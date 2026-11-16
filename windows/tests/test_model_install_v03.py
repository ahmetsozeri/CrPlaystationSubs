"""Offline installer state-machine tests with synthetic dummy weights.

These tests explicitly DO NOT run MarianMT neural inference.
"""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import prepare_offline_model as installer


def mock_source(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "config.json").write_text('{"model_type":"marian"}', encoding="utf-8")
    (folder / "tokenizer_config.json").write_text(
        '{"source_lang":"en","target_lang":"tr"}', encoding="utf-8")
    for name in installer.REQUIRED:
        if name == "model.safetensors":
            header = json.dumps({"encoder.layer.weight": {"dtype": "F32", "shape": [2],
                        "data_offsets": [0, 8]}}).encode("utf-8")
            with (folder / name).open("wb") as f:
                f.write(len(header).to_bytes(8, "little") + header)
                f.truncate(10_000_001)
        elif not (folder / name).exists():
            (folder / name).write_text("fake-test-only", encoding="utf-8")


def fake_convert(source, destination, converter, **_):
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "model.bin").write_bytes(b"FAKE NOT REAL MODEL")
    # A real converter writes its own CTranslate2 config, NOT HF config.
    (destination / "config.json").write_text('{"d_model":512}', encoding="utf-8")
    (destination / "source_config.json").write_bytes((source / "config.json").read_bytes())
    for name in installer.REQUIRED:
        if name not in ("model.safetensors", "config.json"):
            (destination / name).write_bytes((source / name).read_bytes())


class ModelInstallTests(unittest.TestCase):
    def test_source_requires_correct_languages_and_model_architecture(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td)
            mock_source(src)
            installer.check_source(src)
            (src / "tokenizer_config.json").write_text('{"source_lang":"tr","target_lang":"en"}')
            with self.assertRaisesRegex(RuntimeError, "language pair"):
                installer.check_source(src)
            (src / "tokenizer_config.json").write_text('{"source_lang":"en","target_lang":"tr"}')
            (src / "config.json").write_text('{"model_type":"t5"}')
            with self.assertRaisesRegex(RuntimeError, "MarianMT"):
                installer.check_source(src)

    def test_bad_smoke_never_replaces_previous_model(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "raw"
            mock_source(source)
            target = root / "installed"
            target.mkdir()
            (target / "model.bin").write_bytes(b"known-good-before")
            with patch.object(installer, "convert_model", side_effect=fake_convert):
                with self.assertRaisesRegex(RuntimeError, "bad inference"):
                    installer.install(target, source_override=source, converter_path=Path("dummy"),
                                      smoke=lambda _: (_ for _ in ()).throw(RuntimeError("bad inference")))
            self.assertEqual((target / "model.bin").read_bytes(), b"known-good-before")

    def test_success_publishes_and_sets_local_model_path(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "raw"
            mock_source(source)
            target = root / "installed"
            with patch.dict(os.environ, {"LOCALAPPDATA":str(root / "user")}), \
                 patch.object(installer, "convert_model", side_effect=fake_convert):
                tr = installer.install(target, source_override=source, converter_path=Path("dummy"),
                                       smoke=lambda _: "Nereye gidiyorsun?")
                self.assertEqual(tr, "Nereye gidiyorsun?")
                self.assertEqual((target / "model.bin").read_bytes(), b"FAKE NOT REAL MODEL")
                settings = json.loads((root / "user" / "CrPlaystationSubs" / "settings.json").read_text())
                self.assertEqual(settings["backend"], "ctranslate2")
                self.assertEqual(settings["model_dir"], str(target.resolve()))

    def test_missing_source_is_error_not_fake_translation(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(RuntimeError, "Missing model assets"):
                installer.check_source(Path(td))


if __name__ == '__main__': unittest.main()
