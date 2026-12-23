#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build the style, install it and turn it on. Safe to run more than once.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
target=${XDG_DATA_HOME:-$HOME/.local/share}/plasma/desktoptheme/terreverte-style
python3 generate.py
mkdir -p "$target"
cp -r style/. "$target/"
plasma-apply-desktoptheme terreverte-style
echo "If you see no change: systemctl --user restart plasma-plasmashell"
