---
name: "lonely-astronaut"
description: "Make a full Lonely Astronaut episode (cinematic 3-6 min animated short starring Astro) from a topic or premise, end to end in chat: story, voices, 3D sets, animation, score, MP4."
---

# Lonely Astronaut episode maker

Raheel calls this with his finished script (sometimes with a premise block: WORKING TITLE / THUMBNAIL IDEA / MAIN QUESTION / OPENING 15 SECONDS / PLOT BEATS / PROMISED PAYOFF). He writes the script; you turn it into the episode and deliver a finished MP4. Don't ask about style, format or tools: they're fixed below.

## 0. Script rules (Raheel writes it)

- **Use his words exactly.** Never rewrite, shorten, reorder or "improve" a line unless he asks.
- You may only:
  1. add eleven_v4 audio tags for delivery (at most one per line, only where the delivery changes);
  2. write numbers as words in the text sent to the voice (captions keep his original wording and digits);
  3. flag problems in a short list **before generating anything**: the first spoken line lands later than 3 seconds; the total is under about 550 words for a 5-minute episode (scale for other lengths); any banned phrase ("it's not X, it's Y", "not X but Y", delve, testament, tapestry, pivotal, showcase, underscore). Quote the line and say what's wrong; don't propose rewrites unless he asks. He decides whether to change them.
- **Git:** commit or push only when Raheel asks.

## 1. Load the pipeline (first thing)

1. Attach the repo with `add_repo` (owner `Raheel413`, repo `Animation-studio`, access read), then clone it as the tool says to `/home/claude/animation-studio`.
2. If `packs/lonely-astronaut/` is missing on main, the pull request hasn't been merged yet: `git fetch --depth 1 origin lonely-astronaut-pack && git checkout lonely-astronaut-pack`.
3. Read `packs/lonely-astronaut/SKILL.md` (the full recipe: setup, sets, shot builders, voices, sound, render, gotchas) and `packs/lonely-astronaut/STORY.md` (the story engine). Use `episodes/01-the-last-message/` as the working template for the story, sound and interior sets.
4. Read this skill's `references/look-bible.md` (the quality rules, with what went wrong in Episode 3), `references/film-engine.md` (the film engine), `references/pose-rig.md` (how Astro moves) and `references/director-review.md` (the review every cut must pass). They override anything older about the look.
5. Set up the tools: `bash <animation-toolbox skill>/scripts/setup_web.sh` (Playwright, three.js, `record.mjs` in `~/animtools`), then `bash scripts/get_space_assets.sh <episode folder>` for the real sky, planet maps, NASA spacecraft models and the credits file (`references/space-assets.md`). Use the `animation-toolbox` skill for science inserts (Anatomy cutaways, Manim, matter-js).

## 2. Non-negotiables

- **Look (Dec 2026, direction Raheel chose: rig + AI pose images, no AI video):** Astro is his real character art as full-body pose cutouts (`assets/poses/`: sit, pushoff, reach, tumble, lookback, wave), made in Google Flow from his character sheet. They are driven by the pose rig in `engine/film_rig.html`: key-pose swaps with anticipation, a motion-blur smear and overshoot; drag and follow-through; zero-G float; relight with key, fill and rim; code-repainted cyan eyes that blink, look and widen. Need a pose that isn't there? Make it in Flow (`references/pose-rig.md`). Never let the camera show the flatness: keep it within about 20° of facing a card. Space and exterior shots use film.html; interior shots use the Blender plates from the repo with the same relight and eye rules. Never rebuild Astro from code primitives (Episode 3's toy look; Raheel rejected it). 2.39 letterbox, captions in the bottom bar, cyan = memory, amber = living people, red = danger.
- **Real space, real science:** the sky is the real star map; planets use real maps; spacecraft are NASA's own models; black holes are ray-traced (`references/space-assets.md`). Exoplanet models are artist impressions and are never presented as photos. Every mission fact or number on screen is checked against NASA's mission page. Paste `assets/CREDITS.md` CC-BY lines into the video description.
- **Quality bar:** follow `references/look-bible.md` on every shot: one key light per sequence, subject brighter than background, three depth layers, nothing ever fully still, eyes cyan not white, no fog-only, black or white stretch over 2 s, captions never overlapping. Check stills before rendering and a contact sheet after.
- **Story:** a wordless hook in the first 10 s; one want, one clock or cost; a choice made before the payoff is known; one motif planted early and paid off 3 times; about 150-200 spoken words per 5 minutes; the ending answers the title's question, then a reframing end card. Give the journey section its own danger or question.
- **Writing:** the script is Raheel's. The banned-phrase list ("it's not X, it's Y" / "not X but Y", delve / testament / tapestry / pivotal / showcase / underscore) is something to flag in his script, never to fix yourself. Anything you write yourself (beat-table notes, end-card text he asked for) follows it too.
- **Everything is code-rendered in the cloud workspace.** Raheel's laptop has no GPU.

## 2b. Voice-over (ElevenLabs connector)

**Voice and model**
- Narrator / Astro: voice "Eric", voice_id `cjVigY5qzO86Huf0OWal`, model `eleven_v4`.
- **Check credits first** (`account_get_usage`). On 8 Dec 2026 the account was on the free plan with about 1,070 characters left; an episode needs 3,000+. If the balance doesn't cover the script, tell Raheel before generating anything and offer: upgrade ElevenLabs, or the free Kokoro voice (`voice.py` in the `animated-shorts-kit` skill: `am_michael` or `bm_george`, word timings included, runs in the sandbox).
- Always `generations_count` 1. Never re-run a generation to "retry": every call spends credits. Check `account_get_usage` before big jobs (about 5,700 of 10,000 credits were left on 3 Dec 2026).
- A second character's voice comes from `creative_list_voices`. Never type a voice_id from memory.

**How much VO**
- A 5-minute episode needs about 550-650 spoken words (about 4.3 minutes of speech). Episode 2 felt empty because it had too little VO.
- Silence only in short beats (2-4 s) for impact, never in the first 30 seconds.
- First spoken line within 3 seconds of the video starting.

**Writing the VO text**
- eleven_v4 audio tags for delivery, e.g. [quietly], [whispering], [breathing heavily], [pause], [tense], [quietly, close to the mic]. At most one tag per line, only where the delivery actually changes.
- Short sentences, one thought per line. Numbers as words ("thirty-one point two percent").
- Fully human writing: no "it's not X, it's Y" / "not X but Y", no delve, testament, tapestry, pivotal, showcase, underscore.

**Generating**
1. Call `creative_create_flow` first and pass its flow_id to every call.
2. Generate the whole script in 1-2 `creative_generate_speech` calls (split at a natural scene break if long), not one call per line.
3. Run `creative_transcribe_audio` with connect_from = the speech node. Read the per-word timings from `creative_get_flow_run_status`. These timings drive the shot cuts and the captions.
4. The workspace can't download from ElevenLabs (the proxy blocks it). Give Raheel the flow link; he downloads the MP3s and attaches them to the chat.

**Using the audio**
- Captions: strip every [tag] before drawing captions. Multi-word tags such as [quietly, close to the mic] leaked into captions in Episode 3: track the open-tag state across words, and drop everything from `[` to the matching `]` even when it spans several transcript words.
- Mix: VO normalised to about -19 dB, music bed about -29 dB, bed ducked under the VO, final loudnorm to -14 LUFS (`audio3.py` in the repo does this).
- Deliver two versions: the full mix, and voice only (for sound design in CapCut).

## 3. Order of work

1. Task list. Send the flag list (section 0) if there is anything to flag. Then build the beat table (time · picture · sound) from his script, line by line, send it with SendUserMessage, and **wait for his OK** before spending any credits.
   After the OK: generate the VO (section 2b), give him the flow link, and wait for him to attach the MP3s.
2. Voices: follow section 2b (ElevenLabs connector, Eric `cjVigY5qzO86Huf0OWal`, eleven_v4, 550-650 words per 5 minutes). Send the flow link, wait for Raheel to attach the MP3s, then take the word timings from the transcription.
3. Reuse the existing sets; build any new set in `plates.py` (8-sample draft, contact sheet, then final in the background).
4. Write the shots: space/exterior shots as blocks in a copy of `engine/film.html` (see `references/film-engine.md`), interiors with `shots.py` and the Blender plates. Write `audio.py`. Check stills at the start, middle and end of every shot and look at them against the look bible. Then render a **20-second test** (the opening 20 s, with the real VO, captions and mix) and send it, then render the full video (`record.mjs` for film.html shots, ~1 s per 1080p frame in the sandbox; long episodes in Colab with the toolbox notebook).
5. Mix (VO -19 dB, bed -29 dB ducked, -14 LUFS via `audio3.py`), check per-shot RMS, check that no [tag] text appears in any caption, render in 2 background processes, assemble, make a ~crf 23 delivery copy, pull a frame contact sheet, check it, and send two MP4s: full mix and voice only.
6. **Director's review (Nolan strict), before anything reaches Raheel:** build the pack with `scripts/review_pack.py`, spawn a fresh reviewer with the Agent tool using the brief in `references/director-review.md`, fix every must-fix, re-render and re-review with a new reviewer each round, up to 3 rounds. Deliver only on PASS; if round 3 still fails, deliver anyway but lead with the open must-fixes. Tell Raheel the rounds and final scores in one line. Then finish with what works, the honest weak spots (no walking animation: he floats; synthesized music; you can't listen to the audio) and the retention checkpoints to watch after upload.