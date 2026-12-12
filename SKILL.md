---
name: video-shorts
description: "Make an original vertical short video (TikTok, Instagram Reels, YouTube Shorts) start to finish in a terminal: script, voiceover, animated scenes, word-by-word captions, render with Remotion, ffmpeg or the bundled no-install page renderer, then technical and content checks. Use when the user asks for an explainer short, a Reel or TikTok from a script, an animated video with voiceover, a faceless video, a video cover or stills. Not for cutting clips from existing recordings. Shows the user the script before any paid voice API call and the finished video before anything is posted or scheduled."
---

# Video shorts

One short explains one system, result or lesson with a voiceover, animated graphics and captions. Nobody has to be
on camera. You make it on the user's computer: write the scenes as code, render them in the terminal, and hand
over an MP4 plus a cover PNG. If the brand has its own voice or short-form guidelines, follow them.

Two stop points, always:
1. **Before spending:** show the user the script and scene list and wait for a yes before calling any paid voice
   API (ElevenLabs, etc.) or other paid generation service.
2. **Before publishing:** show the user the finished video, cover and captions and wait for a yes before posting
   or scheduling anywhere.

---

## 1. Brief (ask, or infer and confirm)

- One viewer: who they are and what they want.
- One idea: the system, result or lesson. If it needs two ideas, make two shorts.
- Platforms: TikTok, Reels, Shorts (all 9:16, 1080 x 1920).
- Target length: 30-90 s. Shorts allows up to 3 minutes, but shorter usually holds better (ESTIMATE).
- Brand assets the user holds rights to: colours, fonts, logo, music, footage.
- Proof: every number or claim and its source.
- Voice: a voice API the user has connected, the user records it, or no voice yet.

---

## 2. Script (about 2.5 spoken words per second)

| Part | Time | Job |
|---|---|---|
| Hook | 0-3 s | The result or the surprise, in words a stranger gets at once |
| Promise | 3-8 s | What they get by staying. Show the whole map or the finished thing |
| Beats (3-4) | middle | Name each one out loud. One job each. Show it working |
| The turn | near end | The rule, limit or human step that makes it believable |
| Close | last 3-5 s | One line on who makes it, then one question or one action |

Word budget: 30 s is about 75 words; 60 s about 150; 90 s about 225.

Writing rules:
- Short sentences. One clause where possible. Read it out loud and time it.
- Every claim and number is sourced or cut.
- Never copy another creator's script, layout, title wording or look. No competitor names unless the user asks
  and it is factual.
- No promises of results.

Deliver to the user, then stop and wait for a yes:
```
TITLE / COVER LINES (2 lines, <= 6 words each):
LENGTH TARGET: __ s  (word count: __)
SCRIPT:
  [0.0-3.0]  HOOK: ...
  [3.0-8.0]  PROMISE: ...
  [..]       BEAT 1: ...
  ...
  [..]       CLOSE: ...
SCENE LIST:
  time | on screen | what moves | caption emphasis
PLATFORM CAPTIONS: TikTok / Reels / Shorts (text + 3-5 hashtags each)
SOURCES: claim -> source
VOICE PLAN: API (cost estimate if known) | user records | none yet
```

---

## 3. Voice

- **Voice API (ElevenLabs or similar):** only after the user approves the script and the spend. Generate from the
  approved script exactly. Ask the API for word timings; captions need them.
- **The user records it:** give them the script with pacing marks; they drop the file into the project folder.
- **No word timings:** make them locally from the voice file, for example with whisper word timestamps
  (`whisper voice.mp3 --word_timestamps True --output_format json`).
- **Cloned voice:** only of the person who owns that voice and said yes in writing.
- **No voice yet:** stop at the script and scene list. Do not fake a voiceover.

Store timings as JSON: `[{"w": "Most", "s": 0.00, "e": 0.21}, ...]`. Everything visual keys off this file.

---

## 4. Scenes and render

Work in one project folder. Check tools first: `node -v`, `ffmpeg -version`, and a Chromium-based browser
(`chromium`, `google-chrome`, or on macOS set
`CHROME_BIN="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"`).
Install missing packages inside the project (`npm i`), never system-wide, and ask before installing anything.

### A. Remotion (best for animated graphics, when Node works)

1. `npx create-video@latest --blank shorts` (or add `remotion` and `@remotion/cli` to an existing project).
2. One composition at 1080 x 1920, 30 fps, `durationInFrames` = voice length x 30. Put the voice in `public/` and
   play it with `<Audio>`. Drive every motion from `useCurrentFrame()` and the word timings, never from timers.
3. Stills first: `npx remotion still src/index.ts Short out/cover.png --frame=0`, then a few beat frames. Look at them.
4. Video: `npx remotion render src/index.ts Short out/short.mp4 --codec=h264`.

### B. Scene page + bundled renderer (no Node)

Write `scene.html` at 1080 x 1920 that sets `window.DUR` (seconds) and `window.seek(t)`. `seek` draws moment `t`
from the word timings, with no timers, no CSS animation and no randomness, so every render is identical.
Render with [render_short.py](render_short.py) (Python standard library + Chromium + ffmpeg):

```
python3 render_short.py scene.html voice.mp3 out/short.png --at 0,4,9.5   # stills only, check these first
python3 render_short.py scene.html voice.mp3 out/short.mp4                # full video, loudness normalized
```

### C. Plain ffmpeg (slides or images with captions)

```
ffmpeg -framerate 30 -i f-%04d.png -i voice.mp3 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest out.mp4
```

### Loudness (A and C; B already does this)

```
ffmpeg -i in.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=7 -c:a aac -b:a 160k out.mp4
```

### Scene rules

- **One world, one camera.** Draw the whole map once; zoom to the part being talked about and dim the rest.
- **A panel per beat:** it flies or flips in, shows the work happening, then leaves. Something moves at least every 2 s.
- **Captions:** 1-3 words at a time, timed to the voice, 64 px or larger, heavy outline, the spoken word coloured.
- **Safe area:** keep text between x 60-960 and y 130-1500. The apps' buttons and captions cover the rest.
- **Cover = frame 1:** two big, true lines in the top quarter; every number in it counted or sourced.
- **Staged screens** use made-up sample content, never real customer data or a result that did not happen.
- **Rights:** brand colours, fonts, characters, music and footage only where the user holds the rights.
  Platform "trending sounds" may not be licensed for business accounts; default to original or licensed audio.

---

## 5. Checks before showing the user

Content:
- [ ] The first frame makes sense with the sound off.
- [ ] Every word of the voice matches the captions.
- [ ] No overlap, cut-off text, empty panel, or dead second at the start or end.
- [ ] Names, numbers and claims match the approved script. Nothing private on screen.

Technical (`ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration out.mp4`):
- [ ] 1080 x 1920, 30 fps, H.264 video, AAC audio present.
- [ ] Duration within 0.5 s of the planned length.
- [ ] File under the upload limit you plan to use (under 60 MB is a safe default; re-encode with a higher `-crf`
      if bigger).
- [ ] Loudness about -14 LUFS (`ffmpeg -i out.mp4 -af ebur128 -f null -` and read the integrated value).

If a tool cannot run, hand over the script, voice and scene files and say exactly what is missing. Never claim a
video you did not render.

---

## 6. Deliver

Show the user:
```
FILE: out/short.mp4 (duration, size)   COVER: out/cover.png
CAPTION per platform: TikTok / Reels / Shorts
ACCOUNTS + PROPOSED TIME per platform
CHECKS: content pass | technical pass (ffprobe line)
ASK: post / schedule / edit / hold
```
Post or schedule only after an explicit yes, only to the accounts named, exactly as approved, once. A platform with
no connected tool: hand the user the file and caption to post by hand.

---

## 7. Measure

At 48 hours and 7 days, record per platform: views, 3-second hold (or "viewed vs swiped away" on Shorts), average
watch time, average percent watched, shares, saves and follows. Add one line on what to repeat and one on what to
change. Compare to the user's own previous shorts, not to external benchmarks. On Shorts, compare engaged views
across time, since views count every start or replay.

| Symptom | Likely cause | Fix next time |
|---|---|---|
| High swipe-away / low 3-second hold | Weak first 2 s | Open on the result, text on screen from frame 1 |
| Good hold, drop in the middle | A beat runs long | Cut that beat, more motion |
| Good watch time, no shares | Nothing worth sending | End on a rule or number people repeat |
| Spike in rewatches at one point | Dense or interesting moment | Make it the next short |

---

## 8. Guardrails

1. No paid voice or generation API call before the user approves the script and the spend.
2. Nothing posted, scheduled or uploaded to a public platform without the user's explicit yes on the final file
   and caption.
3. Cloned voices only with the voice owner's written consent.
4. No copyrighted music, footage, characters or fonts without rights.
5. No real customer data on screen; no invented results.
6. Never print API keys or tokens.
