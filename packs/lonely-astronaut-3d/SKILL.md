# Lonely Astronaut 3D (Three.js): full episode pipeline

This is the pipeline that made Episode 3, "Falling Into Jupiter" (4:59). Everything is code-rendered: Three.js scenes run in headless Chromium (SwiftShader, no GPU), Python captures and post-processes every frame, ffmpeg assembles, and a numpy synth writes the score. No Blender and no AI video.

Read this whole file before starting. It records every fix that cost time on Episode 3.

## 0. Honest ceiling (tell Raheel up front)
The astronaut is built from code primitives (spheres, capsules, rounded boxes). It reads as a well-lit vinyl toy, about 6.5/10 against Pixar. Lighting, visor, eyes, dust and atmosphere are strong; body shapes are the weak point. To go higher, get a real sculpted Astro model (image-to-3D or a 3D artist, rigged in Mixamo), load it as GLB with `GLTFLoader` and swap it in for the code-built `astro` group in `base.js.part`. The IK and pose code (`ik()`, `cabinPose()`) can then drive the GLB's bones instead.

## 1. Setup (paths are hard-coded to /home/claude/ep3)
```bash
mkdir -p /home/claude/ep3/{web,stills,shots,shots2,dl}
cp packs/lonely-astronaut-3d/engine/* /home/claude/ep3/web/
mv /home/claude/ep3/web/{audio3.py,assemble2.py} /home/claude/ep3/
cp packs/lonely-astronaut-3d/tools/sheet.py /home/claude/ep3/
cd /home/claude/ep3/web && npm init -y >/dev/null && npm i three && python3 -m playwright install chromium
pip install --break-system-packages playwright opencv-python-headless scipy pillow numpy
bash build.sh            # concatenates the .part files into index.html
```
Chromium flags (in rend.py): `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`. Page load takes ~60 s (an 8192x4096 Jupiter map is baked in a shader, plus a PMREM of it). Frames take ~1.5–2.5 s each at 1920x1080.

## 2. Files (concatenated in this order by build.sh)
- `base.js.part` — renderer, procedural canvas textures (worn fabric, scuffed shell, fingerprint/breath-fog visor, brushed metal), the rigged astronaut (`astro`, `head`, `armL/armR` with shoulder/elbow/wrist/finger groups, LED `eyes`), the cabin (walls with a real porthole hole, console `con`, screens, red button, sticky note, cables, tube light), the cold sun key light through the porthole, the light shaft, dust motes, composer (RenderPass, BokehPass, UnrealBloom, OutputPass).
- `jupiter.js.part` — bakes the Jupiter cloud map once (real band layout by latitude, turbulence, white ovals, festoons, Great Red Spot at -22 deg), `makeJupiterMaterial()` (differential band drift, detail tile for close-ups), atmosphere glow.
- `space.js.part` — space scene: Jupiter R=1000, stars, sun, the ship (heat shield, capsule, solar panels), plasma sheath + wake shaders, Pip probe (`makePip()`), parachute, `jupPoint(lat, lon, alt)`.
- `clouds.js.part` — Pip's-eye cloud world: instanced billboard puffs with baked self-shadow, layer colours by depth (white ammonia, tawny NH4SH, water clouds, deep haze), fog dome, ice crystals, mushball hail + lens smear, lightning (flash glow + bolt + puff lighting), Pip's lamp beam.
- `cabin.js.part` — episode props: Pip on its cradle, archive card, amber comms button, "PIP" note, holographic corridor schematic, screen modes (`engine`, `dose`, `g`, `corridor`, `clock`, `home`), porthole backdrops (space / plasma / clouds), visor live feed (render target), Jupiter visor reflection.
- `section.js.part` — Jupiter cutaway with layer caps and labels.
- `shots*.js.part` — every shot as `SHOTS.name = (u, T, t) => {...}` (u = 0..1 progress, T = duration, t = global time). Cabin shots use `cabinPose(t, P_({...}))` + `camSet(pos, look, fov, aperture, focusPoint, shake)`.
- `tail.js.part` — `window.renderShot(name,u,T,t)` returns a JPEG data URL.
- `rend.py` — `python3 rend.py PORT stills name:u:T:t ...` (stills to /home/claude/ep3/stills) or `python3 rend.py PORT shots JOBS.json 0,3,7` (renders those job indices to mp4, through `post.finish`).
- `post.py` — vignette, grain, 2.39 letterbox (BAR=132), Pip telemetry HUD (`TELE` table), glitch, title card, end card, outro text, captions in the bottom bar.
- `audio3.py` — score + SFX + ducked VO mix from the job timeline, writes `mix_full.wav` and `mix_vo_only.wav` at -14 LUFS.
- `assemble2.py` — concat shots, re-draws captions in the bar from `caps2.json`, muxes both mixes.

## 3. Order of work for a new episode
1. Script with the storytelling-master skill. Rules: **Astro speaks within the first 3 seconds** (Episode 1's AVD was 0:51 because the first line came at 0:48), a loop every 60–90 s, ~650–750 spoken words for 5 minutes, humanizer standard, no "not X but Y". Put the script in a Claude Doc with a shot list.
2. Voice: ElevenLabs connector, `creative_generate_speech`, model `eleven_v4`, voice Eric `cjVigY5qzO86Huf0OWal` (check with `creative_list_voices`), `generations_count: 1`, audio tags like `[whispering]` work. One call per batch of paragraphs.
3. **The workspace cannot download from elevenlabsusercontent.com.** Get exact timings anyway: `creative_transcribe_audio` with `connect_from: [speech node_id]` (free), then `creative_get_flow_run_status` returns per-word `start/end`. Build the whole timeline from that and ask Raheel to download and attach the MP3 for the final mix.
4. Build/adapt shots, check stills at the busiest moments (`sheet.py` makes 2-up contact sheets), fix, then render in 2 background processes (split jobs by duration), poll with sleeps.
5. `python3 /home/claude/ep3/assemble2.py` once the MP3(s) are in `vo_src.wav` / `vo2_src.wav`. Deliver a crf ~26 copy with `-vf hqdn3d=0:0:3:3` (grain makes crf 23 files ~800 MB; the denoise brings 5 min to ~50 MB).
6. Deliver two files: full mix and voice-only (Raheel sometimes does sound in CapCut).

## 4. Fixes that already cost time (do not repeat)
- **Eyes:** MeshBasicMaterial colour x0.3, bloom strength ~0.32, radius ~0.22, threshold 0.95, otherwise they blow out into white spotlights.
- **Right hand:** solve the arm with `ik()`, then force the wrist world orientation palm-down with the index extended (see `cabinPose`). Knuckle/wrist/palm spheres (`extras`) make the glove read as one piece.
- **Console glare:** brushed-metal roughness map caused white streaks under the wrist in macro shots; macro shots use a matte panel and dimmer green/amber screen lights.
- **Layout:** astro faces +z, console at z=0.62 in front, porthole at (-0.38, 1.5, -1.58) behind. Monitors face the astronaut, so cameras in front of the console see their backs.
- **Visor:** the visor sphere segment must be centred on +z (`phiStart = PI/2 - 0.36 PI`).
- **Jupiter:** sample the baked map with `pow(c, 2.2)` (double sRGB otherwise = washed out); keep the drift time small (`t * 0.15`) or the Great Red Spot shears into a smear; put the sun on the side you film.
- **Clouds:** puffs darker than the fog read as mould; light puffs mostly by camera depth (`dl = mix(d, camDepth, 0.9)`). Lightning flashes must be placed relative to the camera's forward vector or they happen behind the lens.
- **Captions:** skip every token inside `[audio tags]` (multi-word tags like `[quietly, close to the mic]` leaked into captions on Episode 3).
- **Mix:** ElevenLabs VO comes in quiet (~-26 dB RMS); normalise VO to about -19 dB, bed to about -29 dB, and duck the bed under speech (see `audio3.py`).
- `v3()` must be defined before any part that uses it at top level (it lives in jupiter.js.part).

## 5. Weak spots to improve next
Sculpted Astro model (biggest win); more volumetric white/brown cloud layers; smooth mushballs (higher icosahedron detail); closer Jupiter surface detail.
