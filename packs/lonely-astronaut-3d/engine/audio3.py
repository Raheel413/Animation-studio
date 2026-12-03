import numpy as np, json, subprocess, os
from scipy.signal import lfilter, butter, sosfilt
SR = 48000
E = '/home/claude/ep3'
jobs = json.load(open(f'{E}/jobs2.json')); items = json.load(open(f'{E}/items2.json'))
TOT = jobs[-1]['t0'] + jobs[-1]['T']; N = int(TOT * SR) + SR
rng = np.random.default_rng(7)
def tt(n): return np.arange(n) / SR
def sec(t): return int(t * SR)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def env(n, a, r):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
music = np.zeros((N, 2)); sfx = np.zeros((N, 2))
def put(buf, t0, x, gain=1.0, pan=0.0):
    i = sec(t0); x = np.asarray(x)
    if x.ndim == 1: x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    j = min(N, i + len(x)); buf[i:j] += x[:j - i] * gain
def shots(name): return [j for j in jobs if j['name'] == name]
NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)
# --- instruments ---
def cello(f, dur, amp=1.0, att=1.2, rel=1.5):
    n = sec(dur); t = tt(n); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 1.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR; x = sum(np.sin(ph * h) / h ** 1.15 for h in range(1, 9))
    x = lp(x, 2400) * env(n, att, rel) * amp; return x
def piano(f, dur=4.0, amp=1.0):
    n = sec(dur); t = tt(n); x = sum(np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h * h)) * np.exp(-t * (1.1 + 0.7 * h)) / h ** 1.4 for h in range(1, 8))
    x *= np.minimum(1, t / 0.004); return x * amp
def pad(fs, dur, amp=1.0, att=3, rel=3):
    n = sec(dur); t = tt(n); x = np.zeros(n)
    for f in fs:
        for d in (-0.15, 0, 0.17): x += np.sin(2 * np.pi * (f + d) * t + rng.random() * 6) + 0.3 * np.sin(2 * np.pi * 2 * (f + d) * t)
    return lp(x, 1800) * env(n, att, rel) * amp / len(fs)
def noise(n): return rng.normal(0, 1, n)
# --- score (D minor -> D major) ---
D2, F2, A2, C3, D3, F3, A3, Bb2, G2 = [NOTE(n) for n in (38, 41, 45, 48, 50, 53, 57, 46, 43)]
put(music, 0.0, cello(D2, 31.5, 0.22, 4, 3), pan=-0.1)
for i, (tm, n) in enumerate([(4.0, 74), (9.5, 77), (15.0, 81), (21.0, 79), (26.0, 74)]): put(music, tm, piano(NOTE(n), 5, 0.10), pan=0.3)
# title hit
tit = shots('sp_title')[0]['t0']
put(music, tit, lp(noise(sec(3)), 120) * env(sec(3), 0.01, 2.8) * 0.9); put(music, tit, pad([D3, F3, A3], 6, 0.25, 0.05, 4))
# cabin/plan section: slow chord cycle
prog = [[D3, F3, A3], [Bb2, D3, F3], [F2, A2, C3], [C3, G2 * 2, NOTE(52)]]
t = tit + 3.5
while t < 110:
    for ch in prog:
        if t >= 110: break
        put(music, t, pad(ch, 9, 0.16, 2.5, 3)); put(music, t, cello(ch[0] / 2, 8.5, 0.12, 2, 2.5)); t += 8
for i, tm in enumerate(np.arange(36, 108, 5.3)): put(music, tm, piano(NOTE([74, 77, 76, 72, 74, 81, 79, 77][i % 8]), 4, 0.06), pan=0.25)
# entry: rising cluster
ent = shots('sp_entry')[0]; a = ent['t0'] - 4; dur = ent['T'] + 4 + 5.3
for k, n in enumerate([50, 51, 53, 56, 57]):
    put(music, a + k * 0.6, cello(NOTE(n), dur - k * 0.6, 0.10, 3.5, 0.3))
# blackout: hard silence -> music resumes with tremolo
gf = shots('c_gforce')[0]; black = gf['t0'] + gf['T'] - 1.2
cut = sec(black); music[cut:cut + sec(1.4)] = 0
def trem(f, dur, amp):
    n = sec(dur); x = cello(f, dur, 1, 1, 1); return x * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt(n))) * amp
for f in (D3, A3 / 2, F3 / 2): put(music, black + 1.4, trem(f, 151.9 - black, 0.06))
# descent: long falling pads, one per layer
desc = [(152, [D3, F3, A3]), (172, [C3, F3, A2 * 2]), (188, [Bb2, D3, F3]), (200, [A2, C3, F3]), (214, [G2, Bb2, D3]), (228, [F2, A2, D3])]
for (s, ch), nx in zip(desc, desc[1:] + [(235.3, None)]):
    put(music, s, pad(ch, nx[0] - s + 2.5, 0.17, 2.5, 2.5)); put(music, s, cello(ch[0] / 2, nx[0] - s + 2, 0.10, 2, 2))
# 'Pip?' : everything stops
pq = shots('c_pipq')[0]; s0 = sec(pq['t0'] + 0.9); music[s0:sec(pq['t0'] + pq['T'])] *= np.linspace(1, 0, sec(pq['t0'] + pq['T']) - s0)[:, None] ** 3
# emergence -> D major, piano melody, warm call home
em = shots('x_emerge')[0]['t0']
put(music, em, pad([D3, NOTE(54), A3], 10, 0.22, 4, 4)); put(music, em, cello(D2, 10, 0.14, 4, 4))
ce = shots('c_empty')[0]['t0']
for i, n in enumerate([74, 76, 78, 81, 78, 76, 74, 73, 74]): put(music, ce + i * 1.6, piano(NOTE(n), 5, 0.09), pan=0.2)
put(music, ce, pad([D3, NOTE(54), A3], 21, 0.13, 3, 4))
for i, ch in enumerate([[Bb2, D3, F3], [F2, A2, C3], [G2, Bb2, D3], [A2, NOTE(49), NOTE(52)]]): put(music, 268.3 + i * 3.4, pad(ch, 4.2, 0.15, 0.8, 1.5))
call = shots('c_call')[0]['t0']
put(music, call + 1.4, pad([D3, NOTE(54), A3, NOTE(62)], 17, 0.24, 1.5, 6)); put(music, call + 1.4, cello(D2, 16, 0.16, 1.5, 6))
for i, n in enumerate([81, 78, 74, 78, 86]): put(music, call + 2 + i * 1.8, piano(NOTE(n), 5, 0.08), pan=0.2)
# --- SFX ---
for j in jobs:  # cabin hum on all cabin shots, quiet breathing on helmet close shots
    if j['name'].startswith('c_'):
        n = sec(j['T']); x = lp(noise(n), 90) * 0.5 + 0.25 * np.sin(2 * np.pi * 55 * tt(n)) + 0.08 * np.sin(2 * np.pi * 110 * tt(n)); put(sfx, j['t0'], x * env(n, 0.15, 0.15), 0.10)
        ph = ((tt(n) + j['t0']) % 4.2) / 4.2; br = np.where(ph < 0.4, np.sin(np.pi * ph / 0.4), 0) * 0.8 + np.where((ph > 0.5) & (ph < 0.95), np.sin(np.pi * (ph - 0.5) / 0.45), 0) * 0.55
        put(sfx, j['t0'], bp(noise(n), 300, 2500) * br * env(n, 0.1, 0.1), 0.035)
    if j['name'].startswith('cl_'):
        n = sec(j['T']); x = lp(noise(n), 400) + 0.4 * bp(noise(n), 800, 3000); put(sfx, j['t0'], x * env(n, 0.3, 0.3), 0.05)
def thunder(t0, g=1.0):
    n = sec(3.5); x = lp(noise(n), 160) * np.exp(-tt(n) * 1.3) + 0.5 * bp(noise(n), 1500, 5000) * np.exp(-tt(n) * 18); put(sfx, t0, x, 0.55 * g)
for j in jobs:
    if j['name'] == 'cl_lightning':
        fr = [0.10, 0.45, 0.62, 0.85] if j['T'] > 4 else [0.3]
        for f in fr: thunder(j['t0'] + f * j['T'] + 0.25, 1.0 if j['T'] > 4 else 0.7)
    if j['name'] == 'cl_hail':
        for f in ([0.3, 0.8] if j['T'] > 4 else [0.5]): thunder(j['t0'] + f * j['T'] + 0.25, 0.7)
        for k in range(int(j['T'] * 3)): put(sfx, j['t0'] + rng.random() * j['T'], bp(noise(sec(0.15)), 200, 1500) * np.exp(-tt(sec(0.15)) * 30), 0.15, pan=rng.random() - 0.5)
        if j['T'] > 4: put(sfx, j['t0'] + 0.55 * j['T'], lp(noise(sec(0.6)), 300) * np.exp(-tt(sec(0.6)) * 9), 0.9)
    if j['name'] == 'cl_ammonia':
        for k in range(30): put(sfx, j['t0'] + rng.random() * j['T'], np.sin(2 * np.pi * (3000 + 3000 * rng.random()) * tt(sec(0.4))) * np.exp(-tt(sec(0.4)) * 12), 0.02, pan=rng.random() * 1.6 - 0.8)
    if j['name'] in ('c_window', 'c_window2', 'c_eyes', 'c_comeon'):
        n = sec(j['T']); x = bp(noise(n), 200, 1200) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.3 * tt(n))); put(sfx, j['t0'], x * env(n, 0.3, 0.3), 0.10)
        for k in range(2): f0 = 40 + 30 * rng.random(); m = sec(2.5); put(sfx, j['t0'] + rng.random() * max(0.1, j['T'] - 2.5), lp(np.sin(2 * np.pi * np.cumsum(f0 + 15 * np.sin(2 * np.pi * 0.7 * tt(m))) / SR) * (1 + 0.5 * noise(m)), 500) * env(m, 0.6, 1.2), 0.25)
    if j['name'] == 'sp_entry':
        n = sec(j['T'] + 5.3); x = lp(noise(n), 250) * np.linspace(0, 1, n) ** 1.5 + 0.3 * bp(noise(n), 600, 3000) * np.linspace(0, 1, n) ** 2; put(sfx, j['t0'], x, 0.5)
    if j['name'] == 'c_gforce':
        n = sec(j['T'] - 1.2); x = lp(noise(n), 120) * (1 + 0.5 * np.sin(2 * np.pi * 9 * tt(n))); put(sfx, j['t0'], x * env(n, 0.05, 0.02), 0.6)
    if j['name'] == 'c_press': put(sfx, j['t0'] + 0.82 * j['T'], bp(noise(sec(0.05)), 1000, 6000) * np.exp(-tt(sec(0.05)) * 80), 0.6)
    if j['name'] == 'x_drop':
        put(sfx, j['t0'] + 0.15 * j['T'], lp(noise(sec(0.8)), 200) * np.exp(-tt(sec(0.8)) * 8), 0.8)
        n = sec(1.5); put(sfx, j['t0'] + 0.32 * j['T'], bp(noise(n), 150, 900) * env(n, 0.05, 1.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 12 * tt(n))), 0.3)
    if j['name'] == 'cl_last':
        n = sec(j['T']); k = np.clip((tt(n) / j['T'] - 0.6) / 0.4, 0, 1); x = bp(noise(n), 800, 6000) * k * (rng.random(n) > 0.4); put(sfx, j['t0'], x, 0.12)
    if j['name'] == 'c_pipq':
        n = sec(1.2); put(sfx, j['t0'], bp(noise(n), 800, 6000) * np.linspace(0.3, 0, n), 0.08)
    if j['name'] == 'x_emerge':
        n = sec(j['T']); x = lp(noise(n), 200) * np.linspace(1, 0, n) ** 2; put(sfx, j['t0'], x, 0.4)
    if j['name'] == 'c_call':
        put(sfx, j['t0'] + 0.4 * j['T'], bp(noise(sec(0.06)), 1500, 6000) * np.exp(-tt(sec(0.06)) * 60), 0.4)
        n = sec(1.0); put(sfx, j['t0'] + 0.42 * j['T'], bp(noise(n), 1000, 4000) * np.linspace(0.4, 0, n), 0.05)
# --- VO track ---
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)
srcs = [load(f'{E}/vo_src.wav')]
p2 = f'{E}/vo2_src.wav'
srcs.append(load(p2) if os.path.exists(p2) else None)
vo = np.zeros(N)
for it in items:
    s = srcs[it['src']]
    if s is None: continue
    seg = s[sec(it['s0']):sec(it['s1'])].copy(); f = min(len(seg), 240); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    i = sec(it['dst']); vo[i:i + len(seg)] += seg[:N - i]
missing2 = srcs[1] is None
# ducking
act = np.abs(vo) > 0.01
vo *= 10 ** ((-19.0 - 20 * np.log10(np.sqrt((vo[act] ** 2).mean()) + 1e-9)) / 20)
bed = music * 0.9 + sfx
bed *= 10 ** ((-29.0 - 20 * np.log10(np.sqrt((bed ** 2).mean()) + 1e-9)) / 20)
e = lp(np.abs(vo), 5); e = e / (np.percentile(e[act], 95) + 1e-9); duck = 1 - 0.62 * np.clip(e * 1.5, 0, 1)
bed = bed * duck[:, None]
mix = bed + np.stack([vo, vo], 1)
n_out = sec(TOT)
def wav(path, x):
    x = x[:n_out]; peak = np.abs(x).max(); x = x / max(peak, 1e-9) * 0.89 if peak > 0.89 else x
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), path], input=x.astype(np.float32).tobytes(), check=True)
wav(f'{E}/mix_full.wav', mix)
wav(f'{E}/mix_vo_only.wav', np.stack([vo, vo], 1))
r=lambda x: 20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a in range(0,int(TOT)-10,30): print(a, 'bed',round(r(bed[sec(a):sec(a+30),0]),1),'vo',round(r(vo[sec(a):sec(a+30)]),1))
print('ok', 'VO2 MISSING' if missing2 else 'VO2 in')
