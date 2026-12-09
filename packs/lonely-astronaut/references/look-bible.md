# Lonely Astronaut look bible (animator's rules)

The goal: a frame anyone pauses on should look like a still from an animated feature. Every rule below came from comparing Episode 3 ("Falling Into Jupiter") with the 2.5D proof shot (Dec 2026), which set the new direction.

## What went wrong in Episode 3 (never again)
- Astro built from code primitives (spheres, capsules): reads as a cheap toy next to his real character art.
- Random saturated point lights (red, green, blue LEDs) blowing out the frame; no lighting plan.
- Long empty shots: blurry beige fog for many seconds, a pure white frame, no foreground/background layers.
- Subjects cut off at frame edges, cramped close-ups; tiny captions, one place where two captions overlapped.
- Astro never acted: poses swapped between shots, nothing moved inside a shot.

## 1. Astro is always his real art
- Use the character art cutouts (`assets/c_full_cut.png` 1696x2528 for mediums and close-ups; the 700 px poses only for wides where he is under ~35% of frame height). Never a code-built body.
- He lives as a 2.5D card in a real 3D scene (`engine/film.html`): the card is a dense mesh whose vertex shader adds secondary motion, and whose fragment shader relights it.
- Keep the camera within about 20 degrees of facing the card; beyond that the flatness shows. For other angles, use the matching pose cutout (front34, sideL/R, back34) instead of rotating the card.

## 2. Light like a cinematographer
- One key light per sequence (the sun, a window, a console) with a fixed screen direction; keep it consistent across cuts (continuity of light).
- Key warm (1.0, 0.8, 0.6), fill cool (0.42, 0.55, 0.75) from space or the planet, rim on the key side at 0.75-1.1 (higher looks like a sticker outline).
- Exposure on Astro 0.82-0.95; white suit parts must not clip. Close-ups 0.82-0.9.
- Eyes are cyan capsules (0.16, 0.86, 1.0) with a soft halo, never white blobs. Bloom threshold 0.9, strength about 0.4.
- Colour code stays: cyan = memory/machines, amber = living people/hope, red = danger. Coloured practical lights only where the story needs them, and dim.

## 3. Composition and value
- The subject is the brightest, most contrasted thing in frame. In mediums and close-ups, drop the background (planet `uGain` 0.35-0.45, `uSoft` 1 for out-of-focus bands).
- Every frame has at least three depth layers: foreground (out-of-focus dust, a console edge, a cable), subject, background (planet, stars, set).
- Rule of thirds; lead room in the direction Astro looks; headroom under the top letterbox bar; never crop through joints (neck, waist, knees).
- Shot rhythm: wide (scale, he is small against something huge), medium (body language), close-up (eyes) at the emotional peaks. Use extreme wides for loneliness.
- No shot of only fog, black or white for more than 2 seconds; no full-white frame ever (use a 3-6 frame flash at most 80% brightness).

## 4. Nothing is ever still (animation principles)
- Zero-G float: position drift 0.05-0.1 units at 0.5-0.8 Hz, slow roll 0.02 rad. He never walks: he floats, drifts, pushes off, gets pulled.
- Secondary motion every shot: cape travelling wave (stronger toward its free edge), breathing (chest 1.2%, about 1.6 rad/s), arms and legs as slow pendulums.
- Overlapping action: the eyes lead, the head follows 0.3-0.5 s later, the body last.
- Blinks every 3-5 s and right before or after a big beat; a blink or tiny squint as anticipation before the eyes widen.
- Ease everything (smoothstep or better); no linear starts or stops.
- The camera always moves a little: a slow push of 5-15% per shot, or a slow drift. Static cameras only for a held beat of silence.

## 5. Shots and cutting
- 3-6 s per shot in dialogue stretches, up to 8 s for scale shots. Cut on action or on an eye line (he looks right, cut to what he sees).
- Plan the episode as a shot list with the voice timings: every spoken line gets a picture that adds something (a reaction, an insert, the thing named).

## 6. Text
- Captions in the bottom letterbox bar, 34 px or larger, one line up to about 42 characters, 0.4 s fades, never two at once.
- Title and end cards: thin, widely tracked type; fade in over 0.6 s.

## 7. Grade (already in film.html)
ACES tone mapping, bloom (0.42, 0.55, 0.9), cool-shadow / warm-highlight split tone, vignette, grain 0.035, slight chromatic aberration at the edges, 2.39:1 bars (138 px at 1080p).

## 8. Science and explainer inserts (toolbox)
Lonely Astronaut is a story first. When a line explains something (pressure, orbits, radiation), cut to a short insert in the same palette, 2-4 s, then back to Astro's reaction:
- a ship-part cutaway in the Anatomy style (`animation-toolbox` skill, `references/anatomy.md`), recorded with `record.mjs`
- a clean diagram or number build in Manim (`references/manim.md`), dark background, cyan/amber only
- debris, hail or tumbling parts with matter-js, or as three.js particles in film.html
- on-screen readouts as HTML overlays in film.html (they are DOM, recorded with the frame)

## 8b. Real assets
Use the real sky, real planet maps and NASA's spacecraft models (`space-assets.md`) instead of invented ones whenever the story is set somewhere real. A real object in frame (Cassini's gold foil and dish, Saturn's actual ring gaps) is what makes viewers trust and pause the shot. Keep them lit by the same key light as Astro.

## 9. QA before every full render
1. Stills at the start, middle and end of each shot (`engine/stills.mjs`), read every image.
2. Check: eyes cyan not white; subject brighter than background; three depth layers; nothing cropped at joints; caption readable and single; no blown whites on the suit.
3. After the render: contact sheet (`ffmpeg -i ep.mp4 -vf "fps=1,scale=320:-1,tile=6x8" sheet.jpg`) and the frame check (`scripts/framecheck.py` from the animated-shorts-kit skill) for glitched frames.
