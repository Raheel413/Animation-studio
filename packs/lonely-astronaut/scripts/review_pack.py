#!/usr/bin/env python3
"""Build the 'director's review pack' for one rendered video, so a fresh reviewer can watch it as stills.
usage: review_pack.py <video.mp4> <out_dir> [--focus 7.5,17.4]   (focus = moments to inspect frame by frame)
Writes: overview.jpg (every 0.25 s, timestamped), cuts.jpg (last/first frame at every cut),
motion_<t>.jpg (12 consecutive frames around each focus time and each biggest-motion moment),
report.txt (duration, fps, cuts, glitch frames, loudness, true peak, silence, black frames)."""
import sys, os, subprocess, json, re, glob, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('out'); ap.add_argument('--focus', default='')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
fr = os.path.join(a.out, 'frames'); os.makedirs(fr, exist_ok=True)
for f in glob.glob(fr + '/*.jpg'): os.remove(f)
probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.video]))
vs = [s for s in probe['streams'] if s['codec_type'] == 'video'][0]
num, den = map(int, vs['r_frame_rate'].split('/')); fps = num / den; dur = float(probe['format']['duration'])
has_audio = any(s['codec_type'] == 'audio' for s in probe['streams'])
subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', 'scale=480:-2', '-q:v', '3', fr + '/%05d.jpg'], check=True)
files = sorted(glob.glob(fr + '/*.jpg')); N = len(files)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
except Exception: font = ImageFont.load_default()
def tile(paths, labels, cols, path, w=480):
    ims = [Image.open(p) for p in paths]; h = ims[0].height; rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * w, rows * h), 'black'); d = ImageDraw.Draw(S)
    for i, (im, lb) in enumerate(zip(ims, labels)):
        x, y = (i % cols) * w, (i // cols) * h; S.paste(im, (x, y)); d.rectangle([x, y, x + 92, y + 24], fill='black'); d.text((x + 4, y + 2), lb, fill='yellow', font=font)
    S.save(path, quality=85)
g = lambda i: np.asarray(Image.open(files[i]).convert('L').resize((96, 54)), np.float32)
G = [g(i) for i in range(N)]
diff = [0.0] + [float(np.mean(np.abs(G[i] - G[i - 1]))) for i in range(1, N)]
med = float(np.median(diff[1:])) + 0.5
cuts = [i for i in range(1, N) if diff[i] > max(9, 8 * med)]
bad = [i for i in range(1, N - 1) if min(diff[i], diff[i + 1]) > 25 and float(np.mean(np.abs(G[i + 1] - G[i - 1]))) < 0.6 * min(diff[i], diff[i + 1])]
black = [i for i in range(N) if G[i].mean() < 4]
step = max(1, round(fps / 4)); idx = list(range(0, N, step))
for part in range(0, len(idx), 48):
    sel = idx[part:part + 48]; tile([files[i] for i in sel], [f'{i / fps:5.2f}s' for i in sel], 6, os.path.join(a.out, f'overview_{part // 48 + 1}.jpg'))
if cuts:
    sel = []; lab = []
    for c in cuts: sel += [files[c - 1], files[c]]; lab += [f'{(c - 1) / fps:5.2f}s', f'{c / fps:5.2f}s']
    tile(sel, lab, 4, os.path.join(a.out, 'cuts.jpg'))
focus = [float(x) for x in a.focus.split(',') if x]
# add the 3 biggest motion moments that are not cuts
cand = sorted([i for i in range(2, N - 2) if i not in cuts and all(abs(i - c) > 3 for c in cuts)], key=lambda i: -diff[i])
for i in cand:
    if len(focus) >= len([f for f in a.focus.split(',') if f]) + 3: break
    if all(abs(i / fps - f) > 1.0 for f in focus): focus.append(round(i / fps, 2))
for f in focus:
    c = int(round(f * fps)); sel = list(range(max(0, c - 6), min(N, c + 6)))
    tile([files[i] for i in sel], [f'{i / fps:5.2f}s' for i in sel], 6, os.path.join(a.out, f'motion_{f:05.2f}.jpg'))
rep = [f'video: {a.video}', f'duration {dur:.2f}s  fps {fps:g}  frames {N}  size {vs["width"]}x{vs["height"]}',
       f'cuts at: {", ".join(f"{c / fps:.2f}s" for c in cuts) or "none"}',
       f'glitch frames (differ from both neighbours): {", ".join(f"{b / fps:.2f}s" for b in bad) or "none"}',
       f'black frames: {len(black)} ({", ".join(f"{b / fps:.2f}" for b in black[:12])}{"..." if len(black) > 12 else ""})',
       f'motion per frame: median {med - 0.5:.2f}, max {max(diff[1:]):.1f}; frames with no change at all: {sum(1 for x in diff[1:] if x < 0.05)}',
       f'focus strips: {", ".join(f"{f:.2f}s" for f in focus)}']
if has_audio:
    e = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', a.video, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    s = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', a.video, '-af', 'silencedetect=n=-45dB:d=0.6', '-f', 'null', '-'], capture_output=True, text=True).stderr
    sil = re.findall(r'silence_start: ([\d.]+)', s)
    rep += [f'audio: integrated {I[-1] if I else "?"} LUFS (target -14), true peak {TP[-1] if TP else "?"} dBFS (keep below -1)',
            f'silences over 0.6 s below -45 dB start at: {", ".join(sil) or "none"}']
else: rep.append('audio: NO AUDIO TRACK')
open(os.path.join(a.out, 'report.txt'), 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep))
