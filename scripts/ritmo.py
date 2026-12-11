#!/usr/bin/env python3
"""Genera assets/ritmo.svg: calendario de contribuciones y pulso semanal.

Uso:
  python scripts/ritmo.py --user Eidan210 --out ritmo.svg          # lee la API de GitHub (GITHUB_TOKEN)
  python scripts/ritmo.py --json contrib.json --out ritmo.svg      # lee [{"date": "AAAA-MM-DD", "count": N}, ...]

Además de ritmo.svg (modo oscuro) escribe ritmo-light.svg (modo claro) en la misma carpeta.

Solo usa la librería estándar de Python.
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import to_light  # noqa: E402

# Paleta del README
BG, PANEL, LINE = "#141413", "#1C1B1A", "#2E2A27"
TEXT, SOFT, MUTED = "#F4F3EE", "#A8A29E", "#8A847D"
ACCENT = "#D97757"
LEVELS = ["#262422", "#4A2E24", "#7A3F2C", "#B05A3C", "#D97757"]
MONO = "font-family: 'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;"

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


def build(days):
    counts = {dt.date.fromisoformat(d["date"]): d["count"] for d in days}
    first, last = min(counts), max(counts)
    total = sum(counts.values())
    active = sorted(d for d, c in counts.items() if c > 0)
    best_day = max(active, key=lambda d: (counts[d], d)) if active else last

    # racha más larga de días seguidos con actividad
    streak = run = 0
    prev = None
    for d in active:
        run = run + 1 if prev and (d - prev).days == 1 else 1
        streak = max(streak, run)
        prev = d

    # cortes de nivel por cuartiles de los días activos
    vals = sorted(counts[d] for d in active) or [1]
    q = lambda p: vals[min(len(vals) - 1, int(p * len(vals)))]
    cuts = [q(0.25), q(0.5), q(0.75)]

    # columnas: semanas que empiezan en domingo
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    n_weeks = (last - start).days // 7 + 1

    W, H = 900, 470
    out = []
    a = out.append
    aria = (f"Ritmo de construcción: {total} contribuciones entre el {fmt(first)} y el {fmt(last)}, "
            f"{len(active)} días activos, mejor día {counts[best_day]} contribuciones, racha más larga {streak} días.")
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="{aria}">')
    a(f"<style>.mono {{ {MONO} }}</style>")
    a(f'<rect width="{W}" height="{H}" rx="12" fill="{BG}"/>')
    a(f'<rect x="6" y="6" width="{W-12}" height="{H-12}" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="1.2"/>')

    # encabezado
    a(f'<text x="30" y="44" class="mono" font-size="20" font-weight="700" fill="{TEXT}">'
      f'<tspan fill="{ACCENT}">❯</tspan> La consistencia siempre vence, dale tiempo.</text>')
    a(f'<text x="30" y="68" class="mono" font-size="12" fill="{MUTED}">'
      f'{fmt(first)} — {fmt(last)} · calendario público de contribuciones de GitHub</text>')

    # cifras
    stats = [
        (str(total), "contribuciones"),
        (str(len(active)), "días activos"),
        (str(counts[best_day]), f"mejor día · {best_day.strftime('%d/%m')}"),
        (f"{streak} días", "racha más larga"),
    ]
    sw = (W - 60 - 3 * 12) / 4
    for i, (big, small) in enumerate(stats):
        x = 30 + i * (sw + 12)
        a(f'<rect x="{x:.1f}" y="86" width="{sw:.1f}" height="58" rx="8" fill="{BG}" stroke="{LINE}" stroke-width="1.2"/>')
        a(f'<text x="{x+16:.1f}" y="114" class="mono" font-size="21" font-weight="700" fill="{ACCENT}">{big}</text>')
        a(f'<text x="{x+16:.1f}" y="133" class="mono" font-size="11.5" fill="{SOFT}">{small}</text>')

    # calendario
    cell, gap = 12, 3
    step = cell + gap
    gx, gy = 72, 186
    month_seen = set()
    for w in range(n_weeks):
        wk = start + dt.timedelta(weeks=w)
        for r in range(7):
            d = wk + dt.timedelta(days=r)
            if d.day == 1 or (w == 0 and r == 0):
                key = (d.year, d.month)
                if key not in month_seen and (w < n_weeks - 2 or d.day == 1):
                    month_seen.add(key)
                    a(f'<text x="{gx + w*step:.1f}" y="{gy-9}" class="mono" font-size="10.5" fill="{MUTED}">{MESES[d.month-1]}</text>')
    for r, lab in ((1, "Lun"), (3, "Mié"), (5, "Vie")):
        a(f'<text x="{gx-30}" y="{gy + r*step + 10}" class="mono" font-size="10.5" fill="{MUTED}">{lab}</text>')
    for w in range(n_weeks):
        for r in range(7):
            d = start + dt.timedelta(weeks=w, days=r)
            if d < first or d > last:
                continue
            c = counts.get(d, 0)
            x, y = gx + w * step, gy + r * step
            a(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[level(c, cuts)]}">'
              f'<title>{d.strftime("%d/%m/%Y")}: {c} contribuciones</title></rect>')
            if d == best_day:
                a(f'<rect x="{x-2}" y="{y-2}" width="{cell+4}" height="{cell+4}" rx="4" fill="none" stroke="{TEXT}" stroke-width="1.4">'
                  f'<animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></rect>')

    ly = gy + 7 * step + 22
    a(f'<rect x="{gx}" y="{ly-10}" width="12" height="12" rx="4" fill="none" stroke="{TEXT}" stroke-width="1.4"/>')
    a(f'<text x="{gx+20}" y="{ly}" class="mono" font-size="11" fill="{SOFT}">mejor día</text>')
    lx = W - 30 - (5 * 16 + 2 * 44)
    a(f'<text x="{lx}" y="{ly}" class="mono" font-size="11" fill="{MUTED}">Menos</text>')
    for i, col in enumerate(LEVELS):
        a(f'<rect x="{lx + 44 + i*16}" y="{ly-10}" width="12" height="12" rx="2.5" fill="{col}"/>')
    a(f'<text x="{lx + 44 + 5*16 + 4}" y="{ly}" class="mono" font-size="11" fill="{MUTED}">Más</text>')

    # pulso semanal: últimas 12 semanas (domingo a sábado)
    py = ly + 22
    a(f'<line x1="30" y1="{py}" x2="{W-30}" y2="{py}" stroke="{LINE}" stroke-width="1.2"/>')
    last_week = last - dt.timedelta(days=(last.weekday() + 1) % 7)
    weeks = []
    for i in range(11, -1, -1):
        ws = last_week - dt.timedelta(weeks=i)
        weeks.append((ws, sum(counts.get(ws + dt.timedelta(days=k), 0) for k in range(7))))
    a(f'<text x="30" y="{py+30}" class="mono" font-size="11.5" font-weight="700" fill="{ACCENT}" letter-spacing="1.5">PULSO SEMANAL</text>')
    a(f'<text x="30" y="{py+56}" class="mono" font-size="20" font-weight="700" fill="{TEXT}">12 semanas</text>')
    a(f'<text x="30" y="{py+78}" class="mono" font-size="11" fill="{MUTED}">{sum(c for _, c in weeks)} contribuciones</text>')
    a(f'<text x="30" y="{py+96}" class="mono" font-size="11" fill="{MUTED}">la última semana va en curso</text>')
    top = max(c for _, c in weeks) or 1
    bx0, bx1 = 250, W - 30
    bw = (bx1 - bx0) / 12
    base = py + 104
    hmax = 62
    for i, (ws, c) in enumerate(weeks):
        h = max(3, round(c / top * hmax)) if c else 3
        x = bx0 + i * bw + bw * 0.2
        w_ = bw * 0.6
        col = ACCENT if c == top else ("#B05A3C" if c else LEVELS[0])
        a(f'<rect x="{x:.1f}" y="{base-h}" width="{w_:.1f}" height="{h}" rx="4" fill="{col}">'
          f'<animate attributeName="height" from="0" to="{h}" dur="0.9s" begin="{i*0.08:.2f}s" fill="freeze"/>'
          f'<animate attributeName="y" from="{base}" to="{base-h}" dur="0.9s" begin="{i*0.08:.2f}s" fill="freeze"/>'
          f'<title>Semana del {ws.strftime("%d/%m")}: {c} contribuciones</title></rect>')
        a(f'<text x="{x + w_/2:.1f}" y="{base-h-7}" class="mono" font-size="11" font-weight="700" '
          f'fill="{TEXT if c else MUTED}" text-anchor="middle">{c}</text>')
        a(f'<text x="{x + w_/2:.1f}" y="{base+17}" class="mono" font-size="10" fill="{MUTED}" text-anchor="middle">{ws.strftime("%d/%m")}</text>')
    a("</svg>")
    return "\n".join(out) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--user", default="Eidan210")
    p.add_argument("--json")
    p.add_argument("--out", default="assets/ritmo.svg")
    args = p.parse_args()
    days = json.load(open(args.json)) if args.json else fetch(args.user)
    if len(days) < 300:
        sys.exit(f"Datos incompletos: solo {len(days)} días")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    svg = build(days)
    root, ext = os.path.splitext(args.out)
    for path, content in ((args.out, svg), (f"{root}-light{ext}", to_light(svg))):
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"{path} generado con {len(days)} días")


if __name__ == "__main__":
    main()
