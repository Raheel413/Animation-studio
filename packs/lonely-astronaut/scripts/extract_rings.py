"""Turn the Saturn model's ring texture sheet (the ring disc sits in its top-right quadrant) into a radial
colour/alpha strip for film.html's ring shader. usage: python3 -I extract_rings.py rings_baseColor.png rings_strip.png"""
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(np.float32) / 255.
h, w = im.shape[:2]; q = im[0:h // 2, w // 2:w]
ys, xs = np.nonzero(q[..., 3] > 0.02); cy, cx = ys.mean(), xs.mean()
R = int(min(q.shape[0] // 2, np.sqrt(((ys - cy) ** 2 + (xs - cx) ** 2).max())) + 2)
prof = np.zeros((R, 4)); cnt = np.zeros(R)
for ang in np.linspace(0, 2 * np.pi, 720, endpoint=False):
    r = np.arange(R); y = (cy + r * np.sin(ang)).astype(int); x = (cx + r * np.cos(ang)).astype(int)
    ok = (y >= 0) & (y < q.shape[0]) & (x >= 0) & (x < q.shape[1])
    prof[r[ok]] += q[y[ok], x[ok]]; cnt[r[ok]] += 1
prof /= np.maximum(cnt, 1)[:, None]
nz = np.nonzero(prof[:, 3] > 0.03)[0]; strip = prof[nz.min():nz.max() + 1]
lum = strip[:, :3].mean(-1); strip[:, :3] = np.clip(strip[:, :3] * 0.82 / max(np.percentile(lum, 97), 1e-3), 0, 1)   # the sheet is stored dark
img = (strip * 255).astype(np.uint8)[None].repeat(8, 0)
Image.fromarray(img, 'RGBA').resize((1024, 8)).save(sys.argv[2])
print('ring strip', sys.argv[2], 'inner/outer ratio', round((nz.max()) / max(nz.min(), 1), 3))
