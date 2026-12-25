#!/usr/bin/env python3
"""Genera assets/ritmo.svg: calendario de contribuciones y pulso semanal.

Uso:
  python scripts/ritmo.py --user Eidan210 --out ritmo.svg          # lee la API de GitHub (GITHUB_TOKEN)
  python scripts/ritmo.py --json contrib.json --out ritmo.svg      # lee [{"date": "AAAA-MM-DD", "count": N}, ...]

Además de ritmo.svg (modo oscuro) escribe ritmo-light.svg (modo claro) y las versiones -movil de los dos.

Solo usa la librería estándar de Python.
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from escenas import *  # noqa: E402,F403
import escenas  # noqa: E402

MESES = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]

QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch(user):
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Falta GITHUB_TOKEN para leer la API de GitHub")
    body = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"Error de la API: {data['errors']}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [{"date": d["date"], "count": d["contributionCount"]} for w in weeks for d in w["contributionDays"]]


def fmt(d):
    return d.strftime("%d/%m/%Y")


def level(count, cuts):
    if count == 0:
        return 0
    for i, c in enumerate(cuts, start=1):
        if count <= c:
            return i
    return 4


def resumen(days):
    counts = {dt.date.fromisoformat(d["date"]): d["count"] for d in days}
    first, last = min(counts), max(counts)
    active = sorted(d for d, c in counts.items() if c > 0)
    best = max(active, key=lambda d: (counts[d], d)) if active else last
    streak = run = 0
    prev = None
    for d in active:  # racha más larga de días seguidos con actividad
        run = run + 1 if prev and (d - prev).days == 1 else 1
        streak = max(streak, run)
        prev = d
    vals = sorted(counts[d] for d in active) or [1]  # niveles por cuartiles de los días activos
    q = lambda p: vals[min(len(vals) - 1, int(p * len(vals)))]
    return counts, first, last, active, best, streak, [q(.25), q(.5), q(.75)]


def build(days, noche=True, movil=False):
    counts, first, last, active, best, streak, cuts = resumen(days)
    total = sum(counts.values())
    w, h = (400, 648) if movil else (846, 486)
    e = Lamina(w, h, f"La consistencia siempre vence, dale tiempo. {total} contribuciones entre el {fmt(first)} y el {fmt(last)}, {len(active)} días activos, mejor día {counts[best]} contribuciones, racha más larga {streak} días.", noche)
    c = e.c; D = 15
    niveles = ["#262422", "#4A2E24", "#7A3F2C", "#B05A3C", "#D97757"] if noche else ["#EBEDF0", "#F8DCCF", "#F0B39A", "#E38A66", "#D97757"]
    e += rect(4, 4, w - 8, h - 8, c["panel"], 10, f' stroke="{c["linea"]}" stroke-width="1.2"')
    m = 22 if movil else 28
    # la frase
    if movil:
        e += flecha(m, 44, 19, c["acento"]) + txt("La consistencia", m + 16, 44, 19, c["texto"], "titulo") + txt("siempre vence,", m + 16, 70, 19, c["texto"], "titulo") + txt("dale tiempo.", m + 16, 96, 19, c["acento"], "titulo")
        y = 114
    else:
        t = 23
        e += flecha(m, 46, t, c["acento"]) + txt("La consistencia siempre vence,", m + 18, 46, t, c["texto"], "titulo") + txt("dale tiempo.", m + 18 + ancho("La consistencia siempre vence, ", t), 46, t, c["acento"], "titulo")
        e += txt(f"{fmt(first)} a {fmt(last)} · se actualiza solo cada día", m, 72, 13, c["tenue"], "texto")
        y = 90
    # las cifras
    st = [(str(total), "contribuciones"), (str(len(active)), "días activos"), (str(counts[best]), f"mejor día · {best.strftime('%d/%m')}"), (f"{streak} días", "racha más larga")]
    cols = 2 if movil else 4; sw = (w - 2 * m - (cols - 1) * 10) / cols; sh = 58
    for i, (big, small) in enumerate(st):
        x, yy = m + (i % cols) * (sw + 10), y + (i // cols) * (sh + 10)
        e += rect(x, yy, sw, sh, c["fondo"], 8, f' stroke="{c["linea"]}" stroke-width="1.2"') + txt(big, x + 14, yy + 28, 23, c["acento"], "titulo") + txt(small, x + 14, yy + 47, 12.4, c["suave"], "texto")
    y += (2 * sh + 10 if movil else sh) + 42
    # el calendario: las semanas se encienden en ola
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    sem = [start + dt.timedelta(weeks=i) for i in range((last - start).days // 7 + 1)]
    if movil: sem = sem[-24:]
    gx = m + (0 if movil else 36); st_ = (w - m - gx + 2.4) / len(sem); cel = st_ - 2.6
    if not movil:
        for f, lab in ((1, "Lun"), (3, "Mié"), (5, "Vie")): e += txt(lab, m, y + f * st_ + cel * .86, 12, c["tenue"], "texto")
    rot = []
    for i, s0 in enumerate(sem):
        d1 = next((s0 + dt.timedelta(days=k) for k in range(7) if (s0 + dt.timedelta(days=k)).day == 1), None)
        if d1: rot.append((i, MESES[d1.month - 1]))
        elif i == 0: rot.append((0, MESES[(s0 + dt.timedelta(days=6)).month - 1]))
    if len(rot) > 1 and rot[1][0] - rot[0][0] < 3: rot.pop(0)  # sin rótulos encimados
    for i, l in rot: e += txt(l, min(gx + i * st_, w - m - 22), y - 9, 11.5, c["tenue"], "texto")
    for i, s0 in enumerate(sem):
        celd, apag = [[] for _ in range(5)], []
        for k in range(7):
            d = s0 + dt.timedelta(days=k)
            if not first <= d <= last: continue
            q = (gx + i * st_, y + k * st_); n_ = level(counts.get(d, 0), cuts); apag.append(q)
            if n_: celd[n_].append(q)
            if d == best: ring = q
        r_ = lambda l, col: "".join(rect(a, b, cel, cel, col, 2.6) for a, b in l)
        e += r_(apag, niveles[0])
        luz = "".join(r_(l, niveles[k]) for k, l in enumerate(celd) if l)
        if luz:
            t0 = .2 + i * (1.8 / len(sem))
            e += g(g(luz, mueve("translate", D, [(0, (0, 0)), (t0, (0, -7)), (t0 + .3, (0, 0)), (D, (0, 0))], FRENA)), anim("opacity", D, [(0, 0), (t0, 0), (t0 + .22, 1), (D - .6, 1), (D - .1, 0), (D, 0)], "lin"), o=0)
    e += g(f'<rect x="{n(ring[0] - 2.4)}" y="{n(ring[1] - 2.4)}" width="{n(cel + 4.8)}" height="{n(cel + 4.8)}" rx="4.4" fill="none" stroke="{c["texto"]}" stroke-width="1.8"/>', anim("opacity", 2, [(0, 1), (1, .2), (2, 1)]))
    y += 7 * st_ + 18
    e += f'<rect x="{gx}" y="{n(y - 10)}" width="12" height="12" rx="3.4" fill="none" stroke="{c["texto"]}" stroke-width="1.6"/>' + txt("mejor día", gx + 20, y, 12.4, c["suave"], "texto")
    lx = w - m - 5 * 16
    e += txt("más", lx - 8 + 5 * 16 + 8, y, 12.4, c["tenue"], "texto", "f") + "".join(rect(lx - 32 + i * 16, y - 10, 12, 12, col, 2.6) for i, col in enumerate(niveles)) + txt("menos", lx - 40, y, 12.4, c["tenue"], "texto", "f")
    y += 18
    e += rect(m, y, w - 2 * m, 1.2, c["linea"])
    # el pulso: el robot salta de semana en semana y cada barra crece con él encima
    lw = last - dt.timedelta(days=(last.weekday() + 1) % 7)
    ws = [(lw - dt.timedelta(weeks=i), sum(counts.get(lw - dt.timedelta(weeks=i) + dt.timedelta(days=k), 0) for k in range(7))) for i in range(11, -1, -1)]
    if movil:
        e += txt("Pulso semanal", m, y + 28, 15, c["acento"], "medio") + txt(f"{sum(v for _, v in ws)} en 12 semanas", w - m, y + 28, 12.6, c["suave"], "texto", "f")
        bx0, base = m, h - 40
    else:
        e += txt("Pulso semanal", m, y + 34, 15, c["acento"], "medio") + txt("12 semanas", m, y + 62, 21, c["texto"], "titulo") + txt(f"{sum(v for _, v in ws)} contribuciones", m, y + 84, 12.6, c["suave"], "texto")
        bx0, base = 232, h - 38
    bw = (w - m - bx0) / 12; hmax = 80 if movil else 62; top = max(v for _, v in ws) or 1; u = 2.2 if movil else 2.7
    alt = [max(4, round(v / top * hmax)) if v else 4 for _, v in ws]
    T0, P = 1.2, .72
    X = [bx0 + bw * (i + .5) for i in range(12)]
    for i, (s0, v) in enumerate(ws):
        t0, a_ = T0 + i * P, alt[i]; an_ = bw * .62; x = X[i] - an_ / 2
        col = ARCILLA if v == top else ("#B05A3C" if noche else "#E38A66") if v else niveles[0]
        pts = lambda f: [(0, f(4)), (t0 + .06, f(4)), (t0 + .3, f(a_)), (D - .7, f(a_)), (D - .2, f(4)), (D, f(4))]
        e += f'<rect x="{n(x)}" y="{base - a_}" width="{n(an_)}" height="{a_}" rx="3.4" fill="{col}">{anim("height", D, pts(lambda q: q), FRENA)}{anim("y", D, pts(lambda q: base - q), FRENA)}</rect>'
        e += g(txt(str(v), X[i], base - a_ - 7, 12.4 if not movil else 11.5, c["texto"] if v else c["tenue"], "medio", "m"), anim("opacity", D, [(0, 0), (t0 + (P if i < 11 else 2.9) - .1, 0), (t0 + (P if i < 11 else 2.9) + .1, 1), (D - .7, 1), (D - .4, 0), (D, 0)], "lin"), o=0)
        if not movil or i % 2: e += txt(s0.strftime("%d/%m"), X[i], base + 17, 11.4, c["tenue"], "texto", "m")
    lin, up, dn = "0 0 1 1", "0 .4 .45 1", ".55 0 1 .6"
    px, py, ey = [(0, (X[0], 0)), (T0, (X[0], 0))], [(0, (0, base - 150)), (T0 - .5, (0, base - 150)), (T0, (0, base - 4))], [lin, dn]
    for i in range(12):
        t0 = T0 + i * P; ya = base - alt[i]
        py.append((t0 + .06, (0, base - 4))); ey.append(lin); py.append((t0 + .3, (0, ya))); ey.append(FRENA)
        if i < 11:
            px += [(t0 + .32, (X[i], 0)), (t0 + P, (X[i + 1], 0))]
            py += [(t0 + .32, (0, ya)), (t0 + .5, (0, min(ya, base - 4) - 16)), (t0 + P, (0, base - 4))]; ey += [lin, up, dn]
    tf = T0 + 11 * P + .3; ya = base - alt[11]
    for k in range(3): py += [(tf + .4 + k * .5, (0, ya)), (tf + .62 + k * .5, (0, ya - 16))]; ey += [dn if k else lin, up]
    py += [(tf + 1.9, (0, ya)), (tf + 2.4, (0, ya - 190)), (D, (0, ya - 190))]; ey += [dn, up, lin]
    px.append((D, px[-1][1]))
    e += g(g(g(robot(0, 0, u, gorro(e), brazos="arriba"), mueve("translate", D, py, ey)), mueve("translate", D, px, "lin")), anim("opacity", D, [(0, 0), (T0 - .55, 0), (T0 - .3, 1), (tf + 2, 1), (tf + 2.3, 0), (D, 0)], "lin"), o=0)
    return str(e)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--user", default="Eidan210")
    p.add_argument("--json")
    p.add_argument("--out", default="assets/ritmo.svg")
    p.add_argument("--sin-navidad", action="store_true")
    args = p.parse_args()
    escenas.NAVIDAD = not args.sin_navidad
    days = json.load(open(args.json)) if args.json else fetch(args.user)
    if len(days) < 300:
        sys.exit(f"Datos incompletos: solo {len(days)} días")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    root, ext = os.path.splitext(args.out)
    for noche in (True, False):
        for movil in (False, True):
            path = f"{root}{'' if noche else '-light'}{'-movil' if movil else ''}{ext}"
            with open(path, "w", encoding="utf-8") as f:
                f.write(build(days, noche, movil))
            print(f"{path} generado con {len(days)} días")


if __name__ == "__main__":
    main()
