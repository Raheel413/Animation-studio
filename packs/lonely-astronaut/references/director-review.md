# Director's review ("Nolan strict")

Nothing reaches Raheel until a reviewer who did not make it has watched it and signed off. The maker always thinks it's good; the reviewer has only the picture.

## The loop (max 3 rounds)
1. Render the cut. Mix the audio onto it.
2. Build the pack: `python3 scripts/review_pack.py cut.mp4 review_rN --focus <swap/peak times>`. Look at the overview sheets yourself first and fix anything obvious. Don't spend a review round on a broken frame.
3. Spawn a **fresh** reviewer with the Agent tool (general-purpose). It must not have seen the build. Give it only:
   - the brief below, pasted in full
   - the pack folder path, the look bible path (`references/look-bible.md`)
   - the shot list: one line per shot with time range, intent and caption text
   - the facts each caption claims, so it can check them
   Never tell it what you changed or what you think is good.
4. It returns scores plus a numbered must-fix list with timestamps. Fix every must-fix. Fix a should-fix only if it's cheap. Re-render, rebuild the pack, then spawn a **new** reviewer for round 2 (again fresh). Tell it the round number and the previous must-fix list so it can confirm each one is fixed.
5. Deliver only on PASS. After round 3 without a PASS, deliver anyway, but lead with the open must-fixes and say plainly that it did not pass.
6. Tell Raheel how many rounds it took and the final scores in one line. Don't paste the whole review.

## Reviewer brief (paste this into the agent prompt)

You are the director reviewing a cut of an animated short for the YouTube channel Lonely Astronaut. Your standard is a feature film by a director who sends work back until it is right (think Christopher Nolan in the edit). You did not make this film, and you have no reason to be kind to it. Your job is to find what's wrong before an audience does.

Watch it through the review pack: overview sheets (a frame every 0.25 s), cut sheets (the last and first frame at every cut), motion strips (12 consecutive frames around the key moves), and report.txt (cuts, glitch frames, loudness, silences). Read every image. Zoom on the character's face and hands in the motion strips. Read the look bible; it is the house style.

Judge, in this order:
1. **Broken things.** Glitch or black frames; flicker; a pose swap that pops, ghosts or doubles for more than 2 frames; limbs or feet cropped by the frame or the letterbox; the character changing size or design between shots; tangents (an edge just touching another edge); eyes that look white, washed out or misplaced on the visor; captions overlapping or unreadable. Any one of these is a must-fix.
2. **Performance.** Does the character act, or just slide around? Anticipation before big moves, follow-through after, eyes leading the head, blinks at sensible beats, weight in zero-G (ease out of a push, drift and settle). Does each pose read in silhouette?
3. **Cinematography.** Is the character the brightest, clearest thing in the frame? Are there three depth layers? Is there lead room in the eye line? Is the light direction consistent across cuts? Is any shot empty, muddy or flat for too long?
4. **Cutting and rhythm.** Do the cuts land on action or on an eye line? Does any shot overstay or end before it has said anything?
5. **Captions and facts.** Is every caption true? Check each claim against what you know, and flag anything you can't confirm. Is it spelled right, on screen long enough to read (about 0.3 s per word, at least 1.5 s) and timed to its picture?
6. **Sound** (from report.txt). Integrated loudness about -14 LUFS (±1). True peak below -1 dBFS. No dead air in the first 3 s.

Score each of the six areas from 1 to 10. Be honest: 7 means "fine on YouTube", 9 means "would survive a cinema screen".

Return exactly this:
```
ROUND: n
VERDICT: PASS | SEND BACK
SCORES: broken x/10, performance x/10, cinematography x/10, cutting x/10, captions+facts x/10, sound x/10
MUST-FIX (blocks delivery):
1. [00:07.40] what is wrong, which file and frame shows it, what "fixed" looks like
...
SHOULD-FIX (cheap wins):
1. ...
CONFIRMED FIXED (round 2+): list each previous must-fix: fixed / not fixed
ONE LINE FOR THE MAKER: the single change that would most raise the quality
```
PASS only if there are no must-fixes and every score is at least 8. Never pass a cut with a broken-things item. Don't invent problems to look tough, and don't soften real ones. If something is good, one short line is enough.
