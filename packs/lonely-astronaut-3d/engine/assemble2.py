import json, subprocess, os, sys, numpy as np, cv2
sys.path.insert(0, '/home/claude/ep3/web'); import post
E = '/home/claude/ep3'
jobs = json.load(open(f'{E}/jobs2.json')); caps = json.load(open(f'{E}/caps2.json'))
files = [j['out'] for j in jobs]
missing = [f for f in files if not os.path.exists(f)]
if missing: print('missing', missing); sys.exit(1)
open('/tmp/ep3list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '/tmp/ep3list.txt', '-c', 'copy', f'{E}/out_raw.mp4'], check=True)
# caption pass: clear the bottom bar and draw the corrected captions
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{E}/out_raw.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'{E}/out_video.mp4'], stdin=subprocess.PIPE)
n = 0; FS = 1920 * 1080 * 3
while True:
    buf = dec.stdout.read(FS)
    if len(buf) < FS: break
    img = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3).copy(); t = n / 24
    img[-post.BAR:] = 0
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    for (s, e, txt) in caps:
        if s - 0.05 <= t <= e:
            k = min(post.sm((t - s + 0.05) / 0.15), post.sm((e - t) / 0.15)); rgb = post.caption(rgb, txt, k)
    enc.stdin.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR).tobytes()); n += 1
enc.stdin.close(); enc.wait(); print('frames', n)
subprocess.run(['python3', f'{E}/audio3.py'], check=True)
for wavf, out in [('mix_full.wav', 'Lonely Astronaut - Falling Into Jupiter.mp4'), ('mix_vo_only.wav', 'Lonely Astronaut - Falling Into Jupiter (voice only).mp4')]:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{E}/out_video.mp4', '-i', f'{E}/{wavf}', '-map', '0:v', '-map', '1:a', '-vf', 'hqdn3d=0:0:3:3', '-c:v', 'libx264', '-crf', '24', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{E}/{out}'], check=True)
print('done')
