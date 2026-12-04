"""Check shared-history bounds from Berry source with a small syntax adapter.

This is local logic verification, not Berry compilation or hardware validation.
"""
from pathlib import Path
from types import SimpleNamespace
import re
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "NetworkMonitor.ax"


def load_record_sample():
    source = SOURCE.read_text()
    body = source.split('  def record_sample(index, state, latency)\n', 1)[1]
    body = body.split('    log(\n', 1)[0]
    lines = ['def record_sample(self, index, state, latency):']
    for line in body.splitlines():
        if line.strip() == 'end':
            continue
        line = line[2:].replace('var ', '').replace('&&', 'and').replace('||', 'or')
        line = line.replace('history.push(sample)', 'history.append(sample)')
        line = line.replace('history.remove(0)', 'history.pop(0)')
        if line.lstrip().startswith(('if ', 'while ')):
            if line.endswith(' end'):
                condition, statement = re.split(r' (?=history\.pop|self\.graph_max =)', line[:-4], maxsplit=1)
                line = condition + ': ' + statement
            else:
                line += ':'
        lines.append(line)
    env = {'size': len}
    exec('\n'.join(lines), env)
    return env['record_sample']


class SharedScaleTests(unittest.TestCase):
    def setUp(self):
        self.record = load_record_sample()
        self.app = SimpleNamespace(
            nodes=[{'history': []}, {'history': []}], historysize=2,
            graph_shared_scale=True, graph_min=-1, graph_max=1,
        )

    def test_hosts_share_bounds_and_failures_are_excluded(self):
        self.record(self.app, 0, 'OK', 2)
        self.record(self.app, 1, 'OK', 40)
        self.record(self.app, 1, 'FAIL', 999)
        self.assertEqual((self.app.graph_min, self.app.graph_max), (2, 40))

    def test_expired_minimum_and_maximum_are_removed(self):
        for index, value in [(0, 2), (1, 100), (0, 10), (1, 20), (0, 15), (1, 25)]:
            self.record(self.app, index, 'OK', value)
        self.assertEqual((self.app.graph_min, self.app.graph_max), (10, 25))

    def test_zero_and_failure_only_histories_are_safe(self):
        self.record(self.app, 0, 'FAIL', 100)
        self.assertEqual((self.app.graph_min, self.app.graph_max), (-1, 1))
        self.record(self.app, 1, 'OK', 0)
        self.assertEqual((self.app.graph_min, self.app.graph_max), (0, 1))

    def test_disabled_mode_leaves_local_bounds_initializers(self):
        self.app.graph_shared_scale = False
        self.record(self.app, 0, 'OK', 100)
        self.assertEqual((self.app.graph_min, self.app.graph_max), (-1, 1))


if __name__ == '__main__':
    unittest.main()
