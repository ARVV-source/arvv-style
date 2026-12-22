#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Go back to the default style and delete this one.
set -euo pipefail
plasma-apply-desktoptheme default
themes=${XDG_DATA_HOME:-$HOME/.local/share}/plasma/desktoptheme
# arvv-estilo is the old name of this theme
rm -rf "$themes/arvv-style" "$themes/arvv-estilo"
