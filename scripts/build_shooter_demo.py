"""Turns recorded game frames (a JSON list of screen texts) into a looping SVG
for the README.  Frames are recorded by running the real game with a bot.

    python3 scripts/build_shooter_demo.py frames.json
"""
import json
import sys

FPS = 10
COLS = 48
CW, LH, FS = 9.0, 17, 15     # char width, line height, font size (Courier New)
PAD = 18


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(frames, title_hold=15):
    frames = [frames[0]] * title_hold + frames
    n = len(frames)
    total = n / FPS
    rows = max(len(f.split("\n")) for f in frames)
    W = int(COLS * CW + 2 * PAD)
    screen_h = rows * LH + 2 * PAD - 6
    H = screen_h + 34
    slot = 100 / n
    out = []
    for i, f in enumerate(frames):
        lines = f.split("\n")
        spans = []
        for r, line in enumerate(lines):
            line = line.rstrip()
            if line:
                lead = len(line) - len(line.lstrip())
                spans.append(f'<tspan x="{PAD + lead * CW:.0f}" y="{PAD + 12 + r * LH}">{esc(line.lstrip())}</tspan>')
        out.append(f'<text class="f" style="animation-delay:{i / FPS:.1f}s">{"".join(spans)}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
text {{ font-family: 'Courier New', Courier, 'Liberation Mono', monospace; font-size: {FS}px; font-weight: bold; fill: #bdbdbd; white-space: pre; }}
.f {{ visibility: hidden; animation: fr {total:.1f}s step-end infinite; }}
@keyframes fr {{ 0% {{ visibility: visible; }} {slot:.4f}% {{ visibility: hidden; }} 100% {{ visibility: hidden; }} }}
.blink {{ animation: blink 1.2s step-end infinite; fill: #ffffff; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<rect width="{W}" height="{H}" fill="#000"/>
<rect x="5" y="5" width="{W - 10}" height="{screen_h - 6}" fill="none" stroke="#555" stroke-width="2"/>
{chr(10).join(out)}
<text x="{W / 2}" y="{H - 12}" text-anchor="middle" class="blink">CLICK TO PLAY</text>
</svg>
"""


if __name__ == "__main__":
    frames = json.load(open(sys.argv[1]))
    svg = build(frames)
    open("assets/shooter.svg", "w").write(svg)
    print(f"assets/shooter.svg: {len(frames)} frames, {len(svg) // 1024} KB")
