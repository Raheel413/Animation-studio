# Real space assets (NASA models, maps, real sky, black hole)

Fetch for an episode: `bash $SKILL/scripts/get_space_assets.sh <episode folder>` (about 7 s, 71 MB) → `<folder>/assets/` and `assets/CREDITS.md`. Paste the CC-BY lines from CREDITS.md into the video description of every episode that uses those models (the channel is monetized; CC-BY allows that with credit).

## What is fetched and what it is for
| File | Source / license | Use |
|---|---|---|
| `stars.jpg` (2880x1440) | NASA Tycho star map | The real night sky on the sky sphere (`uStars`, gain about 3) and behind the black hole. The Milky Way is real and in the right place. |
| `saturn8k.jpg` (4096x2048), `rings_strip.png` | "Realistic Saturn 8K" by Shady Tex, CC-BY-4.0 | Saturn's real banding; the ring shader reads the real ring structure (gaps, Cassini Division) from the strip, inner 1.24 R to outer 2.91 R. |
| `jupiter8k.jpg` | "Realistic Jupiter" by Shady Tex, CC-BY-4.0 | Jupiter close-ups (set `uMap` to it). |
| `jupiter.jpg`, `saturn.jpg`, `neptune.jpg`, `mars.jpg`, `earth.jpg`, `moon.jpg`, `titan.jpg`, `europa.jpg` (720x360 to 1440x720) | NASA | Distant or out-of-focus planets and moons. Low resolution: in close shots the shader's fine noise adds detail, or use the 8K maps. |
| `cassini.glb`, `voyager.glb`, `juno.glb`, `hubble.glb`, `jwst.glb`, `iss.glb` | NASA 3D Resources | Real spacecraft in shot. They are Draco-compressed: film.html loads them with `GLTFLoader` + `DRACOLoader` (decoder from three's `examples/jsm/libs/draco/gltf/`, JS build). Lit by `sunLight` + hemisphere light. |
| `exo_51_pegasi_b/`, `exo_kepler_22_b/`, `exo_lp_791-18d/` | Sketchfab authors, CC-BY-4.0 | Exoplanet episodes. These are **artist impressions**: never say or show them as photos of the real planet. Check each `license.txt` title: in the source repo the folder "HD189733b" actually holds "Gliese 581 F", so folder names can be wrong. |

NASA media rules: free to use, but no NASA logo or insignia as branding, and nothing that implies NASA endorses the channel.

## Black hole (film.html `bhScene`)
A full-screen Schwarzschild lensing ray tracer adapted from Shinoo17/black-hole-simulation (MIT): real photon geodesics near the hole, a thin accretion disk from 3 to 9 Schwarzschild radii with Doppler beaming (the side coming toward you is brighter), the real star map lensed behind it.
- Turn it on in a shot by setting `BH = true`: it hides the sky, planet and stars, and the main scene (Astro, dust, props) draws on top.
- `bhView([x,y,z], [tx,ty,tz], fovDeg)` places the black-hole camera in units of the Schwarzschild radius (the disk lies in the y = 0 plane). A camera slightly above the disk plane (y 1.5-2.5) at 24-30 rs gives the classic look with the disk bent over and under the shadow.
- The disk is HDR; its strength is `acc * 0.42` in the shader. Light Astro from the disk side with an orange key (1.0, 0.62, 0.32), exposure about 0.6, rim 1.4.
- Cost in the chat sandbox: about 2 s per 1080p frame. Keep black-hole shots short, or render them in Colab.

## Looked at but not used, and why
- **OpenSpace** (OpenSpace/OpenSpace, MIT): a full astrovisualisation desktop app in C++ that needs a real GPU and downloads gigabytes of data at run time; it can't run in the chat sandbox or a plain Colab. Use it on a desktop for reference if ever needed.
- **solar-system-3d** (Jarvis219): no license file, so its code is not copied; its textures are Solar System Scope CC-BY maps. The NASA and Shady Tex maps above cover the same planets with clear terms.
- **NASA-Space-Apps** (MIT code, 918 MB): only its CC-BY 3D models are used, fetched one folder at a time. The non-commercial (CC-BY-NC) models in it are excluded because the channel is monetized.

## Facts rule
Real assets raise the bar for accuracy: when a caption names a mission or a number (Cassini orbited Saturn from 2004 to 2017 and ended by diving into Saturn on 15 September 2017), check it against NASA's mission page before rendering.
