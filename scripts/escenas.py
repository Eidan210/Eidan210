#!/usr/bin/env python3
"""Dibuja las escenas del README: la misma terminal, el mismo robot y la misma nieve, ahora en movimiento.

  python scripts/escenas.py                 # escribe assets/ (oscuro) y assets/light/ (claro), con su versión -movil
  python scripts/escenas.py --sin-navidad   # sin nieve, guirnaldas ni gorro

El calendario de contribuciones lo dibuja scripts/ritmo.py con los datos de cada día.
"""
import argparse
import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import navidad as nv  # noqa: E402
from lienzo import *  # noqa: E402,F403
from theme import to_light  # noqa: E402

ICONOS = json.load(open(os.path.join(AQUI, "iconos.json"), encoding="utf-8"))
OSCURO = dict(fondo="#141413", panel="#1C1B1A", linea="#2E2A27", texto="#F4F3EE", claro="#E5E2DC", suave="#A8A29E", tenue="#8A847D", acento="#D97757", verde="#57AB5A", rojo="#E5534B", oro="#E8C170", azul="#6CB6FF", papel="#F4F3EE", hueco="#262422")
CLARO_ = dict(fondo="#F6F8FA", panel="#FFFFFF", linea="#D0D7DE", texto="#1F2328", claro="#24292F", suave="#57606A", tenue="#6E7781", acento="#BC5A35", verde="#2F8F46", rojo="#CF3F37", oro="#B7791F", azul="#1F6FC9", papel="#FFFFFF", hueco="#E6EAEF")
NAVIDAD = True


class Lamina(Escena):
    def __init__(s, w, h, titulo, noche):
        super().__init__(w, h, titulo)
        s.noche, s.c = noche, dict(OSCURO if noche else CLARO_)

    def deco(s, svg):
        """La decoración sale de scripts/navidad.py; en modo claro pasa por theme.py como siempre."""
        if NAVIDAD: s += svg if s.noche else to_light(svg)

    def __str__(s):
        t = super().__str__()
        return t.replace("<defs>", f"<style>{nv.CSS}</style><defs>", 1) if "nv-" in t else t


# ---------- piezas de la terminal ----------
def flecha(x, y, t, c):
    """El signo ❯ del prompt."""
    return f'<path d="M{n(x)} {n(y - t * .68)}l{n(t * .3)} {n(t * .34)}l{n(-t * .3)} {n(t * .34)}" fill="none" stroke="{c}" stroke-width="{n(t * .17, 2)}" stroke-linecap="round" stroke-linejoin="round"/>'


def chispa(x, y, r, c):
    """El asterisco ✻ de las tarjetas."""
    return f'<path d="' + "".join(f"M{n(x + r * .25 * math.cos(a), 2)} {n(y + r * .25 * math.sin(a), 2)}L{n(x + r * math.cos(a), 2)} {n(y + r * math.sin(a), 2)}" for a in (math.radians(90 + 60 * i) for i in range(6))) + f'" stroke="{c}" stroke-width="{n(r * .3, 2)}" stroke-linecap="round"/>'


def icono(nombre, x, y, z, c): return f'<path fill="{c}" transform="translate({n(x, 2)} {n(y, 2)}) scale({n(z / 24, 4)})" d="{ICONOS[nombre]}"/>'


def punto(x, y, r, c, late=0):
    a = f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{c}" opacity=".5">{anim("r", late, [(0, r), (late, r * 3)])}{anim("opacity", late, [(0, .5), (late, 0)])}</circle>' if late else ""
    return a + f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{c}"/>'


def marco(e, x, y, w, h, titulo="", sub="", t=14, relleno=None, borde=None, r=10, signo=False):
    """Ventana con el título montado sobre el borde, como en Claude Code."""
    c = e.c; borde = borde or ARCILLA
    if not titulo: return rect(x, y, w, h, relleno or c["fondo"], r, f' stroke="{borde}" stroke-width="1.4"')
    z = 18 if signo else 0; a = z + ancho(titulo, t, "medio") + 22 + (ancho("  " + sub, t * .93, "texto") if sub else 0)
    s = rect(x, y, w, h, relleno or c["fondo"], r)
    s += f'<path d="M{n(x + 16)} {n(y)}H{n(x + r)}a{r} {r} 0 0 0 {-r} {r}V{n(y + h - r)}a{r} {r} 0 0 0 {r} {r}H{n(x + w - r)}a{r} {r} 0 0 0 {r} {-r}V{n(y + r)}a{r} {r} 0 0 0 {-r} {-r}H{n(x + 16 + a)}" fill="none" stroke="{borde}" stroke-width="1.4"/>'
    s += txt(titulo, x + 27 + z, y + t * .36, t, c["acento"], "medio") + (chispa(x + 31, y, 5.6, c["acento"]) if signo else "")
    return s + (txt(sub, x + 27 + z + ancho(titulo + "  ", t, "medio"), y + t * .36, t * .93, c["tenue"], "texto") if sub else "")


def tecla(e, s, x, y, t, D, ini, color, cara="texto", fin=None, vel=.05, cursor=True):
    """Texto que se escribe solo, letra por letra."""
    w = ancho(s, t, cara); q = len(s); fin = fin or D
    pasos = [(0, 0), (ini, 0)] + [(ini + vel * (i + 1), w * (i + 1) / q + 1) for i in range(q)] + ([(fin, 0)] if fin < D else [])
    cl = e.recorte(f'<rect x="{n(x)}" y="{n(y - t)}" width="{n(w + 1)}" height="{n(t * 1.4)}">{anim("width", D, pasos, "paso")}</rect>')
    out = f"<g{cl}>{txt(s, x, y, t, color, cara)}</g>"
    if cursor:
        b = ini + vel * q + .35
        out += g(g(rect(x + 1, y - t * .82, t * .56, t * 1.02, ARCILLA), mueve("translate", D, [(0, (0, 0)), (ini, (0, 0))] + [(ini + vel * (i + 1), (w * (i + 1) / q, 0)) for i in range(q)], "paso")), anim("opacity", D, [(0, 0), (max(.01, ini - .3), 1), (b, 0)], "paso"), o=0)
    return out


def cae(e, cont, D, ini, fin, dy=10):
    """Aparece subiendo un poco y se va al final del ciclo."""
    return g(g(cont, mueve("translate", D, [(0, (0, dy)), (ini, (0, dy)), (ini + .35, (0, 0)), (D, (0, 0))], FRENA)), ventana(D, ini, fin, .25, .3), o=0)


def tapa(e, x0, x1, y, k=0, fina=False):
    """Nieve sobre un borde, con carámbanos."""
    import random
    e.deco(nv.snowcap(x0, x1, y, random.Random(f"{e.titulo}{k}"), 5 if fina else 4, 3 if fina else 4, (1, 2.8) if fina else (1.5, 4.5), (3, 7) if fina else (5, 11)))


def gorro(e): return [("santa", None if e.noche else "#D3DAE2")] if NAVIDAD else []


# ---------- portada ----------
def portada(noche, movil):
    w, h = (400, 752) if movil else (846, 436)
    e = Lamina(w, h, "¡Hola! Soy Eidan Cuadros, Junior Software Developer: backend, automatización e IA. Disponible para mi primer rol junior.", noche)
    c = e.c; D = 15
    x, y, a, b = 4, 22, w - 8, h - 30
    e += marco(e, x, y, a, b, "Claude Code", "· eidan v2.2", 14, signo=True)
    clip = e.recorte(rect(x + 1, y + 1, a - 2, b - 2, "#000", 9))
    import random
    if NAVIDAD:
        cop = nv.snow(random.Random("portada"), x + 8, x + a - 8, y, b, (14, 12, 8) if movil else (26, 20, 11))
        e += f"<g{clip}>{cop if noche else to_light(cop)}</g>"
    # el robot en la nieve
    cx, piso, u = (200, 372, 11.5) if movil else (212, h - 34, 12.4)
    izq = 0; der = 400 if movil else 424
    if movil: e += txt("¡Hola! Soy", 200, 74, 19, c["claro"], "texto", "m") + txt("Eidan Cuadros", 200, 112, 35, c["texto"], ancla="m") + txt("Junior Software Developer", 200, 140, 15, c["claro"], "medio", "m") + txt("Backend · Automatización · IA", 200, 163, 14, c["acento"], "texto", "m")
    else: e += txt("¡Hola! Soy", cx, 78, 19, c["claro"], "texto", "m") + txt("Eidan Cuadros", cx, 118, 38, c["texto"], ancla="m") + txt("Junior Software Developer", cx, 146, 15.5, c["claro"], "medio", "m") + txt("Backend · Automatización · IA", cx, 169, 14, c["acento"], "texto", "m")
    # suelo nevado
    r = azar(5); d = f"M{x + 1} {h}V{piso + 2}"; px = x + 1; tope = der if not movil else x + a - 1
    while px < tope:
        q = min(px + 34 + r() * 50, tope); d += f"Q{n((px + q) / 2)} {n(piso - 5 - r() * 5)} {n(q)} {n(piso + 1)}"; px = q
    nieve_ = "#F1F5F9" if noche else "#DCE6F0"
    if movil: e += f'<path d="{d.replace("M" + str(x + 1) + " " + str(h), "M" + str(x + 1) + " " + str(piso + 14))}V{piso + 14}Q300 {piso + 24} 200 {piso + 18}T{x + 1} {piso + 15}z" fill="{nieve_}"/>'
    # árbol con luces: se enciende cuando le llega la estrella
    tx, k = (330, 1.5) if movil else (366, 1.62)
    est = 4.7
    if NAVIDAD:
        ar = nv.tree(0, 0); e += f'<g transform="translate({tx} {piso + 4}) scale({k})">{ar if noche else to_light(ar)}</g>'
        halo = e.radial(tx, piso - 60 * k * .8, 74, [(0, "#E8C170", .55), (.5, "#E8C170", .16), (1, "#E8C170", 0)])
        e += g(f'<circle cx="{tx}" cy="{n(piso - 48 * k)}" r="74" fill="{halo}"/>', anim("opacity", D, [(0, .15), (est + .75, .15), (est + 1, 1), (est + 1.4, .5), (est + 1.8, 1), (est + 4, .7), (D - .4, .15), (D, .15)], "lin"), o=.15)
        # regalo: la tapa salta cuando el robot cae encima
        gx = 62 if movil else 70; z = 1.55
        q = lambda x0, y0, a0, b0, col: rect(gx + x0 * z, piso + 4 - y0 * z, a0 * z, b0 * z, col)
        e += q(0, 24, 34, 24, "#B8322A") + q(14, 24, 6, 24, "#E8C170")
        lid = q(-1, 27, 36, 7, "#E5534B") + q(14, 27, 6, 7, "#E8C170") + q(6, 34, 8, 7, "#E8C170") + q(20, 34, 8, 7, "#E8C170")
        t0 = est - .25
        e += g(lid, mueve("translate", D, [(0, (0, 0)), (t0, (0, 0)), (t0 + .3, (-10, -62)), (t0 + .75, (0, 0)), (t0 + .87, (0, -7)), (t0 + 1, (0, 0)), (D, (0, 0))], "lin"))
        # la estrella vuela del regalo a la punta del árbol
        x0, y0, x1, y1 = gx + 17 * z, piso - 40, tx, piso + 4 - (60 + 9) * k
        pts = [(0, (x0, y0)), (t0, (x0, y0))] + [(t0 + .95 * s_, (x0 + (x1 - x0) * s_, y0 + (y1 - y0) * s_ - 110 * 4 * s_ * (1 - s_) * .5)) for s_ in (i / 10 for i in range(1, 11))] + [(D, (x1, y1))]
        star = f'<path d="M0 -13l3.6 8.6 9 .7-6.8 5.9 2.1 8.8-7.9-4.7-7.9 4.7 2.1-8.8-6.8-5.9 9-.7z" fill="#E8C170"/>'
        e += g(g(g(star, mueve("rotate", D, [(0, 0), (t0, 0), (t0 + .95, 360), (D, 360)], "lin")), mueve("translate", D, pts, "lin")), anim("opacity", D, [(0, 0), (t0, 0), (t0 + .05, 1), (t0 + 1.2, 1), (t0 + 1.7, 0), (D, 0)], "lin"), o=0)
        r = azar(12); ch = [[], [], []]
        for i in range(24):
            an_, dd = r() * 2 * math.pi, 18 + r() * 46; s_ = 3 + r() * 4; ch[i % 3].append((math.cos(an_) * dd, math.sin(an_) * dd, s_, s_))
        for (px_, py_, ti) in ((x0, y0 - 8, t0), (x1, y1, t0 + .95)):
            e += f'<g transform="translate({n(px_)} {n(py_)})">' + g(g("".join(celdas(l, col) for l, col in zip(ch, ("#E8C170", ARCILLA2, "#6CB6FF"))), mueve("scale", D, [(0, .1), (ti, .1), (ti + .7, 1), (D, 1)], FRENA)), anim("opacity", D, [(0, 0), (ti, 0), (ti + .02, 1), (ti + .8, 0), (D, 0)], "lin"), o=0) + "</g>"
    # el robot: saluda, camina, salta al regalo, celebra y vuelve
    lejos = -(cx - (62 if movil else 70) - 27)
    sube = 44
    px = [(0, (0, 0)), (2.3, (0, 0)), (3.7, (lejos * .55, 0)), (est - .25, (lejos, 0)), (6.6, (lejos, 0)), (7.2, (lejos * .45, 0)), (8.4, (0, 0)), (D, (0, 0))]
    lin = "0 0 1 1"; up, dn = "0 .4 .45 1", ".55 0 1 .6"
    py = [(0, (0, 0)), (3.7, (0, 0)), (4.1, (0, -72)), (est - .25, (0, -sube)), (est - .1, (0, -sube + 6)), (est + .1, (0, -sube)), (5.4, (0, -sube)), (5.65, (0, -sube - 26)), (5.9, (0, -sube)), (6.6, (0, -sube)), (6.9, (0, -sube - 24)), (7.2, (0, 0)), (8.9, (0, 0)), (9.15, (0, -24)), (9.4, (0, 0)), (9.65, (0, -24)), (9.9, (0, 0)), (D, (0, 0))]
    ey = [lin, up, dn, lin, lin, lin, up, dn, lin, up, dn, lin, up, dn, up, dn, lin]
    anda = lambda on: anim("opacity", D, [(0, 0 if on else 1), (2.3, 1 if on else 0), (3.7, 0 if on else 1), (7.2, 1 if on else 0), (8.4, 0 if on else 1)], "paso")
    cuerpo = g(robot(0, 0, u, gorro(e), brazos="saluda", parpadeo=4.5), anda(False)) + g(robot(0, 0, u, gorro(e), paso=.42, parpadeo=4.5), anda(True), o=0)
    if not NAVIDAD: py, ey = [(0, (0, 0)), (4, (0, 0)), (4.3, (0, -24)), (4.6, (0, 0)), (D, (0, 0))], [lin, up, dn, lin]; px = [(0, (0, 0)), (D, (0, 0))]
    e += f'<g transform="translate({cx} {piso + 2})">' + g(g(cuerpo, mueve("translate", D, py, ey)), mueve("translate", D, px, "lin")) + "</g>"
    if not movil: e += f'<g{clip}><path d="{d}V{h}z" fill="{nieve_}"/></g>'
    # la terminal
    if movil: X, Y, W_ = 24, 432, 352
    else:
        X, Y, W_ = 452, 74, 374
        e += rect(424, y + 26, 1.2, b - 52, c["linea"])
    fin = D - .45
    t = 15 if movil else 15
    e += flecha(X, Y, t, c["acento"]) + tecla(e, "ls stack/", X + 18, Y, t, D, .5, c["texto"], "medio", fin)
    pr = ["Java", "Spring Boot", "Python", "JavaScript", "PostgreSQL", "n8n"]
    cw = (W_ - 16) / 3
    for i, nom in enumerate(pr):
        xx, yy = X + (i % 3) * (cw + 8), Y + 16 + (i // 3) * 42
        z_ = 11.5 if len(nom) > 9 else 12.5
        ch = rect(xx, yy, cw, 34, c["panel"], 7, f' stroke="{c["linea"]}" stroke-width="1.2"') + icono(nom, xx + 9, yy + 9, 16, c["acento"]) + txt(nom, xx + 31, yy + 21.5, z_, c["texto"], "medio")
        e += cae(e, ch, D, 1.15 + i * .1, fin)
    Y2 = Y + 134
    e += flecha(X, Y2, t, c["acento"]) + tecla(e, "ls proyectos/", X + 18, Y2, t, D, 2.1, c["texto"], "medio", fin)
    for i, (rep, que) in enumerate((("portafolio-junior", "Buddy en 3D"), ("DinamicIsland", "Windows 11"), ("campustech-hub", "nota 98"))):
        yy = Y2 + 27 + i * 24
        e += cae(e, punto(X + 6, yy - 5, 4, (c["rojo"], c["verde"], c["oro"])[i]) + txt(rep, X + 18, yy, 14, c["claro"], "medio") + txt(que, X + W_, yy, 13.5, c["suave"], "texto", "f"), D, 2.9 + i * .16, fin)
    Y3 = Y2 + 27 + 3 * 24 + 21
    e += flecha(X, Y3, t, c["acento"]) + tecla(e, "estado", X + 18, Y3, t, D, 3.8, c["texto"], "medio", fin)
    e += cae(e, punto(X + 7, Y3 + 23, 5, c["verde"], 2) + txt("Disponible para mi primer rol", X + 22, Y3 + 28, 15 if not movil else 15, c["texto"], "medio"), D, 4.4, fin)
    if not movil:
        e += flecha(X, h - 32, 13, c["acento"]) + txt("Todo lo que digo que sé está en código.", X + 15, h - 32, 13, c["suave"], "texto")
        e += g(rect(X + 15 + ancho("Todo lo que digo que sé está en código. ", 13, "texto"), h - 43, 7.5, 13.5, ARCILLA), anim("opacity", 1.1, [(0, 1), (.55, 0)], "paso"))
    if NAVIDAD: e.deco(nv.garland(262 if movil else 280, w - 16, y, 26, 8, 1))
    return e


# ---------- títulos de sección ----------
SECCIONES = [("sobre-mi", "Sobre mí", "quién soy y qué busco"), ("destacado", "Proyecto destacado", "automatización con IA y criterio humano"), ("proyectos", "Más proyectos", "código publicado y demos en vivo"), ("ritmo", "Ritmo de construcción", "mis contribuciones en GitHub"),
             ("stack", "Stack técnico", "con lo que construyo"), ("metodo", "Cómo trabajo", "principios que aplico"), ("contacto", "Contacto", "respuesta en menos de 24 h")]


def seccion(i, noche, movil):
    clave, tit, com = SECCIONES[i]
    w, h = (400, 96) if movil else (846, 100)
    e = Lamina(w, h, f"0{i + 1} · {tit}", noche); c = e.c
    y0, alto = 40, h - 46
    # el robot patrulla la barra: cada título lo encuentra en otro punto del camino
    D = 16; u = 2.5 if movil else 2.7; x0, x1 = (30, w - 34); ini = -D * ((i * 3) % 7) / 7
    pts = [(0, (x0, 0)), (7, (x1, 0)), (8, (x1, 0)), (15, (x0, 0)), (D, (x0, 0))]
    ve = lambda on: anim("opacity", D, [(0, 1 if on else 0), (7, 0 if on else 1), (8, 1 if on else 0), (15, 0 if on else 1)], "paso", ini)
    salto = [(0, (0, 0)), (7.15, (0, 0)), (7.35, (0, -9)), (7.55, (0, 0)), (D, (0, 0))]
    e += f'<g transform="translate(0 {y0 - 2})">' + g(g(g(robot(0, 0, u, gorro(e), paso=.36), ve(True)) + g(robot(0, 0, u, gorro(e), brazos="saluda"), ve(False), o=0), mueve("translate", D, salto, SUAVE, ini)), mueve("translate", D, pts, "lin", ini)) + "</g>"
    e += rect(4, y0, w - 8, alto, c["panel"], 9, f' stroke="{c["linea"]}" stroke-width="1.2"')
    t = (19 if len(tit) < 19 else 17) if movil else 23
    yy = y0 + alto / 2 + t * .36
    e += flecha(22, yy, t, c["acento"]) + txt(f"0{i + 1}", 22 + t * .75, yy, t, c["acento"], "titulo") + txt(tit, 22 + t * .75 + ancho("00 ", t), yy, t, c["texto"], "titulo")
    if not movil: e += txt("# " + com, 22 + t * .75 + ancho("00 " + tit + "  ", t), yy - .5, 13.5, c["tenue"], "texto")
    fin = 22 + t * .75 + ancho("00 " + tit, t) + (0 if movil else 30 + ancho("# " + com, 13.5, "texto"))
    if NAVIDAD and w - 44 - fin > 60: e.deco(nv.garland(fin + 14, w - 44, y0 + 16, 26, 7, i))
    e += g(f'<g transform="translate({w - 26} {y0 + alto / 2})">' + g(chispa(0, 0, 7.5, c["acento"]), mueve("rotate", 12, [(0, 0), (12, 360)], "lin")) + "</g>")
    tapa(e, 12, w - 12, y0, i, True)
    return e


# ---------- botones ----------
NAV = {f"nav-{i + 1}": (f"0{i + 1}", t) for i, t in enumerate(("Sobre mí", "Destacado", "Proyectos", "Ritmo", "Stack", "Cómo trabajo", "Contacto"))}
BOTONES = {"codigo": ("GitHub", "Ver el código", True), "correo": ("Gmail", "Escríbeme", True), "portafolio": ("Chrome", "Mi portafolio", False), "linkedin": ("in", "LinkedIn", False), "cv": ("cv", "Hoja de vida", False), "mym": ("Chrome", "Demo de Mym Designsx", False), "demo-portafolio": ("Chrome", "Demo del portafolio", False)}


def boton(clave, noche):
    if clave in NAV:
        a, b = NAV[clave]; t = 12.6; w1 = 31; w = round(w1 + ancho(b, t, "medio") + 16); h = 34
        e = Lamina(w, h, f"{a} · {b}", noche); c = e.c
        e += rect(.7, .7, w - 1.4, h - 1.4, c["panel"], 8, f' stroke="{c["linea"]}" stroke-width="1.2"') + f'<path d="M8.7 .7H{w1}V{h - .7}H8.7a8 8 0 0 1 -8 -8V8.7a8 8 0 0 1 8 -8z" fill="{ARCILLA}"/>'
        e += txt(a, w1 / 2 + .5, 21.5, t, "#141413", ancla="m") + txt(b, w1 + 8, 21.5, t, c["texto"], "medio")
        return e
    ic, b, lleno = BOTONES[clave]; t = 14.5; w, h = round(ancho(b, t, "medio") + 62), 44
    e = Lamina(w, h, b, noche); c = e.c
    e += rect(.7, .7, w - 1.4, h - 1.4, ARCILLA if lleno else c["panel"], 10, "" if lleno else f' stroke="{c["linea"]}" stroke-width="1.2"')
    tin = "#141413" if lleno else c["texto"]; col = "#141413" if lleno else c["acento"]
    if ic == "in": e += rect(17, 13, 18, 18, col, 3) + txt("in", 26, 27, 13, "#FFFFFF" if not noche else "#141413", "titulo", "m")
    elif ic == "cv": e += f'<path d="M19 12h10l6 6v14H19z" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/><path d="M23 22h8M23 27h6" stroke="{col}" stroke-width="2" stroke-linecap="round"/>'
    else: e += icono(ic, 17, 13, 18, col)
    e += txt(b, 45, 27, t, tin, "medio")
    if lleno:
        br = e.lineal(0, 0, 50, 0, [(0, "#ffffff", 0), (.5, "#ffffff", .45), (1, "#ffffff", 0)]); cl = e.recorte(rect(0, 0, w, h, "#000", 10))
        e += f'<g{cl}><g transform="skewX(-18)">{g(rect(0, 0, 50, h, br), mueve("translate", 5, [(0, (-70, 0)), (2.6, (-70, 0)), (3.7, (w + 40, 0)), (5, (w + 40, 0))], ".4 0 .6 1"))}</g></g>'
    return e


# ---------- sobre mí ----------
def sobre(noche, movil):
    w, h = (400, 756) if movil else (846, 372)
    e = Lamina(w, h, "Qué hago: aplicaciones completas con Java, Python y JavaScript, y automatización con n8n. Cómo aprendo: en Campuslands, donde cada módulo se aprueba entregando software. Qué busco: mi primer rol junior. Nota 98 en el proyecto de Spring Boot, 80 horas certificadas de Python con IA e inglés B2 certificado.", noche); c = e.c
    D = 9
    fichas = [("Qué hago", "Apps completas y automatización con n8n."), ("Cómo aprendo", "Cada módulo se aprueba entregando software."), ("Qué busco", "Mi primer rol junior, para aportar desde ya.")]
    for i, (tit, tx) in enumerate(fichas):
        if movil: x, y, a, b = 4, 14 + i * 160, 392, 144
        else: a = 274; x, y, b = 4 + i * (a + 8), 14, 222
        e += marco(e, x, y, a, b, tit, "", 15)
        gx, gy = (x + 76, y + 78) if movil else (x + a / 2, y + 76)
        e += f'<g transform="translate({n(gx)} {n(gy)})">' + (codigo, modulos, meta)[i](e, D) + "</g>"
        tt = 15 if movil else 15.5
        ls = parte(tx, tt, "texto", a - 158 if movil else a - 32)
        for j, l in enumerate(ls):
            e += txt(l, x + 148, y + 72 - (len(ls) - 2) * 11 + j * 22, tt, c["claro"], "texto") if movil else txt(l, x + a / 2, y + 166 + j * 23, tt, c["claro"], "texto", "m")
    y = 14 + 3 * 160 if movil else 250
    for i, (num, u_, det) in enumerate((("98", "/100", "proyecto de Spring Boot"), ("80", " h", "Python con IA, Eurecat"), ("B2", "", "inglés certificado"))):
        if movil: x, yy, a, b = 4, y + i * 86, 392, 78
        else: a = 274; x, yy, b = 4 + i * (a + 8), y, 114
        e += rect(x, yy, a, b, c["panel"], 10, f' stroke="{c["linea"]}" stroke-width="1.2"')
        cx, cy, R = (x + 44, yy + 39, 25) if movil else (x + 52, yy + 57, 33)
        L = 2 * math.pi * R
        if i == 0:
            e += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{c["hueco"]}" stroke-width="8"/><circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{c["verde"]}" stroke-width="8" stroke-linecap="round" stroke-dasharray="{n(L)}" stroke-dashoffset="{n(L * .02)}" transform="rotate(-90 {cx} {cy})">{anim("stroke-dashoffset", D, [(0, L), (1.6, L * .02), (D - .5, L * .02), (D, L)], FRENA)}</circle>' + f'<path d="M{cx - R * .34} {cy + 1}l{n(R * .24)} {n(R * .26)}l{n(R * .46)} {n(-R * .5)}" fill="none" stroke="{c["verde"]}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        elif i == 1:
            e += f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{c["oro"]}" stroke-width="6"/>' + "".join(f'<g transform="translate({cx} {cy})">' + g(f'<path d="M0 0V{n(-R * q)}" stroke="{col}" stroke-width="{gr}" stroke-linecap="round"/>', mueve("rotate", dd, [(0, 0), (dd, 360)], "lin")) + "</g>" for q, gr, dd, col in ((.42, 5, 12, c["texto"]), (.66, 4, 2.4, c["acento"]))) + f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="{c["texto"]}"/>'
        else:
            s_ = R / 33
            e += f'<g transform="translate({cx} {cy}) scale({n(s_, 2)})"><path d="M-32 -26h64a8 8 0 0 1 8 8v28a8 8 0 0 1 -8 8h-36l-14 14v-14h-14a8 8 0 0 1 -8 -8v-28a8 8 0 0 1 8 -8z" fill="{ARCILLA}"/>' + g(txt("Hi!", 0, 3, 22, "#141413", ancla="m"), anim("opacity", 4, [(0, 1), (2, 0)], "paso")) + g(txt("¡Ey!", 0, 3, 20, "#141413", ancla="m"), anim("opacity", 4, [(0, 0), (2, 1)], "paso"), o=0) + "</g>"
        xx = x + (90 if movil else 104); z = 28 if movil else 34
        e += txt(num, xx, cy + (2 if movil else 2), z, c["texto"]) + txt(u_, xx + ancho(num, z), cy + 2, z * .5, c["suave"], "medio")
        if movil: e += txt(det, xx, cy + 24, 14, c["suave"], "texto")
        else: e += "".join(txt(l, xx, cy + 24 + j * 18, 13.5, c["suave"], "texto") for j, l in enumerate(parte(det, 13.5, "texto", 160)))
    return e


def codigo(e, D):
    """Una ventana donde el código se escribe solo."""
    c = e.c; s = rect(-56, -42, 112, 84, c["panel"], 7, f' stroke="{c["linea"]}" stroke-width="1.4"') + "".join(f'<circle cx="{-46 + i * 9}" cy="-33" r="2.6" fill="{q}"/>' for i, q in enumerate(("#E5534B", "#E8C170", "#57AB5A")))
    ls = [(0, 30, ARCILLA), (34, 40, c["azul"]), (10, 46, c["verde"]), (60, 22, c["oro"]), (10, 30, c["azul"]), (44, 34, ARCILLA), (0, 18, ARCILLA)]
    filas = [0, 0, 1, 1, 2, 2, 3]
    for i, ((x, a, col), f) in enumerate(zip(ls, filas)):
        t0 = .3 + i * .42
        s += f'<rect x="{-46 + x}" y="{-20 + f * 14}" width="{a}" height="6" rx="3" fill="{col}">{anim("width", D, [(0, 0), (t0, 0), (t0 + .4, a), (D - .5, a), (D, 0)], "lin")}</rect>'
    return s


def modulos(e, D):
    """Los cuatro módulos aprobados al 100 %."""
    c = e.c; s = ""
    for i in range(4):
        x, t0 = -58 + i * 30, .5 + i * .7
        s += rect(x, -14, 26, 26, c["hueco"], 6)
        s += f'<g transform="translate({x + 13} -1)">' + g(rect(-13, -13, 26, 26, c["verde"], 6) + '<path d="M-6 .5l4 4.5l8 -9.5" fill="none" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>', mueve("scale", D, [(0, .01), (t0, .01), (t0 + .2, 1.3), (t0 + .36, 1), (D - .5, 1), (D - .2, .01), (D, .01)], "lin")) + "</g>"
    pts = [(0, (-45, 0))]; ej = []
    for i in range(1, 4): t0 = .5 + i * .7; pts += [(t0 - .45, (-45 + 30 * (i - 1), 0)), (t0 - .22, (-45 + 30 * i - 15, -20)), (t0, (-45 + 30 * i, 0))]
    pts += [(D - .5, (45, 0)), (D, (-45, 0))]
    return s + '<g transform="translate(0 -15)">' + g(robot(0, 0, 2.5, [("birrete", "#D64C3F")] if e.noche is False else [("lana", "#A56CC1")], brazos="arriba"), mueve("translate", D, pts, "lin")) + "</g>" + txt("4 de 4 al 100 %", 0, 38, 12.5, c["suave"], "texto", "m")


def meta(e, D):
    """Sube los escalones hasta la bandera."""
    c = e.c; s = "".join(rect(-62 + i * 31, 40 - (i + 1) * 15, 31, (i + 1) * 15, mezcla(c["hueco"], c["tenue"], .12 * i), 2) for i in range(4))
    s += rect(52, -62, 3, 42, c["claro"]) + g(f'<path d="M55 -62h26l-7 8.500l7 8.500h-26z" fill="{c["verde"]}"/>', mueve("translate", 1.6, [(0, (0, 0)), (.8, (0, 2)), (1.6, (0, 0))]))
    pts = [(0, (-47, 25))]
    for i in range(1, 4): t0 = .9 * i + .3; pts += [(t0, (-47 + 31 * (i - 1), 25 - 15 * (i - 1))), (t0 + .22, (-47 + 31 * i - 14, 25 - 15 * i - 16)), (t0 + .44, (-47 + 31 * i - (8 if i == 3 else 0), 25 - 15 * i))]
    t1 = 3.6
    for j in range(4): pts += [(t1 + j * .5, (38, -20)), (t1 + .25 + j * .5, (38, -32))]
    pts += [(t1 + 2, (38, -20)), (D - .6, (38, -20)), (D - .1, (-47, 25)), (D, (-47, 25))]
    return s + g(robot(0, 0, 2.5, [("gorra", "#4F86C6")], brazos="arriba"), mueve("translate", D, pts, "lin"))


# ---------- proyecto destacado: tres hojas de vida recorren el flujo ----------
def flujo(noche, movil):
    w, h = (400, 640) if movil else (846, 330)
    e = Lamina(w, h, "Cómo funciona: llega el CV en PDF, n8n extrae el texto, Google Gemini lo puntúa contra la vacante y sale por uno de tres caminos: 80 % o más, revisión prioritaria; de 60 a 79 %, manual; menos de 60 %, secundaria. La decisión final es de una persona.", noche); c = e.c
    D, T = 13.5, 4.5
    e += rect(4, 4, w - 8, h - 8, c["fondo"], 10, f' stroke="{c["linea"]}" stroke-width="1.2"')
    sal = [("80 % o más", "Prioritaria", c["verde"]), ("60 a 79 %", "Manual", c["oro"]), ("menos de 60 %", "Secundaria", c["rojo"])]
    if movil:
        N = [(110, 74), (110, 186), (110, 312)]; S = [(74, 496), (200, 496), (326, 496)]; bif = (200, 404)
        caminos = [[N[0], N[1], N[2], (110, 404), (s[0], 404), (s[0], s[1])] for s in S]
        tubo = f"M110 74V404M74 404H326" + "".join(f"M{s[0]} 404V{s[1]}" for s in S)
    else:
        N = [(84, 146), (252, 146), (452, 146)]; S = [(690, 62), (690, 146), (690, 230)]
        caminos = [[N[0], N[1], N[2], (580, 146), (580, s[1]), (s[0] - 56, s[1])] for s in S]
        tubo = "M84 146H640M580 62V230" + "M580 62H640M580 230H640"
    e += f'<path d="{tubo}" fill="none" stroke="{c["linea"]}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><path d="{tubo}" fill="none" stroke="{ARCILLA}" stroke-width="2.4" stroke-dasharray="3 11" stroke-linecap="round">{anim("stroke-dashoffset", 1, [(0, 14), (1, 0)], "lin")}</path>'
    # salidas
    for i, ((xx, yy), (rango, nom, col)) in enumerate(zip(S, sal)):
        a, b = (112, 62) if movil else (196, 64); x0, y0 = (xx - a / 2, yy) if movil else (640, yy - b / 2)
        e += rect(x0, y0, a, b, c["panel"], 9, f' stroke="{c["linea"]}" stroke-width="1.4"')
        t1 = i * T + 3.4
        p = ([(0, 0)] if t1 > 0 else []) + [(t1, 0), (t1 + .15, 1), (t1 + 1.1, 1), (t1 + 1.7, 0)]
        p = [(q % D if q > D else q, v) for q, v in p]; p.sort()
        if i == 2: p = [(0, 1), (.03, 1), (.6, 0), (t1, 0), (t1 + .15, 1), (D, 1)] if t1 + 1.7 > D else p
        e += g(rect(x0, y0, a, b, col, 9, ' fill-opacity=".18"') + rect(x0, y0, a, b, "none", 9, f' stroke="{col}" stroke-width="2.4"'), anim("opacity", D, p, "lin"), o=0)
        if movil: e += txt(nom, xx, yy + 28, 14 if len(nom) < 11 else 13.5, c["texto"], "medio", "m") + txt(("≥ 80".replace("≥ ", "") + " % o +", "60 a 79 %", "< 60 %")[i], xx, yy + 48, 12.5, col, "medio", "m")
        else: e += punto(x0 + 20, yy, 5, col) + txt(nom, x0 + 36, yy - 3, 17, c["texto"], "medio") + txt(rango, x0 + 36, yy + 18, 13.5, c["suave"], "texto")
    # estaciones
    z = 1
    for i, ((xx, yy), (ic, nom, sub)) in enumerate(zip(N, ((None, "CV en PDF", "llega solo"), ("n8n", "n8n", "extrae el texto"), ("Gemini", "Gemini", "lo puntúa")))):
        R = 40 if i < 2 else 50
        e += rect(xx - R, yy - R, 2 * R, 2 * R, c["panel"], 14, f' stroke="{ARCILLA if i == 2 else c["linea"]}" stroke-width="{2 if i == 2 else 1.4}"')
        if ic == "Gemini":
            e += f'<g transform="translate({xx} {yy})">' + g(f'<g transform="translate(-24 -24)">{icono("Gemini", 0, 0, 48, ARCILLA)}</g>', mueve("scale", T, [(0, 1), (2, 1), (2.25, 1.22), (2.5, .94), (2.75, 1.16), (3.1, 1), (T, 1)])) + "</g>"
        elif ic: e += icono(ic, xx - 24, yy - 24, 48, ARCILLA)
        else: e += f'<path d="M{xx - 16} {yy - 22}h20l12 12v32h-32z" fill="none" stroke="{ARCILLA}" stroke-width="3.4" stroke-linejoin="round"/><path d="M{xx - 8} {yy - 2}h16M{xx - 8} {yy + 8}h16M{xx - 8} {yy + 16}h9" stroke="{ARCILLA}" stroke-width="3" stroke-linecap="round"/>'
        if movil: e += txt(nom, xx + 66 + (10 if i == 2 else 0), yy - 2, 18, c["texto"], "medio") + txt(sub, xx + 66 + (10 if i == 2 else 0), yy + 20, 14, c["suave"], "texto")
        else: e += txt(nom, xx, yy + R + 26, 16, c["texto"], "medio", "m") + txt(sub, xx, yy + R + 46, 13.5, c["suave"], "texto", "m")
    # las hojas viajan: una por ciclo, cada una a su salida
    for k, nota in enumerate((92, 71, 48)):
        P = caminos[k]; col = sal[k][2]; t0 = k * T
        tm = [t0, t0 + .8, t0 + 1.2, t0 + 1.9, t0 + 2.7, t0 + 3.0, t0 + 3.2, t0 + 3.5]
        q = [P[0], P[1], P[1], P[2], P[2], P[3], P[4], P[5]]
        pts = [(0, P[0])] * (t0 > 0) + list(zip(tm, q)) + [(D, P[5])] * (tm[-1] < D)
        hoja = rect(-13, -17, 26, 34, "#FBF7EE", 3, ' stroke="#141413" stroke-opacity=".25"') + rect(-8, -11, 8, 8, ARCILLA, 1.5) + rect(3, -10, 6, 2.6, "#8A847D") + rect(-8, 1, 16, 2.6, "#BDB4A6") + rect(-8, 6, 12, 2.6, "#BDB4A6")
        sello = f'<g transform="translate(14 -16)">' + g(f'<circle r="15" fill="{col}"/>' + txt(str(nota), 0, 5, 14.5, "#FFFFFF" if not noche else "#141413", "titulo", "m"), mueve("scale", D, [(0, .01), (t0 + 2.35, .01), (t0 + 2.55, 1.35), (t0 + 2.7, 1), (D, 1)], "lin")) + "</g>"
        e += g(g(hoja + sello, mueve("translate", D, pts, SUAVE)), anim("opacity", D, ([(0, 0), (t0, 0)] if t0 else [(0, 0)]) + [(t0 + .2, 1), (t0 + 3.6, 1), (t0 + 3.9, 0), (D, 0)], "lin"), o=0)
    # la persona decide
    if movil: e += robot(60, h - 22, 4.4, [("gafas", "#1D1A17"), ("corbata", "#4F86C6")], brazos="saluda") + txt("La IA propone.", 114, h - 46, 16, c["texto"], "medio") + txt("La persona decide.", 114, h - 23, 16, c["acento"], "medio")
    else:
        e += rect(24, h - 62, w - 48, 1.2, c["linea"]) + robot(54, h - 15, 3.5, [("gafas", "#1D1A17"), ("corbata", "#4F86C6")], brazos="saluda") + txt("La IA propone.", 96, h - 25, 17, c["texto"], "medio") + txt("La persona decide.", 96 + ancho("La IA propone. ", 17, "medio"), h - 25, 17, c["acento"], "medio") + "".join(icono(ic, w - 36 - 34 * (4 - i), h - 42, 20, c["tenue"]) for i, ic in enumerate(("n8n", "Gemini", "Gmail", "Telegram")))
    return e


# ---------- tarjetas de proyectos ----------
# id: (etiqueta, título, qué es, con qué, traje del robot)
FICHAS = {
    "libreria": ("JAVA · SPRING BOOT", "Campus Librería API", "Libros, préstamos y multas.", "Java 25 · Spring Boot · MySQL", [("boina", "#5F8F45"), ("bufanda", "#A8432B")]),
    "campuscontrol": ("HACKATÓN · LÍDER TÉCNICO", "CampusControl", "Reservas, equipos e IA.", "Node.js · Express · PostgreSQL", [("gorra", "#27527F"), ("corbata", "#6CB6FF")]),
    "erp": ("JAVA · EQUIPO DE 3", "ERP Frescura Total", "Avisa antes de que venza.", "Java 21 · JDBC · MySQL", [("casco", "#EFB43F")]),
    "mym": ("TIENDA + N8N", "Mym Designsx", "Diseña tu prenda y cómprala.", "JavaScript · n8n · PostgreSQL", [("lana", "#A56CC1"), ("bufanda", "#6B3F8C")]),
    "portafolio": ("REACT · TYPESCRIPT", "Portafolio Buddy", "Una mascota guía la visita.", "React · Vite · Tailwind CSS", "santa"),
    "jwt": ("PYTHON · FASTAPI", "Campus API segura", "Solo entras con tu token.", "FastAPI · JWT · Argon2", [("vaquero", "#8A5A38")]),
    "campustech": ("SPRING BOOT · NOTA 98", "CampusTech Hub", "Sin cupo no hay inscripción.", "Java 21 · PostgreSQL · JWT", [("lana", "#D64C3F"), ("mochila", "#EFB43F")]),
    "michi": ("ELECTRON · C#", "Michi", "La isla del iPhone, en Windows.", "Electron · JavaScript · C#", [("audifonos", "#E8504A")]),
}


def accion(e, clave):
    """La escena de cada proyecto: 232 x 40, con el origen abajo a la izquierda."""
    c, D, s = e.c, 6, ""
    if clave == "campustech":  # los cupos se llenan y el último no entra
        for i in range(7):
            a = .3 + i * .42
            s += rect(i * 25, -22, 19, 20, c["hueco"], 5) + f'<g transform="translate({i * 25 + 9.5} -12)">' + g(rect(-9.5, -10, 19, 20, c["azul"], 5), mueve("scale", D, [(0, .01), (a, .01), (a + .18, 1.35), (a + .32, 1), (5.4, 1), (5.7, .01), (D, .01)], "lin")) + "</g>"
        s += g(rect(184, -22, 20, 20, "#E5534B", 5) + rect(192, -18, 4, 7, "#fff") + rect(192, -9, 4, 4, "#fff"), mueve("translate", D, [(0, (40, 0)), (3.4, (40, 0)), (3.7, (-7, 0)), (3.85, (12, 0)), (4, (0, 0)), (4.12, (9, 0)), (4.3, (4, 0)), (D, (4, 0))], "lin"), ventana(D, 3.4, 5.5, .1, .2), o=0)
    elif clave == "libreria":  # los libros llegan al estante
        r = azar(6); x = 0
        for i, col in enumerate(("#D64C3F", "#4F86C6", "#E8C170", "#7FAE5C", "#A56CC1", "#3FAE9F", "#D97757", "#4F86C6", "#E8C170")):
            a_, al, t = 14 + round(r() * 7), 24 + round(r() * 14), .2 + i * .24
            l = rect(x, -al, a_, al, col, 2) + rect(x, -al + 6, a_, 3, "#FBF7EE", extra=' opacity=".75"') + rect(x, -9, a_, 3, "#FBF7EE", extra=' opacity=".75"')
            s += g(g(l, mueve("translate", D, [(0, (0, -30)), (t, (0, -30)), (t + .26, (0, 0)), (t + .34, (0, -5)), (t + .44, (0, 0)), (D, (0, 0))], "lin")), anim("opacity", D, [(0, 0), (t, 0), (t + .1, 1), (5.4, 1), (5.8, 0), (D, 0)], "lin"), o=0)
            x += a_ + 3
        s += rect(-3, 0, 206, 4, "#8A5A38", 2)
    elif clave == "mym":  # la prenda cambia de color
        cs = ("#D64C3F", "#4F86C6", "#EFB43F", "#7FAE5C")
        for i in range(4):
            col = [cs[(i + k) % 4] for k in range(5)]
            p = celdas([(8, -36, 24, 36), (0, -34, 8, 12), (32, -34, 8, 12)], col[0]).replace("/>", ">" + f'<animate attributeName="fill" values="{";".join(col)}" keyTimes="0;.25;.5;.75;1" calcMode="discrete" dur="4s" repeatCount="indefinite"/></path>') + rect(15, -36, 10, 4, "#000", extra=' opacity=".28"') + rect(13, -24, 14, 7, "#FFF6EA") + rect(15.5, -22, 2, 3, "#141413") + rect(22.5, -22, 2, 3, "#141413")
            s += f'<g transform="translate({i * 50} 0)">' + g(p, mueve("translate", 1, [(0, (0, 0)), (.18, (0, -6)), (.36, (0, 0)), (1, (0, 0))], SUAVE, -.12 * (3 - i))) + "</g>"
    elif clave == "erp":  # cuenta atrás de los días; el último avisa
        for i in range(7):
            x, a = i * 29, .4 + i * .4
            caja = rect(x, -28, 25, 28, "#A9774A", 3) + rect(x, -28, 25, 6, "#C89562", 3) + rect(x + 9, -28, 7, 28, "#8A5A38") + txt(str(7 - i), x + 12.5, -8, 15, "#FFF6EA", ancla="m")
            if i < 6: s += g(caja, anim("opacity", D, [(0, 1), (a, 1), (a + .15, .22), (5.5, .22), (5.8, 1), (D, 1)], "lin"))
            else: s += g(caja + rect(x, -28, 25, 28, "#E5534B", 3, ' opacity="0"').replace("/>", ">" + anim("opacity", D, [(0, 0), (2.8, 0), (3, .85), (3.4, 0), (3.8, .85), (4.2, 0), (4.6, .85), (5.2, .85), (5.5, 0), (D, 0)], "lin") + "</rect>"), mueve("translate", D, [(0, (0, 0)), (2.8, (0, 0)), (3, (0, -8)), (3.2, (0, 0)), (3.8, (0, -8)), (4, (0, 0)), (4.6, (0, -8)), (4.8, (0, 0)), (D, (0, 0))]))
    elif clave == "michi":  # la isla se abre y suena la música
        s += f'<rect x="0" y="-36" width="64" height="36" rx="18" fill="#05060A" stroke="{c["verde"]}" stroke-width="1.6">{anim("width", D, [(0, 64), (.8, 64), (1.3, 212), (1.45, 204), (4.8, 204), (5.3, 64), (D, 64)])}</rect>'
        s += rect(13, -24, 5, 9, "#4ADE80") + rect(23, -24, 5, 9, "#4ADE80")
        s += "".join(f'<rect x="{39 + i * 5}" y="-22" width="3" height="8" rx="1.5" fill="#4ADE80">{anim("height", .5 + i * .13, [(0, 5), (.25, 18), (.5 + i * .13, 5)])}{anim("y", .5 + i * .13, [(0, -20.5), (.25, -27), (.5 + i * .13, -20.5)])}</rect>' for i in range(4))
        s += g(txt("Sonando ahora", 68, -13.5, 13, "#F4F3EE", "medio") + rect(180, -24, 4, 12, "#F4F3EE", 1) + rect(187, -24, 4, 12, "#F4F3EE", 1), ventana(D, 1.3, 4.9, .25, .2), o=0)
    elif clave == "campuscontrol":  # aula, equipo e incidencia: la IA ordena por prioridad
        for i, (col, ord_) in enumerate(((c["azul"], 1), (c["rojo"], 0), (c["oro"], 2))):
            f = rect(0, -34, 62, 34, c["fondo"], 7, f' stroke="{col}" stroke-width="2"') + punto(13, -17, 5, col) + rect(24, -23, 28, 4, c["suave"], 2) + rect(24, -14, 18, 4, c["tenue"], 2)
            x0, x1 = i * 70, ord_ * 70
            s += g(f, mueve("translate", D, [(0, (x0, 0)), (1.5, (x0, 0)), (1.9, ((x0 + x1) / 2, -9 if x1 < x0 else (6 if x1 > x0 else 0))), (2.3, (x1, 0)), (5.2, (x1, 0)), (5.7, (x0, 0)), (D, (x0, 0))]))
        s += g(f'<g transform="translate(31 -40)">' + g(icono("Gemini", -9, -9, 18, ARCILLA), mueve("rotate", D, [(0, 0), (D, 360)], "lin")) + "</g>", ventana(D, 1.4, 5.2, .2, .3), o=0)
    elif clave == "portafolio":  # Buddy cruza la página del portafolio
        s += rect(0, -40, 204, 40, c["fondo"], 6, f' stroke="{c["linea"]}" stroke-width="1.4"') + rect(0, -40, 204, 10, c["hueco"], 5) + "".join(f'<circle cx="{8 + i * 8}" cy="-35" r="2.2" fill="{q}"/>' for i, q in enumerate(("#E5534B", "#E8C170", "#57AB5A")))
        s += "".join(rect(14 + i * 46, -22, 30, 5, c["tenue"], 2) + rect(14 + i * 46, -13, 20, 4, c["linea"], 2) for i in range(4))
        s += g(robot(0, -1, 1.55, [], paso=.36), mueve("translate", D, [(0, (12, 0)), (1.4, (60, 0)), (1.65, (72, -9)), (1.9, (84, 0)), (3.2, (128, 0)), (3.45, (140, -9)), (3.7, (152, 0)), (4.6, (190, 0)), (5.4, (190, 0)), (D, (190, 0))], "lin"), anim("opacity", D, [(0, 0), (.3, 1), (5.3, 1), (5.7, 0), (D, 0)], "lin"), o=0)
    else:  # el token abre el candado
        s += rect(150, -26, 34, 26, c["verde"], 5) + f'<circle cx="167" cy="-14" r="3.6" fill="#141413"/>' + rect(165.5, -13, 3, 8, "#141413")
        s += g(f'<path d="M157 -26v-6a10 10 0 0 1 20 0v6" fill="none" stroke="{c["claro"]}" stroke-width="4.4"/>', mueve("translate", D, [(0, (0, 2)), (2.6, (0, 2)), (2.8, (0, -7)), (5.2, (0, -7)), (5.4, (0, 2)), (D, (0, 2))], "lin"))
        ll = rect(0, -23, 104, 20, c["fondo"], 10, f' stroke="{ARCILLA}" stroke-width="1.8"') + txt("eyJh", 12, -8.5, 12.5, c["azul"], "medio") + txt(".x9f.", 42, -8.5, 12.5, c["rojo"], "medio") + txt("K3", 80, -8.5, 12.5, c["verde"], "medio")
        s += g(ll, mueve("translate", D, [(0, (-10, 0)), (1.2, (-10, 0)), (2.5, (40, 0)), (5.2, (40, 0)), (5.7, (-10, 0)), (D, (-10, 0))]), anim("opacity", D, [(0, 1), (2.5, 1), (2.8, .35), (5.4, .35), (D, 1)], "lin"))
    return s


def tarjeta(clave, noche):
    et, tit, que, con, traje = FICHAS[clave]; k = list(FICHAS).index(clave)
    w, h = 412, 218
    e = Lamina(w, h, f"{tit}. {que} {con}.", noche); c = e.c
    e += rect(4, 12, w - 8, h - 18, c["panel"], 10, f' stroke="{ARCILLA}" stroke-width="1.4"')
    e += txt(et, 22, 42, 12, c["acento"], "medio") + txt(tit, 21, 72, 22.5 if len(tit) < 19 else 21, c["texto"], "titulo")
    e += flecha(22, 98, 14, c["acento"]) + txt(que, 36, 98, 13.6 if len(que) < 30 else 13, c["suave"], "texto")
    e += f'<g transform="translate(24 158)">{accion(e, clave)}</g>'
    e += rect(22, 172, 236, 1.2, c["linea"]) + txt(con, 22, 194, 12.2, c["tenue"], "texto")
    # el robot, con su traje, de pie en la esquina
    T, ini, u, bx, by = 2.6, -.4 * k, 7.4, 334, h - 9
    s = robot(0, 0, u, gorro(e) if traje == "santa" else traje, brazos="arriba" if k % 2 else "saluda", fase=-.7 * k, parpadeo=3.4 + .4 * k)
    s = g(s, mueve("scale", T, [(0, (1, 1)), (1.1, (1, 1)), (1.28, (1.1, .86)), (1.42, (.94, 1.08)), (1.75, (1, 1)), (2, (.96, 1.05)), (2.1, (1.12, .84)), (2.28, (1, 1)), (T, (1, 1))], "lin", ini))
    s = g(s, mueve("translate", T, [(0, (0, 0)), (1.38, (0, 0)), (1.72, (0, -20)), (2.05, (0, 0)), (T, (0, 0))], [SUAVE, "0 .4 .45 1", ".55 0 1 .6", SUAVE], ini))
    e += f'<ellipse cx="{bx}" cy="{by - 2}" rx="48" ry="5" fill="#000" opacity="{.4 if noche else .14}"/><g transform="translate({bx} {by - 3})">{s}</g>'
    e += f'<g transform="translate({w - 26} 34)">' + g(chispa(0, 0, 7, c["acento"]), mueve("rotate", 9, [(0, 0), (9, 360)], "lin", ini)) + "</g>"
    tapa(e, 12, w - 12, 12)
    return e


# ---------- la lista: una sola ventana, un enlace por renglón ----------
LISTA = [("streamcampus", "Aplicativo-de-videos", "StreamCampus", "API de videos, canales y playlists"), ("taller", "TallerBicicletas", "Taller de bicicletas", "Clientes y reparaciones en Spring Boot"), ("cafeteria", "cafeteria-patrones", "Cafetería con patrones", "Decorator, Strategy y Observer"),
         ("jdbc", "libreria-jdbc-mvc", "Librería JDBC", "CRUD con JDBC puro, MVC y DAO"), ("carrera", "condicion-de-carrera-java", "Condición de carrera", "Hilos en Java: el fallo y su arreglo"), ("videojuegos", "Control-De-Apis-JS", "Buscador de videojuegos", "Un mensaje para cada error de la API"),
         ("campustech-v2", "CampusTech-V2.0-Eidan", "CampusTech v2.0", "Inventario modular en Python"), ("moneda", "Moneda", "Moneda", "Gastos en COP, USD o EUR"), ("asogasinga", "ASOGASINGA", "ASOGASINGA", "MySQL: triggers, eventos y funciones")]
RITMO_L = .8


def renglon(i, noche, movil):
    """i = -1 es la cabecera; len(LISTA), el pie."""
    N = len(LISTA); w = 400 if movil else 846; cab, pie = i < 0, i == N
    h = 52 if cab else (14 if pie else (52 if movil else 36))
    e = Lamina(w, h, "También en mi GitHub" if cab else ("" if pie else f"{LISTA[i][2]}: {LISTA[i][3]}"), noche); c = e.c
    bor = lambda d: f'<path d="{d}" fill="none" stroke="{c["linea"]}" stroke-width="1.4"/>'
    if cab:
        e += f'<path d="M4 {h}V22a10 10 0 0 1 10 -10H{w - 14}a10 10 0 0 1 10 10V{h}z" fill="{c["panel"]}"/>' + bor(f"M4 {h}V22a10 10 0 0 1 10 -10H{w - 14}a10 10 0 0 1 10 10V{h}")
        e += flecha(22, 38, 14.5, c["acento"]) + tecla(e, "ls ~/github", 38, 38, 14.5, 9, .4, c["texto"], "medio", 8.8)
        tapa(e, 12, w - 12, 12)
        return e
    if pie:
        e += f'<path d="M4 0V2a10 10 0 0 0 10 10H{w - 14}a10 10 0 0 0 10 -10V0z" fill="{c["panel"]}"/>' + bor(f"M4 0V2a10 10 0 0 0 10 10H{w - 14}a10 10 0 0 0 10 -10V0")
        return e
    _, _, nom, que = LISTA[i]; D = RITMO_L * N; t0 = i * RITMO_L
    e += rect(4, 0, w - 8, h, c["panel"]) + bor(f"M4 0V{h}M{w - 4} 0V{h}")
    p = ([(0, 0), (t0, 0)] if i else [(0, 1)]) + ([(t0 + .1, 1)] if i else []) + [(t0 + RITMO_L, 1)] + ([(t0 + RITMO_L + .35, 0), (D, 0)] if i < N - 1 else [])
    e += g(rect(10, 2, w - 20, h - 4, ARCILLA, 6, ' fill-opacity=".16"') + rect(10, 2, 3.4, h - 4, ARCILLA, 1.7), anim("opacity", D, p, "lin"), o=0)
    col = (c["rojo"], c["verde"], c["oro"])[i % 3]
    if movil: e += punto(28, 20, 4, col) + txt(nom, 42, 25, 14.5, c["texto"], "medio") + txt(que, 42, 43, 12, c["suave"], "texto")
    else: e += punto(28, 18, 4, col) + txt(nom, 44, 23, 14.5, c["texto"], "medio") + txt(que, 276, 23, 13.5, c["suave"], "texto")
    x, y = w - 32, h / 2
    e += f'<path d="M{x} {n(y + 5)}l10 -10m-8 0h8v8" fill="none" stroke="{c["acento"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    return e


# ---------- stack ----------
STACK = [("Lenguajes", ["Java 25", "Python", "JavaScript", "SQL"]), ("Backend", ["Spring Boot", "JPA", "JDBC", "FastAPI", "JWT"]), ("Datos", ["MySQL", "PostgreSQL"]), ("Frontend", ["HTML5", "CSS3"]),
         ("IA y automatización", ["Claude", "Gemini", "n8n", "Telegram", "Gmail"]), ("Entorno", ["Git", "GitHub", "Docker", "Linux", "Postman", "IntelliJ"]), ("Aprendiendo", ["TypeScript", "Microservicios", "Scrum"])]


def stack(noche, movil):
    t = 12.8 if movil else 13.5; hc = 32
    def mide(nom): return 14 + (22 if nom.split(" 25")[0] in ICONOS else 0) + ancho(nom, t, "medio") + 12
    w = 400 if movil else 846
    filas, y = [], 22
    for et, cs in STACK:
        x = 20 if movil else 190; y0 = y; yy = y + (24 if movil else 0); lin = []
        for nom in cs:
            a = mide(nom)
            if x + a > w - 18: x = 20 if movil else 190; yy += hc + 8
            lin.append((nom, x, yy, a)); x += a + 8
        filas.append((et, y0, lin)); y = yy + hc + (18 if movil else 14)
    h = round(y + 4)
    e = Lamina(w, h, "Stack técnico. " + " ".join(f"{a}: {', '.join(b)}." for a, b in STACK), noche); c = e.c
    e += rect(4, 4, w - 8, h - 8, c["fondo"], 10, f' stroke="{c["linea"]}" stroke-width="1.2"')
    D, k = 8, 0
    for i, (et, y0, lin) in enumerate(filas):
        if i: e += rect(20, y0 - (9 if movil else 7), w - 40, 1.2, c["linea"])
        e += txt(et, 20, y0 + (13 if movil else 21), 14, c["acento"], "medio")
        for nom, x, yy, a in lin:
            base_ = nom.split(" 25")[0]; ti = 1 + (x / w) * 1.5 + i * .16  # una ola de luz recorre las teclas
            tec = rect(x, yy + 3, a, hc - 3, c["linea"], 7)
            cara = rect(x, yy, a, hc - 4, c["panel"], 7, f' stroke="{c["linea"]}" stroke-width="1.2"')
            cara += g(rect(x, yy, a, hc - 4, ARCILLA, 7, ' fill-opacity=".22"') + rect(x, yy, a, hc - 4, "none", 7, f' stroke="{ARCILLA}" stroke-width="1.8"'), anim("opacity", D, [(0, 0), (ti, 0), (ti + .2, 1), (ti + .8, 0), (D, 0)], "lin"), o=0)
            if base_ in ICONOS: cara += icono(base_, x + 12, yy + 6.5, 15, c["acento"])
            cara += txt(nom, x + (34 if base_ in ICONOS else 13), yy + 19, t, c["texto"], "medio")
            e += tec + g(cara, mueve("translate", D, [(0, (0, 0)), (ti, (0, 0)), (ti + .15, (0, 3)), (ti + .4, (0, 0)), (D, (0, 0))]))
            k += 1
    return e


# ---------- cómo trabajo ----------
def metodo(noche, movil):
    w, h = (400, 492) if movil else (846, 262)
    e = Lamina(w, h, "Diagnóstico antes que parche: reproduzco el fallo y corrijo el origen. Commits atómicos: un historial que se lee. README que explica la decisión: el porqué, no solo el cómo. Nativo antes que dependencia: mido lo que cuesta mantener algo.", noche); c = e.c
    D = 6
    qs = [("Diagnóstico antes que parche", "Corrijo el origen, no el síntoma."), ("Commits atómicos", "Un historial que se puede leer."), ("README que explica", "El porqué, no solo el cómo."), ("Nativo primero", "Mido lo que cuesta cada paquete.")]
    for i, (tit, tx) in enumerate(qs):
        if movil: x, y, a, b = 4, 14 + i * 120, 392, 104
        else: a, b = 415, 108; x, y = 4 + (i % 2) * (a + 8), 14 + (i // 2) * 126
        e += marco(e, x, y, a, b, tit, "", 14.5)
        s = ""
        if i == 0:  # la lupa encuentra el bicho
            s = "".join(rect(-34, -22 + j * 13, q, 5, c["linea"], 2.5) for j, q in enumerate((60, 44, 66, 38))) + rect(8, 0, 16, 12, "#E5534B", 3) + "".join(rect(8 + j * 12.5, -4, 2, 5, "#E5534B") for j in (0, 1)) + rect(4, 4, 24, 2, "#E5534B")
            s += g(f'<circle r="15" fill="{c["azul"]}" fill-opacity=".18" stroke="{c["claro"]}" stroke-width="4"/><path d="M11 11l11 11" stroke="{c["claro"]}" stroke-width="6" stroke-linecap="round"/>', mueve("translate", D, [(0, (-24, -16)), (1.2, (20, -14)), (2.2, (-14, 10)), (3, (16, 5)), (5, (16, 5)), (D, (-24, -16))]))
        elif i == 1:  # los commits van cayendo en la rama
            s = rect(-40, -2, 80, 4, c["linea"], 2)
            for j in range(4):
                t0 = .4 + j * .7
                s += f'<g transform="translate({-33 + j * 22} 0)">' + g(f'<circle r="8" fill="{c["fondo"]}" stroke="{ARCILLA if j < 3 else c["verde"]}" stroke-width="4.4"/>', mueve("translate", D, [(0, (0, -38)), (t0, (0, -38)), (t0 + .3, (0, 0)), (t0 + .4, (0, -6)), (t0 + .5, (0, 0)), (D, (0, 0))], "lin"), anim("opacity", D, [(0, 0), (t0, 0), (t0 + .1, 1), (5.3, 1), (5.8, 0), (D, 0)], "lin"), o=0) + "</g>"
        elif i == 2:  # el documento responde la pregunta
            s = f'<path d="M-26 -30h36l14 14v46h-50z" fill="{c["panel"]}" stroke="{c["claro"]}" stroke-width="3" stroke-linejoin="round"/>'
            s += g(txt("?", -1, 13, 32, ARCILLA, ancla="m"), anim("opacity", D, [(0, 1), (2.2, 1), (2.4, 0), (5.6, 0), (D, 1)], "lin"))
            s += "".join(f'<rect x="-16" y="{-8 + j * 11}" width="0" height="5" rx="2.5" fill="{ARCILLA if j == 0 else c["suave"]}">{anim("width", D, [(0, 0), (2.4 + j * .4, 0), (2.8 + j * .4, q), (5.4, q), (5.6, 0), (D, 0)], "lin")}</rect>' for j, q in enumerate((30, 26, 18)))
        else:  # la balanza: lo nativo pesa menos
            s = f'<path d="M-15 30h30M0 30V-20" stroke="{c["claro"]}" stroke-width="4" stroke-linecap="round"/>'
            s += '<g transform="translate(0 -20)">' + g(f'<path d="M-32 0H32" stroke="{c["claro"]}" stroke-width="4" stroke-linecap="round"/><path d="M-32 0l-9 18h18zM32 0l-9 18h18z" fill="none" stroke="{c["tenue"]}" stroke-width="1.6"/>' + rect(-40, 6, 16, 12, c["verde"], 2) + rect(22, -4, 20, 22, "#A9774A", 2) + rect(30, -4, 4, 22, "#8A5A38"), mueve("rotate", D, [(0, 0), (1, 14), (1.6, 8), (2.2, 12), (4.8, 12), (5.6, 0), (D, 0)])) + "</g>"
        e += f'<g transform="translate({x + 62} {y + b / 2 + 4})">{s}</g>'
        ls = parte(tx, 14.6, "texto", a - 136)
        for j, l in enumerate(ls): e += txt(l, x + 122, y + b / 2 + 9 - (len(ls) - 1) * 11 + j * 22, 14.6, c["claro"], "texto")
    return e


# ---------- despedida ----------
def pie(noche, movil):
    w, h = (400, 300) if movil else (846, 220)
    e = Lamina(w, h, ("¡Felices fiestas! " if NAVIDAD else "") + "Gracias por pasar. Si algo te interesa, escríbeme: respondo en menos de 24 horas.", noche); c = e.c
    y0 = 16
    e += rect(4, y0, w - 8, h - y0 - 6, c["panel"], 10, f' stroke="{c["linea"]}" stroke-width="1.2"')
    clip = e.recorte(rect(5, y0 + 1, w - 10, h - y0 - 8, "#000", 9))
    import random
    cop = nv.snow(random.Random("pie"), 12, w - 12, y0, h - y0 - 6, (14, 12, 7)) if NAVIDAD else ""
    e += f"<g{clip}>{cop if noche else to_light(cop)}</g>"
    piso = h - 14
    if NAVIDAD:
        ar = nv.tree(0, 0); e += f'<g transform="translate({w - 52 if movil else w - 74} {piso + 2}) scale({1.25 if movil else 1.7})">{ar if noche else to_light(ar)}</g>'
    # vuelve a saludar y salta de gusto
    D = 5; bx, u = (84, 7.6) if movil else (118, 10.4)
    s = g(robot(0, 0, u, gorro(e), brazos="saluda"), mueve("translate", D, [(0, (0, 0)), (3, (0, 0)), (3.25, (0, -18)), (3.5, (0, 0)), (3.75, (0, -18)), (4, (0, 0)), (D, (0, 0))], ["0 0 1 1", "0 .4 .45 1", ".55 0 1 .6", "0 .4 .45 1", ".55 0 1 .6", "0 0 1 1"]))
    e += f'<g transform="translate({bx} {piso + 2})">{s}</g>'
    if movil: x, y, t = 24, 68, 21
    else: x, y, t = 228, 84, 27
    tit = "¡Felices fiestas!" if NAVIDAD else "Gracias por pasar."
    e += flecha(x, y, t, c["acento"]) + txt(tit, x + t * .75, y, t, c["texto"], "titulo")
    e += txt("Si algo te interesa, escríbeme.", x, y + (28 if movil else 34), 14.5 if movil else 17, c["claro"], "texto")
    yy = y + (44 if movil else 56)
    e += rect(x, yy, 168, 32, c["fondo"], 8, f' stroke="{ARCILLA}" stroke-opacity=".7" stroke-width="1.4"') + punto(x + 18, yy + 16, 4.6, c["verde"], 2) + txt("Respuesta · 24 h", x + 32, yy + 20.5, 13, c["acento"], "medio")
    tapa(e, 12, w - 12, y0)
    if NAVIDAD: e.deco(nv.garland(16, w - 16, y0 + 5, 26, 7, 2))
    return e


def main():
    global NAVIDAD
    p = argparse.ArgumentParser(); p.add_argument("--sin-navidad", action="store_true"); p.add_argument("--out", default=os.path.join(os.path.dirname(AQUI), "assets"))
    a = p.parse_args(); NAVIDAD = not a.sin_navidad; q = 0
    def guarda(nombre, e):
        nonlocal q
        s = str(e)
        carpeta = a.out if e.noche else os.path.join(a.out, "light"); os.makedirs(carpeta, exist_ok=True); q += 1
        with open(os.path.join(carpeta, nombre + ".svg"), "w", encoding="utf-8") as f: f.write(s)
    for noche in (True, False):
        for movil in (False, True):
            m = "-movil" if movil else ""
            for nombre, f in (("banner", portada), ("about", sobre), ("featured-flow", flujo), ("stack", stack), ("method", metodo), ("footer", pie)): guarda(nombre + m, f(noche, movil))
            for i, (clave, *_) in enumerate(SECCIONES): guarda(f"section-{clave}{m}", seccion(i, noche, movil))
            for i in range(-1, len(LISTA) + 1): guarda("more-" + ("header" if i < 0 else "pie" if i == len(LISTA) else LISTA[i][0]) + m, renglon(i, noche, movil))
        for k in FICHAS: guarda("project-" + k, tarjeta(k, noche))
        for k in {**NAV, **BOTONES}: guarda("btn-" + k, boton(k, noche))
    print(q, "archivos en", a.out)


if __name__ == "__main__":
    main()
