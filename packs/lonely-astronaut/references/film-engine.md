# film.html: the 2.5D film engine

`engine/film.html` is a single three.js page that renders any moment of an episode with `window.renderAt(t)`. It holds the 17-second proof (Astro beside NASA's Cassini model at a real-texture Saturn, a medium on the rings, then Astro in front of a ray-traced black hole) and is the template for every new episode's space and exterior shots. Real assets come from `scripts/get_space_assets.sh` (see `space-assets.md`).

## Setup (chat sandbox or Colab)
```bash
bash <animation-toolbox>/scripts/setup_web.sh            # ~/animtools: playwright, three, record.mjs
mkdir -p ~/animtools/ep && cd ~/animtools/ep && ln -sf ../node_modules node_modules
cp <this skill>/engine/{film.html,stills.mjs} .
cp <repo>/packs/lonely-astronaut/assets/c_full_cut.png astro.png      # the real character art
bash <this skill>/scripts/get_space_assets.sh .                        # ./assets: star map, planet maps, spacecraft, ring strip, CREDITS.md
PAGE=film.html node stills.mjs 3 9 14                      # stills -> st_*.jpg, ~0.7 s each (~2 s in black-hole shots)
node ../record.mjs film.html ep_raw.mp4 --size 1920x1080 --fps 24 --seconds 17 --audio mix.wav
```
Speed in the chat sandbox: about 1 s per 1080p frame including capture (15 s at 24 fps = 6 min). Longer pieces: render shot ranges in parallel pages (one Chrome each, max 2 on the 2-core sandbox) or in Colab (animation-toolbox `colab/toolbox_colab.ipynb`, engine "browser page").

## Structure of the page
| Part | What it is | Knobs |
|---|---|---|
| `SUN` | key light direction, shared by planet, rings, glare and Astro's relight | keep fixed per sequence |
| sky | the real NASA Tycho star map (`uStars`, `uGain` ~3.2) over a faint fbm nebula wash | gain |
| `stars()` | one mid-depth point layer for parallax (the far stars come from the real map) | count, size |
| planet | sphere with a real map (`uMap`, default Saturn 8K; `uUseMap` 0 = procedural bands) + atmosphere shell + rings from the real ring strip (`uStrip`), with the planet's shadow | `uGain`, `uSoft`, `uMap` (swap to `jupiter8k.jpg`, `neptune.jpg`...), position/rotation per shot; set `ring.visible = false` for planets without rings |
| `craft` | a NASA spacecraft GLB (default Cassini), Draco-decoded, normalised to 2.4 units, lit by `sunLight` + hemisphere | load another file the same way (`voyager.glb`, `juno.glb`, `jwst.glb`, `hubble.glb`, `iss.glb`) |
| `bhScene` | full-screen black-hole lensing layer drawn before the main scene | `BH = true` in a shot, `bhView(pos, target, fov)` (see `space-assets.md`) |
| glare | sun sprite placed along `SUN` from the camera | opacity |
| Astro card | `PlaneGeometry(…, 90, 130)` with the character art; vertex shader = secondary motion, fragment shader = relight, rim, visor reflection, code-drawn eyes | see below |
| dust | out-of-focus bokeh points; size from distance to `uFocus` | `uFocus` per shot = distance to Astro |
| post | RenderPass, UnrealBloom (0.42, 0.55, 0.9), OutputPass (ACES), grade pass (aberration, split tone, vignette, grain, `uFade`) | |
| DOM | letterbox bars, `#cap` caption, `#title` card: HTML over the canvas, recorded with the frame | |
| `shot(t)` | the timeline: one `if` block per shot sets every object, camera and uniform from `t` | add shots here |

## Astro card uniforms
| Uniform | Meaning | Typical |
|---|---|---|
| `uHead` (x, y) | head roll (rad) and sideways shift | roll ±0.06, shift 0-0.4 |
| `uLook` (x, y) | eye direction, -1..1 | eyes lead the head |
| `uBlink` | 0 open, 1 closed | from `blinkAt(t, [times])` |
| `uEyeOpen`, `uEyeWide` | lid height; widen for surprise/wonder | wide 0.15 curious, 0.7 awe |
| `uKey`, `uKeyCol`, `uFill`, `uRim`, `uExpo` | relight | see the look bible |
| `uRefl`, `uReflShift` | visor reflection strength and the planet limb's position on the glass | animate the shift for a sliding reflection |
| `uCape`, `uArm` | cape wave amount, extra left-arm angle (a reach or wave) | |

The motion masks are tuned for `c_full_cut.png` (image coords, x right, y down): head above y 0.31 (neck pivot 0.50, 0.31), chest 0.30-0.55, left arm x<0.33 from y 0.36 (shoulder 0.33, 0.37), right arm x 0.62-0.86, legs below y 0.62 (hip 0, 0.62), cape x>0.68 and y 0.34-0.68, visor centre (0.565, 0.150) radii (0.165, 0.115), eyes at (0.537, 0.172) and (0.637, 0.163). For another cutout, measure the same points on that image and add a pose block with its own numbers; until then, set `uCape`, arms and head to 0 for it (it still gets relight, rim and eyes if the eye positions are set).

## Adding a shot
1. Add an `else if (t < END)` block in `shot(t)`: set planet (position, `uGain`, `uSoft`), Astro (position, scale, rotation), camera (`kv([...],[...],k)` from start to end with `ease`), `dust` focus, the Astro uniforms, caption text and opacity.
2. Stills at three moments, read them, fix, then record.
3. New worlds (a ship exterior, a moon surface, a station) go in as new scene objects created once at the top and shown/hidden per shot. Build them with the same rules: lit by `SUN`, value lower than Astro, three depth layers.
