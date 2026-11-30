# Story Video Generator

Makes vertical (1080×1920) "story time" short videos for Facebook Reels, TikTok and
YouTube Shorts:

**story title card → AI voiceover → word-by-word pop captions → gameplay in the background**

## Setup (one time)

1. Install **Python 3.10+** and **FFmpeg** (`winget install ffmpeg` on Windows,
   `brew install ffmpeg` on Mac, `sudo apt install ffmpeg` on Linux).
2. `pip install -r requirements.txt`
3. Put a few of your own gameplay recordings in `gameplay/` (see `gameplay/README.md`),
   **or** generate an original, copyright-free endless-runner background:
   ```
   python tools/make_runner_bg.py --seconds 180 --out gameplay/runner_01.mp4 --seed 1
   ```
   Change `--seed` (layout) and `--palette 0|1|2` (colours) to get different clips.
4. Optional: download **Montserrat** from Google Fonts and copy `Montserrat-ExtraBold.ttf`
   (plus `Montserrat-SemiBold.ttf`) into `fonts/`. Without it, DejaVu Sans is used.

## Make a video

1. Write a story. Use `prompts/story_prompt.md` with Claude or ChatGPT, then save the
   answer in `stories/`. See `stories/example.txt` for the format:
   ```
   title: My boss fired me for refusing to work on my wedding day...
   username: throwaway_bride92
   label: Story Time
   ---
   Story body...
   ```
2. Run:
   ```
   python make_video.py stories/example.txt
   ```
   The video is saved to `output/example.mp4`.

Every story in a folder at once (batch mode):
```
python make_video.py stories/
```

## Options

| Option | What it does |
| --- | --- |
| `--voice en-US-AriaNeural` | Change the free edge-tts voice (`edge-tts --list-voices` lists them all). You can also set `voice:` in the story file. |
| `--rate +15%` | Faster or slower narration. The default is `+12%`. |
| `--voice-audio vo.mp3` | Use your own voiceover (Vocify, ElevenLabs, your own voice). It must read the title first, then the story. |
| `--layout blur` | Show the full 16:9 gameplay on a blurred background. The default `crop` fills the whole screen. |
| `--music music/lofi.mp3` | Add quiet background music (`--music-volume 0.08`). |
| `--words 3` | Show up to 3 words per caption. The default is 2. |
| `--gameplay path` | Use a different gameplay clip or folder. |
| `--out output/` | Choose the output folder (or a `.mp4` path for a single story). |

### Word timings with your own voiceover
edge-tts gives exact timing for every word. When you use `--voice-audio`, the timings
are estimated from word length. For exact sync, run `pip install faster-whisper`. The
script then uses it automatically (it downloads a ~500 MB model the first time).

## Tips for monetization
- Use **original** stories (the prompt asks for them) and gameplay you **recorded yourself**.
  Re-uploading copied Reddit posts or other people's footage is the main reason pages in
  this niche get demonetized or claimed.
- Keep the title hook short. Viewers decide in the first 2 seconds.
- 60–90 seconds works well on Reels and Shorts. TikTok also allows longer videos.
