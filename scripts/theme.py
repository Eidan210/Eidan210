#!/usr/bin/env python3
"""Convierte un SVG del README (tema oscuro) a su versión para modo claro.

Uso:
  python scripts/theme.py assets/*.svg --out assets/light
"""
import argparse
import os
import re

# Colores de texto (text, tspan) en modo claro
TEXT = {
    "#F4F3EE": "#1F2328",
    "#E5E2DC": "#24292F",
    "#A8A29E": "#57606A",
    "#8A847D": "#6E7781",
    "#D97757": "#BC5A35",
    "#E8956F": "#BC5A35",
}

# Colores de formas (rect, circle, path, line...) en modo claro
SHAPE = {
    "#141413": "#F6F8FA",
    "#1C1B1A": "#FFFFFF",
    "#2E2A27": "#D0D7DE",
    "#4A4540": "#AFB8C1",
    "#6B645D": "#8C959F",
    "#F4F3EE": "#D8DEE4",  # detalles claros
    # decoración navideña (scripts/navidad.py)
    "#EEF2F7": "#9FB3C8",  # copos de nieve
    "#F1F5F9": "#DCE6F0",  # nieve acumulada
    "#D5DFEA": "#AFC0D1",  # borde de la nieve acumulada
    "#CFE0EE": "#B6CADC",  # carámbanos
    "#E5E2DC": "#D8DEE4",
    "#A8A29E": "#8C959F",
    "#8A847D": "#8C959F",
    # niveles del calendario de contribuciones
    "#262422": "#EBEDF0",
    "#4A2E24": "#F8DCCF",
    "#7A3F2C": "#F0B39A",
    "#B05A3C": "#E38A66",
}

# Trazos claros que deben verse oscuros sobre fondo blanco
STROKE = {"#F4F3EE": "#1F2328"}

TAG = re.compile(r"<(\w+)\b[^>]*>")
COLOR = re.compile(r'(fill|stroke)="(#[0-9A-Fa-f]{6})"')


def to_light(svg: str) -> str:
    def tag(m):
        name, s = m.group(1), m.group(0)
        is_text = name in ("text", "tspan")

        def col(c):
            attr, hexc = c.group(1), c.group(2).upper()
            if attr == "stroke" and hexc in STROKE:
                new = STROKE[hexc]
            elif is_text:
                new = TEXT.get(hexc, hexc)
            else:
                new = SHAPE.get(hexc, hexc)
            return f'{attr}="{new}"'

        return COLOR.sub(col, s)

    return TAG.sub(tag, svg)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in a.files:
        with open(f, encoding="utf-8") as fh:
            s = fh.read()
        with open(os.path.join(a.out, os.path.basename(f)), "w", encoding="utf-8") as fh:
            fh.write(to_light(s))
    print(f"{len(a.files)} archivos en {a.out}")


if __name__ == "__main__":
    main()
