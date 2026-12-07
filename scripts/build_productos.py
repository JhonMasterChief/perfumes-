# -*- coding: utf-8 -*-
"""Genera index.html, catalogo.html, una página por producto (28) y assets/productos.js
(datos para el buscador) de la web de Bakhoor. Estilos en assets/bakhoor.css y
comportamiento en assets/bakhoor.js.

Fotos: 1) foto real propia en assets/productos/<slug>.jpg si existe; 2) si no, la foto
oficial de la marca (IMG_MARCA), marcada siempre como "Imagen referencial"; 3) si no hay
ninguna, el marcador de marca (botella dorada). Nunca una foto genérica."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # raíz del repo (donde vive index.html)
PROD_DIR = OUT / "producto"
PROD_DIR.mkdir(parents=True, exist_ok=True)

# WhatsApp de ventas confirmado por Willy (06/12/2026, "por ahora").
WHATSAPP = "584246969440"
# Formas de pago que se muestran en la web (solo el nombre; los datos de cuenta se dan por WhatsApp).
PAGOS = ["Pago Móvil", "Zelle", "Binance (USDT)", "Efectivo en dólares"]


def lista_pagos():
    return " · ".join(PAGOS)


# Dominio público del sitio. Si se compra un dominio propio, cambiar solo esta línea
# (y las mismas URLs en index.html, sitemap.xml y robots.txt).
SITE = "https://bakhoor-ruby.vercel.app"
OG_IMAGE = f"{SITE}/og-image.png"

# --- Stock ---
# `stock` de cada producto = unidades disponibles. Arrancó con las cantidades de la
# factura Shoppex #5678030; actualizarlo a mano cada vez que se venda una pieza y
# volver a correr este script. Con stock entre 1 y ULTIMAS_UNIDADES_MAX se muestra la
# etiqueta "Últimas unidades"; con 0 se muestra "Agotado".
ULTIMAS_UNIDADES_MAX = 2  # con 1-2 unidades; con más no se muestra etiqueta

# --- Género ---
GENEROS = {"hombre": "Hombre", "mujer": "Mujer", "unisex": "Unisex"}

# --- Fotos reales ---
# Para publicar la foto real de un producto, guardarla en assets/productos/ con el
# mismo nombre que su página (ej. assets/productos/lattafa-asad-22.jpg). Si no hay
# foto se sigue usando el marcador de marca; nunca una foto genérica.
FOTOS_DIR = Path(__file__).resolve().parent.parent / "assets" / "productos"
FOTO_EXTS = (".webp", ".jpg", ".jpeg", ".png")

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


# --- Familia olfativa (para "Compra por familia" y el filtro del catálogo), por Nº ---
FAMILIAS = {
    "amaderado": ("Amaderados", "Cedro, abedul, especias secas"),
    "oriental": ("Orientales y oud", "Oud, ámbar, azafrán"),
    "floral": ("Florales", "Flores blancas, frutas, almizcle"),
    "fresco": ("Frescos y cítricos", "Mandarina, notas marinas"),
    "gourmand": ("Dulces y gourmand", "Vainilla, café, caramelo"),
}
FAMILIA_POR_NUM = {
    1: "oriental", 2: "floral", 3: "amaderado", 4: "floral", 5: "fresco", 6: "fresco", 7: "oriental",
    8: "floral", 9: "fresco", 10: "amaderado", 11: "gourmand", 12: "amaderado", 13: "amaderado",
    14: "oriental", 15: "fresco", 16: "oriental", 17: "amaderado", 18: "floral", 19: "gourmand",
    20: "gourmand", 21: "floral", 22: "amaderado", 23: "floral", 24: "fresco", 25: "floral",
    26: "amaderado", 27: "fresco", 28: "floral",
}

# --- Foto oficial de la marca (imagen referencial), por Nº ---
# Elegida por Willy el 07/12/2026 hasta tener fotos propias. Salen de las tiendas oficiales
# de cada casa (lattafa-usa.com, armaf.com, afnan.com, rasasistore.com) y se cargan desde su
# CDN; si una deja de cargar, la página vuelve sola al marcador de marca.
# Sin entrada = la marca no publica esa referencia (o no coincide la presentación): marcador.
_LAT = "https://cdn.shopify.com/s/files/1/0754/4936/8799/files/"
_ARM = "https://cdn.shopify.com/s/files/1/0875/1513/6299/files/"
_AFN = "https://cdn.shopify.com/s/files/1/0655/0473/9421/files/"
_RAS = "https://cdn.shopify.com/s/files/1/0670/2940/1841/files/"
IMG_MARCA = {
    1: _AFN + "9PM-Product-01_ac1d61da-68bc-4cf8-8086-8cdc3accfbdf.jpg?v=1727709082",
    2: _AFN + "9AM-01_1.jpg?v=1727708698",
    3: _ARM + "CDN12.png?v=1781552801",
    4: _ARM + "CDN1.png?v=1774468835",
    5: _ARM + "odysseymandarinsky-bottle.jpg?v=1739111516",
    6: _ARM + "35721_6.png?v=1767893940",
    7: _ARM + "64.png?v=1758576052",
    8: _ARM + "LCDNExtrait.webp?v=1762471848",
    9: _ARM + "Untitleddesign_74.png?v=1749140075",
    10: _ARM + "CLUBDENUITINTENSEMANGIFTSET_4b719408-1ee0-4c57-b729-bc738d1aeb9b.png?v=1770765386",
    11: _ARM + "ODYSSEYCANDEE4PCSGIFTSET1.png?v=1770938707",
    16: _LAT + "1_f99cafbc-8099-4624-a156-2441c35fe142.png?v=1749465596",
    17: _LAT + "ASADELIXIRBOTTLE.png?v=1760805808",
    18: _LAT + "Badee-Al-Oud-Noble-Blush-1_efc7268e-6d5c-413d-ae1e-ef7c9873bb6e.png?v=1747415567",
    19: _LAT + "Yara-Moi-1_81ec2a74-066f-45ef-b35a-465dfda22eac.png?v=1747422182",
    20: _LAT + "Khamrah-Qahwa-1_a2c9fdc2-8264-4da1-83e2-e5e065cecd53.png?v=1747416095",
    21: _LAT + "Badee-Al-Oud-Noble-Blush-1_efc7268e-6d5c-413d-ae1e-ef7c9873bb6e.png?v=1747415567",
    22: _LAT + "Asad-1_ceed76c7-7a80-46b3-b372-68cc309137f4.png?v=1747421311",
    23: _LAT + "1_41c223e4-f73e-41b5-8959-2f7e87f54a85.png?v=1747576544",
    25: _RAS + "Shurah_PourFemme_1.jpg?v=1708591016",
    26: _RAS + "Shurah_PourHomme_1.jpg?v=1708591053",
    27: _RAS + "Angle_1_d40af1a6-4235-4566-977e-e7acae8a51f5.png?v=1793179254",
}
IMG_ANCHO = 600  # el CDN de Shopify entrega la foto ya reducida a este ancho

# Favoritos de la casa (portada y "más buscados"), por Nº. Las tres primeras ya eran las
# que más se preguntan por WhatsApp según la landing original.
FAVORITOS = [22, 23, 3, 27, 20, 5, 1, 7, 17, 16]
SETS = [n for n in range(1, 29)]  # se filtra abajo por "Set" en la presentación


def slugify(s):
    s = s.lower()
    s = (s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u"))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


for i, p in enumerate(PRODUCTOS, start=1):
    p["num"] = i
    p["slug"] = slugify(f"{p['marca']}-{p['nombre']}-{i}")
    p["marca_slug"] = slugify(p["marca"])
    assert p["genero"] in GENEROS, p
    p["familia"] = FAMILIA_POR_NUM[i]
    p["foto"] = next((f"assets/productos/{p['slug']}{ext}" for ext in FOTO_EXTS
                      if (FOTOS_DIR / f"{p['slug']}{ext}").exists()), None)
    p["img_marca"] = f"{IMG_MARCA[i]}&width={IMG_ANCHO}" if i in IMG_MARCA else None
    p["es_set"] = "set" in p["tam"].lower()

POR_NUM = {p["num"]: p for p in PRODUCTOS}
MARCAS = sorted({p["marca"] for p in PRODUCTOS})


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def wsp_url(texto=None):
    import urllib.parse
    return f"https://wa.me/{WHATSAPP}" + (f"?text={urllib.parse.quote(texto)}" if texto else "")


def wsp_producto(p):
    return wsp_url(f"Hola Bakhoor, me interesa el {p['marca']} {p['nombre']}, {p['tam']}, de ${p['precio']}. ¿Está disponible?")


WSP_GENERAL = wsp_url("Hola Bakhoor, quiero ver el catálogo de perfumes")


def tam_con_genero(p):
    g = GENEROS[p["genero"]]
    return p["tam"] if g.lower() in p["tam"].lower() else f"{p['tam']} · {g}"


def etiqueta_stock_html(p):
    n = p["stock"]
    if n <= 0:
        return '<span class="etq-stock agotado">Agotado</span>'
    if n <= ULTIMAS_UNIDADES_MAX:
        return f'<span class="etq-stock">{"Última unidad" if n == 1 else f"Últimas {n}"}</span>'
    return ""


def precio_html(p):
    return f'<div class="precio"><sup>$</sup>{p["precio"]}</div>'


ICONO_WSP = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20Z"/>'
             '<path d="M9.2 9.1c.2 2.3 2.4 4.6 4.8 5 .5.1 1.4-.6 1.5-1.1l-1.6-.9-.8.8c-.9-.4-1.7-1.2-2.1-2.1l.8-.8-.8-1.6c-.5 0-1.8.3-1.8.7Z"/></svg>')
ICONO_LUPA = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">'
              '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')
ICONO_PIN = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg>')
ICONOS_CONFIANZA = {
    "sello": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5l-8-3Z"/><path d="m8.5 12 2.5 2.5 4.5-5"/></svg>',
    "camion": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h11v10H3zM14 9h4l3 3v4h-7z"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20Z"/></svg>',
    "camara": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>',
}
ICONO_CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4.5 4.5L19 7"/></svg>'


def foto_tag(p, base, clase_img=""):
    """Devuelve (clase_contenedor, html_img, es_referencial)."""
    alt = f"{p['marca']} {p['nombre']}"
    if p["foto"]:
        return "real", f'<img src="{base}{p["foto"]}" alt="{esc(alt)} — foto real" loading="lazy">', False
    if p["img_marca"]:
        return "", (f'<img src="{p["img_marca"]}" alt="{esc(alt)} — imagen referencial de la marca" '
                    f'loading="lazy" referrerpolicy="no-referrer" data-ref>'), True
    return "ph", "", False


def tarjeta(p, base):
    clase, img, ref = foto_tag(p, base)
    nota = '<span class="ref">Imagen referencial</span>' if ref else ""
    agot = " agotado" if p["stock"] <= 0 else ""
    fam = FAMILIAS[p["familia"]][0]
    return f"""<article class="pcard{agot}" data-slug="{p['slug']}">
  <a class="pcard-link" href="{base}producto/{p['slug']}.html">
    <div class="pcard-img {clase}">{img}{etiqueta_stock_html(p)}{nota}</div>
    <div class="pcard-body">
      <div class="pcard-marca">{p['marca']}</div>
      <h3>{p['nombre']}</h3>
      <div class="pcard-tam">{esc(tam_con_genero(p))}</div>
      <div class="pcard-familia">{fam}</div>
      {precio_html(p)}
      <div class="pcard-entrega">Entrega en <b>Caracas</b> y <b>Punto Fijo</b></div>
    </div>
  </a>
  <a class="btn-pedir" href="{wsp_producto(p)}" target="_blank" rel="noopener">{ICONO_WSP}Pedir<span class="lg">&nbsp;por WhatsApp</span></a>
</article>"""


def carrusel(productos, base, etiqueta):
    cards = "\n".join(tarjeta(p, base) for p in productos)
    return f"""<div class="carrusel" role="region" aria-label="{esc(etiqueta)}">
  <button type="button" class="flecha izq" aria-label="Anterior">‹</button>
  <div class="pista">{cards}</div>
  <button type="button" class="flecha der" aria-label="Siguiente">›</button>
</div>"""


# ---------- Piezas comunes ----------
HEAD_COMUN = """<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0B0B0D">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/png" sizes="32x32" href="{base}favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="{base}icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="{base}apple-touch-icon.png">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Bakhoor">
<meta property="og:locale" content="es_VE">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Bakhoor, perfumería árabe en Caracas y Punto Fijo">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{og_image}">
{extra_head}
<!-- Vercel Web Analytics: no usa ID; se activa en Vercel → proyecto bakhoor → Analytics. -->
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://cdn.shopify.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}assets/bakhoor.css?v={ver}">"""


def header_html(base, wsp_href):
    opciones = "".join(f'<option value="{g}">{n}</option>' for g, n in GENEROS.items())
    sub = [
        (f"{base}catalogo.html", "Todo el catálogo", "dest"),
        (f"{base}catalogo.html?genero=hombre", "Hombre", ""),
        (f"{base}catalogo.html?genero=mujer", "Mujer", ""),
        (f"{base}catalogo.html?genero=unisex", "Unisex", ""),
        (f"{base}catalogo.html?q=set", "Sets y regalos", ""),
        (f"{base}catalogo.html?precio=0-45", "Hasta $45", ""),
    ] + [(f"{base}catalogo.html?marca={slugify(m)}", m, "") for m in ("Lattafa", "Armaf", "Rasasi", "Afnan")] + [
        (f"{base}index.html#como-comprar", "Cómo comprar", ""),
    ]
    sub_html = "".join(f'<a href="{h}"{" class=" + chr(34) + c + chr(34) if c else ""}>{t}</a>' for h, t, c in sub)
    return f"""<header class="top">
  <div class="top-fila">
    <a class="brand" href="{base}index.html" aria-label="Bakhoor, inicio">
      <img src="{base}apple-touch-icon.png" alt="" width="38" height="38">
      <span class="marca"><b>BAKHOOR</b><small>Perfumería árabe</small></span>
    </a>
    <div class="entrega-a">{ICONO_PIN}<span>Entregamos en<b>Caracas y Punto Fijo</b></span></div>
    <form class="buscador" action="{base}catalogo.html" method="get" role="search">
      <label class="sr" for="buscar-cat">Para</label>
      <select id="buscar-cat" name="genero"><option value="">Todos</option>{opciones}</select>
      <label class="sr" for="buscar">Buscar perfume o marca</label>
      <input id="buscar" name="q" type="search" placeholder="Busca un perfume, marca o nota (ej. Yara, oud, vainilla)" autocomplete="off">
      <button type="submit" aria-label="Buscar">{ICONO_LUPA}</button>
    </form>
    <a class="btn-wsp" href="{wsp_href}" target="_blank" rel="noopener">{ICONO_WSP}<span class="txt-largo">Escríbenos por WhatsApp</span><span class="sr">WhatsApp</span></a>
  </div>
  <nav class="subnav" aria-label="Categorías"><div class="wrap">{sub_html}</div></nav>
</header>"""


def footer_html(base, wsp_href):
    marcas = "".join(f'<li><a href="{base}catalogo.html?marca={slugify(m)}">{m}</a></li>' for m in MARCAS)
    return f"""<a class="arriba" href="#">Volver arriba</a>
<footer>
  <div class="wrap cols">
    <div>
      <a class="brand" href="{base}index.html"><img src="{base}apple-touch-icon.png" alt="" width="38" height="38"><span class="marca"><b>BAKHOOR</b><small>Perfumería árabe</small></span></a>
      <p>Fragancias árabes originales, compradas directo al mayorista. Entregas en Caracas y Punto Fijo.</p>
      <a class="btn-wsp" href="{WSP_GENERAL}" target="_blank" rel="noopener">{ICONO_WSP}Escríbenos por WhatsApp</a>
    </div>
    <div><h4>Comprar</h4><ul>
      <li><a href="{base}catalogo.html">Todo el catálogo</a></li>
      <li><a href="{base}catalogo.html?genero=hombre">Para hombre</a></li>
      <li><a href="{base}catalogo.html?genero=mujer">Para mujer</a></li>
      <li><a href="{base}catalogo.html?genero=unisex">Unisex</a></li>
      <li><a href="{base}catalogo.html?q=set">Sets y regalos</a></li>
    </ul></div>
    <div><h4>Marcas</h4><ul>{marcas}</ul></div>
    <div><h4>Ayuda</h4><ul>
      <li><a href="{base}index.html#como-comprar">Cómo comprar</a></li>
      <li><a href="{base}index.html#nosotros">Quiénes somos</a></li>
      <li><a href="{base}index.html#entregas">Zonas de entrega</a></li>
      <li><a href="{wsp_href}" target="_blank" rel="noopener">WhatsApp 0424 696 9440</a></li>
    </ul></div>
  </div>
  <div class="legal">© Bakhoor — Perfumería árabe · Caracas y Punto Fijo. Las imágenes marcadas como “referencial” son fotos oficiales de cada marca; pide la foto real de tu pieza por WhatsApp. Marcas y nombres de producto pertenecen a sus dueños.</div>
</footer>
<a class="wsp-flotante" href="{wsp_href}" target="_blank" rel="noopener" aria-label="Escríbenos por WhatsApp">{ICONO_WSP}</a>"""


PAGE_TMPL = """<!doctype html>
<html lang="es" data-base="{base}">
<head>
{head}
</head>
<body>
{header}
<main>
{body}
</main>
{footer}
<script src="{base}assets/productos.js?v={ver}"></script>
<script src="{base}assets/bakhoor.js?v={ver}" defer></script>
<script src="{base}assets/precio-bs.js" data-base="{base}" defer></script>
</body>
</html>
"""

# Versión de los recursos (rompe la caché del navegador cuando cambian)
import hashlib
VER = hashlib.sha1(b"".join((OUT / "assets" / f).read_bytes() for f in ("bakhoor.css", "bakhoor.js"))).hexdigest()[:8]


def pagina(base, title, description, canonical, og_type, extra_head, wsp_href, body):
    head = HEAD_COMUN.format(title=esc(title), description=esc(description), canonical=canonical, og_type=og_type,
                             og_image=OG_IMAGE, extra_head=extra_head, base=base, ver=VER)
    return PAGE_TMPL.format(base=base, head=head, header=header_html(base, wsp_href), body=body,
                            footer=footer_html(base, wsp_href), ver=VER)


# ---------- Datos para el buscador ----------
# Las fotos reales propias van con ruta relativa; bakhoor.js les antepone la base de cada página.
import json
datos = [dict(slug=p["slug"], marca=p["marca"], marcaSlug=p["marca_slug"], nombre=p["nombre"], precio=p["precio"],
              genero=p["genero"], familia=p["familia"], stock=p["stock"],
              img=p["foto"] or p["img_marca"],
              buscar=" ".join([p["marca"], p["nombre"], p["tam"], p["apodo"], p["notas"], GENEROS[p["genero"]],
                               FAMILIAS[p["familia"]][0], FAMILIAS[p["familia"]][1]]))
         for p in PRODUCTOS]
(OUT / "assets" / "productos.js").write_text(
    "/* Generado por scripts/build_productos.py — no editar a mano. */\nwindow.BKH_PRODUCTOS = "
    + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

# ---------- Portada ----------
def mini_cuadro(productos, base, textos):
    celdas = []
    for p, t in zip(productos, textos):
        clase, img, _ = foto_tag(p, base)
        celdas.append(f'<a href="{base}producto/{p["slug"]}.html"><div class="ib {clase}">{img}</div>{t}</a>')
    return "".join(celdas)


def primeros(cond, n, preferir=()):
    lista = [POR_NUM[i] for i in preferir if cond(POR_NUM[i])]
    lista += [p for p in PRODUCTOS if cond(p) and p not in lista]
    con_img = [p for p in lista if p["img_marca"] or p["foto"]]
    return (con_img + [p for p in lista if p not in con_img])[:n]


ellos = primeros(lambda p: p["genero"] == "hombre", 4, (22, 3, 27, 1))
ellas = primeros(lambda p: p["genero"] == "mujer", 4, (23, 2, 21, 4))
sets = primeros(lambda p: p["es_set"], 4, (23, 10, 11, 18))
favoritos = [POR_NUM[n] for n in FAVORITOS]
hasta45 = sorted([p for p in PRODUCTOS if p["precio"] <= 45], key=lambda p: (p["img_marca"] is None and not p["foto"], p["precio"]))
vitrina = [POR_NUM[22], POR_NUM[23], POR_NUM[27]]

vitrina_html = "".join(
    f'<a href="producto/{p["slug"]}.html" aria-label="{esc(p["marca"] + " " + p["nombre"])}">'
    f'<img src="{p["img_marca"]}" alt="{esc(p["marca"] + " " + p["nombre"])} — imagen referencial" referrerpolicy="no-referrer" data-ref></a>'
    for p in vitrina)

confianza = [
    ("sello", "100% originales", "Compradas directo a mayoristas en Miami."),
    ("camion", "Caracas y Punto Fijo", "Entrega coordinada en las dos ciudades."),
    ("camara", "Foto real antes de pagar", "Te mostramos la pieza exacta que recibes."),
    ("chat", "Atención por WhatsApp", "Te asesoramos según tu estilo y ocasión."),
]
confianza_html = "".join(f'<div>{ICONOS_CONFIANZA[i]}<p style="margin:0"><b>{t}</b><span>{d}</span></p></div>' for i, t, d in confianza)

familias_html = "".join(
    f'<a class="familia" href="catalogo.html?familia={k}" style="background-image:url(assets/img/familia-{k}.webp)">'
    f'<div><b>{n}</b><span>{d} · {sum(1 for p in PRODUCTOS if p["familia"] == k)} perfumes</span></div></a>'
    for k, (n, d) in FAMILIAS.items())

marcas_html = "".join(
    f'<a href="catalogo.html?marca={slugify(m)}"><b>{m}</b><span>{sum(1 for p in PRODUCTOS if p["marca"] == m)} fragancias</span></a>'
    for m in MARCAS)

FAQ = [
    ("¿Los perfumes son originales?",
     "Sí. Todas las piezas vienen de un pedido mayorista a distribuidores en Miami, selladas de fábrica. Antes de pagar te enviamos fotos reales de la botella que vas a recibir."),
    ("¿Las fotos de la web son de la pieza que recibo?",
     "Las fotos marcadas como “imagen referencial” son las fotos oficiales de cada marca. Por WhatsApp te mandamos la foto real de tu pieza antes de cerrar la compra."),
    ("¿Hacen entregas en Caracas y Punto Fijo?",
     "Sí, trabajamos en las dos ciudades. Coordinamos contigo el día, la hora y el punto de entrega por WhatsApp."),
    ("¿Cómo hago el pedido?",
     "Toca “Pedir por WhatsApp” en el perfume que te guste. Te llega el mensaje listo con el nombre y el precio; confirmamos disponibilidad y te explicamos las formas de pago."),
    ("¿Cuánto dura un perfume árabe?",
     "Depende de la concentración y de tu piel. Los EDP y extrait de casas como Lattafa, Armaf o Rasasi suelen durar una jornada completa; pregúntanos y te orientamos según el uso que le darás."),
    ("¿Me pueden recomendar uno?",
     "Claro. Cuéntanos qué perfumes te gustan, si es para día o noche y tu presupuesto, y te sugerimos dos o tres opciones."),
]
FAQ_HTML = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ensure_ascii=False, indent=1)

index_body = f"""<section class="hero">
  <div class="wrap">
    <div>
      <div class="kicker">Perfumería árabe · Caracas y Punto Fijo</div>
      <h1>El lujo de Oriente, <em>original</em> y a un mensaje de distancia</h1>
      <p class="sub">Lattafa, Armaf, Rasasi, Afnan y más, compradas directo al mayorista. Elige aquí, confirma por WhatsApp y recíbelo en Caracas o Punto Fijo.</p>
      <div class="acciones">
        <a class="btn-wsp btn-grande" href="{WSP_GENERAL}" target="_blank" rel="noopener">{ICONO_WSP}Escríbenos por WhatsApp</a>
        <a class="btn-sec btn-grande" href="catalogo.html">Ver las {len(PRODUCTOS)} fragancias</a>
      </div>
    </div>
    <div class="hero-vitrina" aria-label="Favoritos de la casa">
      <div class="aro"></div>
      {vitrina_html}
      <span class="nota-ref">Imágenes referenciales de cada marca</span>
    </div>
  </div>
</section>

<div class="wrap">
  <div class="mosaico">
    <section class="mcard">
      <h2>Para él</h2>
      <div class="cuad">{mini_cuadro(ellos, "", [p["nombre"] for p in ellos])}</div>
      <a class="mas" href="catalogo.html?genero=hombre">Ver perfumes para hombre</a>
    </section>
    <section class="mcard">
      <h2>Para ella</h2>
      <div class="cuad">{mini_cuadro(ellas, "", [p["nombre"] for p in ellas])}</div>
      <a class="mas" href="catalogo.html?genero=mujer">Ver perfumes para mujer</a>
    </section>
    <section class="mcard">
      <h2>Sets para regalar</h2>
      <div class="cuad">{mini_cuadro(sets, "", [p["nombre"] for p in sets])}</div>
      <a class="mas" href="catalogo.html?q=set">Ver todos los sets</a>
    </section>
    <section class="mcard oscura">
      <h2>¿No sabes cuál elegir?</h2>
      <p>Cuéntanos qué te gusta y te recomendamos 2 o 3 opciones con foto real.</p>
      <ul><li>Para el día o la noche</li><li>Dulce, fresco o intenso</li><li>Para regalar, con presupuesto</li></ul>
      <a class="btn-wsp" href="{wsp_url('Hola Bakhoor, quiero que me recomienden un perfume')}" target="_blank" rel="noopener">{ICONO_WSP}Pedir recomendación</a>
    </section>
  </div>

  <div class="confianza">{confianza_html}</div>

  <section class="seccion">
    <div class="seccion-cab"><div><h2>Los favoritos de la casa</h2><p>Las referencias por las que más nos escriben.</p></div><a href="catalogo.html">Ver todo el catálogo →</a></div>
    {carrusel(favoritos, "", "Favoritos de la casa")}
  </section>

  <section class="seccion">
    <div class="seccion-cab"><div><h2>Compra por familia olfativa</h2><p>¿Te gustan los dulces, los frescos o los intensos? Empieza por aquí.</p></div></div>
    <div class="familias">{familias_html}</div>
  </section>
</div>

<div class="banda">
  <div class="wrap">
    <section class="seccion">
      <div class="seccion-cab"><div><h2>Hasta $45</h2><p>Fragancias de casa árabe a buen precio.</p></div><a href="catalogo.html?precio=0-45&orden=precio-asc">Ver más →</a></div>
      {carrusel(hasta45, "", "Hasta 45 dólares")}
    </section>
    <section class="seccion">
      <div class="seccion-cab"><div><h2>Compra por marca</h2></div><a href="catalogo.html">Ver catálogo →</a></div>
      <div class="marcas-fila">{marcas_html}</div>
    </section>
  </div>
</div>

<div class="wrap">
  <section class="seccion" id="como-comprar">
    <div class="seccion-cab"><div><h2>Cómo comprar</h2><p>Sin carrito ni registros: todo se cierra por WhatsApp.</p></div></div>
    <div class="pasos-grid">
      <div class="paso"><div class="num">1</div><div><h3>Elige o pregúntanos</h3><p>Busca aquí tu perfume o cuéntanos qué buscas por WhatsApp.</p></div></div>
      <div class="paso"><div class="num">2</div><div><h3>Confirmamos</h3><p>Disponibilidad, precio y foto real de la pieza que vas a recibir.</p></div></div>
      <div class="paso"><div class="num">3</div><div><h3>Recibes tu pedido</h3><p>Entrega coordinada en Caracas o envío a Punto Fijo.</p></div></div>
    </div>
  </section>

  <section class="seccion" id="preguntas">
    <div class="seccion-cab"><div><h2>Preguntas frecuentes</h2></div></div>
    <div class="faq">{FAQ_HTML}</div>
  </section>

  <section class="historia" id="nosotros">
    <div class="foto"><img src="assets/bakhoor_logo.png" alt="Logo de Bakhoor" width="200" height="200"></div>
    <div>
      <div class="etiqueta">Quiénes somos</div>
      <h2>Un pedido real de {len(PRODUCTOS)} fragancias, sin intermediarios</h2>
      <p>Bakhoor nace de un pedido mayorista real: {len(PRODUCTOS)} referencias compradas directo a distribuidores en Miami. Cada botella pasa por nuestras manos antes de llegar a las tuyas, y antes de pagar te enviamos la foto real de tu pieza.</p>
      <p>Trabajamos con las casas árabes que más se han ganado un lugar fuera de sus fronteras, pensadas para durar una jornada completa de calor caribeño.</p>
    </div>
  </section>
</div>

<section class="cta-final" id="entregas">
  <div class="wrap">
    <h2>¿Buscas tu próxima fragancia?</h2>
    <p>Pide el catálogo completo o pregúntanos por una fragancia específica. Coordinamos la entrega en las dos ciudades.</p>
    <div class="ciudades"><span>Caracas</span><span>Punto Fijo</span></div>
    <a class="btn-wsp btn-grande" href="{WSP_GENERAL}" target="_blank" rel="noopener">{ICONO_WSP}Escríbenos por WhatsApp</a>
    <div class="pagos" id="pagos">
      <h3>Formas de pago</h3>
      <ul>{"".join(f"<li>{x}</li>" for x in PAGOS)}</ul>
      <p>Los precios están en dólares. Los datos para pagar te los damos por WhatsApp al confirmar tu pedido.</p>
      <p class="tasa-bcv-nota"></p>
    </div>
  </div>
</section>"""

store_ld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Store",
  "name": "Bakhoor",
  "url": "{SITE}/",
  "image": "{OG_IMAGE}",
  "logo": "{SITE}/assets/bakhoor_logo.png",
  "telephone": "+58 424 696 9440",
  "description": "Perfumería árabe: fragancias originales Afnan, Armaf, Lattafa, Rasasi y más, compradas directo a mayoristas.",
  "areaServed": [
    {{ "@type": "City", "name": "Caracas" }},
    {{ "@type": "City", "name": "Punto Fijo" }}
  ],
  "priceRange": "${min(p['precio'] for p in PRODUCTOS)} - ${max(p['precio'] for p in PRODUCTOS)}"
}}
</script>"""

(OUT / "index.html").write_text(pagina(
    "", "Bakhoor — Perfumería árabe en Caracas y Punto Fijo",
    "Perfumes árabes originales Lattafa, Armaf, Rasasi, Afnan y más, comprados directo a mayoristas. Entregas en Caracas y Punto Fijo. Pide por WhatsApp.",
    f"{SITE}/", "website", store_ld + f'\n<script type="application/ld+json">\n{faq_ld}\n</script>', WSP_GENERAL, index_body), encoding="utf-8")

# ---------- Catálogo ----------
def grupo(nombre, titulo, tipo, opciones, abierto=True):
    filas = "".join(
        f'<label><input type="{tipo}" name="{nombre}" value="{v}" data-nombre="{esc(n)}"> {n}<span class="cuenta">{c}</span></label>'
        for v, n, c in opciones)
    return f'<details{" open" if abierto else ""}><summary>{titulo}</summary>{filas}</details>'


RANGOS = [("0-30", "Hasta $30"), ("0-45", "Hasta $45"), ("45-60", "$45 a $60"), ("60-999", "Más de $60")]
def en_rango(p, r):
    a, b = r.split("-"); return float(a) < p["precio"] <= float(b) if a != "0" else p["precio"] <= float(b)

filtros = "".join([
    grupo("genero", "Para", "radio", [(g, n, sum(1 for p in PRODUCTOS if p["genero"] == g)) for g, n in GENEROS.items()]),
    grupo("marca", "Marca", "checkbox", [(slugify(m), m, sum(1 for p in PRODUCTOS if p["marca"] == m)) for m in MARCAS]),
    grupo("familia", "Familia olfativa", "checkbox", [(k, n, sum(1 for p in PRODUCTOS if p["familia"] == k)) for k, (n, _) in FAMILIAS.items()]),
    grupo("precio", "Precio", "radio", [(v, n, sum(1 for p in PRODUCTOS if en_rango(p, v))) for v, n in RANGOS]),
    grupo("stock", "Disponibilidad", "checkbox", [("1", "Disponible ahora", sum(1 for p in PRODUCTOS if p["stock"] > 0))]),
])

catalogo_body = f"""<div class="cat-barra">
  <div class="wrap">
    <div class="res" id="conteo" aria-live="polite"><b>{len(PRODUCTOS)}</b> de {len(PRODUCTOS)} fragancias</div>
    <div style="display:flex;gap:10px;align-items:center">
      <button type="button" class="btn-filtros" id="btn-filtros" aria-expanded="false" aria-controls="filtros">Filtros</button>
      <label for="orden" class="sr">Ordenar por</label>
      <select id="orden"><option value="">Ordenar: destacados</option><option value="precio-asc">Precio: menor a mayor</option><option value="precio-desc">Precio: mayor a menor</option><option value="nombre">Nombre A–Z</option></select>
    </div>
  </div>
</div>
<div class="wrap cat-layout">
  <aside class="filtros-lat" id="filtros" aria-label="Filtros">
    {filtros}
    <button type="button" class="limpiar" id="limpiar">Quitar todos los filtros</button>
  </aside>
  <div>
    <div class="cat-titulo"><h1 id="cat-h1">Catálogo completo</h1><p>Todas las piezas vienen del mismo pedido mayorista real. Escríbenos para confirmar disponibilidad y ver la foto real.</p><p class="tasa-bcv-nota"></p></div>
    <div class="chips-activos" id="chips-activos"></div>
    <div class="cat-grid" id="cat-grid">
      {''.join(tarjeta(p, '') for p in PRODUCTOS)}
    </div>
    <p class="sin-resultados" id="sin-resultados" hidden>No encontramos fragancias con esa combinación. Prueba con otra búsqueda o <a href="{wsp_url('Hola Bakhoor, busco un perfume que no encontré en la web')}" target="_blank" rel="noopener">escríbenos</a>: te buscamos algo parecido.</p>
  </div>
</div>"""

(OUT / "catalogo.html").write_text(pagina(
    "", "Catálogo completo — Bakhoor Perfumería Árabe",
    f"Las {len(PRODUCTOS)} fragancias árabes originales disponibles ahora en Bakhoor: Afnan, Armaf, Lattafa, Rasasi y más. Filtra por marca, género, familia y precio.",
    f"{SITE}/catalogo.html", "website", "", wsp_url("Hola Bakhoor, quiero ver el catálogo completo"), catalogo_body), encoding="utf-8")

# ---------- Fichas de producto ----------
for p in PRODUCTOS:
    relacionados = [q for q in PRODUCTOS if q["marca"] == p["marca"] and q is not p]
    relacionados += [q for q in PRODUCTOS if q["familia"] == p["familia"] and q is not p and q not in relacionados]
    relacionados += [q for q in PRODUCTOS if q is not p and q not in relacionados]
    relacionados = relacionados[:10]

    clase, img, ref = foto_tag(p, "../")
    pie = ("Imagen referencial de la marca. Antes de pagar te enviamos la foto real de tu pieza." if ref
           else "Foto real de la pieza." if p["foto"] else "")
    n = p["stock"]
    if n <= 0:
        disp = '<div class="disp agotado">Agotado por ahora</div>'
    elif n <= ULTIMAS_UNIDADES_MAX:
        disp = f'<div class="disp pocas">{"Queda 1 unidad" if n == 1 else f"Quedan {n} unidades"}</div>'
    else:
        disp = '<div class="disp">Disponible</div>'
    fam_n, fam_d = FAMILIAS[p["familia"]]
    wsp = wsp_producto(p)

    body = f"""<div class="wrap">
  <div class="migas"><a href="../index.html">Inicio</a> › <a href="../catalogo.html">Catálogo</a> › <a href="../catalogo.html?marca={p['marca_slug']}">{p['marca']}</a> › {p['nombre']}</div>
  <div class="ficha">
    <div class="ficha-foto">
      <div class="marco {clase}">{img}</div>
      {f'<p class="pie-foto">{pie}</p>' if pie else ''}
    </div>
    <div class="ficha-info">
      <a class="marca-link" href="../catalogo.html?marca={p['marca_slug']}">Ver más de {p['marca']}</a>
      <h1>{p['marca']} {p['nombre']}</h1>
      <div class="tam">{esc(tam_con_genero(p))}</div>
      <div class="apodo">{p['apodo']}</div>
      <hr>
      {precio_html(p)}
      <hr>
      <h2>Cómo huele</h2>
      <p class="notas">{p['notas']}</p>
      <h2>Detalles</h2>
      <table class="detalles">
        <tr><th>Marca</th><td>{p['marca']}</td></tr>
        <tr><th>Para</th><td>{GENEROS[p['genero']]}</td></tr>
        <tr><th>Familia olfativa</th><td><a href="../catalogo.html?familia={p['familia']}">{fam_n}</a> ({fam_d.lower()})</td></tr>
        <tr><th>Presentación</th><td>{esc(p['tam'])}</td></tr>
        <tr><th>Referencia</th><td>Nº {p['num']:02d}</td></tr>
      </table>
    </div>
    <aside class="buybox" aria-label="Pedir">
      {precio_html(p)}
      {disp}
      <div class="entrega">Entrega en <b>Caracas</b> y <b>Punto Fijo</b>. Coordinamos día y lugar por WhatsApp.</div>
      <a class="btn-wsp" href="{wsp}" target="_blank" rel="noopener">{ICONO_WSP}Pedir por WhatsApp</a>
      <a class="btn-cat" href="../catalogo.html">Seguir viendo el catálogo</a>
      <p class="pagos"><b>Formas de pago:</b> {lista_pagos()}.</p>
      <p class="tasa-bcv-nota"></p>
      <ul>
        <li>{ICONO_CHECK}Original, comprado directo al mayorista</li>
        <li>{ICONO_CHECK}Te enviamos la foto real antes de pagar</li>
        <li>{ICONO_CHECK}Asesoría por WhatsApp sin compromiso</li>
      </ul>
    </aside>
  </div>
  <section class="seccion" style="padding-bottom:40px">
    <div class="seccion-cab"><div><h2>También te puede gustar</h2><p>Más de {p['marca']} y de la familia {fam_n.lower()}.</p></div></div>
    {carrusel(relacionados, '../', 'Productos relacionados')}
  </section>
</div>"""

    imagen_ld = f'{SITE}/{p["foto"]}' if p["foto"] else p["img_marca"]
    product_ld = f"""<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{p['marca']} {p['nombre']} — {p['tam']}",
  "brand": {{ "@type": "Brand", "name": "{p['marca']}" }},
  "description": "{p['notas']}",{(chr(10) + '  "image": "' + imagen_ld + '",') if imagen_ld else ''}
  "offers": {{
    "@type": "Offer",
    "url": "{SITE}/producto/{p['slug']}.html",
    "price": "{p['precio']}",
    "priceCurrency": "USD",
    "availability": "https://schema.org/{'InStock' if p['stock'] > 0 else 'OutOfStock'}",
    "areaServed": ["Caracas", "Punto Fijo"]
  }}
}}
</script>"""

    (PROD_DIR / f"{p['slug']}.html").write_text(pagina(
        "../", f"{p['marca']} {p['nombre']} — Bakhoor Perfumería Árabe",
        f"{p['marca']} {p['nombre']} ({p['tam']}): {p['notas']} ${p['precio']} en Bakhoor, entregas en Caracas y Punto Fijo.",
        f"{SITE}/producto/{p['slug']}.html", "product", product_ld, wsp, body), encoding="utf-8")

print(f"OK: index.html, catalogo.html, {len(PRODUCTOS)} fichas y assets/productos.js (versión {VER})")
