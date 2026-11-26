#!/usr/bin/env bash
# Uso: ./hacer-qr.sh https://tu-url-final.vercel.app
#
# Genera los QR y las tres piezas imprimibles del stand:
#
#   qr/qr-trabajos.png|svg   -> abre la galería de los 12 proyectos
#   qr/qr-curso.png|svg      -> abre la sección "El curso"
#   qr/cartel-a4.pdf|png     -> A4 con los dos QR juntos (pieza principal)
#   qr/cartel-a5-trabajos.*  -> A5 con el QR de los proyectos
#   qr/cartel-a5-curso.*     -> A5 con el QR del curso
#
# Requiere: python con segno (/tmp/opencode/venv), google-chrome, pdftoppm.
set -euo pipefail

URL="${1:?Falta la URL. Ej: ./hacer-qr.sh https://cfp402-expo.vercel.app}"
BASE="${URL%/}"
DIR="$(cd "$(dirname "$0")" && pwd)"
PY=/tmp/opencode/venv/bin/python
Q="$DIR/qr"
mkdir -p "$Q"

# ---------- 1. los dos QR ----------
"$PY" - "$URL" "$BASE" "$Q" <<'EOF'
import sys, segno
url, base, q = sys.argv[1], sys.argv[2], sys.argv[3]
destinos = {
    "qr-trabajos": url,
    "qr-curso": base + "/#curso",
}
for nombre, destino in destinos.items():
    qr = segno.make(destino, error='q')
    qr.save(f"{q}/{nombre}.svg", dark='#16130f', light=None, border=0, xmldecl=True)
    qr.save(f"{q}/{nombre}.png", dark='#16130f', light='#ffffff', border=4, scale=24)
    print(f"  {nombre}: {destino}")
EOF

# ---------- 2. cartel A4 con los dos QR ----------
google-chrome --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$Q/cartel-a4.pdf" "file://$Q/cartel-a4.html" >/dev/null 2>&1
pdftoppm -r 200 -png -singlefile "$Q/cartel-a4.pdf" "$Q/cartel-a4"

# ---------- 3. dos A5, uno por destino ----------
"$PY" - "$Q" <<'EOF'
import pathlib, sys
q = pathlib.Path(sys.argv[1])
base = (q / "cartel-a5.html").read_text(encoding="utf-8")

piezas = {
    "trabajos": dict(
        etiqueta="01 / Los trabajos",
        titulo="Doce proyectos,<br><em>doce emprendimientos</em>",
        baja="Producciones finales de la cursada, para leer completas desde el celular.",
        qr="qr-trabajos.png",
        datos="<span><b>Gratuito</b> · con certificado</span>"
              "<span>@cfp_402_lujan</span>",
    ),
    "curso": dict(
        etiqueta="02 / El curso",
        titulo="Todo esto se aprende<br><em>en el CFP 402</em>",
        baja="Operador/a en Herramientas de Marketing y Venta Digital: 27 encuentros, "
             "con tu emprendimiento como caso real.",
        qr="qr-curso.png",
        datos="<span><b>27 encuentros</b> con práctica en cada clase</span>"
              "<span>Sede y horario: a confirmar</span>"
              "<span>Info: @cfp_402_lujan</span>",
    ),
}

for nombre, p in piezas.items():
    html = (base
            .replace("__ETIQUETA__", p["etiqueta"])
            .replace("__TITULO__", p["titulo"])
            .replace("__BAJA__", p["baja"])
            .replace("__QR__", p["qr"])
            .replace("__DATOS__", p["datos"]))
    (q / f"cartel-a5-{nombre}.html").write_text(html, encoding="utf-8")
EOF

for pieza in trabajos curso; do
  google-chrome --headless=new --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="$Q/cartel-a5-$pieza.pdf" "file://$Q/cartel-a5-$pieza.html" >/dev/null 2>&1
  pdftoppm -r 200 -png -singlefile "$Q/cartel-a5-$pieza.pdf" "$Q/cartel-a5-$pieza"
done

echo
echo "Listo en $Q"
ls -1sh "$Q" | sed 's/^/  /'
