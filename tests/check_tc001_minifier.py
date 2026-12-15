"""Check the TC001 build without connecting to a clock."""

from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import minify_tc001 as build


class MinifierTests(unittest.TestCase):
    def test_device_contract(self):
        source = build.SOURCE.read_text(encoding="utf-8")
        result = build.minify(source)
        self.assertEqual(result, build.minify(source))
        self.assertLess(len(result), len(source))
        self.assertEqual(build.STRING.findall(source), build.STRING.findall(result))
        self.assertEqual(re.findall(r"^# @config .*$", source, re.M),
                         re.findall(r"^# @config .*$", result, re.M))
        for hook in ("init", "loop", "draw", "duration", "on_show", "on_hide", "on_button"):
            self.assertIn(f"def {hook}(", result)

    def test_quoted_text_and_metadata(self):
        source = r'''# @config label text "a  b" default="a + b"
  # Drop this comment
  var label
  self.label = "label # \"a  b\" / x"
'''
        self.assertEqual(build.compact(source, {"label": "x"}),
                         '# @config label text "a  b" default="a + b"\n'
                         'var x\nself.x="label # \\"a  b\\" / x"\n')

    def test_configuration_mismatch(self):
        with self.assertRaises(ValueError):
            build.minify('# @config missing bool "Missing" default=true\n')


if __name__ == "__main__":
    unittest.main()
