"""Draw the contribution graph as a Conway's Game of Life animation (assets/life.svg)."""
import datetime as dt
import re
import urllib.request
from pathlib import Path

from pixel import text, width as text_width

USER = "russssl"
OUT = Path(__file__).resolve().parent.parent / "assets" / "life.svg"
GENERATIONS, FRAME, HOLD = 48, 0.35, 10  # HOLD: frames spent showing the real graph

page = urllib.request.urlopen(f"https://github.com/users/{USER}/contributions", timeout=30).read().decode()
days = {}
for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
    date = dt.date.fromisoformat(re.search(r'data-date="([^"]+)"', tag).group(1))
    days[date] = int(re.search(r'data-level="(\d)"', tag).group(1))
if len(days) < 300:
    raise SystemExit(f"only found {len(days)} days, leaving the old image in place")

start = min(days)
start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # weeks begin on Sunday
cells = {((d - start).days // 7, (d - start).days % 7): level for d, level in days.items()}
cols = max(x for x, _ in cells) + 1


def step(alive):
    counts = {}
    for x, y in alive:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    key = ((x + dx) % cols, (y + dy) % 7)
                    counts[key] = counts.get(key, 0) + 1
    return {c for c, n in counts.items() if n == 3 or (n == 2 and c in alive)}


alive = {c for c, level in cells.items() if level}
frames = [alive]
for _ in range(GENERATIONS):
    alive = step(alive)
    if not alive or alive in frames:
        break
    frames.append(alive)

SHADE = [0.06, 0.35, 0.55, 0.75, 1]
size, gap, pad = 12, 3.6, 20
width = 860
height = int(pad * 2 + 7 * size + 6 * gap) + 32
CAPTION = "my contributions playing the game of life"
left = (width - (cols * size + (cols - 1) * gap)) / 2
duration = (HOLD + len(frames) - 1) * FRAME

rects = []
for x in range(cols):
    for y in range(7):
        first = SHADE[cells.get((x, y), 0)]
        values = [first] * HOLD + [0.85 if (x, y) in f else SHADE[0] for f in frames[1:]]
        anim = ""
        if len(set(values)) > 1:
            anim = (f'<animate attributeName="fill-opacity" calcMode="discrete" dur="{duration:.2f}s" '
                    f'repeatCount="indefinite" values="{";".join(map(str, values))}"/>')
        rects.append(f'<rect x="{left + x * (size + gap):.1f}" y="{pad + y * (size + gap):.1f}" width="{size}" '
                     f'height="{size}" fill="#fff" fill-opacity="{first}">{anim}</rect>')

OUT.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
    f'role="img" aria-label="{USER}\'s contribution graph playing the Game of Life">\n'
    f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="14" fill="#050505" stroke="#262626"/>\n'
    + "\n".join(rects) + "\n"
    + text(CAPTION, (width - text_width(CAPTION, 2)) // 2, height - 34, 2, "#6f6f6f") + "\n</svg>\n"
)
print(f"{len(days)} days, {len(frames)} generations")
