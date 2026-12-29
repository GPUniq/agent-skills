"""Group local word timings into readable SubRip captions.

Adapted from Higgsfield AI Skills' audio_to_captions.py (MIT, see ../LICENSE).
Copyright (c) 2026 Higgsfield AI and GPUniq
"""
import argparse
import json
import math
from pathlib import Path
import re
from typing import Any


def readable_captions(
    words: list[dict[str, Any]],
    *,
    max_words: int,
    max_gap: float,
    max_chars: int,
    min_duration: float,
    max_cps: float,
) -> list[dict[str, Any]]:
    """Partition speech on existing word boundaries, never by stretching cues.

    A greedy four-word cut can strand a 0.26s final word. Look ahead within
    each sentence/pause-delimited span to find a readable partition instead.
    Keep the fewest cues; on ties prefer the longer opening phrase.
    """
    if max_words < 1 or max_chars < 1 or not math.isfinite(max_gap) or max_gap <= 0:
        raise ValueError("caption word, character and gap limits must be positive")
    spans: list[list[dict[str, Any]]] = []
    for word in words:
        start, end = float(word["start"]), float(word["end"])
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end < start:
            raise ValueError("caption word timings must be finite, ordered and nonnegative")
        if not spans or (
            start - float(spans[-1][-1]["end"]) >= max_gap
            or re.search(r"[.!?]$", str(spans[-1][-1]["word"]).strip())
        ):
            spans.append([])
        spans[-1].append(word)

    captions: list[dict[str, Any]] = []
    for span in spans:
        count = len(span)
        costs = [count + 1] * count + [0]
        choices: dict[int, tuple[int, dict[str, Any]]] = {}
        for start_index in range(count - 1, -1, -1):
            for stop in range(start_index + 1, min(count, start_index + max_words) + 1):
                text = " ".join(str(word["word"]).strip() for word in span[start_index:stop])
                text = re.sub(r"\s+([,.!?;:])", r"\1", text)
                if len(text) > max_chars:
                    break
                start = round(float(span[start_index]["start"]), 3)
                end = round(float(span[stop - 1]["end"]), 3)
                duration = end - start
                if duration <= 0 or duration + 1e-6 < min_duration:
                    continue
                if max_cps and len(text) > max_cps * duration + 1e-6:
                    continue
                if costs[stop] < count + 1 and 1 + costs[stop] <= costs[start_index]:
                    costs[start_index] = 1 + costs[stop]
                    choices[start_index] = (stop, {"text": text, "start": start, "end": end})
        if 0 not in choices:
            raise ValueError(
                f"no readable caption grouping for speech at {span[0]['start']}s "
                f"under {max_words} words/{max_chars} chars, {min_duration}s minimum "
                f"and {max_cps or 'unlimited'} chars/s; inspect the word timings "
                "or speech pace, do not invent times or extend through a pause"
            )
        index = 0
        while index < count:
            index, caption = choices[index]
            captions.append(caption)
    return captions


def _timestamp(seconds: float) -> str:
    total_milliseconds = int(round(seconds * 1000))
    hours, remaining_milliseconds = divmod(total_milliseconds, 3_600_000)
    minutes, remaining_milliseconds = divmod(remaining_milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(remaining_milliseconds, 1000)
    return (
        f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},"
        f"{milliseconds:03d}"
    )


def to_srt(captions: list[dict[str, Any]]) -> str:
    return "\n".join(
        f"{index}\n{_timestamp(caption['start'])} --> "
        f"{_timestamp(caption['end'])}\n{caption['text']}\n"
        for index, caption in enumerate(captions, start=1)
    )


def convert(words):
    if not isinstance(words, list) or not words:
        raise ValueError("Expected a nonempty array of timed words")
    last = 0.0
    for record in words:
        text = record["word"]
        if not isinstance(text, str) or not text.strip() or not text.isprintable():
            raise ValueError("Each word must be printable text")
        if "<" in text or ">" in text or "{" in text or "}" in text:
            raise ValueError("Use plain text without subtitle tags")
        start, end = float(record["start"]), float(record["end"])
        if start < last or end <= start:
            raise ValueError("Word intervals must be ordered and cannot overlap")
        last = end
    return to_srt(readable_captions(words, max_words=7, max_gap=0.55,
                                    max_chars=42, min_duration=0.4, max_cps=24))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timings", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        srt = convert(json.loads(args.timings.read_text(encoding="utf-8")))
        with args.output.open("x", encoding="utf-8") as handle:
            handle.write(srt)
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        parser.error(str(error))
