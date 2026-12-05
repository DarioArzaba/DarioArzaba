"""Generates the static SVG assets and the gear STL used in the profile README.

Run once from the repo root:  python3 scripts/build_assets.py
Requires: pip install Hershey-Fonts  (only for the signature)
"""
import math
import os

ASSETS = "assets"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', 'DejaVu Sans Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- boot screen
BIO = ("I'm a software engineer who loves turning ideas into code that just works. "
       "These days I build test automation: frameworks in Java with Selenium and "
       "Playwright that catch bugs long before users ever see them. I'm a big fan of "
       "open source, new tech and learning in public. Lately I've been writing a lot "
       "of Kotlin and Rust, always from Neovim on Linux.")

CHECKS = [
    "USB controllers", "SATA port 0: SSD 512 GB", "Mechatronics engineer", "Keyboard",
    "Java, expert level", "Network adapter", "Kotlin", "Audio device", "Rust",
    "SATA port 1: HDD 2 TB", "Selenium WebDriver", "Playwright", "Display adapter",
    "Python", "TypeScript", "Boot device",
]


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    return lines + [cur]


def boot_svg():
    W, X, LH, CW = 800, 26, 22, 9.0          # CW = approx char width at 15px
    GRAY, WHITE = "#bdbdbd", "#ffffff"
    els, css = [], []
    y = 38

    def line(text, t, color=GRAY, x=X, cls="ln"):
        els.append(f'<text x="{x:.0f}" y="{y}" fill="{color}" class="{cls}" '
                   f'style="animation-delay:{t:.2f}s">{esc(text)}</text>')

    line("BIOS Version 2.6.12   Release 12/04/2026", 0.2, WHITE); y += LH
    line("CPU: x86-64 Processor @ 3.60 GHz, 8 cores", 0.5); y += LH
    line("Memory Test:", 0.8)
    t = 0.9
    sizes = [512, 1024, 2048, 4096, 6144, 8192, 10240, 12288, 14336, 16384]
    for i, m in enumerate(sizes):
        last = i == len(sizes) - 1
        els.append(f'<text x="{X + 13 * CW:.0f}" y="{y}" fill="{GRAY}" class="{"ln" if last else "flash"}" '
                   f'style="animation-delay:{t:.2f}s">{m}M{" OK" if last else ""}</text>')
        t += 0.09
    y += LH * 2
    t += 0.3
    line("Initializing devices ...", t); y += LH
    t += 0.3

    # two-line window: each item appears on the lower line, moves up, then disappears
    dt = 0.24
    y_low = y + LH
    n = len(CHECKS)
    for i, name in enumerate(CHECKS):
        ti = t + i * dt
        anims = [f"show .01s linear {ti:.2f}s forwards"]
        if i < n - 1:
            anims.append(f"up .01s linear {ti + dt:.2f}s forwards")
        if i < n - 2:
            anims.append(f"hide .01s linear {ti + 2 * dt:.2f}s forwards")
        dots = "." * (34 - len(name))
        els.append(
            f'<g class="item" style="animation:{", ".join(anims)}">'
            f'<text x="{X + 2 * CW:.0f}" y="{y_low}" fill="{GRAY}">{esc(name)} {dots}</text>'
            f'<text x="{X + 40 * CW:.0f}" y="{y_low}" fill="{GRAY}" class="pend" style="animation-delay:{ti + dt * 0.5:.2f}s">[    ]</text>'
            f'<text x="{X + 40 * CW:.0f}" y="{y_low}" fill="{WHITE}" class="ln" style="animation-delay:{ti + dt * 0.5:.2f}s">[ OK ]</text>'
            f'</g>'
        )
    t += n * dt + 0.5
    y = y_low + LH * 2

    line("C:\\>", t)
    t += 0.35
    cmd = "whoami"
    spans = "".join(f'<tspan class="ln" style="animation-delay:{t + i * 0.1:.2f}s">{c}</tspan>'
                    for i, c in enumerate(cmd))
    els.append(f'<text x="{X + 5 * CW:.0f}" y="{y}" fill="{WHITE}">{spans}</text>')
    t += len(cmd) * 0.1 + 0.4
    y += LH
    line("Dario Arzaba =", t, WHITE)
    y += LH
    for ln in wrap(BIO, 80):
        t += 0.12
        line(ln, t)
        y += LH
    t += 0.3
    y += LH * 0.4
    line("C:\\>", t)
    els.append(f'<rect x="{X + 5 * CW:.0f}" y="{y + 3}" width="{CW:.0f}" height="3" fill="{GRAY}" class="cur" '
               f'style="animation-delay:{t:.2f}s, {t:.2f}s"/>')
    H = int(y + 26)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>
text {{ font-family: 'Courier New', Courier, 'Liberation Mono', monospace; font-size: 15px; font-weight: bold; white-space: pre; }}
.ln, .item, .flash, .cur {{ opacity: 0; }}
.ln {{ animation: show .01s linear forwards; }}
.flash {{ animation: flash .09s step-end forwards; }}
.pend {{ animation: hide .01s linear forwards; }}
.cur {{ animation: show .01s linear forwards, blink 1s step-end infinite; }}
@keyframes show {{ to {{ opacity: 1; }} }}
@keyframes hide {{ to {{ opacity: 0; }} }}
@keyframes flash {{ 0% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
@keyframes up {{ to {{ transform: translateY(-{LH}px); }} }}
</style>
<rect width="{W}" height="{H}" fill="#000000"/>
{chr(10).join(els)}
</svg>
"""


# ---------------------------------------------------------------- signature
def signature_svg(text="Dario Arzaba"):
    from HersheyFonts import HersheyFonts

    f = HersheyFonts()
    f.load_default_font("scriptc")
    f.normalize_rendering(60)
    segs = list(f.lines_for_text(text))
    # join consecutive segments into polylines
    strokes = []
    for (a, b) in segs:
        if strokes and strokes[-1][-1] == a:
            strokes[-1].append(b)
        else:
            strokes.append([a, b])
    xs = [p[0] for s in strokes for p in s]
    ys = [p[1] for s in strokes for p in s]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    pad = 10
    W, H = maxx - minx + 2 * pad, maxy - miny + 2 * pad
    lens = [sum(math.dist(s[i], s[i + 1]) for i in range(len(s) - 1)) for s in strokes]
    total = sum(lens)
    dur = 3.2          # time spent drawing
    cycle = 12.0       # full loop: draw, hold, fade, start again
    t = 0.4
    paths, frames = [], []
    pct = lambda x: f"{100 * x / cycle:.2f}%"
    for i, (s, L) in enumerate(zip(strokes, lens)):
        d = "M" + " L".join(f"{x - minx + pad:.1f} {maxy - y + pad:.1f}" for x, y in s)
        dt = dur * L / total
        frames.append(
            f"@keyframes s{i} {{ 0%, {pct(t)} {{ stroke-dashoffset: 1; opacity: 1; }} "
            f"{pct(t + dt)}, {pct(cycle - 1.0)} {{ stroke-dashoffset: 0; opacity: 1; }} "
            f"{pct(cycle - 0.4)}, 100% {{ stroke-dashoffset: 0; opacity: 0; }} }}"
        )
        paths.append(f'<path d="{d}" pathLength="1" style="animation-name:s{i}"/>')
        t += dt
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">
<style>
path {{ fill: none; stroke: #58a6ff; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 1; stroke-dashoffset: 1; animation-duration: {cycle}s; animation-timing-function: linear; animation-iteration-count: infinite; }}
{chr(10).join(frames)}
</style>
{chr(10).join(paths)}
</svg>
"""


# ---------------------------------------------------------------- gear STL
def gear_stl(teeth=12, r_root=20.0, r_tip=25.0, r_bore=6.0, thick=8.0):
    pitch = 2 * math.pi / teeth
    outer = []
    # 4 points per tooth: root start, tip start, tip end, root end (trapezoid tooth)
    for k in range(teeth):
        a = k * pitch
        for frac, r in ((0.0, r_root), (0.18, r_tip), (0.42, r_tip), (0.6, r_root)):
            outer.append((r * math.cos(a + frac * pitch), r * math.sin(a + frac * pitch)))
    n = len(outer)
    inner = []
    for p in outer:
        ang = math.atan2(p[1], p[0])
        inner.append((r_bore * math.cos(ang), r_bore * math.sin(ang)))

    tris = []

    def quad(a, b, c, d):  # counter-clockwise when seen from outside
        tris.append((a, b, c))
        tris.append((a, c, d))

    z0, z1 = 0.0, thick
    for i in range(n):
        j = (i + 1) % n
        o_i, o_j, i_i, i_j = outer[i], outer[j], inner[i], inner[j]
        # top face (normal +z)
        quad((*i_i, z1), (*o_i, z1), (*o_j, z1), (*i_j, z1))
        # bottom face (normal -z)
        quad((*i_i, z0), (*i_j, z0), (*o_j, z0), (*o_i, z0))
        # outer wall
        quad((*o_i, z0), (*o_j, z0), (*o_j, z1), (*o_i, z1))
        # bore wall
        quad((*i_j, z0), (*i_i, z0), (*i_i, z1), (*i_j, z1))

    def normal(a, b, c):
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        nx, ny, nz = u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]
        L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1
        return nx / L, ny / L, nz / L

    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < 0.005 else f"{v:.2f}".rstrip("0").rstrip(".")
    out = ["solid gear"]
    for a, b, c in tris:
        nn = normal(a, b, c)
        out.append(f"facet normal {f(nn[0])} {f(nn[1])} {f(nn[2])}")
        out.append("outer loop")
        for p in (a, b, c):
            out.append(f"vertex {f(p[0])} {f(p[1])} {f(p[2])}")
        out.append("endloop")
        out.append("endfacet")
    out.append("endsolid gear")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    files = {
        "boot.svg": boot_svg(),
        "signature.svg": signature_svg(),
    }
    for name, content in files.items():
        with open(os.path.join(ASSETS, name), "w") as fh:
            fh.write(content)
    with open(os.path.join(ASSETS, "gear.stl"), "w") as fh:
        fh.write(gear_stl())
    print("done:", ", ".join(list(files) + ["gear.stl"]))
