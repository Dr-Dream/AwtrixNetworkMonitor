#!/bin/sh
# Refresh both files from Blueforcer's complete skill distribution.
# Pass a commit SHA to reproduce a specific upstream revision.
set -eu

cd "$(dirname "$0")/.."
ref=${1:-main}
tmp=$(mktemp -d)
trap 'rm -f "$tmp/skill.zip" "$tmp/SKILL.md" "$tmp/awtrix-api.md" && rmdir "$tmp"' EXIT
url="https://raw.githubusercontent.com/Blueforcer/awtrix-ng/$ref/docs/examples/awtrix-berry-app-skill.zip"
curl -fsSL "$url" -o "$tmp/skill.zip"

skill=awtrix-berry-app
for file in SKILL.md references/awtrix-api.md; do
    unzip -p "$tmp/skill.zip" "$skill/$file" > "$tmp/${file##*/}"
    test -s "$tmp/${file##*/}"
done
grep -qx "name: $skill" "$tmp/SKILL.md"

dest=".codex/skills/$skill"
mkdir -p "$dest/references"
for file in SKILL.md references/awtrix-api.md; do
    src="$tmp/${file##*/}"
    if ! cmp -s "$src" "$dest/$file"; then
        cp "$src" "$dest/$file"
        echo "Updated $dest/$file"
    fi
done
echo "Skill matches $url"
