"""Build the compact NetworkMonitorTC001.ax with the Python standard library.

Run python3 tools/minify_tc001.py from the repository root.
This tool targets the declaration layout and string syntax of this app.
"""

from collections import Counter
import hashlib
from pathlib import Path
import re
import string


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "NetworkMonitorTC001.ax"
OUTPUT = ROOT / "build" / SOURCE.name
HOOKS = {
    "init", "setup", "loop", "duration", "on_show", "on_hide", "draw",
    "on_button", "on_button_event", "should_show", "on_assistant", "on_knob",
}
WORD = re.compile(r"\b\w+\b")
STRING = re.compile(r'("(?:\\.|[^"\\])*")')
SPACING = re.compile(r" *([=,!&|?:+*/%]) *")


def rename_table(source):
    fields = WORD.findall(" ".join(re.findall(r"^  var (.*)$", source, re.M)))
    methods = re.findall(r"^  def (\w+)", source, re.M)
    members = set(re.findall(r"self\.(\w+)", source))
    unknown = members.difference(fields, methods)
    if unknown:
        raise ValueError(f"Unrecognized class members: {sorted(unknown)}")

    names = fields + [m for m in methods if m not in HOOKS]
    local = set(re.findall(r"\bvar (\w+)", source))
    local.update(re.findall(r"\bfor (\w+) :", source))
    for args in re.findall(r"def \w+\((.*?)\)", source):
        local.update(args.split(", "))
    # Leave external member names and function calls untouched.
    names.extend(sorted(
        k for k in local.difference(names)
        if len(k) > 2 and not re.search(r"\." + k + r"\b|\b" + k + r"\(", source)
    ))

    # Count the original source, including comments, to reproduce the device build.
    # Stable ties use declaration order for members and lexical order for locals.
    counts = Counter(WORD.findall(source))
    aliases = (
        letter + suffix
        for suffix in [""] + list(string.digits)
        for letter in string.ascii_letters
        if letter + suffix not in counts
    )
    ordered = sorted(names, key=lambda k: -counts[k])
    return dict(zip(ordered, aliases))


def compact(source, mapping):
    lines = []
    for line in source.splitlines():
        line = line.strip()
        if not line or (line.startswith("#") and not line.startswith("# @")):
            continue
        parts = STRING.split(line)
        for i in range(0, len(parts), 2):
            part = parts[i]
            if line.startswith("# @"):
                parts[i] = re.sub(" +", " ", part)
                continue
            if any(c in part for c in ('"', "'", "#")):
                raise ValueError(f"Unsupported string or inline comment: {line}")
            part = WORD.sub(lambda m: mapping.get(m[0], m[0]), part)
            parts[i] = SPACING.sub(r"\1", part)
        lines.append("".join(parts))
    return "\n".join(lines) + "\n"


def minify(source):
    keys = set(re.findall(r"^# @config (\w+)", source, re.M))
    reads = set(re.findall(r'store.get\("(\w+)"', source))
    if keys != reads:
        raise ValueError(f"Configuration mismatch: {sorted(keys ^ reads)}")
    mapping = rename_table(source)
    result = compact(source, mapping)
    inverse = {alias: name for name, alias in mapping.items()}
    if compact(result, inverse) != compact(source, {}):
        raise ValueError("Identifier round trip failed")
    return result


def main():
    original = SOURCE.read_bytes()
    result = minify(original.decode("utf-8")).encode("utf-8")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(result)
    print(f"{OUTPUT.relative_to(ROOT)}: {len(original)} -> {len(result)} bytes")
    print(f"SHA-256: {hashlib.sha256(result).hexdigest()}")


if __name__ == "__main__":
    main()
