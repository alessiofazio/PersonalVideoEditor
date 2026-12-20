"""Test senza materiale personale, modelli Whisper o render Remotion."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from common import EXAMPLE, SCHEMA, TIMELINE, digest, ffmpeg, load, save
from extract_qc_frames import extract, samples
from orchestrate import analyze, arguments, assemble
from probe_media import probe
from render import REVIEW, approved, render, stage, verify_video
from timeline import assets, build, validate


def options(*args):
    with patch.object(sys, "argv", ["editor", *args]):
        return arguments()


class Contract(unittest.TestCase):
    def setUp(self):
        self.t = load(EXAMPLE)

    def test_contract(self):
        validate(self.t)
        self.t["height"] = self.t["width"]
        with self.assertRaises(ValueError):
            validate(self.t)

    def test_forbidden_paths(self):
        for path in ["../secret.mp4", "https://example.org/a.mp4", "work/normalized/../a.mp4"]:
            self.t["clips"][0]["src"] = path
            with self.assertRaises(ValueError):
                validate(self.t)
        self.t = load(EXAMPLE)
        self.t["style"]["sans"] = "assets/fonts/../../secret.ttf"
        with self.assertRaises(ValueError):
            validate(self.t)

    def test_timing(self):
        for field, value in [("startFrame", 8), ("durationInFrames", 5)]:
            self.t = load(EXAMPLE)
            self.t["clips"][1][field] = value
            with self.assertRaises(ValueError):
                validate(self.t)
        self.t = load(EXAMPLE)
        self.t["captions"][1]["startMs"] = 0
        with self.assertRaises(ValueError):
            validate(self.t)

    def test_captions_rebased_once(self):
        clips = [{"src": f"work/normalized/c{i}.mp4", "frames": 30} for i in [1, 2]]
        transcript = {c["src"]: {"words": self.t["captions"][:2]} for c in clips}
        scene = {c["src"]: [{"startFrame": 0}, {"startFrame": 12}] for c in clips}
        beats = {"src": None, "beatsMs": [0, 1000, 1001, 2500]}
        t = build(clips, scene, transcript, beats, options("analyze", "--split-scenes"), (1920, 1080))
        validate(t)
        self.assertEqual([0, 12, 30, 42], [c["startFrame"] for c in t["clips"]])
        self.assertEqual([0, 30], t["beatFrames"])
        self.assertEqual([150, 520, 1150, 1520], [w["startMs"] for w in t["captions"]])

    def test_qc_distinct(self):
        self.assertIn(90, samples(self.t).values())
        self.t.update(durationInFrames=6, titles=[], captions=[], clips=self.t["clips"][:1])
        self.assertEqual(set(range(6)), set(samples(self.t).values()))

    def test_no_implicit_consent(self):
        with patch("render.encode") as encoder:
            for command in ["draft", "final"]:
                with self.assertRaises(ValueError):
                    render(options(command))
            encoder.assert_not_called()


class Workspace(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir="work")
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(temp.name)
        for directory in ("input", "reference", "assets/audio", "assets/luts", "work", "schemas"):
            Path(directory).mkdir(parents=True)
        shutil.copyfile(ROOT / SCHEMA, SCHEMA)

    def test_approval_is_specific(self):
        t = load(ROOT / EXAMPLE)
        key = "a123456789ab"
        folder = Path("output/drafts") / key
        folder.mkdir(parents=True)
        files = [folder / "draft.mp4"] + [folder / f"{i:02d}-{label}-f{frame}.png"
                                         for i, (label, frame) in enumerate(samples(t).items(), 1)]
        for file in files:
            file.write_bytes(b"fixture")
        inputs = {"timeline": "abc"}
        review = {"id": key, "inputs": inputs, "outputs": {p.name: digest(p) for p in files}}
        self.assertEqual(approved(review, key, t, inputs), Path(f"output/final/edit-{key}.mp4"))
        for token, state in [("wrong", inputs), (key, {"timeline": "changed"})]:
            with self.assertRaises(ValueError):
                approved(review, token, t, state)
        files[3].write_bytes(b"updated")
        with self.assertRaises(ValueError):
            approved(review, key, t, inputs)
        files[3].unlink()
        with self.assertRaises(ValueError):
            approved(review, key, t, inputs)

    def test_missing_font_fails(self):
        with self.assertRaisesRegex(ValueError, "Asset mancante"):
            assets(load(ROOT / EXAMPLE))

    def test_synthetic_media(self):
        source = "input/due scene.mp4"
        ffmpeg("-f", "lavfi", "-i", "color=red:s=160x90:r=25:d=0.8[a];"
               "color=blue:s=160x90:r=25:d=0.8[b];[a][b]concat=n=2:v=1:a=0",
               "-f", "lavfi", "-i", "sine=frequency=440:duration=1.6", "-c:v", "libx264",
               "-c:a", "aac", "-pix_fmt", "yuv420p", source)
        shutil.copyfile(source, "reference/ref.mp4")
        ffmpeg("-f", "lavfi", "-i", "aevalsrc=sin(2*PI*440*t)*lt(mod(t\\,0.5)\\,0.08):d=6", "assets/audio/test.wav")
        lut = "assets/luts/Test LUT.cube"
        Path(lut).write_text("LUT_3D_SIZE 2\n0 0 0\n1 0 0\n0 1 0\n1 1 0\n0 0 1\n1 0 1\n0 1 1\n1 1 1\n")
        analyze(options("analyze", "--fps", "25", "--no-transcript", "--split-scenes",
                        "--flash-cuts", "--fit", "letterbox", "--lut", lut))
        t = load(TIMELINE)
        self.assertEqual(len(t["clips"]), 2)
        self.assertTrue(t["clips"][1]["flash"])
        self.assertEqual(2, len(load("data/scenes.json")["reference/ref.mp4"]))
        self.assertGreater(len(load("data/beats.json")["onsetsMs"]), 3)
        self.assertTrue(t["beatFrames"])
        self.assertEqual(2, len(list(Path("work/scenes").glob("*.mp4"))))
        files = assets(t)
        with stage(files) as (base, _):
            self.assertEqual(load(base / "timeline.json"), t)
            self.assertTrue((base / "public" / t["clips"][0]["src"]).is_file())
            self.assertFalse((base / "public" / source).exists())
        fixture = Path("work/half.mp4")
        ffmpeg("-i", t["clips"][0]["src"], "-vf", "scale=540:960", "-c:v", "libx264", "-c:a", "aac", fixture)
        verify_video(fixture, t, 0.5)
        self.assertEqual(len(extract(t, fixture)), 6)
        self.assertFalse(REVIEW.exists())
        with self.assertRaises(ValueError):
            analyze(options("analyze"))
        transcript = load("data/transcript.json")
        transcript[t["clips"][0]["src"]]["words"] = [
            {"text": "Prova", "startMs": 80, "endMs": 480, "confidence": None}]
        save("data/transcript.json", transcript)
        assemble(options("assemble", "--replace"))
        self.assertEqual(load(TIMELINE)["captions"][0]["text"], "Prova")
        self.assertEqual(load("work/timeline.previous.json"), t)
        analyze(options("analyze", "--format", "16:9", "--trim-start", "0.2", "--trim-end", "1.2",
                        "--replace", "--no-music", "--no-scenes", "--no-transcript"))
        wide = load(TIMELINE)
        assets(wide)
        self.assertEqual(wide["durationInFrames"], 30)
        self.assertEqual(probe(wide["clips"][0]["src"])["video"]["width"], 1920)
        self.assertTrue(Path(t["clips"][0]["src"]).is_file())
