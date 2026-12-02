# Google's 10-Year Side Project: motion-cutout Short

**Double-click `Render.bat`** to make the full 1080x1920 / 60 fps video with motion blur. `Preview.bat` makes a quick half-size version without blur.
Each render is saved in `Rendered/` with a timestamp, so older renders are never overwritten.
The first run installs Node.js (through winget) and the project packages. Remotion fetches its own Chrome and FFmpeg.

| Folder | What's inside |
|---|---|
| `Raw/refs` | the reference Short |
| `Raw/photos` | contact sheet, full-res source photos (`hi/`), `credits.json` |
| `Raw/cutouts` | background-removed PNGs plus `cutouts_check.jpg` |
| `Raw/voice` | Kokoro takes and the faster-whisper word timings |
| `Raw/sfx` | growing Mixkit SFX bank |
| `Raw/music` | music bed (used once, for this video) |
| `Claude/SCRIPT_AND_BEATS.md` | script, timings, beat list, sources, upload text, credits |
| `Claude/video` | Remotion project (`src/lib` holds springs, parallax camera, cutouts, tags, slam text, captions and stamps) |
| `Claude/tools` | Python helpers: TTS, whisper word timings, Commons search/fetch, cutouts |
| `Claude/stills` | approval stills |
| `Rendered` | finished videos and cover |

To regenerate the voice (Kokoro is free and runs on the CPU):
`python Claude/tools/tts.py Claude/script.txt am_onyx Raw/voice/vo.wav 1.08`
Then run `python Claude/tools/words.py Raw/voice/vo.wav Raw/voice/words.json`.
The Kokoro model files go in `Claude/models/` (they're too big for git). Download them from the kokoro-onnx GitHub releases.
