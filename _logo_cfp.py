#!/usr/bin/env python3
"""Saca el fondo tipo 'tablero de ajedrez' del logo del CFP y lo deja en PNG transparente.

- Detecta los dos tonos del fondo (blanco y gris claro), siempre neutros.
- Rellena desde los bordes (flood fill) para no comerse las zonas claras internas.
- Dilata 1 px el recorte para eliminar el halo blanco del borde.
- Suaviza el alfa para que no queden dientes de sierra.
"""
import sys
from collections import deque
from PIL import Image, ImageFilter

SRC = "/run/media/califloyd/HIPER-307/MATERIAS DOCENTE/2026/TRABAJOS FINALES PARA EXPO/721701265_1616809402746000_3668398452841682810_n.jpeg"
OUT = sys.argv[1] if len(sys.argv) > 1 else "logo-cfp402.png"

im = Image.open(SRC).convert("RGB")
w, h = im.size
px = im.load()

# 1. máscara de "posible fondo": claro y neutro
fb = bytearray(w * h)
for y in range(h):
    row = y * w
    for x in range(w):
        r, g, b = px[x, y]
        if r > 210 and g > 210 and b > 210 and max(r, g, b) - min(r, g, b) <= 10:
            fb[row + x] = 1

# 2. flood fill desde el borde
seen = bytearray(w * h)
dq = deque()
for x in range(w):
    for y in (0, h - 1):
        i = y * w + x
        if fb[i] and not seen[i]:
            seen[i] = 1
            dq.append(i)
for y in range(h):
    for x in (0, w - 1):
        i = y * w + x
        if fb[i] and not seen[i]:
            seen[i] = 1
            dq.append(i)

while dq:
    i = dq.popleft()
    x, y = i % w, i // w
    if x > 0:
        j = i - 1
        if fb[j] and not seen[j]:
            seen[j] = 1; dq.append(j)
    if x < w - 1:
        j = i + 1
        if fb[j] and not seen[j]:
            seen[j] = 1; dq.append(j)
    if y > 0:
        j = i - w
        if fb[j] and not seen[j]:
            seen[j] = 1; dq.append(j)
    if y < h - 1:
        j = i + w
        if fb[j] and not seen[j]:
            seen[j] = 1; dq.append(j)

# 3. alfa: fondo -> 0, resto -> 255
alfa = Image.frombytes("L", (w, h), bytes(0 if seen[i] else 255 for i in range(w * h)))

# 4. dilatar el fondo 1 px (recorta el halo claro del borde)
alfa = alfa.filter(ImageFilter.MaxFilter(3))
alfa = alfa.filter(ImageFilter.GaussianBlur(0.6))

# 5. recortar al contenido y exportar
bbox = alfa.getbbox()
salida = im.convert("RGBA")
salida.putalpha(alfa)
salida = salida.crop(bbox)

lado = 900
salida = salida.resize((lado, round(salida.height * lado / salida.width)), Image.LANCZOS)
salida.save(OUT, "PNG", optimize=True)
print(f"{OUT}: {salida.size[0]}x{salida.size[1]}")
