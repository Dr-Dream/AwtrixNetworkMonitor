"""Exercise the handoff methods from the Berry source using a small syntax adapter.

This checks event ordering without compiling Berry or simulating device timing.
Only the simple statements in these methods are translated; API calls are mocks.
"""
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "NetworkMonitor.ax"


def load_methods():
    source = SOURCE.read_text()
    methods = {}
    for name in ("finish_turn", "next_page", "on_hide", "loop"):
        match = re.search(r"^  def " + name + r"\(([^\n]*)\)\n(.*?)^  end$", source, re.M | re.S)
        if match is None:
            raise AssertionError(f"Missing method: {name}")
        args = ", " + match[1] if match[1] else ""
        lines = [f"def {name}(self{args}):"]
        for line in match[2].splitlines():
            if line.strip() == "end":
                continue
            line = line[2:].replace("var ", "")
            if line.rstrip().endswith("&&"):
                line += " \\"
            if line.strip() == 'if self.config_error != "" return end':
                line = '  if self.config_error != "": return'
            line = re.sub(r"\btrue\b", "True", line)
            line = re.sub(r"\bfalse\b", "False", line)
            line = re.sub(r"\bnil\b", "None", line)
            line = re.sub(r"!(?!=)", "not ", line).replace("&&", "and").replace("||", "or")
            if (line.lstrip().startswith(("if ", "elif ")) and ": return" not in line) or line.strip() == "else":
                line += ":"
            lines.append(line)
        methods[name] = "\n".join(lines)
    return methods


class RotationHandoffTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.now = 0
        env = {
            "now_ms": lambda: self.now,
            "size": len,
            "rotation": SimpleNamespace(
                resume=lambda: self.events.append("resume"),
                next=lambda: self.events.append("next"),
            ),
        }
        methods = load_methods()
        for code in methods.values():
            exec(code, env)
        app_class = type("App", (), {name: env[name] for name in methods})
        self.app = app_class()
        self.app.visible = True
        self.app.held = True
        self.app.manual_hold_until = None
        self.app.mode = "auto"
        self.app.fail_count = 0
        self.app.show_nodes = False
        self.app.page = 0
        self.app.reset_entry = lambda: None

    def test_repeated_completion_before_hide_advances_once(self):
        # The next loop can run before the transition delivers on_hide.
        self.app.next_page(False)
        self.app.next_page(False)
        self.app.on_hide()
        self.assertEqual(self.events, ["resume", "next"])
        self.assertFalse(self.app.visible)
        self.assertFalse(self.app.held)

    def test_final_nodes_page_and_late_timer_advance_once(self):
        self.app.show_nodes = True
        self.app.page = 2
        self.app.next_page(False)
        self.app.finish_turn()
        self.app.on_hide()
        self.assertEqual(self.events, ["resume", "next"])

    def test_manual_page_wrap_does_not_advance_rotation(self):
        self.app.page = 2
        self.app.next_page(True)
        self.assertEqual(self.app.page, 0)
        self.assertTrue(self.app.visible)
        self.assertEqual(self.events, [])

    def test_auto_page_wrap_respects_knob_hold(self):
        self.app.page = 2
        self.app.manual_hold_until = 7
        self.app.next_page(False)
        self.assertTrue(self.app.visible)
        self.assertEqual(self.app.manual_hold_until, 7)
        self.assertEqual(self.events, [])

    def test_expired_knob_hold_waits_for_entry_reading_window(self):
        self.app.config_error = ""
        self.app.busy = True
        self.app.entry_min = 20
        self.app.entry_max = 40
        self.app.strip_done = [True, False]
        self.app.manual_hold_until = 10
        for self.now in (9, 10, 19, 20, 39):
            self.app.loop()
            self.assertEqual(self.events, [])
        self.now = 40
        self.app.loop()
        self.app.loop()
        self.assertEqual(self.events, ["resume", "next"])

    def test_hidden_app_cannot_advance_other_app(self):
        self.app.visible = False
        self.app.finish_turn()
        self.assertEqual(self.events, [])

    def test_manual_hold_deadline_cleared_before_leaving(self):
        self.app.manual_hold_until = 7
        self.app.finish_turn()
        self.app.on_hide()
        self.assertEqual(self.events, ["resume", "next"])
        self.assertIsNone(self.app.manual_hold_until)


if __name__ == "__main__":
    unittest.main()
