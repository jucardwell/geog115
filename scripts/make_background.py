"""Draw the title-band background: a portolan-chart rhumb-line network.

Portolan charts (13th-16th c. sea charts) are covered in a web of straight
"rhumb lines" radiating from a ring of compass roses. That ties the band to the
course's thread on how maps encode a point of view. Run once to rewrite
assets/rhumb.svg; site.js recolors the strokes per page.
"""
import math
from pathlib import Path

W, H = 1200, 320
CX, CY, R = 600, 160, 330          # hub circle (wider than the band, like a real chart)
WINDS = 32                         # 32 rhumb directions from every rose
REACH = 1500

def rays(x, y, n=WINDS, step=1):
    seg = []
    for k in range(0, n, step):
        a = 2 * math.pi * k / n
        seg.append(f"M{x:.1f} {y:.1f}L{x + REACH * math.cos(a):.1f} {y + REACH * math.sin(a):.1f}")
    return "".join(seg)

def rose(x, y, r):
    pts = []
    for k in range(16):
        a = 2 * math.pi * k / 16 - math.pi / 2
        rr = r if k % 4 == 0 else (r * 0.55 if k % 2 == 0 else r * 0.32)
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" stroke-width="1.1"/><circle cx="{x}" cy="{y}" r="{r*0.18:.1f}" stroke-width="1.1"/>'

hubs = [(CX + R * math.cos(2 * math.pi * k / 16), CY + R * math.sin(2 * math.pi * k / 16)) for k in range(16)]
parts = [f'<path d="{rays(CX, CY)}" stroke-width="0.6"/>']
for i, (x, y) in enumerate(hubs):
    # Cardinal and half-wind lines are drawn heavier, as on the charts.
    parts.append(f'<path d="{rays(x, y, step=4)}" stroke-width="0.7"/>')
    parts.append(f'<path d="{rays(x, y)}" stroke-width="0.35"/>')
parts.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" stroke-width="0.6" stroke-dasharray="2 4"/>')
parts.append(rose(CX, CY, 46))
for x, y in hubs:
    if 0 <= x <= W and 0 <= y <= H:
        parts.append(rose(x, y, 16))

svg = (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" class="contours" aria-hidden="true" '
       f'fill="none" stroke="#9C5B2E" opacity="0.5" stroke-linecap="round">' + "".join(parts) + "</svg>\n")
Path(__file__).resolve().parent.parent.joinpath("assets", "rhumb.svg").write_text(svg, encoding="utf-8")
print(len(svg), "bytes")
