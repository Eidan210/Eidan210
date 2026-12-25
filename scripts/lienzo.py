"""Piezas comunes del README: letras de terminal en trazos, animaciones y el robot.

GitHub no ejecuta JavaScript en un README: todo el movimiento va dentro de cada SVG. Las letras son trazos
(letras.json, de JetBrains Mono) para que se vean igual en cualquier equipo. Solo biblioteca estándar.
"""
import json
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
LETRAS = json.load(open(os.path.join(AQUI, "letras.json"), encoding="utf-8"))
ARCILLA, ARCILLA2 = "#D97757", "#E8956F"
SUAVE, REBOTE, FRENA = ".45 0 .2 1", "rebote", ".1 .8 .2 1"  # en SMIL las curvas no pueden salirse de 0 a 1


def n(v, d=1):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".") if d else str(round(v))
    return "0" if s in ("-0", "") else s


def mezcla(a, b, t):
    p = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(p(a), p(b)))


# ---------- letras ----------
def ancho(s, t, cara="titulo", aire=None):
    f = LETRAS[cara]
    aire = AIRE[cara] if aire is None else aire
    return sum(f["g"][c][0] + f["k"].get(s[i:i + 2], 0) + aire for i, c in enumerate(s)) * t / 1000


AIRE = {"titulo": 0, "medio": 0, "texto": 0}


def trazo(s, x, y, t, cara="titulo", ancla="i", aire=None):
    """El atributo d de un texto: cada letra es un contorno ya puesto en su sitio."""
    f = LETRAS[cara]
    aire = AIRE[cara] if aire is None else aire
    w = ancho(s, t, cara, aire)
    x -= {"i": 0, "m": w / 2, "f": w}[ancla]
    k, out = t / 1000, []
    for i, c in enumerate(s):
        av, d = f["g"][c]
        if d:
            out.append(_mueve(d, x, y, k, 2 if t < 40 else 1))
        x += (av + f["k"].get(s[i:i + 2], 0) + aire) * k
    return "".join(out)


_ORD = {"M": "xy", "L": "xy", "H": "x", "V": "y", "Q": "xyxy", "C": "xyxyxy", "Z": ""}


def _mueve(d, dx, dy, k, dec):
    out, i, num, cmd = [], 0, "", None
    toks, cur = [], ""
    for ch in d:
        if ch.isalpha():
            if cur:
                toks.append(cur)
            toks.append(ch); cur = ""
        elif ch in " ,":
            if cur:
                toks.append(cur)
            cur = ""
        elif ch == "-" and cur:
            toks.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        toks.append(cur)
    px = py = 0.0
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]; i += 1
            if cmd == "Z":
                out.append("z"); px, py = ix, iy
                continue
        eje = _ORD[cmd]
        v = [round((dx if e == "x" else dy) + float(toks[i + j]) * k, dec) for j, e in enumerate(eje)]
        i += len(eje)
        if cmd == "M":
            out.append(f"M{n(v[0], dec)} {n(v[1], dec)}"); px, py = v; ix, iy = v; cmd = "L"
            continue
        r = [q - (px if e == "x" else py) for q, e in zip(v, eje)]
        s = cmd.lower()
        for j, q in enumerate(r):
            q = n(q, dec)
            s += q if j == 0 or q[0] == "-" else " " + q
        out.append(s)
        if cmd == "H": px = v[0]
        elif cmd == "V": py = v[0]
        else: px, py = v[-2:]
    return "".join(out)


def txt(s, x, y, t, color="#F4F3EE", cara="titulo", ancla="i", extra="", aire=None, dentro=""):
    d = trazo(s, x, y, t, cara, ancla, aire)
    return f'<path fill="{color}" d="{d}"{extra}>{dentro}</path>' if dentro else f'<path fill="{color}" d="{d}"{extra}/>'


def parte(s, t, cara, w):
    """Reparte un texto en renglones que caben en w."""
    ls, a = [], ""
    for p in s.split():
        if a and ancho(a + " " + p, t, cara) > w:
            ls.append(a); a = p
        else:
            a = (a + " " + p).strip()
    return ls + [a]


def parrafo(s, x, y, t, w, color, cara="texto", alto=1.35, ancla="i"):
    ls = parte(s, t, cara, w)
    return "".join(txt(l, x, y + i * t * alto, t, color, cara, ancla) for i, l in enumerate(ls)), len(ls)


# ---------- animación ----------
def _bota(pts):
    """Un rebote son dos tramos: se pasa un poco y vuelve."""
    out = [pts[0]]
    for (t0, a), (t1, b) in zip(pts, pts[1:]):
        if a != b:
            pasa = tuple(y + (y - x) * .1 for x, y in zip(a, b)) if isinstance(b, tuple) else b + (b - a) * .1
            out.append((t0 + (t1 - t0) * .58, pasa))
        out.append((t1, b))
    return out


def _tiempos(dur, pts):
    pts = sorted(pts, key=lambda p: p[0])
    if pts[0][0] > 0: pts = [(0, pts[0][1])] + pts
    if pts[-1][0] < dur: pts = pts + [(dur, pts[-1][1])]
    return ";".join(n(p[0] / dur, 4) for p in pts), pts


def _val(v):
    return " ".join(n(q, 3) for q in v) if isinstance(v, (tuple, list)) else (v if isinstance(v, str) else n(v, 3))


def _modo(pts, ease):
    if isinstance(ease, list):  # una curva por tramo
        assert len(ease) == len(pts) - 1, (len(ease), len(pts))
        return f' calcMode="spline" keySplines="{";".join(ease)}"'
    if ease == "paso": return ' calcMode="discrete"'
    if ease == "lin": return ""
    return f' calcMode="spline" keySplines="{";".join([ease] * (len(pts) - 1))}"'


def _cola(dur, inicio): return f' dur="{n(dur, 2)}s"' + (f' begin="{n(inicio, 2)}s"' if inicio else "") + ' repeatCount="indefinite"'


def anim(attr, dur, pts, ease=SUAVE, inicio=0):
    if ease == REBOTE: pts, ease = _bota(pts), SUAVE
    kt, pts = _tiempos(dur, pts)
    return f'<animate attributeName="{attr}" values="{";".join(_val(p[1]) for p in pts)}" keyTimes="{kt}"{_modo(pts, ease)}{_cola(dur, inicio)}/>'


def mueve(tipo, dur, pts, ease=SUAVE, inicio=0, suma=False):
    if ease == REBOTE: pts, ease = _bota(pts), SUAVE
    kt, pts = _tiempos(dur, pts)
    return (f'<animateTransform attributeName="transform" type="{tipo}" values="{";".join(_val(p[1]) for p in pts)}" keyTimes="{kt}"'
            f'{_modo(pts, ease)}{" additive=" + chr(34) + "sum" + chr(34) if suma else ""}{_cola(dur, inicio)}/>')


def una(tipo, dur, pts, ease=SUAVE):
    """Una sola vez, al abrir la página: así entra la portada."""
    if ease == REBOTE: pts, ease = _bota(pts), SUAVE
    kt, pts = _tiempos(dur, pts)
    cab = '<animate attributeName="opacity"' if tipo == "opacity" else f'<animateTransform attributeName="transform" type="{tipo}"'
    return f'{cab} values="{";".join(_val(p[1]) for p in pts)}" keyTimes="{kt}"{_modo(pts, ease)} dur="{n(dur, 2)}s" fill="freeze"/>'


def g(cont, *an, t="", o=None, extra=""):
    return f'<g{f" transform={chr(34)}{t}{chr(34)}" if t else ""}{f" opacity={chr(34)}{n(o, 3)}{chr(34)}" if o is not None else ""}{extra}>{"".join(an)}{cont}</g>'


def ventana(dur, a, b, sube=.35, baja=.3):
    """Opacidad: visible solo entre a y b."""
    p = [(0, 0)] if a > 0 else [(0, 1)]
    if a > 0: p += [(a, 0), (a + sube, 1)]
    if b < dur: p += [(b - baja, 1), (b, 0)]
    return anim("opacity", dur, p, "lin")


def rect(x, y, w, h, c, r=0, extra=""):
    return f'<rect x="{n(x, 2)}" y="{n(y, 2)}" width="{n(w, 2)}" height="{n(h, 2)}"{f" rx={chr(34)}{n(r)}{chr(34)}" if r else ""} fill="{c}"{extra}/>'


def celdas(lista, c, extra=""):
    """Muchos rectángulos (x, y, w, h) del mismo color en un solo trazo."""
    return f'<path fill="{c}"{extra} d="' + "".join(f"M{n(x, 2)} {n(y, 2)}h{n(w, 2)}v{n(h, 2)}h{n(-w, 2)}z" for x, y, w, h in lista) + '"/>'


class Escena:
    """Un SVG. Con radio lleva esquinas redondeadas; sin radio (None) no tiene fondo ni marco: se dibuja sobre la página de GitHub."""

    def __init__(s, w, h, titulo, radio=None):
        s.w, s.h, s.titulo, s.radio, s.defs, s.cont, s._id = w, h, titulo, radio, [], [], 0

    def id(s):
        s._id += 1
        return f"i{s._id}"

    def lineal(s, x1, y1, x2, y2, paradas, dentro="", unidades=True):
        i = s.id()
        s.defs.append(f'<linearGradient id="{i}"{" gradientUnits=" + chr(34) + "userSpaceOnUse" + chr(34) if unidades else ""} x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}">{dentro}{_paradas(paradas)}</linearGradient>')
        return f"url(#{i})"

    def radial(s, cx, cy, r, paradas, trans="", dentro=""):
        i = s.id()
        s.defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"{f" gradientTransform={chr(34)}{trans}{chr(34)}" if trans else ""}>{dentro}{_paradas(paradas)}</radialGradient>')
        return f"url(#{i})"

    def recorte(s, forma):
        i = s.id()
        s.defs.append(f'<clipPath id="{i}">{forma}</clipPath>')
        return f' clip-path="url(#{i})"'

    def funde(s, lados=0, arriba=0, abajo=0):
        """Máscara que disuelve los bordes en la página."""
        i, a = s.id(), []
        if lados: a.append(s.lineal(0, 0, s.w, 0, [(0, "#fff", 0), (lados / s.w, "#fff"), (1 - lados / s.w, "#fff"), (1, "#fff", 0)]))
        if arriba or abajo: a.append(s.lineal(0, 0, 0, s.h, [(0, "#fff", 0 if arriba else 1), (arriba / s.h, "#fff"), (1 - abajo / s.h, "#fff"), (1, "#fff", 0 if abajo else 1)]))
        c = f'<rect width="{s.w}" height="{s.h}" fill="{a[0]}"/>'
        if len(a) == 2:
            j = s.id(); s.defs.append(f'<mask id="{j}" maskUnits="userSpaceOnUse" x="0" y="0" width="{s.w}" height="{s.h}"><rect width="{s.w}" height="{s.h}" fill="{a[1]}"/></mask>')
            c = f'<g mask="url(#{j})">{c}</g>'
        s.defs.append(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="{s.w}" height="{s.h}">{c}</mask>')
        return f' mask="url(#{i})"'

    def __iadd__(s, x):
        s.cont.append(x)
        return s

    def __str__(s):
        c = f'<clipPath id="m"><rect width="{s.w}" height="{s.h}" rx="{s.radio}"/></clipPath>' if s.radio else ""
        cont = "".join(s.cont)
        if s.radio: cont = f'<g clip-path="url(#m)">{cont}</g>'
        t = s.titulo.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{t}">'
                f'<title>{t}</title><defs>{c}{"".join(s.defs)}</defs>{cont}</svg>\n')


def _paradas(ps):
    out = ""
    for p in ps:
        out += f'<stop offset="{n(p[0], 3)}" stop-color="{p[1]}"' + (f' stop-opacity="{n(p[2], 3)}"' if len(p) > 2 else "") + "/>"
    return out



# ---------- el robot del README ----------
# Medidas del robot original, en celdas: el cuerpo va de -6 a 6 y de -7.45 a -1.45; el origen está entre las patas.
NEGRO, ORO, CREMA, METAL = "#4A4540", "#e9b949", "#f6efe2", "#d9dce2"
# Los accesorios se dibujan para un cuerpo que empieza en -10; robot() los baja a su sitio.
ROPA = {
    "santa": lambda c: [(CREMA, [(-6.4, -11, 12.8, 1.6)]), ("#c8322b", [(-5, -12.4, 10, 1.4), (-3.6, -13.8, 8.2, 1.4), (-1.6, -15.2, 7, 1.4), (1.4, -16.2, 5, 1)]), ("#a3241f", [(-5, -11.4, 10, .4)]), (CREMA, [(5.6, -16.6, 2.2, 2.2)])],
    "gorra": lambda c: [(c, [(-5, -12.6, 10, 2.6), (-3.6, -13.6, 7.2, 1), (2, -10.8, 6.6, .9)]), (CREMA, [(-.6, -14.3, 1.2, .8)])],
    "mochila": lambda c: [(c, [(-8, -8.4, 2, 5.4)]), ("#7a4a2c", [(-4.8, -5.4, 1, 3.4), (3.8, -5.4, 1, 3.4)])],
    "gafas": lambda c: [(c, [(-4.7, -9, 3.6, .5), (-4.7, -6.4, 3.6, .5), (-4.7, -9, .5, 3.1), (-1.6, -9, .5, 3.1), (1.1, -9, 3.6, .5), (1.1, -6.4, 3.6, .5), (1.1, -9, .5, 3.1), (4.2, -9, .5, 3.1), (-1.1, -8.2, 2.2, .5)])],
    "corbata": lambda c: [(c, [(-.8, -4.6, 1.6, .8), (-.55, -3.8, 1.1, 1.8)])],
    "boina": lambda c: [(c, [(-5.4, -11.2, 11.6, 1.4), (-4, -12.2, 9.6, 1), (.6, -13, 1, .8)])],
    "bufanda": lambda c: [(c, [(-6.3, -4.8, 12.6, 1.6), (2.6, -3.2, 1.8, 2.4)]), (CREMA, [(2.6, -1.4, 1.8, .5)])],
    "lana": lambda c: [(c, [(-4.6, -13.2, 9.2, 2.6), (-3.2, -14.2, 6.4, 1)]), (CREMA, [(-5.4, -11, 10.8, 1.5), (-1.1, -15.8, 2.2, 1.8)])],
    "casco": lambda c: [(c, [(-6, -10.8, 12, .9), (-5, -12.6, 10, 1.8), (-3.6, -13.6, 7.2, 1)]), (mezcla(c if c[0] == "#" else ORO, "#ffffff", .4), [(-.6, -14, 1.2, 3.2)])],
    "audifonos": lambda c: [(NEGRO, [(-6.4, -11.4, 12.8, .9), (-6.8, -11, .9, 3), (5.9, -11, .9, 3)]), (c, [(-7.6, -8.8, 1.9, 3.2), (5.7, -8.8, 1.9, 3.2)])],
    "cuello": lambda c: [("#17161a", [(-6, -5.4, 12, 3.4), (-8, -5, 2, 1.6), (6, -5, 2, 1.6)]), ("#2c2a31", [(-6, -5.8, 12, .8)]), ("#4a6b96", [(-6, -2.6, 12, .6)])],
    "redondas": lambda c: [(METAL, [(-1.1, -7.9, 2.2, .35)])],
    "birrete": lambda c: [(NEGRO, [(-4, -11.4, 8, 1.4), (-7, -12.4, 14, 1)]), (c, [(5.4, -11.6, .7, 2.8)])],
    "chef": lambda c: [(CREMA, [(-4, -12, 8, 2), (-5, -14.6, 10, 2.8), (-3.4, -15.4, 6.8, .9)]), (c, [(-4, -10.8, 8, .8)])],
    "helice": lambda c: [(c, [(-4, -12, 8, 2)]), (ORO, [(-4.6, -13.4, 9.2, .7)]), (NEGRO, [(-.35, -13, .7, 1)])],
    "chistera": lambda c: [(NEGRO, [(-6.4, -10.9, 12.8, .9), (-4, -15.6, 8, 4.8)]), (c, [(-4, -12.2, 8, 1.2)])],
    "antenas": lambda c: [(NEGRO, [(-3.4, -13, .6, 3), (2.8, -13, .6, 3)]), (c, [(-4, -14.4, 1.8, 1.6), (2.2, -14.4, 1.8, 1.6)])],
    "vaquero": lambda c: [(c, [(-8.4, -11.2, 16.8, 1.1), (-3.8, -14.2, 7.6, 3)]), (NEGRO, [(-3.8, -12, 7.6, .8)])],
    "mago": lambda c: [(c, [(-6.4, -11, 12.8, 1), (-4, -13, 8, 2), (-2.6, -15, 5.2, 2), (-1.2, -17, 2.8, 2)]), (ORO, [(-4, -11.6, 8, .7), (0, -18, 1.6, 1.2)])],
}
BAJA = 2.55
GORRO = lambda borla: [("#B8322A", [(-3.64, -9.27, 7.27, .91), (-2.55, -10.18, 5.09, .91), (-1.45, -10.9, 3.45, .73), (1.27, -11.45, 2, .73)]), (borla or "#F4F3EE", [(-4.55, -8.36, 9.1, .91), (2.9, -12, 1.09, 1.09)])]


def robot(x, y, u, ropa=(), paso=0, brazos="", fase=0, parpadeo=4.5, contorno=False):
    """u = tamaño de la celda. paso = segundos por zancada (0, quieto). brazos: '', 'arriba' o 'saluda'."""
    s = ""
    for k, px in enumerate(((-5.1, 2), (-3.1, 4))):
        m = mueve("translate", paso, [(0, (0, 0)), (paso * .25, (0, -.75) if k else (0, 0)), (paso * .5, (0, 0)), (paso * .75, (0, 0) if k else (0, -.75)), (paso, (0, 0))], "lin", fase) if paso else ""
        s += g(celdas([(q, -1.5, 1.09, 1.5) for q in px], ARCILLA), m)
    izq, der = celdas([(-7.27, -5.1, 1.4, 2)], ARCILLA), celdas([(5.87, -5.1, 1.4, 2)], ARCILLA)
    if brazos == "arriba":
        izq, der = g(izq, mueve("translate", .7, [(0, (0, -2)), (.35, (0, -3)), (.7, (0, -2))], SUAVE, fase)), g(der, mueve("translate", .7, [(0, (0, -3)), (.35, (0, -2)), (.7, (0, -3))], SUAVE, fase))
    if brazos == "saluda":
        der = g(der, mueve("translate", 3.4, [(0, (0, 0)), (.3, (0, -3.2)), (.6, (0, -2)), (.9, (0, -3.2)), (1.2, (0, -2)), (1.5, (0, -3.2)), (1.9, (0, 0)), (3.4, (0, 0))], SUAVE, fase))
    s += izq + der + rect(-6, -7.45, 12, 6, ARCILLA)
    p = parpadeo
    s += "".join(f'<rect x="{ox}" y="-5.82" width="1.09" height="1.64" fill="#141413">' + anim("height", p, [(0, 1.64), (p * .92, 1.64), (p * .95, .18), (p * .98, 1.64), (p, 1.64)], "lin", fase) + anim("y", p, [(0, -5.82), (p * .92, -5.82), (p * .95, -5.09), (p * .98, -5.82), (p, -5.82)], "lin", fase) + "</rect>" for ox in (-3.64, 2.55))
    for nombre, color in ropa:
        s += "".join(celdas(cs, c) for c, cs in GORRO(color)) if nombre == "santa" else g("".join(celdas(cs, c) for c, cs in ROPA[nombre](color)), t=f"translate(0 {BAJA - 1.3 if nombre in ('bufanda', 'corbata') else BAJA})")
    return g(s, t=f"translate({n(x, 2)} {n(y, 2)}) scale({n(u, 3)})")


def azar(semilla):
    s = [semilla]
    def r():
        s[0] = s[0] * 16807 % 2147483647
        return (s[0] - 1) / 2147483646
    return r
