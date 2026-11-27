#!/usr/bin/env python3
"""Genera el QR de la galería con la identidad del CFP 402.

- Puntitos suaves (módulos redondeados) en degradé magenta -> teal.
- Logo del CFP al centro sobre una placa blanca (corrección de errores H).
- Salidas: qr-galeria.svg (vector), qr-galeria.png (2000 px) y qr-galeria.pdf (A6).

Uso:  python3 qr/hacer-qr-galeria.py [url] [nombre]
"""
import base64
import io
import pathlib
import sys

import segno
from PIL import Image, ImageDraw

URL = sys.argv[1] if len(sys.argv) > 1 else "https://califloyd2.github.io/expo-cfp402/"
NOMBRE = sys.argv[2] if len(sys.argv) > 2 else "qr-galeria"
AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
LOGO = RAIZ / "logo-cfp402-720.webp"

MAGENTA = (196, 0, 122)
TEAL = (10, 127, 140)
QUIET = 4          # módulos de margen blanco
RADIO = 0.30       # redondeo de cada módulo (en módulos)
PLACA = 0.23       # lado de la placa del logo (proporción del símbolo)
MARGEN_EXTRA = 0.06  # aire blanco alrededor, proporción del símbolo


def color(t):
    """Degradé diagonal magenta -> teal."""
    t = max(0.0, min(1.0, t))
    return tuple(round(a + (b - a) * t) for a, b in zip(MAGENTA, TEAL))


def matriz():
    qr = segno.make(URL, error="h", micro=False)
    return [list(fila) for fila in qr.matrix]


def logo_png(lado):
    """Logo recortado a un cuadrado, con margen interno, en PNG."""
    im = Image.open(LOGO).convert("RGBA")
    bbox = im.getbbox()
    im = im.crop(bbox)
    w, h = im.size
    lado_src = max(w, h)
    lienzo = Image.new("RGBA", (lado_src, lado_src), (0, 0, 0, 0))
    lienzo.paste(im, ((lado_src - w) // 2, (lado_src - h) // 2))
    return lienzo.resize((lado, lado), Image.LANCZOS)


def render(px):
    """Renderiza el PNG. px = píxeles por módulo."""
    m = matriz()
    n = len(m)
    total = n + QUIET * 2
    lado = round(total * px)
    img = Image.new("RGBA", (lado, lado), (255, 255, 255, 255))
    d = ImageDraw.Draw(img)

    for y, fila in enumerate(m):
        for x, v in enumerate(fila):
            if not v:
                continue
            x0 = (x + QUIET) * px
            y0 = (y + QUIET) * px
            t = (x + y) / (2 * (n - 1))
            d.rounded_rectangle(
                [x0, y0, x0 + px - 1, y0 + px - 1],
                radius=max(1, round(px * RADIO)),
                fill=color(t),
            )

    simbolo = n * px
    centro = lado / 2
    lado_placa = round(simbolo * PLACA)
    r = round(lado_placa * 0.18)
    d.rounded_rectangle(
        [centro - lado_placa / 2, centro - lado_placa / 2,
         centro + lado_placa / 2, centro + lado_placa / 2],
        radius=r, fill=(255, 255, 255, 255),
    )
    lg = logo_png(round(lado_placa * 0.84))
    img.alpha_composite(lg, (round(centro - lg.width / 2), round(centro - lg.height / 2)))
    return img


def svg():
    """Mismo dibujo en SVG, con el logo embebido en base64."""
    m = matriz()
    n = len(m)
    b = QUIET
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="{-b} {-b} {n + 2 * b} {n + 2 * b}" width="100%" height="100%">',
        "<defs>",
        f'<linearGradient id="g" x1="0" y1="0" x2="{n}" y2="{n}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="#{MAGENTA[0]:02x}{MAGENTA[1]:02x}{MAGENTA[2]:02x}"/>'
        f'<stop offset="1" stop-color="#{TEAL[0]:02x}{TEAL[1]:02x}{TEAL[2]:02x}"/>'
        "</linearGradient>",
        "</defs>",
        f'<rect x="{-b}" y="{-b}" width="{n + 2 * b}" height="{n + 2 * b}" fill="#fff"/>',
        '<g fill="url(#g)">',
    ]
    for y, fila in enumerate(m):
        for x, v in enumerate(fila):
            if v:
                d = 0.94
                o = (1 - d) / 2
                partes.append(
                    f'<rect x="{x + o:.3f}" y="{y + o:.3f}" width="{d}" height="{d}" '
                    f'rx="{d * RADIO:.3f}"/>'
                )
    partes.append("</g>")

    lado_placa = n * PLACA
    lg_px = 600
    buf = io.BytesIO()
    logo_png(lg_px).save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    c = n / 2
    partes.append(
        f'<rect x="{c - lado_placa / 2:.3f}" y="{c - lado_placa / 2:.3f}" '
        f'width="{lado_placa:.3f}" height="{lado_placa:.3f}" rx="{lado_placa * 0.18:.3f}" fill="#fff"/>'
    )
    partes.append(
        f'<image x="{c - lado_placa * 0.42:.3f}" y="{c - lado_placa * 0.42:.3f}" '
        f'width="{lado_placa * 0.84:.3f}" height="{lado_placa * 0.84:.3f}" '
        f'xlink:href="data:image/png;base64,{b64}"/>'
    )
    partes.append("</svg>")
    return "\n".join(partes)


def main():
    print("URL:", URL)
    (AQUI / f"{NOMBRE}.svg").write_text(svg(), encoding="utf-8")
    img = render(48)
    lado = 2000
    img = img.resize((lado, lado), Image.LANCZOS)
    img.convert("RGB").save(AQUI / f"{NOMBRE}.png", optimize=True)
    img.convert("RGB").save(AQUI / f"{NOMBRE}.pdf", resolution=400)
    print(f"{NOMBRE}.svg · {NOMBRE}.png · {NOMBRE}.pdf")


if __name__ == "__main__":
    main()
