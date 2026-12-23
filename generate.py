#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 ARVV-source
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draws the style backgrounds. Change the numbers below and run ./install.sh"""
import json
from pathlib import Path

#                              radius  opacity  margin  shadow
BACKGROUNDS = {
    "widgets/panel-background": (14,    0.70,     4,      12),  # bar and dock
    "dialogs/background":       (14,    0.80,     6,      14),  # menus and popups
    "widgets/tooltip":          (9,     0.85,     5,       8),  # tooltips
    "widgets/background":       (14,    0.78,    12,       0),  # desktop widgets
}
PANEL_SIDES = 6      # extra left and right margin in bar and dock, for the curve
OUTLINE = 0.10       # opacity of the light outline
SHADOW_STRENGTH = 0.35

OUTPUT = Path(__file__).parent / "style"
STYLESHEET = """<style type="text/css" id="current-color-scheme">
.ColorScheme-Text { color:#fcfcfc; } .ColorScheme-Background { color:#202326; }
</style>"""

# Each corner: rotation of the top left drawing
ROTATION = {"topleft": 0, "topright": 90, "bottomright": 180, "bottomleft": 270}


def piece(id_, x, y, side_w, side_h, inner, rotation=0):
    """Group with an id, placed at (x, y) and rotated around its own center."""
    r = f" rotate({rotation} {side_w / 2} {side_h / 2})" if rotation else ""
    return f'<g id="{id_}"><g transform="translate({x} {y}){r}">{inner}</g></g>'


def fill(d, op):
    return f'<path class="ColorScheme-Background" fill="currentColor" fill-opacity="{op}" d="{d}"/>'


def line(d):
    return f'<path class="ColorScheme-Text" fill="currentColor" fill-opacity="{OUTLINE}" d="{d}"/>'


def frame(r, op, x0, y0, prefix="", outline=True):
    """The 9 pieces of a rounded rectangle."""
    c = 10  # size of the stretched part
    corner = fill(f"M0 {r}A{r} {r} 0 0 1 {r} 0V{r}Z", op)
    side = fill(f"M0 0H{c}V{r}H0Z", op)
    if outline:
        corner += line(f"M0 {r}A{r} {r} 0 0 1 {r} 0V1A{r-1} {r-1} 0 0 0 1 {r}Z")
        side += line(f"M0 0H{c}V1H0Z")
    left = side.replace(f"M0 0H{c}V{r}H0Z", f"M0 0H{r}V{c}H0Z").replace(f"M0 0H{c}V1H0Z", f"M0 0H1V{c}H0Z")
    g = 2  # gap between pieces of the drawing
    xs, ys = (x0, x0 + r + g, x0 + r + c + 2 * g), (y0, y0 + r + g, y0 + r + c + 2 * g)
    return "\n".join([
        piece(prefix + "topleft", xs[0], ys[0], r, r, corner),
        piece(prefix + "topright", xs[2], ys[0], r, r, corner, 90),
        piece(prefix + "bottomright", xs[2], ys[2], r, r, corner, 180),
        piece(prefix + "bottomleft", xs[0], ys[2], r, r, corner, 270),
        piece(prefix + "top", xs[1], ys[0], c, r, side),
        piece(prefix + "bottom", xs[1], ys[2], c, r, side, 180),
        piece(prefix + "left", xs[0], ys[1], r, c, left),
        piece(prefix + "right", xs[2], ys[1], r, c, left, 180),
        piece(prefix + "center", xs[1], ys[1], c, c, fill(f"M0 0H{c}V{c}H0Z", op)),
    ])


def shadow(r, s, x0, y0):
    """Shadow outside the frame: rings in the corners and gradients on the sides."""
    c, t, g = 10, r + s, 2
    stops = "".join(
        f'<stop offset="{o:.3f}" stop-color="#000" stop-opacity="{SHADOW_STRENGTH * (1 - k) ** 2:.3f}"/>'
        for k in (0, .25, .5, .75, 1) for o in [(r + s * k) / t])
    straight = "".join(
        f'<stop offset="{k}" stop-color="#000" stop-opacity="{SHADOW_STRENGTH * (1 - k) ** 2:.3f}"/>'
        for k in (0, .25, .5, .75, 1))
    defs = (f'<defs><radialGradient id="sc" gradientUnits="userSpaceOnUse" cx="{t}" cy="{t}" r="{t}">{stops}</radialGradient>'
            f'<linearGradient id="sv" gradientUnits="userSpaceOnUse" x1="0" y1="{s}" x2="0" y2="0">{straight}</linearGradient>'
            f'<linearGradient id="sh" gradientUnits="userSpaceOnUse" x1="{s}" y1="0" x2="0" y2="0">{straight}</linearGradient></defs>')
    corner = f'<path fill="url(#sc)" d="M0 {t}A{t} {t} 0 0 1 {t} 0V{s}A{r} {r} 0 0 0 {s} {t}Z"/>'
    top = f'<path fill="url(#sv)" d="M0 0H{c}V{s}H0Z"/>'
    left = f'<path fill="url(#sh)" d="M0 0H{s}V{c}H0Z"/>'
    xs, ys = (x0, x0 + t + g, x0 + t + c + 2 * g), (y0, y0 + t + g, y0 + t + c + 2 * g)
    parts = [piece(f"shadow-{n}", xs[2] if "right" in n else xs[0], ys[2] if "bottom" in n else ys[0], t, t, corner, a)
             for n, a in ROTATION.items()]
    parts += [
        piece("shadow-top", xs[1], ys[0], c, s, top),
        piece("shadow-bottom", xs[1], ys[2] + r, c, s, top, 180),
        piece("shadow-left", xs[0], ys[1], s, c, left),
        piece("shadow-right", xs[2] + r, ys[1], s, c, left, 180),
        f'<rect id="shadow-center" x="{xs[1]}" y="{ys[1]}" width="{c}" height="{c}" fill="#000" fill-opacity="0"/>',
    ]
    return defs + "\n" + "\n".join(parts) + "\n" + hints(s, x0, y0 + 2 * t + 20, "shadow-")


def hints(m, x0, y0, prefix="", extra=0):
    """Invisible rectangles that tell Plasma how much margin to leave."""
    return "\n".join(
        f'<rect id="{prefix}hint-{l}-margin" x="{x0 + i * 20}" y="{y0}" width="{m + extra * (i > 1)}" height="{m + extra * (i > 1)}" fill="#f0f" fill-opacity="0.01"/>'
        for i, l in enumerate(("top", "bottom", "left", "right")))


def svg(r, op, margin, s, extra=0):
    parts = [STYLESHEET, frame(r, op, 0, 0), frame(r, 1, 60, 0, "mask-", outline=False), hints(margin, 0, 50, extra=extra)]
    if s:
        parts.append(shadow(r, s, 120, 0))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120" viewBox="0 0 240 120">\n'
            + "\n".join(parts) + "\n</svg>\n")


for name, (r, op, margin, s) in BACKGROUNDS.items():
    # Plasma picks the folder: translucent with blur, solid if the panel asks for it
    for folder, o in (("", op), ("translucent/", op), ("solid/", 1)):
        f = OUTPUT / f"{folder}{name}.svg"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(svg(r, o, margin, s, PANEL_SIDES if "panel" in name else 0))

(OUTPUT / "metadata.json").write_text(json.dumps({
    "KPackageStructure": "Plasma/Theme",
    "KPlugin": {
        "Id": "terreverte-style", "Name": "Terreverte Style", "License": "GPL-3.0-or-later", "Version": "0.1.0",
        "Description": "Rounded corners and transparency with the system colors",
        "Name[es]": "Terreverte Estilo",
        "Description[es]": "Esquinas redondas y transparencia con los colores del sistema",
        "Category": "", "EnabledByDefault": True,
    },
    "X-Plasma-API": "5.0",
}, indent=4, ensure_ascii=False) + "\n")
(OUTPUT / "plasmarc").write_text(
    "[AdaptiveTransparency]\nenabled=true\n\n[BlurBehindEffect]\nenabled=true\n\n[ContrastEffect]\nenabled=false\n")
print("Done:", OUTPUT)
