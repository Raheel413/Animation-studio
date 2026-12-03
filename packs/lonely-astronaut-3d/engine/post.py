import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
W, H, BAR = 1920, 1080, 132
F_THIN = "/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf"
F_LIGHT = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
F_REG = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]
yy, xx = np.mgrid[0:H, 0:W]
VIG = np.clip(1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2), 0, 1).astype(np.float32)[..., None]
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
# Pip telemetry per shot: (depth km, pressure bar, temp C) at u=0 and u=1
TELE = {'cl_pipfall': ((2, 0.5, -125), (12, 0.75, -118)), 'cl_ammonia': ((14, 0.8, -115), (26, 1.0, -108)),
        'cl_brown': ((38, 1.6, -72), (52, 2.3, -55)), 'cl_lightning': ((64, 3.2, -25), (78, 4.6, -4)),
        'cl_hail': ((80, 5.0, 2), (86, 5.8, 12)), 'cl_deep': ((105, 10.0, 62), (118, 15.0, 95)),
        'cl_down': ((119, 16.0, 100), (124, 18.5, 122)), 'cl_last': ((126, 21.0, 145), (132, 22.0, 152))}
def hud(img, name, u, t):
    if name not in TELE: return img
    a, b = TELE[name]; d, p, tc = [lerp(a[i], b[i], u) for i in range(3)]
    pil = Image.fromarray(img); dr = ImageDraw.Draw(pil, 'RGBA'); x0, y0 = 70, H - BAR - 150
    warn = p >= 20.5
    col = (255, 90, 70, 235) if warn else (255, 190, 120, 220)
    dr.text((x0, y0), 'PIP  ·  LIVE', font=font(F_MONO, 22), fill=(255, 176, 90, 230))
    if int(t * 2) % 2 == 0: dr.ellipse((x0 + 168, y0 + 6, x0 + 180, y0 + 18), fill=(255, 70, 50, 230))
    dr.text((x0, y0 + 36), f'DEPTH     {d:6.1f} km', font=font(F_MONO, 26), fill=(230, 230, 230, 220))
    dr.text((x0, y0 + 70), f'PRESSURE  {p:6.1f} bar', font=font(F_MONO, 26), fill=col)
    dr.text((x0, y0 + 104), f'TEMP      {tc:+6.0f} °C', font=font(F_MONO, 26), fill=col)
    return np.array(pil)
def glitch(img, k, seed):
    if k <= 0: return img
    rng = np.random.default_rng(seed); out = img.copy()
    for _ in range(int(6 + 30 * k)):
        y = rng.integers(BAR, H - BAR - 40); h = rng.integers(4, 40); dx = int(rng.integers(-120, 120) * k)
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    if k > 0.6: out = (out * (1 - (k - 0.6) / 0.4 * 0.9)).astype(np.uint8)
    return out
def title(img, text, sub, k):
    if k <= 0: return img
    pil = Image.fromarray(img); dr = ImageDraw.Draw(pil, 'RGBA'); f = font(F_THIN, 92)
    tw = dr.textlength(text, font=f); dr.text(((W - tw) / 2, H / 2 - 70), text, font=f, fill=(245, 245, 245, int(255 * k)))
    if sub:
        f2 = font(F_LIGHT, 30); sw = dr.textlength(sub, font=f2); dr.text(((W - sw) / 2, H / 2 + 50), sub, font=f2, fill=(200, 205, 215, int(220 * k)))
    return np.array(pil)
def endcard(img, lines, k):
    if k <= 0: return img
    pil = Image.fromarray(img); dr = ImageDraw.Draw(pil, 'RGBA'); f = font(F_LIGHT, 40); y = H / 2 - 30 * len(lines)
    for i, l in enumerate(lines):
        kk = sm(k * 3 - i * 0.6); lw = dr.textlength(l, font=f); dr.text(((W - lw) / 2, y + i * 62), l, font=f, fill=(240, 240, 240, int(255 * kk)))
    return np.array(pil)
def caption(img, text, k):
    if not text or k <= 0: return img
    pil = Image.fromarray(img); dr = ImageDraw.Draw(pil, 'RGBA'); f = font(F_REG, 34)
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        tst = (cur + ' ' + w_).strip()
        if dr.textlength(tst, font=f) > 1500: lines.append(cur); cur = w_
        else: cur = tst
    lines.append(cur); lines = lines[-2:]
    y = H - BAR + (BAR - 44 * len(lines)) / 2 - 4
    for i, l in enumerate(lines):
        lw = dr.textlength(l, font=f); dr.text(((W - lw) / 2, y + i * 44), l, font=f, fill=(235, 235, 235, int(240 * k)))
    return np.array(pil)
def finish(bgr, job, u, t, i):
    img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    img = img * VIG
    fx = job.get('fx', {})
    if 'white' in fx:  # radio blackout flash at the end of a shot
        a, b = fx['white']; k = sm((u - a) / max(1e-3, b - a)); img = img * (1 - k) + k
    if 'fadein' in fx: img *= sm(u / fx['fadein'])
    if 'fadeout' in fx: img *= 1 - sm((u - (1 - fx['fadeout'])) / fx['fadeout'])
    rng = np.random.default_rng(i * 7919 + 13); img = img + rng.normal(0, 0.016, (H, W, 1)).astype(np.float32)
    img = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    if not fx.get('nohud'): img = hud(img, job['name'], u, t)
    if 'glitch' in fx: img = glitch(img, sm((u - fx['glitch']) / (1 - fx['glitch'])), i)
    if 'title' in fx:
        a, b = fx['title']; k = sm((u - a) / 0.12) * (1 - sm((u - b) / 0.1)); img = title(img, 'FALLING INTO JUPITER', 'what an astronaut would actually see', k)
    if 'outro' in fx:
        pil = Image.fromarray(img); dr = ImageDraw.Draw(pil, 'RGBA'); k1 = sm((t - 1.2) / 1.2); k2 = sm((t - 2.4) / 1.2)
        dr.text((120, 330), 'LONELY ASTRONAUT', font=font(F_THIN, 78), fill=(240, 240, 240, int(255 * k1)))
        dr.line((124, 430, 124 + int(520 * k1), 430), fill=(255, 170, 80, int(200 * k1)), width=2)
        dr.text((122, 452), 'Next transmission soon.', font=font(F_LIGHT, 34), fill=(205, 210, 220, int(230 * k2)))
        img = np.array(pil)
    if 'end' in fx: img = endcard(img, ['The Galileo probe fell into Jupiter on 7 December 1995.', 'It sent back data for 57 minutes.', 'Then the planet kept it.'], sm((u - 0.05) / 0.5))
    img[:BAR] = 0; img[-BAR:] = 0
    for (s, e, txt) in job.get('caps', []):
        if s - 0.05 <= t <= e:
            k = min(sm((t - s + 0.05) / 0.15), sm((e - t) / 0.15)); img = caption(img, txt, k)
    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
