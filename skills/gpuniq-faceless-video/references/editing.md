# Editing with local files

Use Python 3.10+ and a current FFmpeg with ffprobe, libx264 and AAC. Resolve the scripts relative to this skill. Run them in a private working directory or use absolute paths to the media. Use trusted, reviewed local clips and new output filenames. No helper downloads assets, contacts an account, installs packages or generates speech.

## Cut and sound

Trim clips to the measured narration cues first. Supply MP4, MOV or WebM, in timeline order. The helper fits each clip inside the selected frame with padding, normalizes to 30 fps and **discards all embedded audio**. Use only for silent edits or an intentionally separate finished soundtrack. If original sound matters, export and mix it into the soundtrack first. WAV, M4A, FLAC and MP3 are supported. A shorter track leaves a quiet tail. A longer track is rejected. Preview alignment and ensure the last line finishes on screen.

```sh
python3 scripts/assemble.py intro.mp4 bloom.webm finish.mp4 --audio mix.wav --size 720x1280 --out coffee.mp4
```

For a silent cut omit `--audio`. Available sizes are 1280x720, 720x1280, 1920x1080, 1080x1920 and 1080x1080. Compose for the target ratio up front. If sources have other ratios, inspect the padding and reframe only when it preserves the subject.

## Captions

Use verified, non-overlapping word timings from the final audio in seconds. Check spelling against the authored script and retain punctuation. For example, save this array as `words.json`.

```json
[
  {"word":"Fresh","start":0.0,"end":0.42},
  {"word":"coffee","start":0.42,"end":0.92},
  {"word":"blooms.","start":0.93,"end":1.55}
]
```

```sh
python3 scripts/captions.py words.json coffee.srt
```

Each cue fits seven words and 42 characters, lasts at least 0.4 seconds and stays within 24 characters per second. Inspect fast speech, overlaps or a long word if grouping fails. Correct the timing source or edit the narration, keeping the transcript faithful. Supply the subtitle file separately unless a burn-in is requested. Check title-safe placement on a phone.
