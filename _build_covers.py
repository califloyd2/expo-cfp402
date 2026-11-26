#!/usr/bin/env python3
import json, os, subprocess, sys
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
PDF_DIR = "/tmp/opencode/expo-pdf"
OUT = os.path.join(BASE, "covers")
PROY = os.path.join(BASE, "proyectos")
os.makedirs(OUT, exist_ok=True)
os.makedirs(PROY, exist_ok=True)

datos = json.load(open(os.path.join(BASE, "datos.json"), encoding="utf-8"))

for d in datos:
    slug = d["slug"]
    src = os.path.join(PDF_DIR, d["src"])
    dest_pdf = os.path.join(PROY, slug + ".pdf")
    if not os.path.exists(dest_pdf):
        subprocess.run(["cp", src, dest_pdf], check=True)
    tmp = f"/tmp/opencode/cv-{slug}"
    subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-scale-to-x", "880", "-scale-to-y", "-1",
                    "-png", dest_pdf, tmp], check=True)
    png = [p for p in os.listdir("/tmp/opencode") if p.startswith(os.path.basename(tmp))]
    png.sort()
    im = Image.open("/tmp/opencode/" + png[0]).convert("RGB")
    # las presentaciones verticales se recortan a 16:9 para que la tarjeta no quede diminuta
    if im.height > im.width:
        alto = int(im.width * 9 / 16)
        arriba = min(int(im.height * 0.06), im.height - alto)
        arriba = max(0, arriba)
        im = im.crop((0, arriba, im.width, arriba + alto))
    d["ratio"] = round(im.width / im.height, 3)
    im.save(os.path.join(OUT, slug + ".webp"), "WEBP", quality=82, method=6)
    for p in png:
        os.remove("/tmp/opencode/" + p)
    print(f"{slug:22s} {im.width}x{im.height} ratio={d['ratio']}")

json.dump(datos, open(os.path.join(BASE, "datos.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
