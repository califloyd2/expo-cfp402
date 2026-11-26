#!/usr/bin/env python3
"""Genera index.html a partir de template.html + datos.json."""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
datos = json.load(open(os.path.join(BASE, "datos.json"), encoding="utf-8"))
tpl = open(os.path.join(BASE, "template.html"), encoding="utf-8").read()

html = tpl.replace("__DATOS__", json.dumps(datos, ensure_ascii=False, separators=(",", ":")))
open(os.path.join(BASE, "index.html"), "w", encoding="utf-8").write(html)
print("index.html generado con", len(datos), "proyectos")
