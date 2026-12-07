# -*- coding: utf-8 -*-
"""Genera catalogo.html + una pagina por producto (28) para la landing de Bakhoor.
Sin fotos reales todavia -> usa un placeholder de marca (bottle-icon + patron),
nunca una foto generica haciendose pasar por el producto real."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # raíz del repo (donde vive index.html)
PROD_DIR = OUT / "producto"
PROD_DIR.mkdir(parents=True, exist_ok=True)

# Número de WhatsApp de ventas (formato internacional, sin "+" ni espacios).
# Cambiarlo aquí y en index.html (busca "wa.me/") y volver a correr este script.
WHATSAPP = "584246969440"
# Dominio público del sitio. Si se compra un dominio propio, cambiar solo esta línea
# (y las mismas URLs en index.html, sitemap.xml y robots.txt).
SITE = "https://bakhoor-ruby.vercel.app"
OG_IMAGE = f"{SITE}/og-image.png"

# --- Stock ---
# `stock` de cada producto = unidades disponibles. Arrancó con las cantidades de la
# factura Shoppex #5678030; actualizarlo a mano cada vez que se venda una pieza y
# volver a correr este script. Con stock entre 1 y ULTIMAS_UNIDADES_MAX se muestra la
# etiqueta "Últimas unidades"; con 0 se muestra "Agotado".
ULTIMAS_UNIDADES_MAX = 4

# --- Género ---
GENEROS = {"hombre": "Hombre", "mujer": "Mujer", "unisex": "Unisex"}

# --- Fotos reales ---
# Para publicar la foto real de un producto, guardarla en assets/productos/ con el
# mismo nombre que su página (ej. assets/productos/lattafa-asad-22.jpg). Si no hay
# foto se sigue usando el marcador de marca; nunca una foto genérica.
FOTOS_DIR = Path(__file__).resolve().parent.parent / "assets" / "productos"
FOTO_EXTS = (".webp", ".jpg", ".jpeg", ".png")

# Formas de pago que se muestran en la web (solo el nombre; los datos de cuenta se dan por WhatsApp).
# Mantener igual a la lista de index.html (sección "Formas de pago").
PAGOS = ["Pago Móvil", "Zelle", "Binance (USDT)", "Efectivo en dólares"]

def lista_pagos():
    return " · ".join(PAGOS)

PRODUCTOS = [
    dict(stock=2, genero="hombre", marca="Afnan", nombre="9pm", tam="3.4oz EDP Hombre", precio=45, apodo="El nocturno intenso",
         notas="Oriental amaderado: canela y frutas rojas de salida, oud y vainilla de fondo."),
    dict(stock=2, genero="mujer", marca="Afnan", nombre="9am", tam="3.4oz EDP Mujer", precio=40, apodo="El fresco de día",
         notas="Floral afrutado: bergamota y pera, con un fondo cálido de sándalo."),
    dict(stock=3, genero="hombre", marca="Armaf", nombre="Club de Nuit Intense", tam="3.6oz EDT Hombre", precio=55, apodo="El clásico de la casa",
         notas="Afrutado-especiado: piña y manzana de salida, abedul ahumado de fondo."),
    dict(stock=2, genero="mujer", marca="Armaf", nombre="Club de Nuit", tam="3.6oz EDP Mujer", precio=50, apodo="Su versión femenina",
         notas="Floral-frutal con un fondo amaderado suave — la versión femenina de la línea insignia."),
    dict(stock=2, genero="hombre", marca="Armaf", nombre="Odyssey Mandarin Sky", tam="3.4oz EDP Hombre", precio=45, apodo="Cítrico y fresco",
         notas="Cítrico-amaderado: mandarina fresca con fondo de cedro y almizcle."),
    dict(stock=1, genero="hombre", marca="Armaf", nombre="Club de Nuit Iconic Blue", tam="3.6oz EDP Hombre", precio=65, apodo="El acuático",
         notas="Acuático-aromático: notas marinas frescas sobre un fondo amaderado limpio."),
    dict(stock=2, genero="unisex", marca="Armaf", nombre="Club de Nuit Untold", tam="3.6oz EDP Unisex", precio=70, apodo="El más intenso",
         notas="Especiado-ambarado — la versión más intensa y unisex de la familia Club de Nuit."),
    dict(stock=2, genero="mujer", marca="Armaf", nombre="Club de Nuit Extrait", tam="70ml Extrait de Parfum Mujer", precio=50, apodo="Máxima duración",
         notas="Concentración extrait de la línea Club de Nuit — mayor duración y proyección."),
    dict(stock=2, genero="hombre", marca="Armaf", nombre="Odyssey Mandarin Sky Elixir", tam="3.4oz EDP Hombre", precio=50, apodo="Versión concentrada",
         notas="La versión elixir del Mandarin Sky original: más concentrada e intensa."),
    dict(stock=2, genero="hombre", marca="Armaf", nombre="Club de Nuit Intense", tam="Set de viaje (mini + gel + body spray)", precio=70, apodo="Para llevar a todos lados",
         notas="El Club de Nuit Intense en formato de viaje completo."),
    dict(stock=1, genero="mujer", marca="Armaf", nombre="Odyssey Candee", tam="Set completo Mujer (EDT + loción + deo + shampoo)", precio=40, apodo="El dulce completo",
         notas="Gourmand dulce: notas de caramelo y frutas blancas, set de cuidado completo."),
    dict(stock=2, genero="unisex", marca="Fragaby", nombre="Fragaby 2", tam="100ml EDP", precio=40, apodo="El económico de firma",
         notas="Amaderado especiado de firma propia — alternativa económica de proyección duradera."),
    dict(stock=2, genero="hombre", marca="Armaf", nombre="Club de Nuit Intense Overdose", tam="3.4oz Extrait de Parfum", precio=85, apodo="El más fuerte de todos",
         notas="La versión más concentrada e intensa de toda la familia Club de Nuit."),
    dict(stock=2, genero="hombre", marca="Fragrance World", nombre="Liquid Brun", tam="100ml EDP (by French Avenue)", precio=60, apodo="Cuero y especias",
         notas="Amaderado oriental profundo, inspirado en las fragancias árabes clásicas de cuero y especias."),
    dict(stock=2, genero="unisex", marca="Fragrance World", nombre="Aether", tam="3.4oz EDP Unisex", precio=60, apodo="El unisex versátil",
         notas="Fresco-amaderado unisex, versátil para uso diario."),
    dict(stock=2, genero="hombre", marca="Lattafa", nombre="Pride King of Arabia", tam="3.4oz EDP Hombre", precio=45, apodo="Dulce y real",
         notas="Oriental dulce: azafrán y miel de salida, oud y ámbar de fondo."),
    dict(stock=2, genero="unisex", marca="Lattafa", nombre="Asad Elixir", tam="3.4oz EDP Unisex", precio=50, apodo="El Asad más intenso",
         notas="Versión concentrada del clásico Asad — más intensa y de mayor duración."),
    dict(stock=2, genero="mujer", marca="Lattafa", nombre="Badee Al Oud Noble Blush", tam="Set (100ml EDP + 200ml spray corporal)", precio=45, apodo="Floral con oud",
         notas="Floral afrutado con un fondo de oud, en formato perfume + spray corporal."),
    dict(stock=2, genero="unisex", marca="Lattafa", nombre="Yara Moi", tam="3.4oz EDP Unisex", precio=40, apodo="Yara, para todos",
         notas="Floral dulce: vainilla y frutas blancas — la versión unisex de Yara."),
    dict(stock=1, genero="unisex", marca="Lattafa", nombre="Khamrah Qahwa", tam="3.4oz EDP Unisex", precio=50, apodo="Notas de café",
         notas="Gourmand especiado: notas de café y canela sobre un fondo ambarado."),
    dict(stock=1, genero="mujer", marca="Lattafa", nombre="Badee Al Oud Noble Blush", tam="3.4oz EDP Mujer", precio=40, apodo="El floral con fondo de oud",
         notas="Floral afrutado con fondo de oud — la versión femenina de la línea."),
    dict(stock=4, genero="hombre", marca="Lattafa", nombre="Asad", tam="3.4oz EDP Hombre", precio=40, apodo="El más pedido de Lattafa",
         notas="Amaderado especiado clásico — el Lattafa para hombre que más se repite en los pedidos."),
    dict(stock=2, genero="mujer", marca="Lattafa", nombre="Yara", tam="Set (100ml EDP + 200ml spray corporal)", precio=45, apodo="El floral best-seller",
         notas="El floral más vendido de Lattafa, en formato perfume + spray corporal."),
    dict(stock=2, genero="unisex", marca="Maison Alhambra", nombre="Philos Centro", tam="3.4oz EDP Unisex", precio=20, apodo="El ligero de diario",
         notas="Fresco cítrico-amaderado, ligero y versátil para uso diario."),
    dict(stock=2, genero="mujer", marca="Rasasi", nombre="Shuhrah", tam="3.0oz EDP Mujer", precio=25, apodo="Suave y floral",
         notas="Floral afrutado suave, ideal para el día."),
    dict(stock=2, genero="hombre", marca="Rasasi", nombre="Shuhrah", tam="3.0oz EDP Hombre", precio=30, apodo="Fresco y amaderado",
         notas="Amaderado fresco — la versión masculina de Shuhrah."),
    dict(stock=2, genero="hombre", marca="Rasasi", nombre="Hawas", tam="3.4oz EDP Hombre", precio=55, apodo="El favorito clásico",
         notas="Amaderado-acuático: manzana y bergamota de salida, ámbar y almizcle de fondo."),
    dict(stock=3, genero="mujer", marca="Rasasi", nombre="Hawas Diva", tam="3.4oz EDP Mujer", precio=60, apodo="Su versión femenina",
         notas="Floral oriental intenso — la versión femenina de Hawas, con más dulzura."),
]

def slugify(s):
    s = s.lower()
    s = (s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u"))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s

for i, p in enumerate(PRODUCTOS, start=1):
    p["num"] = i
    p["slug"] = slugify(f"{p['marca']}-{p['nombre']}-{i}")
    assert p["genero"] in GENEROS, p
    p["foto"] = next((f"assets/productos/{p['slug']}{ext}" for ext in FOTO_EXTS
                      if (FOTOS_DIR / f"{p['slug']}{ext}").exists()), None)


def etiqueta_stock_html(p):
    """Etiqueta de disponibilidad: '' si hay stock normal."""
    n = p["stock"]
    if n <= 0:
        return '<span class="etq-stock agotado">Agotado</span>'
    if n <= ULTIMAS_UNIDADES_MAX:
        texto = "Última unidad" if n == 1 else f"Últimas {n} unidades"
        return f'<span class="etq-stock">{texto}</span>'
    return ""


def tam_con_genero(p):
    g = GENEROS[p["genero"]]
    return p["tam"] if g.lower() in p["tam"].lower() else f"{p['tam']} · {g}"


def foto_html(p, base, pattern_id):
    if p["foto"]:
        alt = f"{p['marca']} {p['nombre']} — foto real"
        return f'<div class="img-real"><img src="{base}{p["foto"]}" alt="{alt}" loading="lazy"></div>'
    return placeholder_html(pattern_id)

CSS_COMUN = """
:root {
  --bkh-negro: #0B0B0D; --bkh-negro-2: #151217;
  --bkh-oro: #C9A24B; --bkh-oro-claro: #E7C874;
  --bkh-burdeos: #6B1E2B; --bkh-crema: #F5EDE0; --bkh-texto-suave: #4a4640;
}
* { box-sizing: border-box; -webkit-font-smoothing: antialiased; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--bkh-crema); color: var(--bkh-negro); font-family: 'Inter', sans-serif; line-height: 1.5; }
h1, h2, h3 { font-family: 'Playfair Display', serif; font-weight: 600; margin: 0; }
a { color: inherit; }
.wrap { max-width: 1120px; margin: 0 auto; padding: 0 28px; }
header { position: sticky; top: 0; z-index: 20; background: var(--bkh-negro); border-bottom: 1px solid rgba(201,162,75,.25); }
header .wrap { display: flex; align-items: center; justify-content: space-between; padding: 14px 28px; gap: 12px; flex-wrap: wrap; }
.brand { display: flex; align-items: center; gap: 10px; }
.brand img { width: 34px; height: 34px; border-radius: 50%; display: block; }
.brand .marca { color: var(--bkh-oro-claro); font-family: 'Playfair Display', serif; font-size: 21px; letter-spacing: .05em; }
nav { display: flex; gap: 26px; }
nav a { color: var(--bkh-crema); text-decoration: none; font-size: 14px; font-weight: 500; }
nav a:hover { color: var(--bkh-oro-claro); }
.btn-wsp { background: var(--bkh-oro); color: var(--bkh-negro); padding: 10px 22px; border-radius: 2px; font-weight: 700; font-size: 14px; text-decoration: none; display: inline-block; white-space: nowrap; }
.btn-wsp:hover { background: var(--bkh-oro-claro); }
footer { background: var(--bkh-negro); color: rgba(245,237,224,.55); padding: 26px 0; font-size: 13px; }
footer .wrap { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
footer a { color: var(--bkh-oro); text-decoration: none; }
.etq-stock { display: inline-block; font-size: 10.5px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; color: var(--bkh-crema); background: var(--bkh-burdeos); padding: 4px 9px; border-radius: 2px; white-space: nowrap; }
.etq-stock.agotado { background: var(--bkh-texto-suave); }
.wsp-flotante { display: none; }
@media (max-width: 760px) {
  nav { display: none; } .btn-wsp { padding: 9px 16px; font-size: 13px; } footer .wrap { flex-direction: column; text-align: center; }
  .wsp-flotante { display: flex; align-items: center; justify-content: center; position: fixed; right: 18px; bottom: 18px; z-index: 50;
    width: 58px; height: 58px; border-radius: 50%; background: var(--bkh-oro); color: var(--bkh-negro);
    box-shadow: 0 6px 18px rgba(11,11,13,.35); border: 1px solid var(--bkh-oro-claro); text-decoration: none; }
  .wsp-flotante:active { background: var(--bkh-oro-claro); }
  .wsp-flotante svg { width: 28px; height: 28px; }
  footer { padding-bottom: 90px; }
}
"""

HEAD_COMUN = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" type="image/png" sizes="32x32" href="{base}favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="{base}apple-touch-icon.png">
<meta name="theme-color" content="#0B0B0D">
<!-- Vercel Web Analytics (se activa en Vercel → proyecto bakhoor → Analytics) -->
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>"""

HEADER_HTML = """<header>
  <div class="wrap">
    <div class="brand"><img src="{base}apple-touch-icon.png" alt="Bakhoor" width="34" height="34"><span class="marca">Bakhoor</span></div>
    <nav>
      <a href="{base}index.html#historia">Nosotros</a>
      <a href="{base}index.html#como-comprar">Cómo comprar</a>
      <a href="{base}catalogo.html">Catálogo</a>
      <a href="{base}index.html#zonas">Zonas de entrega</a>
    </nav>
    <a class="btn-wsp" href="https://wa.me/{wsp}?text={wsp_texto}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a>
  </div>
</header>"""

FOOTER_HTML = """<footer>
  <div class="wrap">
    <span>Bakhoor — Perfumería árabe · Caracas y Punto Fijo</span>
    <a href="https://wa.me/{wsp}?text={wsp_texto}" target="_blank" rel="noopener">WhatsApp</a>
  </div>
</footer>
<a class="wsp-flotante" href="https://wa.me/{wsp}?text={wsp_texto}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20Z"/>
    <path d="M9.2 9.1c.2 2.3 2.4 4.6 4.8 5 .5.1 1.4-.6 1.5-1.1l-1.6-.9-.8.8c-.9-.4-1.7-1.2-2.1-2.1l.8-.8-.8-1.6c-.5 0-1.8.3-1.8.7Z"/>
  </svg>
</a>"""

# Ícono de botella (línea, mismo lenguaje de marca) + patrón geométrico de fondo,
# como marcador de producto -- nunca una foto genérica haciéndose pasar por la pieza real.
def placeholder_html(pattern_id):
    return f"""<div class="img-placeholder">
  <svg class="patron-svg" viewBox="0 0 300 300">
    <defs>
      <pattern id="{pattern_id}" width="42" height="42" patternUnits="userSpaceOnUse">
        <path d="M21 2 L40 21 L21 40 L2 21 Z" fill="none" stroke="#C9A24B" stroke-width="1" opacity=".45"/>
        <circle cx="21" cy="21" r="2.2" fill="#C9A24B" opacity=".45"/>
      </pattern>
      <radialGradient id="fade-{pattern_id}" cx="50%" cy="50%" r="50%">
        <stop offset="45%" stop-color="white" stop-opacity="1"/>
        <stop offset="100%" stop-color="white" stop-opacity="0"/>
      </radialGradient>
      <mask id="mask-{pattern_id}"><rect width="300" height="300" fill="url(#fade-{pattern_id})"/></mask>
    </defs>
    <rect width="300" height="300" fill="url(#{pattern_id})" mask="url(#mask-{pattern_id})"/>
  </svg>
  <svg class="botella" viewBox="0 0 100 160" fill="none" stroke="#E7C874" stroke-width="1.4" stroke-linejoin="round">
    <rect x="35" y="8" width="30" height="13" rx="2"/>
    <rect x="42" y="21" width="16" height="9"/>
    <path d="M31 32 h38 l5 13 v98 a6 6 0 0 1-6 6 h-36 a6 6 0 0 1-6-6 v-98 Z"/>
    <line x1="31" y1="68" x2="69" y2="68" stroke-opacity=".6"/>
  </svg>
  <span class="placeholder-nota">Foto real disponible al escribirnos</span>
</div>"""

CATALOGO_CSS = """
.cat-header { background: var(--bkh-negro); color: var(--bkh-crema); padding: 60px 0 44px; text-align: center; }
.cat-header .kicker { color: var(--bkh-oro); font-size: 13px; font-weight: 700; letter-spacing: .3em; text-transform: uppercase; margin-bottom: 14px; }
.cat-header h1 { font-size: 38px; color: var(--bkh-oro-claro); }
.cat-header p { color: rgba(245,237,224,.75); max-width: 520px; margin: 16px auto 0; }
.cat-grid { padding: 60px 0 90px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 0; border-top: 1px solid rgba(11,11,13,.12); border-left: 1px solid rgba(11,11,13,.12); }
.cat-item { border-right: 1px solid rgba(11,11,13,.12); border-bottom: 1px solid rgba(11,11,13,.12); padding: 26px 22px; text-decoration: none; color: var(--bkh-negro); display: block; }
.cat-item:hover { background: rgba(201,162,75,.08); }
.cat-item .no { font-family: 'Playfair Display', serif; font-style: italic; font-size: 13px; color: var(--bkh-oro); }
.cat-item .marca-mini { font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: var(--bkh-burdeos); margin: 10px 0 6px; }
.cat-item h3 { font-size: 20px; margin-bottom: 4px; }
.cat-item .tam { font-size: 12.5px; color: var(--bkh-texto-suave); margin-bottom: 14px; }
.cat-item .precio { font-family: 'Playfair Display', serif; font-size: 20px; }
.cat-header .tasa-bcv-nota { color: rgba(245,237,224,.6); margin-top: 14px; }
.cat-item .fila-sup { display: flex; justify-content: space-between; align-items: center; gap: 8px; min-height: 22px; }
.cat-item .thumb { display: block; width: 100%; aspect-ratio: 1/1; object-fit: cover; margin: 12px 0 4px; background: var(--bkh-negro); }
.cat-item.agotado { opacity: .55; }
.cat-item[hidden] { display: none; }
.filtros { padding: 34px 0 0; display: flex; flex-wrap: wrap; gap: 18px 34px; align-items: flex-end; }
.filtro-grupo .etq { font-size: 11px; letter-spacing: .18em; text-transform: uppercase; color: var(--bkh-burdeos); font-weight: 700; margin-bottom: 8px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; }
.chip { font: inherit; font-size: 13.5px; font-weight: 500; padding: 7px 16px; border: 1px solid rgba(11,11,13,.25); background: transparent; color: var(--bkh-negro); border-radius: 2px; cursor: pointer; }
.chip:hover { border-color: var(--bkh-oro); }
.chip[aria-pressed="true"] { background: var(--bkh-negro); color: var(--bkh-oro-claro); border-color: var(--bkh-negro); }
.filtro-grupo select { font: inherit; font-size: 14px; padding: 7px 12px; border: 1px solid rgba(11,11,13,.25); background: var(--bkh-crema); border-radius: 2px; min-width: 200px; }
.filtros-resumen { padding: 18px 0 0; font-size: 13.5px; color: var(--bkh-texto-suave); }
.filtros-resumen button { font: inherit; background: none; border: 0; color: var(--bkh-burdeos); text-decoration: underline; cursor: pointer; padding: 0 0 0 8px; }
.sin-resultados { padding: 50px 0 90px; text-align: center; color: var(--bkh-texto-suave); }
.cat-grid { padding-top: 0; margin-top: 22px; }
@media (max-width: 860px) { .cat-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 560px) { .cat-grid { grid-template-columns: 1fr; } .filtro-grupo select { width: 100%; } .filtros { flex-direction: column; align-items: stretch; } }
"""

PRODUCTO_CSS = """
.migas { padding: 18px 0; font-size: 13px; color: var(--bkh-texto-suave); }
.migas a { color: var(--bkh-burdeos); text-decoration: none; }
.ficha { padding: 20px 0 70px; display: grid; grid-template-columns: .85fr 1fr; gap: 56px; align-items: start; }
.img-placeholder {
  position: relative; aspect-ratio: 1/1.1; background: var(--bkh-negro);
  display: flex; align-items: center; justify-content: center; overflow: hidden;
  border: 1px solid rgba(201,162,75,.3);
}
.img-real { aspect-ratio: 1/1.1; background: var(--bkh-negro); border: 1px solid rgba(201,162,75,.3); overflow: hidden; }
.img-real img { width: 100%; height: 100%; object-fit: cover; display: block; }
.ficha-info .etq-stock { font-size: 12px; margin-bottom: 14px; }
.img-placeholder .patron-svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.img-placeholder .botella { position: relative; width: 90px; height: 144px; z-index: 2; }
.img-placeholder .placeholder-nota {
  position: absolute; bottom: 16px; left: 0; right: 0; text-align: center;
  font-size: 11.5px; letter-spacing: .04em; color: rgba(245,237,224,.55); z-index: 2;
}
.ficha-info .marca-mini { font-size: 13px; letter-spacing: .18em; text-transform: uppercase; color: var(--bkh-burdeos); font-weight: 700; margin-bottom: 10px; }
.ficha-info h1 { font-size: 40px; line-height: 1.1; }
.ficha-info .tam { font-size: 15px; color: var(--bkh-texto-suave); margin: 8px 0 4px; }
.ficha-info .apodo { font-family: 'Playfair Display', serif; font-style: italic; font-size: 19px; color: var(--bkh-burdeos); margin: 4px 0 22px; }
.ficha-info .notas { font-size: 16px; color: var(--bkh-texto-suave); max-width: 480px; margin-bottom: 26px; }
.ficha-info .precio { font-family: 'Playfair Display', serif; font-size: 34px; margin-bottom: 22px; }
.ficha-info .btn-wsp { font-size: 15px; padding: 14px 30px; }
.ficha-info .pagos { font-size: 14px; color: var(--bkh-texto-suave); margin: 18px 0 4px; max-width: 480px; }
.ficha-info .pagos strong { color: var(--bkh-negro); font-weight: 600; }
.relacionados { padding: 0 0 80px; }
.relacionados h2 { font-size: 24px; margin-bottom: 26px; }
.rel-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }
.rel-card { border: 1px solid rgba(11,13,13,.12); padding: 20px; text-decoration: none; color: var(--bkh-negro); display: block; }
.rel-card:hover { background: rgba(201,162,75,.08); }
.rel-card .marca-mini { font-size: 11px; letter-spacing: .14em; text-transform: uppercase; color: var(--bkh-burdeos); }
.rel-card h3 { font-size: 18px; margin: 6px 0 4px; }
.rel-card .precio { font-family: 'Playfair Display', serif; font-size: 17px; }
@media (max-width: 860px) { .ficha { grid-template-columns: 1fr; gap: 30px; } .rel-grid { grid-template-columns: 1fr; } }
"""

def wsp_link(texto):
    import urllib.parse
    return urllib.parse.quote(texto)

PAGE_TMPL = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Bakhoor">
<meta property="og:locale" content="es_VE">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_image}">
{extra_head}
{head_comun}
<style>{css_comun}{css_extra}</style>
</head>
<body>
{header}
{body}
{footer}
<script src="{base}assets/precio-bs.js" data-base="{base}" defer></script>
</body>
</html>
"""

# ---------- Página de catálogo ----------
items_html = []
for p in PRODUCTOS:
    thumb = (f'<img class="thumb" src="{p["foto"]}" alt="{p["marca"]} {p["nombre"]}" loading="lazy">'
             if p["foto"] else "")
    clase = "cat-item agotado" if p["stock"] <= 0 else "cat-item"
    items_html.append(f"""<a class="{clase}" href="producto/{p['slug']}.html" data-genero="{p['genero']}" data-marca="{slugify(p['marca'])}">
  <div class="fila-sup"><span class="no">Nº {p['num']:02d}</span>{etiqueta_stock_html(p)}</div>{thumb}
  <div class="marca-mini">{p['marca']}</div>
  <h3>{p['nombre']}</h3>
  <div class="tam">{tam_con_genero(p)}</div>
  <div class="precio">${p['precio']}</div>
</a>""")

marcas = sorted({p["marca"] for p in PRODUCTOS})
chips_genero = '<button type="button" class="chip" data-genero="" aria-pressed="true">Todos</button>' + "".join(
    f'<button type="button" class="chip" data-genero="{g}" aria-pressed="false">{nombre}</button>'
    for g, nombre in GENEROS.items())
opciones_marca = '<option value="">Todas las marcas</option>' + "".join(
    f'<option value="{slugify(m)}">{m} ({sum(1 for p in PRODUCTOS if p["marca"] == m)})</option>' for m in marcas)

FILTROS_JS = """<script>
(function () {
  var items = Array.prototype.slice.call(document.querySelectorAll('.cat-item'));
  var chips = Array.prototype.slice.call(document.querySelectorAll('.chip[data-genero]'));
  var selMarca = document.getElementById('filtro-marca');
  var resumen = document.getElementById('filtros-conteo');
  var limpiar = document.getElementById('filtros-limpiar');
  var vacio = document.getElementById('sin-resultados');
  var estado = { genero: '', marca: '' };

  function leerURL() {
    var q = new URLSearchParams(location.search);
    estado.genero = q.get('genero') || '';
    estado.marca = q.get('marca') || '';
  }
  function escribirURL() {
    var q = new URLSearchParams();
    if (estado.genero) q.set('genero', estado.genero);
    if (estado.marca) q.set('marca', estado.marca);
    var s = q.toString();
    history.replaceState(null, '', location.pathname + (s ? '?' + s : ''));
  }
  function aplicar() {
    var visibles = 0;
    items.forEach(function (el) {
      var ok = (!estado.genero || el.dataset.genero === estado.genero) &&
               (!estado.marca || el.dataset.marca === estado.marca);
      el.hidden = !ok;
      if (ok) visibles++;
    });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.dataset.genero === estado.genero)); });
    selMarca.value = estado.marca;
    resumen.textContent = visibles === items.length
      ? 'Mostrando las ' + items.length + ' fragancias'
      : 'Mostrando ' + visibles + ' de ' + items.length + ' fragancias';
    limpiar.hidden = !(estado.genero || estado.marca);
    vacio.hidden = visibles !== 0;
  }
  chips.forEach(function (c) {
    c.addEventListener('click', function () { estado.genero = c.dataset.genero; escribirURL(); aplicar(); });
  });
  selMarca.addEventListener('change', function () { estado.marca = selMarca.value; escribirURL(); aplicar(); });
  limpiar.addEventListener('click', function () { estado.genero = ''; estado.marca = ''; escribirURL(); aplicar(); });
  leerURL();
  if (!Array.prototype.some.call(selMarca.options, function (o) { return o.value === estado.marca; })) estado.marca = '';
  aplicar();
})();
</script>"""

catalogo_body = f"""<section class="cat-header">
  <div class="wrap">
    <div class="kicker">Catálogo completo</div>
    <h1>{len(PRODUCTOS)} fragancias, un pedido a la vez</h1>
    <p>Cada pieza en esta lista viene del mismo pedido mayorista real. Escríbenos por cualquiera para confirmar disponibilidad y foto real.</p>
    <p class="tasa-bcv-nota"></p>
  </div>
</section>
<section class="wrap">
  <div class="filtros" role="group" aria-label="Filtrar catálogo">
    <div class="filtro-grupo">
      <div class="etq">Para</div>
      <div class="chips">{chips_genero}</div>
    </div>
    <div class="filtro-grupo">
      <label class="etq" for="filtro-marca">Marca</label>
      <select id="filtro-marca">{opciones_marca}</select>
    </div>
  </div>
  <div class="filtros-resumen" aria-live="polite"><span id="filtros-conteo">Mostrando las {len(PRODUCTOS)} fragancias</span><button type="button" id="filtros-limpiar" hidden>Quitar filtros</button></div>
  <div class="cat-grid">
    {''.join(items_html)}
  </div>
  <p class="sin-resultados" id="sin-resultados" hidden>No hay fragancias con esa combinación. Prueba otra marca o escríbenos: te buscamos algo parecido.</p>
</section>
{FILTROS_JS}"""

catalogo_html = PAGE_TMPL.format(
    title="Catálogo completo — Bakhoor Perfumería Árabe",
    description=f"Las {len(PRODUCTOS)} fragancias árabes originales disponibles ahora en Bakhoor: Afnan, Armaf, Lattafa, Rasasi y más. Precios y notas por pieza.",
    canonical=f"{SITE}/catalogo.html",
    og_type="website", og_image=OG_IMAGE,
    extra_head="",
    base="",
    head_comun=HEAD_COMUN.format(base=""),
    css_comun=CSS_COMUN, css_extra=CATALOGO_CSS,
    header=HEADER_HTML.format(base="", wsp=WHATSAPP, wsp_texto=wsp_link("Hola Bakhoor, quiero ver el catálogo completo")),
    body=catalogo_body,
    footer=FOOTER_HTML.format(wsp=WHATSAPP, wsp_texto=wsp_link("Hola Bakhoor, quiero ver el catálogo completo")),
)
(OUT / "catalogo.html").write_text(catalogo_html, encoding="utf-8")

# ---------- Páginas de producto ----------
for p in PRODUCTOS:
    relacionados = [q for q in PRODUCTOS if q["marca"] == p["marca"] and q["slug"] != p["slug"]][:3]
    if len(relacionados) < 3:
        otros = [q for q in PRODUCTOS if q["slug"] != p["slug"] and q not in relacionados]
        relacionados += otros[: 3 - len(relacionados)]

    rel_html = "".join(f"""<a class="rel-card" href="{r['slug']}.html">
      <div class="marca-mini">{r['marca']}</div>
      <h3>{r['nombre']}</h3>
      <div class="precio">${r['precio']}</div>
    </a>""" for r in relacionados)

    # Mensaje que llega escrito al abrir WhatsApp desde la ficha: perfume, presentación y precio.
    wsp_texto = wsp_link(f"Hola Bakhoor, me interesa el {p['marca']} {p['nombre']}, {p['tam']}, de ${p['precio']}. ¿Está disponible?")

    body = f"""<div class="wrap">
  <div class="migas"><a href="../index.html">Inicio</a> / <a href="../catalogo.html">Catálogo</a> / {p['marca']} {p['nombre']}</div>
  <div class="ficha">
    {foto_html(p, '../', 'p' + str(p['num']))}
    <div class="ficha-info">
      <div class="marca-mini">{p['marca']} · Nº {p['num']:02d} · {GENEROS[p['genero']]}</div>
      {etiqueta_stock_html(p)}
      <h1>{p['nombre']}</h1>
      <div class="tam">{p['tam']}</div>
      <div class="apodo">{p['apodo']}</div>
      <p class="notas">{p['notas']}</p>
      <div class="precio">${p['precio']}</div>
      <a class="btn-wsp" href="https://wa.me/{WHATSAPP}?text={wsp_texto}" target="_blank" rel="noopener">Escríbenos por WhatsApp</a>
      <p class="pagos"><strong>Formas de pago:</strong> {lista_pagos()}.</p>
      <p class="tasa-bcv-nota"></p>
    </div>
  </div>
</div>
<div class="wrap relacionados">
  <h2>También de {p['marca']}{'​' if False else ''}</h2>
  <div class="rel-grid">{rel_html}</div>
</div>"""

    product_ld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{p['marca']} {p['nombre']} — {p['tam']}",
  "brand": {{ "@type": "Brand", "name": "{p['marca']}" }},
  "description": "{p['notas']}",{(chr(10) + '  "image": "https://bakhoor.ve/' + p['foto'] + '",') if p['foto'] else ''}
  "offers": {{
    "@type": "Offer",
    "price": "{p['precio']}",
    "priceCurrency": "USD",
    "availability": "https://schema.org/{'InStock' if p['stock'] > 0 else 'OutOfStock'}",
    "areaServed": ["Caracas", "Punto Fijo"]
  }}
}}
</script>"""

    page = PAGE_TMPL.format(
        title=f"{p['marca']} {p['nombre']} — Bakhoor Perfumería Árabe",
        description=f"{p['marca']} {p['nombre']} ({p['tam']}) — {p['notas']} Disponible por ${p['precio']} en Bakhoor, entregas en Caracas y Punto Fijo.",
        canonical=f"{SITE}/producto/{p['slug']}.html",
        og_type="product", og_image=OG_IMAGE,
        extra_head=product_ld,
        base="../",
        head_comun=HEAD_COMUN.format(base="../"),
        css_comun=CSS_COMUN, css_extra=PRODUCTO_CSS,
        header=HEADER_HTML.format(base="../", wsp=WHATSAPP, wsp_texto=wsp_texto),
        body=body,
        footer=FOOTER_HTML.format(wsp=WHATSAPP, wsp_texto=wsp_texto),
    )
    (PROD_DIR / f"{p['slug']}.html").write_text(page, encoding="utf-8")

print(f"Generado: catalogo.html + {len(PRODUCTOS)} páginas de producto en {PROD_DIR}")
