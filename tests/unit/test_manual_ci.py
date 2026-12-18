"""Static manual-only triggers and fail-closed targeted selection."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.manual_test_target import target_path


ROOT = Path(__file__).resolve().parents[2]


class ManualCI(unittest.TestCase):
    def test_all_workflows_are_manual_only(self):
        paths = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
        self.assertTrue(paths)
        for path in paths:
            source = path.read_text(encoding="utf-8")
            trigger = source.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
            self.assertEqual(trigger.splitlines()[0], "  workflow_dispatch:", path)
            self.assertTrue(all(not line.startswith("  ") or line.startswith("    ")
                                for line in trigger.splitlines()[1:]), path)

    def test_target_requires_existing_file_or_node(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            tests = root / "tests"
            tests.mkdir()
            (tests / "test_sample.py").touch()
            for value in ("tests/test_sample.py", "tests/test_sample.py::test_one[param]"):
                self.assertEqual(target_path(value, root), value)
            for value in ("", "tests", "--collect-only", "tests/missing.py",
                          "tests/test_sample.py::", "tests/../outside.py", "tests\\test_sample.py"):
                with self.assertRaises(ValueError):
                    target_path(value, root)
