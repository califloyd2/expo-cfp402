# Expo 2026 — Proyectos finales · CFP N.º 402 Luján

Galería web con las 12 producciones finales del curso **Operador/a en Herramientas de
Marketing y Venta Digital**. Se abre desde el celular sin cuenta, sin app y sin descargar
nada: cada tarjeta muestra la presentación original en PDF.

## Estructura

```
index.html        la página (se genera desde template.html)
estilos.css       estilos
app.js            buscador, filtros y visor
datos.json        datos de cada proyecto (título, estudiante, rubro, bajada)
covers/           tapas de las tarjetas (WebP, 880 px)
proyectos/        los 12 PDF comprimidos para web
fonts/            tipografías (self-hosted, no depende de Google)
logo-cfp402-*.webp  logo con fondo transparente
logos/ba-blanco.svg  logo oficial del Gobierno de la Provincia de Buenos Aires (blanco)
qr/               material para el stand: los dos QR + carteles A4 y A5 imprimibles
```

## Bloque "El curso"

Debajo de la galería hay una sección que presenta el curso: los 5 bloques de contenido
(en base al cronograma, con Meta Ads y Google Ads), un bloque de "para quién es" con el
perfil profesional y el requisito, y una ficha con costo (gratuito, solo cuota de
cooperadora), certificación, duración y consultas (Instagram, teléfono y mail).

La sede y el horario figuran como **"a confirmar"**: la cursada 2027 todavía no tiene
lugar asignado y se avisa por Instagram. La sección está escrita **sin fechas, sin
dirección y sin horario** a propósito: así no queda vieja ni manda gente al lugar
equivocado. Si querés tocar algo, está en `template.html`, dentro de
`<section class="curso">`. El estilo vive en `estilos.css`, bloque "bloque del curso".

## Cómo actualizar el contenido

1. Editá `datos.json` (o reemplazá un PDF en `proyectos/` con el mismo nombre).
2. Regenerá la página:

```bash
python3 build.py
```

3. Si agregás un proyecto nuevo: sumá su PDF en `proyectos/`, su entrada en `datos.json`
y corré `python3 _build_covers.py` (genera la tapa) + `python3 build.py`.

## Cómo publicarlo

### Opción A — GitHub + Vercel (recomendada, se actualiza solo)

1. Creá un repositorio nuevo en GitHub (puede ser privado).
2. Subí **el contenido de esta carpeta** (no la carpeta): `index.html`, `estilos.css`,
   `app.js`, y las carpetas `covers/`, `proyectos/`, `fonts/`, `logos/`, `qr/`.
   Desde la web de GitHub: *Add file → Upload files*, arrastrás todo y confirmás.
3. En [vercel.com](https://vercel.com) → *Add New → Project* → importás ese repositorio.
4. Framework Preset: **Other**. No toques nada más. *Deploy*.
5. Te queda una URL tipo `https://algo.vercel.app`. Esa es la que va en el QR.

> Si en lugar de subir el contenido creás el repo con la carpeta `expo/` adentro, en
> Vercel poné **Root Directory = `expo`**, si no te va a dar 404.

Cada vez que cambies algo en GitHub, Vercel republica solo.

### Opción B — Vercel sin GitHub

```bash
npx vercel --prod
```

Pide login la primera vez y sube la carpeta tal cual.

## QR para el stand

Son **dos QR**, con dos destinos distintos:

| QR | Abre | Para qué |
|---|---|---|
| `qr-trabajos` | la galería de los 12 proyectos | el que está sobre la mesa / las pantallas |
| `qr-curso` | la sección "El curso" (`/#curso`) | el que está donde se explica qué se aprende y cómo inscribirse |

Con la URL final:

```bash
./hacer-qr.sh https://tu-url.vercel.app
```

Genera en `qr/`:

- `cartel-a4.pdf` — **la pieza principal**: A4 con los dos QR juntos, «Qué se aprende» y «Para quién es» (y `.png` para WhatsApp)
- `cartel-a5-trabajos.pdf` — A5 con el QR de los proyectos
- `cartel-a5-curso.pdf` — A5 con el QR del curso
- `qr-trabajos.png|svg` y `qr-curso.png|svg` — los QR sueltos, para flyers, pantalla o lo que armes

Los tres carteles llevan la banda del **Gobierno de la Provincia de Buenos Aires** y el
pie «Dirección de Formación Profesional / Dirección Provincial de Educación Técnico
Profesional», como el flyer oficial.

**Importante:** si después cambiás la URL, volvé a correr el script y reimprimí.
El QR viejo deja de funcionar.

## Peso y límites

- Total de la carpeta: **~50 MB** (12 PDFs = 45 MB, tapas = 376 KB, carteles = 4 MB).
- Archivo más pesado: **9,9 MB**. El que entra a la galería solo baja las tapas
  (~400 KB) y el PDF que abre.
- Límites: GitHub 1 GB por repo y 100 MB por archivo; Vercel Hobby 100 MB de archivos
  estáticos por deploy. Entra cómodo.
