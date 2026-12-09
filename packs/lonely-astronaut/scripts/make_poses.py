#!/usr/bin/env python3
"""Turn new Astro pose images (plain studio background, from Flow) into rig-ready cutouts.
usage: make_poses.py <in_dir with name.jpg/png> <out_dir> [--ref c_full_cut.png]
Steps: rembg cutout (isnet-general-use, largest piece only) -> crop -> 1400 px -> defringe (alpha choke + colour bleed)
-> colour-match the suit to the original character art (Lab mean/std, 85%) -> find the two cyan eyes
(centre, long/short radius, tilt, visor colour around them) -> out_dir/<name>.png + out_dir/meta.json.
Needs: pip install --break-system-packages "rembg[cpu]" scikit-image scipy"""
import sys, os, glob, json, argparse
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from skimage import color
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--ref', default='')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
from rembg import remove, new_session
S = new_session('isnet-general-use')
def suit_stats(x):
    m = x[..., 3] > 0.6; lab = color.rgb2lab(x[..., :3])[m]; lab = lab[lab[:, 0] > 25]; return lab.mean(0), lab.std(0)
ref = suit_stats(np.array(Image.open(a.ref).convert('RGBA')).astype(float) / 255) if a.ref else None
meta = json.load(open(os.path.join(a.out, 'meta.json'))) if os.path.exists(os.path.join(a.out, 'meta.json')) else {}
for f in sorted(glob.glob(a.src + '/*.jpg') + glob.glob(a.src + '/*.png')):
    n = os.path.splitext(os.path.basename(f))[0]
    arr = np.array(remove(Image.open(f).convert('RGB'), session=S, post_process_mask=True))
    m = arr[..., 3] > 20; lab, k = ndimage.label(m)
    if k > 1: arr[..., 3][lab != 1 + np.argmax(ndimage.sum(m, lab, range(1, k + 1)))] = 0
    ys, xs = np.where(arr[..., 3] > 20)
    im = Image.fromarray(arr).crop((max(xs.min() - 20, 0), max(ys.min() - 20, 0), min(xs.max() + 20, arr.shape[1]), min(ys.max() + 20, arr.shape[0])))
    sc = 1400 / max(im.size); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    # defringe
    al = im.getchannel('A'); A = np.array(al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))).astype(float) / 255
    rgb = np.array(im.convert('RGB')).astype(float); inner = np.array(al.filter(ImageFilter.MinFilter(9))).astype(float) / 255
    W = np.array(Image.fromarray((inner * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float) / 255
    bl = np.stack([np.array(Image.fromarray((rgb[..., c] * inner).astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(float) for c in range(3)], -1) / np.maximum(W[..., None], 1e-3)
    rgb = np.where((A < 0.98)[..., None], np.clip(bl, 0, 255), rgb) / 255
    x = np.dstack([rgb, A])
    if ref:  # colour-match the suit to the original art so pose swaps don't jump
        mu, sd = suit_stats(x); L = color.rgb2lab(rgb); sel = L[..., 0] > 25
        for c in range(3): L[..., c] = np.where(sel, L[..., c] + 0.85 * ((L[..., c] - mu[c]) / max(sd[c], 1e-3) * ref[1][c] + ref[0][c] - L[..., c]), L[..., c])
        x[..., :3] = np.clip(color.lab2rgb(L), 0, 1)
    out = (x * 255).astype('uint8'); Image.fromarray(out, 'RGBA').save(os.path.join(a.out, n + '.png'))
    # eyes
    v = out.astype(float); H, Wd = v.shape[:2]
    cy = ndimage.binary_closing((v[..., 2] > 175) & (v[..., 1] > 160) & (v[..., 0] < 150) & (v[..., 3] > 200), iterations=2)
    lab, k = ndimage.label(cy); sizes = ndimage.sum(cy, lab, range(1, k + 1)); idx = np.argsort(sizes)[::-1][:2]
    if len(idx) < 2: print(n, 'WARNING: found', len(idx), 'eyes; check the image (visor turned away?)'); continue
    eyes = []
    for i in sorted(idx, key=lambda i: ndimage.center_of_mass(cy, lab, i + 1)[1]):
        yy, xx = np.where(lab == i + 1); cx, cy0 = xx.mean(), yy.mean()
        ev, evec = np.linalg.eigh(np.cov(np.vstack([xx - cx, yy - cy0])))
        Y, X = np.ogrid[:H, :Wd]; d = np.sqrt((X - cx) ** 2 + (Y - cy0) ** 2); rl = 2 * np.sqrt(ev[1])
        ring = (d > rl * 1.5) & (d < rl * 2.1) & (v[..., 3] > 200); px = v[ring][:, :3]; dark = px[px.mean(1) < np.percentile(px.mean(1), 60)]
        eyes.append(dict(u=cx / Wd, v=cy0 / H, rl=rl / H, rs=2 * np.sqrt(ev[0]) / H, ang=float(np.arctan2(evec[1, 1], evec[0, 1])), col=[round(c, 3) for c in np.median(dark, 0) / 255]))
    meta[n] = dict(w=Wd, h=H, eyes=eyes); print(n, im.size, 'eyes ok')
json.dump(meta, open(os.path.join(a.out, 'meta.json'), 'w'), indent=1)
print('Paste into film_rig.html: const POSE_META = <meta.json>; and add the name to POSES.')
