"""CT2 vs HF config collision regression: mock converter, not real inference."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import prepare_offline_model as setup
from test_model_install_v03 import mock_source

class FakeProcess:
    def __init__(self): self.cmd = None
    def __call__(self, args, check):
        self.cmd = args
        out = Path(args[args.index("--output_dir")+1])
        out.mkdir(parents=True, exist_ok=True)
        (out/"config.json").write_text('{"num_heads":8,"num_layers":6}')
        (out/"model.bin").write_bytes(b"MOCK WEIGHTS")
        for name in args[args.index("--copy_files")+1:]:
            (out/name).write_bytes((Path(args[args.index("--model")+1])/name).read_bytes())

class CT2ConfigCollisionTests(unittest.TestCase):
    def test_conversion_preserves_ct2_native_config_and_original_hf_config(self):
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/"source"; dst=Path(td)/"target"; mock_source(src)
            fake=FakeProcess()
            with patch.object(setup.subprocess, "run", side_effect=fake):
                setup.convert_model(src,dst,Path("ct2-transformers-converter"))
            self.assertNotIn("config.json", fake.cmd[fake.cmd.index("--copy_files")+1:])
            self.assertEqual(json.loads((dst/"config.json").read_text())["num_heads"], 8)
            self.assertEqual(json.loads((dst/"source_config.json").read_text())["model_type"], "marian")

    def test_hf_config_replacing_native_ct2_config_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            src=Path(td)/"source"; dst=Path(td)/"target"; mock_source(src)
            fake=FakeProcess()
            def bad_converter(args,check):
                fake(args, check)
                (dst/"config.json").write_text('{"model_type":"marian"}')
            with patch.object(setup.subprocess, "run", side_effect=bad_converter):
                with self.assertRaisesRegex(RuntimeError,"replaced"):
                    setup.convert_model(src,dst,Path("converter"))

if __name__ == "__main__": unittest.main()
