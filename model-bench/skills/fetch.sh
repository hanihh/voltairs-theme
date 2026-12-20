#!/usr/bin/env bash
# Downloads the third-party skills used by the benchmark into skills/vendor (not committed).
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p vendor src; cd src
[ -d ui-ux-pro-max-skill ] || git clone --depth 1 https://github.com/nextlevelbuilder/ui-ux-pro-max-skill.git
[ -d impeccable ] || git clone --depth 1 https://github.com/pbakaus/impeccable.git
[ -d superpowers ] || git clone --depth 1 https://github.com/obra/superpowers.git
cd ..
rm -rf vendor/*; mkdir -p vendor/uiux vendor/impeccable vendor/superpowers
cp -rL src/ui-ux-pro-max-skill/.claude/skills/ui-ux-pro-max vendor/uiux/
cp -rL src/impeccable/.claude/skills/impeccable vendor/impeccable/
cp -rL src/superpowers/skills/* vendor/superpowers/
for d in src/*; do echo "$(basename $d) $(git -C $d rev-parse --short HEAD)"; done > vendor/VERSIONS.txt
cat vendor/VERSIONS.txt
