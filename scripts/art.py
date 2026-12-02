"""Draw the header and project cards.  Usage: python3 scripts/art.py avatar.jpg  (needs ImageMagick)"""
import random
import subprocess
import sys
from html import escape
from pathlib import Path

from pixel import runs, text, width

OUT = Path(__file__).resolve().parent.parent / "assets"
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}">\n<style>{css}{STILL}</style>\n'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="#050505" stroke="#262626"/>\n{body}\n</svg>\n')


# ---- header: the avatar, Atkinson-dithered to 1 bit, with grain that boils ----
COLS, ROWS, PX, LEFT = 240, 220, 2, 366
raw = subprocess.run(["magick", sys.argv[1], "-crop", "360x330+30+70", "+repage", "-colorspace", "Gray",
                      "-level", "8%,90%", "-resize", f"{COLS}x{ROWS}!", "-unsharp", "0x1+1.2", "-depth", "8", "gray:-"],
                     capture_output=True, check=True).stdout
base = [[raw[y * COLS + x] / 255 for x in range(COLS)] for y in range(ROWS)]
for y in range(ROWS):
    for x in range(COLS):
        # fade the edges into the card so there is no visible photo border
        d = (((x - COLS * .52) / (COLS * .52)) ** 2 + ((y - ROWS * .55) / (ROWS * .56)) ** 2) ** .5
        base[y][x] *= min(1, max(0, (1.02 - d) / .3))
        # lift the shaded half of the face so its outline survives the dither
        sx, sy = 30 + x * 360 / COLS, 70 + y * 330 / ROWS
        if ((sx - 178) / 70) ** 2 + ((sy - 253) / 76) ** 2 < 1 and base[y][x] > .12:
            base[y][x] = min(1, base[y][x] * 1.7 + .08)


def dither(seed):
    rnd = random.Random(seed)
    g = [[v + rnd.uniform(-.05, .05) if .08 < v < .92 else v for v in row] for row in base]
    on = [[False] * COLS for _ in range(ROWS)]
    for y in range(ROWS):
        for x in range(COLS):
            on[y][x] = g[y][x] > .5
            err = (g[y][x] - on[y][x]) / 8
            for dx, dy in ((1, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
                if 0 <= x + dx < COLS and y + dy < ROWS:
                    g[y + dy][x + dx] += err
    return on


frames = [dither(s) for s in range(3)]
still = [[all(f[y][x] for f in frames) for x in range(COLS)] for y in range(ROWS)]
BAND = 5
art = [f'<path class="in" style="animation-delay:{b / BAND * .03:.2f}s" d="{runs(still[b:b + BAND], LEFT, b * PX, PX)}"/>'
       for b in range(0, ROWS, BAND)]
for n, f in enumerate(frames):
    extra = [[f[y][x] and not still[y][x] for x in range(COLS)] for y in range(ROWS)]
    art.append(f'<path class="boil" style="animation-delay:{n * .15 - .45:.2f}s" d="{runs(extra, LEFT, 0, PX)}"/>')

NAME, S = "russssl", 7
css = (".in{animation:in .01s backwards}@keyframes in{from{opacity:0}}"
       ".boil{opacity:0;animation:boil .45s steps(1) infinite}@keyframes boil{0%{opacity:1}33.4%,100%{opacity:0}}"
       ".lamp{animation:fl 9s linear infinite}@keyframes fl{0%,40%,44%,71%,73%,100%{opacity:1}41%{opacity:.5}42%{opacity:.95}43%{opacity:.65}72%{opacity:.75}}"
       ".cur{animation:b 1.1s steps(1) infinite}@keyframes b{50%{opacity:0}}")
body = (f'<g class="lamp" fill="#e6e6e6" shape-rendering="crispEdges">{"".join(art)}</g>\n'
        + text(NAME, 44, 192, S)
        + f'<rect class="cur" x="{44 + width(NAME, S) + S}" y="{192 + 2 * S}" width="{4 * S}" height="{5 * S}" fill="#fff"/>')
(OUT / "header.svg").write_text(svg(860, 440, NAME, css, body))

# ---- project cards, same pixels ----
ICONS = {
    "moneyger": "...####... .#......#. .#..##..#. #..#..#..# #..#.....# #...##...# #.....#..# .#.#..#.#. .#..##..#. ...####...",
    "vpn-port-controller": "..#....... .##....... ########## .##....... ..#....... .......#.. .......##. ########## .......##. .......#..",
    "arch-postinstall": "########## #........# ########## #........# #.#......# #..#.....# #.#......# #....###.# #........# ##########",
    "file_organizer": ".......... .####..... #....#.... ########## #........# #.######.# #........# #.####...# #........# ##########",
}
CARDS = {
    "moneyger": ["personal finance", "tracker"],
    "vpn-port-controller": ["keeps a vpn's forwarded", "port in sync"],
    "arch-postinstall": ["my setup script for", "fresh installs"],
    "file_organizer": ["sorts files based", "on a config"],
}
for name, lines in CARDS.items():
    css = ".i{animation:bob 2.4s steps(1) infinite}@keyframes bob{50%{transform:translateY(-3px)}}"
    body = (f'<path class="i" fill="#fff" shape-rendering="crispEdges" d="{runs(ICONS[name].split(), 26, 28, 3)}"/>'
            + text(name, 26, 80, 3)
            + "".join(text(line, 26, 122 + n * 22, 2, "#8c8c8c") for n, line in enumerate(lines)))
    (OUT / f"{name}.svg").write_text(svg(420, 180, f"{name}: {' '.join(lines)}", css, body))
