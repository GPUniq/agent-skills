"""Offline behavior checks for the optional helpers."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


def helper(skill, name):
    file = Path(__file__).resolve().parents[1] / "skills" / f"gpuniq-{skill}/scripts/{name}.py"
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


compare = helper("cost-optimizer", "compare")
palette = helper("brandkit", "palette")
captions = helper("faceless-video", "captions")
video = helper("faceless-video", "assemble")


class Costs(unittest.TestCase):
    def setUp(self):
        self.model = dict(slug="sample", available=True, media_kind="text",
                          retail_input_usd_per_mtok=2, retail_output_usd_per_mtok=10,
                          retail_cached_input_usd_per_mtok=0.5,
                          capabilities={"context_tokens": 4096, "max_output_tokens": 1024})
        self.catalog = {"data": {"models": [self.model]}}

    def test_partial_cache_and_break_even(self):
        row, = compare.estimate(self.catalog, ["sample"], 2000, 100, 1000, 800, "0.5")
        self.assertEqual(compare.Decimal(row["baseline_usd"]), 5)
        self.assertEqual(compare.Decimal(row["if_cache_hits_usd"]), compare.Decimal("3.8"))
        self.assertEqual(compare.Decimal(row["baseline_break_even_gpu_hours"]), 10)

    def test_unavailable_rate_is_not_free(self):
        self.model["retail_cached_input_usd_per_mtok"] = None
        row, = compare.estimate(self.catalog, ["sample"], 400, 50, cached=400)
        self.assertIsNone(row["if_cache_hits_usd"])
        self.model["retail_input_usd_per_mtok"] = None
        with self.assertRaises(ValueError):
            compare.estimate(self.catalog, ["sample"], 10, 10)

    def test_reject_bad_inputs_and_unusable_models(self):
        for kwargs in ({"cached": 11}, {"requests": 0}, {"gpu_hour": "NaN"}, {"gpu_hour": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                compare.estimate(self.catalog, ["sample"], 10, 5, **kwargs)
        for key, value in (("available", False), ("media_kind", "image"),
                           ("retail_output_usd_per_mtok", -1)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare.estimate({"data": {"models": [{**self.model, key: value}]}}, ["sample"], 10, 10)
        for i, o in ((4000, 100), (1, 2000), (-1, 0)):
            with self.assertRaises(ValueError):
                compare.estimate(self.catalog, ["sample"], i, o)


class Palette(unittest.TestCase):
    def test_board_and_safe_output(self):
        self.assertEqual(palette.contrast("#000000", "#FFFFFF"), 21)
        with TemporaryDirectory() as temp:
            path = Path(temp) / "brand"
            palette.build(path, "<script>alert(1)</script>", "#ffffff", "#eeeeee", "#012345")
            html = (path / "index.html").read_text()
            self.assertNotIn("<script>", html)
            self.assertIn("Review", html)
            self.assertIn("--on-accent: #FFFFFF", (path / "tokens.css").read_text())
            with self.assertRaises(FileExistsError):
                palette.build(path, "New", "#ffffff", "#111111", "#eaeaea")
            self.assertEqual(html, (path / "index.html").read_text())

    def test_invalid_css(self):
        with self.assertRaises(ValueError):
            palette.color("#ffeeff;display:none")


class Captions(unittest.TestCase):
    def test_unicode_and_pause(self):
        data = [{"word": "Добрый", "start": 0, "end": 0.6},
                {"word": "день!", "start": 0.6, "end": 1.4},
                {"word": "Kaffee?", "start": 2.101, "end": 3.2}]
        srt = captions.convert(data)
        self.assertIn("Добрый день!", srt)
        self.assertIn("2\n00:00:02,101 --> 00:00:03,200\nKaffee?", srt)

    def test_refuse_unreadable_or_overlapping_words(self):
        for times in ([(0, 0.1)], [(1, 2), (1.5, 3)], [(0, float("inf"))], [(-1, 0)]):
            with self.subTest(times=times), self.assertRaises(ValueError):
                captions.convert([{"word": "quick", "start": a, "end": b} for a, b in times])
        with self.assertRaises(ValueError):
            captions.convert([{"word": "<b>hello</b>", "start": 0, "end": 1}])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg needed")
class Video(unittest.TestCase):
    def test_local_edit_with_audio_and_no_overwrite(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            clips = [root / "1 ; title.mp4", root / "2.mp4"]
            for clip, size in zip(clips, ["160x90", "90x160"]):
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                                f"testsrc2=s={size}:r=30:d=0.5", "-c:v", "libx264", str(clip)],
                               check=True)
            soundtrack = root / "voice.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=1",
                            str(soundtrack)], check=True)
            out = root / "result.mp4"
            video.assemble(clips, out, "720x1280", soundtrack)
            info = json.loads(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height",
                 "-of", "json", str(out)]))
            self.assertEqual(info["streams"][0], {"width": 720, "height": 1280, "codec_name": "h264"})
            self.assertEqual(info["streams"][1]["codec_name"], "aac")
            with self.assertRaises(ValueError):
                video.assemble(clips, out, "720x1280")
            with self.assertRaises(ValueError):
                video.assemble(clips[:1], root / "short.mp4", "720x1280", soundtrack)
            with self.assertRaises(ValueError):
                video.assemble(clips, root / "new.mp4", "1280x720;movie=file")
            video.assemble(clips[:1], root / "silent.mp4", "1280x720")


if __name__ == "__main__":
    unittest.main()
