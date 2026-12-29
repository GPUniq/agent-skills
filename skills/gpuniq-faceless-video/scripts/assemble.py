"""Join local video clips in order, discarding clip audio. Optionally add one soundtrack."""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile

SIZES = ("1280x720", "720x1280", "1920x1080", "1080x1920", "1080x1080")
VIDEO = {".mp4": "mov", ".mov": "mov", ".webm": "matroska"}
AUDIO = {".mp3": "mp3", ".wav": "wav", ".m4a": "mov", ".flac": "flac"}


def source(path, formats, track):
    path = path.resolve(strict=True)
    fmt = formats.get(path.suffix.lower())
    if not fmt or not path.is_file():
        raise ValueError(f"Expected a local {track} file: {path.name!r}")
    # Restrict demuxing to actual media, so playlists cannot trigger network fetches.
    options = ["-protocol_whitelist", "file", "-f", fmt]
    probe = subprocess.run(
        ["ffprobe", "-v", "error", *options, "-select_streams", track,
         "-show_entries", "stream=codec_type,duration:format=duration", "-of", "json", str(path)],
        capture_output=True, check=True, timeout=30, stdin=subprocess.DEVNULL,
    )
    info = json.loads(probe.stdout)
    if not info.get("streams"):
        raise ValueError(f"Missing {track} stream in {path.name!r}")
    duration = float(info["streams"][0].get("duration") or info["format"]["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid media duration")
    return [*options, "-i", str(path)], duration


def assemble(clips, out, size, audio=None):
    if not 1 <= len(clips) <= 64 or size not in SIZES:
        raise ValueError("Choose 1 to 64 clips and a supported output size")
    if out.suffix.lower() != ".mp4" or out.exists() or out.is_symlink():
        raise ValueError("Choose a new .mp4 output file")
    width, height = size.split("x")
    args = ["ffmpeg", "-nostdin", "-v", "error", "-n"]
    filters = []
    runtime = 0.0
    for i, clip in enumerate(clips):
        options, seconds = source(clip, VIDEO, "v:0")
        args.extend(options)
        runtime += seconds
        filters.append(
            f"[{i}:v:0]setpts=PTS-STARTPTS,scale={width}:{height}:"
            f"force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p[v{i}]"
        )
    filters.append("".join(f"[v{i}]" for i in range(len(clips))) +
                   f"concat=n={len(clips)}:v=1:a=0[video]")
    if audio:
        options, seconds = source(audio, AUDIO, "a:0")
        if seconds > runtime + 0.05:
            raise ValueError("Soundtrack is longer than the cut. Adjust the edit before export.")
        args.extend(options)
    args.extend(["-filter_complex", ";".join(filters), "-map", "[video]"])
    if audio:
        args.extend(["-map", f"{len(clips)}:a:0", "-c:a", "aac", "-b:a", "192k"])
    args.extend(["-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264",
                 "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        result = Path(temp).resolve() / "cut.mp4"
        subprocess.run([*args, str(result)], check=True, timeout=3600)
        _, length = source(result, VIDEO, "v:0")
        if abs(length - runtime) > max(0.1, len(clips) / 30):
            raise ValueError("Unexpected edit length. Check clip timestamps.")
        if audio:
            source(result, AUDIO | {".mp4": "mov"}, "a:0")
        with result.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src, dst)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clips", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--size", choices=SIZES, default="1280x720")
    try:
        assemble(**vars(parser.parse_args()))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.error(str(error))
