# Astro pose rig (how Astro moves)

Astro acts through **full-body pose cutouts** made from Raheel's character art. They are swapped mid-motion like a 2D animator's key poses, and each one is kept alive in between by code. Engine: `engine/film_rig.html` (film.html plus the rig). Poses live in `assets/poses/` (PNG + `meta.json`). In an episode folder, copy the engine next to `assets/` (from `get_space_assets.sh`) and copy `assets/poses/` to `poses/`; the engine loads `poses/<name>.png`. Render with `record.mjs film_rig.html out.mp4 --seconds N --fps 24 --size 1920x1080` (about 1.1 s a frame here; black-hole frames are slower).

## Poses on hand (Dec 2026)
| name | reads as | faces | notes |
|---|---|---|---|
| sit | sitting on nothing, hands on knees | screen right | calm wides, watching |
| pushoff | kicking off a wall, legs bent | screen left (mirror to go right) | entrances, starts of glides |
| reach | one arm forward | camera | arm is bent; reads as "reach/hello" more than a full stretch |
| tumble | upside down, limbs loose | n/a | use `spin` to rotate about his body |
| lookback | side-on, looking over the shoulder | screen left (mirror) | looking at something big |
| wave | front, hand raised | camera | endings, greeting the viewer |

## Making new poses (Google Flow, Raheel's account, in his Chrome)
1. Open flow.google.com in a new tab (he's signed in). Project → **+ → Create character → Add from project**, using the "Astro" character already made from `full.jpg` (or upload `full.jpg`; Flow asks him to confirm image rights, which is his click, not yours).
2. In the prompt box type `@Astro`, pick the character, then ask for N images: "this exact character (same suit, helmet with two cyan capsule eyes, cape, same 3D render style), full body fully in frame with margin, plain flat light-grey seamless studio background, soft even key light from the upper left, no props, no text, portrait 3:4. Poses, one per image: …". Nano Banana 3 keeps him on-model.
3. Each image: ⋮ → Download → 2K. Ask Raheel before downloading. The files land in his Downloads.
4. Bring them over: `device_request_folder_access` for Downloads (he approves), then `device_stage_files`. Copy them to a working folder with short names (`reach.jpg`).
5. `python3 scripts/make_poses.py <folder> assets/poses --ref <pack assets>/c_full_cut.png`. This cuts out, defringes, colour-matches the suit to the original art (unmatched poses made the swap look like a different character), and measures the eyes. Look at the cutouts on a dark background before using them.
6. Paste the new `meta.json` into film_rig.html (`const POSE_META = …`) and add the names to `POSES`.

## Driving it: `pose({...})` once per frame in `shot(t)`
- `a`, `b`, `mix`: current pose, next pose, 0→1. **Only one body is ever drawn** (b takes over at mix ≥ 0.5). Two cards cross-fading looked like a double exposure; the director failed it.
- `blur: [x, y]`: directional motion blur in UV units. Carries the motion (velocity × 0.006), and on a swap a 3–4 frame pulse of about 0.05 along the move. That pulse is the smear that sells the change.
- `squash: [sx, sy]`: anticipation dip before a swap (about 0.06 over 6–8 frames), then a `spring()` overshoot after it.
- `drag: [x, y]`: limbs trail opposite to velocity (about −velocity × 0.03).
- `spin`: rotation about the body centre (not the helmet).
- `mirror: {name: true}`: flips a pose; the lighting and the eye look flip with it.
- `look: [x, y]` (screen direction, −1..1), `blink` (`blinkAt(t, [...])`), `wide`, `flut` (cape and loose-part flutter), `eyes: 0` to keep the painted eyes.
- The rig origin is the **helmet**, so the head stays put through a swap. Size is normalised by eye size, so every pose is the same Astro scale.

## Rules learned in review
- Swap on a motion peak, never on a still hold: anticipation, then the smear (3–4 frames), then the overshoot.
- Keep the whole body inside the 2.39 frame with clear space at the bars; check the first and last frames of every shot.
- Keep his helmet off strong lines (ring edges, accretion-disk planes); keep dark space under his boots so he floats.
- Eyes lead: turn them 0.3–0.5 s before a swap or a cut (an eye line into the next shot).
- After any change to the poses, check that the suit colour matches across a swap (bright-pixel mean before and after; it should be within a few levels).
