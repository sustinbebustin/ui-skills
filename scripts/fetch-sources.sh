#!/usr/bin/env bash
# Clones the three source repos into opensrc/ at their fork SHAs (ADR-0004).
# The evidence base, the originals eval fixture and build-inventory.py read them.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/opensrc"

fetch() {
  local dir="$1" url="$2" sha="$3"
  local dest="$root/opensrc/$dir"
  if [ ! -d "$dest/.git" ]; then
    git clone --quiet "$url" "$dest"
  fi
  git -C "$dest" fetch --quiet origin "$sha" 2>/dev/null || git -C "$dest" fetch --quiet origin
  git -C "$dest" -c advice.detachedHead=false checkout --quiet "$sha"
  echo "opensrc/$dir @ $(git -C "$dest" rev-parse HEAD)"
}

fetch impeccable https://github.com/pbakaus/impeccable.git c28cabf0c3e86089a0eb55e2075837f8119477fe
fetch emilkowalski-skills https://github.com/emilkowalski/skills.git 8660acef2380863cd8a6f40febd208e4f396d0d2
fetch skills https://github.com/ibelick/skills.git 9cbc21ecaadc099e4ba6478b051b615cbe9d066a
