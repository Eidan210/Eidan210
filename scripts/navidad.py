#!/usr/bin/env python3
"""Decoración navideña del README: nieve, guirnaldas y gorros de nieve.

Reemplaza la decoración de los SVG del tema oscuro por una versión más fina:
  - Nieve en tres capas (lejos, medio, cerca) con copos de seis puntas.
  - Guirnaldas con bombillos que brillan en ola y un halo suave.
  - Nieve acumulada con carámbanos sobre las tarjetas y los títulos.
  - Pino y regalo junto a la mascota del banner.

Todo se anima con CSS dentro del SVG y se detiene si el sistema pide
movimiento reducido (prefers-reduced-motion). Se puede volver a ejecutar:
primero quita lo que puso la vez anterior.

Uso:
  python scripts/navidad.py assets/*.svg
  python scripts/theme.py assets/*.svg --out assets/light
  python scripts/navidad.py assets/banner.svg --frame 3.2   # imprime un fotograma fijo
"""
import argparse
import math
import random
import re
import sys

SNOW = "#EEF2F7"     # copos (tema claro: ver theme.py)
CAP = "#F1F5F9"      # nieve acumulada
CAP_EDGE = "#D5DFEA"  # borde de la nieve acumulada
ICE = "#CFE0EE"      # carámbanos
BULBS = ["#E5534B", "#57AB5A", "#E8C170", "#6CB6FF", "#D97757"]
WIRE = "#4A4540"
SOCKET = "#8A847D"

CSS = (
    "@keyframes nv-fall{from{transform:translateY(0)}to{transform:translateY(var(--h,300px))}}"
    "@keyframes nv-sway{0%,100%{transform:translateX(-5px)}50%{transform:translateX(5px)}}"
    "@keyframes nv-spin{to{transform:rotate(360deg)}}"
    "@keyframes nv-tw{0%,100%{opacity:1}50%{opacity:.6}}"
    "@keyframes nv-glow{0%,100%{opacity:.7}50%{opacity:.1}}"
    ".nv-f{animation:nv-fall linear infinite}"
    ".nv-w{animation:nv-sway ease-in-out infinite}"
    ".nv-r{animation:nv-spin linear infinite;transform-box:fill-box;transform-origin:center}"
    ".nv-b{animation:nv-tw 2.4s ease-in-out infinite}"
    ".nv-g{animation:nv-glow 2.4s ease-in-out infinite}"
    "@media (prefers-reduced-motion:reduce){.nv-f,.nv-w,.nv-r,.nv-b,.nv-g{animation-play-state:paused}}"
)

# ---------- utilidades de fotograma fijo (para vistas previas) ----------
FRAME = None  # segundos; None = SVG animado


def ease(p):
    """Aproxima ease-in-out entre 0 y 1."""
    return 0.5 - 0.5 * math.cos(math.pi * p)


def phase(dur, delay):
    return ((FRAME - delay) % dur) / dur


def tw_opacity(delay, lo=0.6, hi=1.0, dur=2.4):
    p = phase(dur, delay)
    k = ease(p * 2) if p < 0.5 else ease((1 - p) * 2)
    return hi + (lo - hi) * k


# ---------- piezas ----------
def flake_path(s):
    d = []
    for i in range(6):
        a = math.radians(60 * i - 90)
        ex, ey = s * math.cos(a), s * math.sin(a)
        d.append(f"M0 0L{ex:.1f} {ey:.1f}")
        bx, by = 0.55 * ex, 0.55 * ey
        for side in (-1, 1):
            b = a + side * math.radians(40)
            d.append(f"M{bx:.1f} {by:.1f}l{0.32 * s * math.cos(b):.1f} {0.32 * s * math.sin(b):.1f}")
    return "".join(d)


def snow(rng, x0, x1, top, height, counts=(26, 20, 11)):
    """Nieve en tres capas. Devuelve SVG."""
    out = []
    layers = [  # (cuántos, radio, opacidad, duración)
        (counts[0], (0.7, 1.1), (0.22, 0.38), (15, 19)),
        (counts[1], (1.3, 2.0), (0.45, 0.62), (10, 13)),
        (counts[2], (4.0, 6.0), (0.70, 0.88), (8, 10.5)),
    ]
    fall = height + 24
    for li, (n, rr, oo, dd) in enumerate(layers):
        for _ in range(n):
            x = rng.uniform(x0, x1)
            r = rng.uniform(*rr)
            op = rng.uniform(*oo)
            dur = rng.uniform(*dd)
            delay = rng.uniform(0, dur)
            sdur = rng.uniform(3.5, 6.5)
            sdel = rng.uniform(0, sdur)
            if li == 2:
                spin = rng.uniform(9, 16)
                shape = (f'<path class="nv-r" style="animation-duration:{spin:.1f}s" d="{flake_path(r)}" '
                         f'stroke="{SNOW}" stroke-width="1.1" stroke-linecap="round" fill="none" opacity="{op:.2f}"/>')
                if FRAME is not None:
                    ang = 360 * phase(spin, 0)
                    shape = (f'<path transform="rotate({ang:.0f})" d="{flake_path(r)}" stroke="{SNOW}" '
                             f'stroke-width="1.1" stroke-linecap="round" fill="none" opacity="{op:.2f}"/>')
            else:
                shape = f'<circle r="{r:.1f}" fill="{SNOW}" opacity="{op:.2f}"/>'
            y0 = top - 12
            if FRAME is None:
                out.append(
                    f'<g transform="translate({x:.1f} {y0})"><g class="nv-f" style="--h:{fall}px;'
                    f'animation-duration:{dur:.1f}s;animation-delay:-{delay:.1f}s"><g class="nv-w" '
                    f'style="animation-duration:{sdur:.1f}s;animation-delay:-{sdel:.1f}s">{shape}</g></g></g>')
            else:
                y = y0 + fall * phase(dur, -delay)
                sx = -5 + 10 * ease(phase(sdur, -sdel) * 2 if phase(sdur, -sdel) < .5 else (1 - phase(sdur, -sdel)) * 2)
                out.append(f'<g transform="translate({x + sx:.1f} {y:.1f})">{shape}</g>')
    return "".join(out)


def garland(x0, x1, y, step=26, sag=7, offset=0):
    """Cable con bombillos que brillan en ola."""
    n = max(2, round((x1 - x0) / step))
    step = (x1 - x0) / n
    d = [f"M{x0:.1f} {y}"]
    for i in range(n):
        a = x0 + i * step
        d.append(f"Q{a + step / 2:.1f} {y + sag} {a + step:.1f} {y}")
    out = [f'<path d="{"".join(d)}" fill="none" stroke="{WIRE}" stroke-width="1.3"/>']
    for i in range(1, n):
        cx = x0 + i * step
        col = BULBS[(i + offset) % len(BULBS)]
        delay = (i * 0.3) % 2.4
        if FRAME is None:
            b_cls = f' class="nv-b" style="animation-delay:-{delay:.1f}s"'
            g_cls = f' class="nv-g" style="animation-delay:-{delay:.1f}s"'
            g_op = ""
        else:
            o = tw_opacity(-delay)
            b_cls = f' opacity="{o:.2f}"'
            g_cls = ""
            g_op = f' opacity="{tw_opacity(-delay, .1, .7):.2f}"'
        out.append(
            f'<circle cx="{cx:.1f}" cy="{y + 9}" r="8" fill="{col}" fill-opacity=".35"{g_cls}{g_op}/>'
            f'<rect x="{cx - 2:.1f}" y="{y - 1}" width="4" height="4" rx="1" fill="{SOCKET}"/>'
            f'<g{b_cls}><path d="M{cx:.1f} {y + 3}c3.6 0 4.4 4.2 3.4 7.2c-.8 2.2-2 3.3-3.4 3.3s-2.6-1.1-3.4-3.3'
            f'c-1-3 -.2-7.2 3.4-7.2z" fill="{col}"/>'
            f'<ellipse cx="{cx - 1.2:.1f}" cy="{y + 7}" rx=".9" ry="1.6" fill="#FFFFFF" opacity=".55"/></g>')
    return "".join(out)


def snowcap(x0, x1, y, rng, icicles=4, depth=4, bump=(1.5, 4.5), ice=(5, 10)):
    """Nieve acumulada sobre un borde horizontal, con carámbanos."""
    pts = []
    x = x0
    while x < x1:
        w = rng.uniform(26, 48)
        pts.append((min(x + w, x1), rng.uniform(*bump)))
        x += w
    d = [f"M{x0} {y + 2}", f"Q{x0} {y - 2} {x0 + 6} {y - 2.5}"]
    prev = x0 + 6
    for px, h in pts:
        mid = (prev + px) / 2
        d.append(f"Q{mid:.1f} {y - 2.5 - h:.1f} {px:.1f} {y - 2.5:.1f}")
        prev = px
    d.append(f"L{x1} {y + 1}")
    # borde inferior ondulado
    xs = x1
    while xs > x0:
        w = rng.uniform(14, 30)
        nx = max(xs - w, x0)
        d.append(f"Q{(xs + nx) / 2:.1f} {y + depth + rng.uniform(0, 2):.1f} {nx:.1f} {y + 1.5:.1f}")
        xs = nx
    d.append("Z")
    out = [f'<path d="{" ".join(d)}" fill="{CAP}" stroke="{CAP_EDGE}" stroke-width=".8"/>']
    for _ in range(icicles):
        ix = rng.uniform(x0 + 30, x1 - 30)
        ih = rng.uniform(*ice)
        out.append(f'<path d="M{ix - 2.2:.1f} {y + 2}L{ix:.1f} {y + 2 + ih:.1f}L{ix + 2.2:.1f} {y + 2}Z" '
                   f'fill="{ICE}" opacity=".85"/>')
    return "".join(out)


def drift(x0, x1, y_base, rng):
    """Nieve en el suelo del banner."""
    d = [f"M{x0} {y_base + 6}", f"L{x0} {y_base}"]
    x = x0
    while x < x1:
        w = rng.uniform(40, 90)
        nx = min(x + w, x1)
        d.append(f"Q{(x + nx) / 2:.1f} {y_base - rng.uniform(3, 7):.1f} {nx:.1f} {y_base:.1f}")
        x = nx
    d.append(f"L{x1} {y_base + 6}Z")
    return f'<path d="{" ".join(d)}" fill="{CAP}" opacity=".9"/>'


def tree(x, y):
    """Pino pixelado con estrella y esferas (base en y)."""
    u = 6
    rows = [3, 5, 4, 6, 8, 6, 8, 10]  # ancho en celdas, de arriba abajo
    out = []
    top = y - u * (len(rows) + 2)
    for i, w in enumerate(rows):
        out.append(f'<rect x="{x - w * u / 2:.0f}" y="{top + i * u}" width="{w * u}" height="{u}" fill="#3F8F4A"/>')
        if i in (3, 6):
            out.append(f'<rect x="{x - w * u / 2:.0f}" y="{top + i * u}" width="{w * u}" height="{u / 2:.0f}" fill="#57AB5A"/>')
    out.append(f'<rect x="{x - u:.0f}" y="{top + len(rows) * u}" width="{2 * u}" height="{2 * u}" fill="#6B645D"/>')
    # estrella
    sy = top - 9
    star = (f'<path d="M{x} {sy - 6}l1.8 4.2 4.4.4-3.4 2.9 1.1 4.3-3.9-2.3-3.9 2.3 1.1-4.3-3.4-2.9 4.4-.4z" '
            f'fill="#E8C170"/>')
    out.append(f'<circle cx="{x}" cy="{sy}" r="9" fill="#E8C170" fill-opacity=".3"'
               + (' class="nv-g"/>' if FRAME is None else f' opacity="{tw_opacity(0, .1, .7):.2f}"/>'))
    out.append(star)
    # esferas
    balls = [(-1, 2, "#E5534B"), (1.5, 3, "#6CB6FF"), (-2.5, 5, "#E8C170"), (2, 6, "#E5534B"),
             (-3.5, 7, "#6CB6FF"), (0, 4.6, "#D97757"), (3.5, 7.4, "#E8C170")]
    for k, (cx, cy, col) in enumerate(balls):
        delay = k * 0.35
        attr = (f' class="nv-b" style="animation-delay:-{delay:.2f}s"' if FRAME is None
                else f' opacity="{tw_opacity(-delay):.2f}"')
        out.append(f'<rect x="{x + cx * u - 2:.0f}" y="{top + cy * u - 2:.0f}" width="4" height="4" fill="{col}"{attr}/>')
    # nieve sobre las ramas
    for i in (0, 3, 6):
        w = rows[i]
        out.append(f'<rect x="{x - w * u / 2:.0f}" y="{top + i * u - 1}" width="{w * u / 2:.0f}" height="2" fill="{CAP}"/>')
    return "".join(out)


def gift(x, y):
    w, h = 34, 24
    return (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="#B8322A"/>'
            f'<rect x="{x}" y="{y - h}" width="{w}" height="6" fill="#E5534B"/>'
            f'<rect x="{x + w / 2 - 3:.0f}" y="{y - h}" width="6" height="{h}" fill="#E8C170"/>'
            f'<rect x="{x + w / 2 - 11:.0f}" y="{y - h - 7}" width="8" height="7" fill="#E8C170"/>'
            f'<rect x="{x + w / 2 + 3:.0f}" y="{y - h - 7}" width="8" height="7" fill="#E8C170"/>'
            f'<rect x="{x}" y="{y - h - 2}" width="{w}" height="2" fill="{CAP}"/>')


# ---------- edición de archivos ----------
OLD_GARLAND = re.compile(
    r'<path d="M([\d.]+) ([\d.]+) Q[^"]*" fill="none" stroke="#4A4540" stroke-width="1\.2"/>'
    r'(?:<rect [^>]*/><ellipse [^>]*>(?:<animate [^>]*/>)*</ellipse>)+')
NV_BLOCK = re.compile(r'<g id="nv-([a-z]+)" data-p="([^"]*)">.*?</g><!--/nv-->', re.S)
OLD_CAP = re.compile(r'<rect x="18" y="4" width="\d+" height="5" rx="2.5" fill="#F4F3EE"/>\n'
                     r'(?:<ellipse cx="[\d.]+" cy="7" rx="[\d.]+" ry="[\d.]+" fill="#F4F3EE"/>\n)+')
OLD_SNOW = re.compile(r'(<g clip-path="url\(#box\)">).*?(</g>)', re.S)
SECTION_BOX = 'stroke="#2E2A27" stroke-width="1.2"/>\n'


def block(kind, params):
    """Bloque decorado; guarda sus parámetros para poder regenerarlo."""
    return f'<g id="nv-{kind}" data-p="{",".join(str(v) for v in params)}">{build(kind, params)}</g><!--/nv-->'


def build(kind, p):
    p = [str(v) for v in p]
    rng = random.Random(f"{kind}:{','.join(p)}")
    if kind == "garland":
        x0, x1, y, off = p
        return garland(float(x0), float(x1), float(y), offset=int(off))
    if kind == "cap":
        x0, x1, y, n, depth, small = p
        bump, ice = ((1, 2.5), (3, 6)) if int(small) else ((1.5, 4.5), (5, 10))
        return snowcap(float(x0), float(x1), float(y), rng, int(n), float(depth), bump, ice)
    if kind == "snow":
        x0, x1, top, h = (float(v) for v in p)
        return snow(rng, x0, x1, top, h) + drift(x0 - 2, x1 + 2, top + h - 4, rng)
    if kind == "deco":
        tx, gx, base = (float(v) for v in p)
        return tree(tx, base) + gift(gx, base)
    raise ValueError(kind)


def add_css(s):
    s = re.sub(r"@keyframes nv-fall.*?(?=</style>)", "", s, flags=re.S)
    return s.replace("</style>", CSS + "</style>", 1)


def process(name, s):
    width = float(re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).group(1))
    seed = sum(map(ord, name))

    # 1) bloques ya decorados: regenerar con sus parámetros
    s = NV_BLOCK.sub(lambda m: block(m.group(1), m.group(2).split(",")), s)

    # 2) guirnaldas viejas -> nuevas
    def repl_garland(m):
        x0, y = m.group(1), m.group(2)
        nums = re.findall(r"([\d.]+) [\d.]+", re.search(r'd="([^"]*)"', m.group(0)).group(1))
        return block("garland", [x0, nums[-1], y, seed % 5])
    s = OLD_GARLAND.sub(repl_garland, s)

    # 3) nieve plana de las tarjetas -> nieve con carámbanos
    s = OLD_CAP.sub(lambda m: block("cap", [14, int(width) - 14, 6, 4, 4, 0]) + "\n", s)

    # 4) títulos de sección: nieve sobre el borde
    if name.startswith("section-") and 'id="nv-cap"' not in s:
        s = s.replace(SECTION_BOX, SECTION_BOX + block("cap", [16, int(width) - 16, 6, 5, 3, 1]) + "\n", 1)

    # 5) banner: nieve en capas, suelo nevado, pino y regalo
    if name == "banner.svg" and 'id="nv-snow"' not in s:
        s = OLD_SNOW.sub(lambda m: m.group(1) + block("snow", [14, int(width) - 14, 20, 250]) + m.group(2), s, 1)
        s = s.replace('<text x="215" y="218"', block("deco", [345, 84, 194]) + '\n<text x="215" y="218"', 1)

    if "nv-" in s and FRAME is None:
        s = add_css(s)
    return s


def main():
    global FRAME
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--frame", type=float, help="imprime un fotograma fijo en vez de escribir los archivos")
    a = p.parse_args()
    FRAME = a.frame
    for f in a.files:
        name = f.replace("\\", "/").split("/")[-1]
        with open(f, encoding="utf-8") as fh:
            s = fh.read()
        new = process(name, s)
        if FRAME is not None:
            sys.stdout.write(new)
            continue
        if new != s:
            with open(f, "w", encoding="utf-8") as fh:
                fh.write(new)
            print("decorado:", f)


if __name__ == "__main__":
    main()
