# -*- coding: utf-8 -*-
"""Genera index.html, catalogo.html, una página por producto (28) y assets/productos.js
(datos para el buscador) de la web de Bakhoor. Estilos en assets/bakhoor.css y
comportamiento en assets/bakhoor.js.

Fotos: 1) foto real propia en assets/productos/<slug>.jpg si existe; 2) si no, la foto
oficial de la marca (img_marca en data/productos.json), marcada siempre como "Imagen referencial"; 3) si no hay
ninguna, el marcador de marca (botella dorada). Nunca una foto genérica."""
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent  # raíz del repo (donde vive index.html)
PROD_DIR = OUT / "producto"
PROD_DIR.mkdir(parents=True, exist_ok=True)

# WhatsApp de ventas confirmado por Willy (06/12/2026, "por ahora").
WHATSAPP = "584246969440"
# Formas de pago que se muestran en la web (solo el nombre; los datos de cuenta se dan por WhatsApp).
PAGOS = ["Pago Móvil", "Zelle", "Binance (USDT)", "Efectivo en dólares", "Cashea (en cuotas)"]

# Temporada: muestra la franja y la sección de regalos de Navidad. Poner False en enero.
NAVIDAD = True
NAVIDAD_FECHA = "22/12"  # pide antes de esta fecha para recibir antes de Navidad (confirmar con Willy)


def lista_pagos():
    return " · ".join(PAGOS)


# Dominio público del sitio. Si se compra un dominio propio, cambiar solo esta línea
# (y las mismas URLs en index.html, sitemap.xml y robots.txt).
SITE = "https://bakhoor-ruby.vercel.app"
OG_IMAGE = f"{SITE}/og-image.png"

# --- Productos ---
# Los productos viven en data/productos.json (no en este script). Campos:
#   id        dirección fija de la ficha (producto/<id>.html). NUNCA cambiarla: rompe enlaces.
#   antiguo   dirección vieja (con número de posición); vercel.json la redirige a la nueva.
#   stock     unidades disponibles. Con 1 a ULTIMAS_UNIDADES_MAX sale "Últimas unidades"; con 0, "Agotado".
#   genero    hombre | mujer | unisex      familia  clave de FAMILIAS
#   img_marca foto oficial de la marca (imagen referencial) o null
#   favorito  posición en "Favoritos de la casa" (1 = primero) o null
# Para agregar un perfume: copiar un bloque en el JSON con un id nuevo y correr este script.
import json
DATA = Path(__file__).resolve().parent.parent / "data" / "productos.json"
PRODUCTOS = json.loads(DATA.read_text(encoding="utf-8"))
ULTIMAS_UNIDADES_MAX = 1  # con 2 en casi todo el catálogo, "últimas" solo se muestra con la última pieza

GENEROS = {"hombre": "Hombre", "mujer": "Mujer", "unisex": "Unisex"}
FAMILIAS = {
    "amaderado": ("Amaderados", "Cedro, abedul, especias secas"),
    "oriental": ("Orientales y oud", "Oud, ámbar, azafrán"),
    "floral": ("Florales", "Flores blancas, frutas, almizcle"),
    "fresco": ("Frescos y cítricos", "Mandarina, notas marinas"),
    "gourmand": ("Dulces y gourmand", "Vainilla, café, caramelo"),
}

# --- Fotos ---
# 1) Foto real propia: assets/productos/<id>.jpg (o .webp/.png). Tiene prioridad.
# 2) Foto oficial de la marca (img_marca), elegida por Willy el 07/12/2026 hasta tener
#    fotos propias; siempre marcada "Imagen referencial". Se carga del CDN de la tienda
#    oficial de cada casa y, si deja de cargar, la página vuelve sola al marcador.
# 2b) Imagen del catálogo PDF de Willy (assets/productos/catalogo/<id>.jpg), para las
#    referencias que ninguna tienda oficial publica y para los de mujer (pedido de Willy).
#    Si existe, tiene prioridad sobre img_marca. También marcada "Imagen referencial".
# 3) Marcador de marca (botella dorada). Nunca una foto genérica.
FOTOS_DIR = Path(__file__).resolve().parent.parent / "assets" / "productos"
FOTO_EXTS = (".webp", ".jpg", ".jpeg", ".png")
IMG_ANCHO = 600  # el CDN de Shopify entrega la foto ya reducida a este ancho


def slugify(s):
    s = s.lower()
    s = (s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u"))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


_ids = set()
for i, p in enumerate(PRODUCTOS, start=1):
    assert re.fullmatch(r"[a-z0-9-]+", p["id"]) and p["id"] not in _ids, f"id inválido o repetido: {p['id']}"
    _ids.add(p["id"])
    assert p["genero"] in GENEROS and p["familia"] in FAMILIAS, p
    p["num"] = i
    p["slug"] = p["id"]
    p["marca_slug"] = slugify(p["marca"])
    p["foto"] = next((f"assets/productos/{p['id']}{ext}" for ext in FOTO_EXTS
                      if (FOTOS_DIR / f"{p['id']}{ext}").exists()), None)
    p["img_marca"] = f"{p['img_marca']}&width={IMG_ANCHO}" if p.get("img_marca") else None
    p["img_cat"] = (f"assets/productos/catalogo/{p['id']}.jpg"
                    if (FOTOS_DIR / "catalogo" / f"{p['id']}.jpg").exists() else None)
    p["es_set"] = "set" in (p["tam"] + " " + p["nombre"]).lower()

FAVORITOS = [p["num"] for p in sorted((p for p in PRODUCTOS if p.get("favorito")), key=lambda p: p["favorito"])]
POR_ID = {p["id"]: p for p in PRODUCTOS}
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
    return f'<div class="precio" data-precio="{p["precio"]}"><sup>$</sup>{p["precio"]}</div>'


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
    "cuotas": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h3"/></svg>',
    "camara": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>',
}
ICONO_MAS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
ICONO_BOLSA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>'
ICONO_CASA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/></svg>'
ICONO_GRID = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4" width="7" height="7"/><rect x="13" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/></svg>'
ICONO_CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 4.5 4.5L19 7"/></svg>'


def foto_tag(p, base, clase_img=""):
    """Devuelve (clase_contenedor, html_img, es_referencial)."""
    alt = f"{p['marca']} {p['nombre']}"
    if p["foto"]:
        return "real", f'<img src="{base}{p["foto"]}" alt="{esc(alt)} — foto real" loading="lazy">', False
    if p["img_cat"]:
        return "", (f'<img src="{base}{p["img_cat"]}" alt="{esc(alt)} — imagen referencial" '
                    f'loading="lazy" data-ref>'), True
    if p["img_marca"]:
        return "", (f'<img src="{p["img_marca"]}" alt="{esc(alt)} — imagen referencial de la marca" '
                    f'loading="lazy" referrerpolicy="no-referrer" data-ref>'), True
    return "ph", "", False


def tarjeta(p, base):
    clase, img, ref = foto_tag(p, base)
    nota = ""  # "Imagen referencial" se muestra en la ficha y en el pie, no en cada tarjeta
    etq = etiqueta_stock_html(p) or ('<span class="etq-fav">★ Favorito</span>' if p.get("favorito") else
                                     '<span class="etq-fav regalo">Listo para regalar</span>' if p["es_set"] else "")
    agot = " agotado" if p["stock"] <= 0 else ""
    fam = FAMILIAS[p["familia"]][0]
    return f"""<article class="pcard{agot}" data-slug="{p['slug']}">
  <a class="pcard-link" href="{base}producto/{p['slug']}.html">
    <div class="pcard-img {clase}">{img}{etq}{nota}</div>
    <div class="pcard-body">
      <div class="pcard-marca">{p['marca']}</div>
      <h3>{p['nombre']}</h3>
      <div class="pcard-tam">{esc(tam_con_genero(p))}</div>
      <div class="pcard-apodo">{p['apodo']}</div>
      {precio_html(p)}
      <div class="pcard-cashea">o en cuotas con <b>Cashea</b></div>
      <div class="pcard-entrega">Entrega en <b>Caracas</b> y <b>Punto Fijo</b></div>
    </div>
  </a>
  <div class="pcard-acciones">
    <a class="btn-pedir" href="{wsp_producto(p)}" target="_blank" rel="noopener">{ICONO_WSP}Pedir<span class="lg">&nbsp;por WhatsApp</span></a>
    <button type="button" class="btn-agregar" data-agregar="{p['id']}" aria-label="Agregar {esc(p['marca'] + ' ' + p['nombre'])} al pedido" title="Agregar al pedido">{ICONO_MAS}</button>
  </div>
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
    franja = (f'<a class="franja" href="{base}index.html#navidad">🎁 <b>Navidad:</b> pide antes del <b>{NAVIDAD_FECHA}</b><span class="ext"> y recíbelo a tiempo</span> · Cuotas con <b>Cashea</b></a>'
              if NAVIDAD else "")
    return f"""{franja}<header class="top">
  <div class="top-fila">
    <a class="brand" href="{base}index.html" aria-label="Bakhoor, inicio">
      <img src="{base}assets/img/logo-76.png" srcset="{base}assets/img/logo-76.png 1x, {base}assets/img/logo-152.png 2x" alt="" width="40" height="40">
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
      <a class="brand" href="{base}index.html"><img src="{base}assets/img/logo-76.png" srcset="{base}assets/img/logo-76.png 1x, {base}assets/img/logo-152.png 2x" alt="" width="40" height="40"><span class="marca"><b>BAKHOOR</b><small>Perfumería árabe</small></span></a>
      <p>Fragancias árabes originales, compradas directo al mayorista. Entregas en Caracas y Punto Fijo. Desde 2026.</p>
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
      <li><a href="{base}index.html#nosotros">Nuestra historia</a></li>
      <li><a href="{base}index.html#entregas">Zonas de entrega</a></li>
      <li><a href="{wsp_href}" target="_blank" rel="noopener">WhatsApp 0424 696 9440</a></li>
    </ul></div>
  </div>
  <div class="legal">© 2026 Bakhoor — Perfumería árabe · Caracas y Punto Fijo. Las imágenes marcadas como “referencial” son fotos oficiales o de catálogo de cada perfume; pide la foto real de tu pieza por WhatsApp. Marcas y nombres de producto pertenecen a sus dueños.</div>
</footer>
<nav class="barra-inferior" aria-label="Accesos rápidos">
  <a href="{base}index.html">{ICONO_CASA}<span>Inicio</span></a>
  <a href="{base}catalogo.html">{ICONO_GRID}<span>Catálogo</span></a>
  <button type="button" class="abrir-pedido">{ICONO_BOLSA}<span>Pedido</span><b class="pedido-n" hidden>0</b></button>
  <a class="wsp" href="{wsp_href}" target="_blank" rel="noopener">{ICONO_WSP}<span>WhatsApp</span></a>
</nav>
<button type="button" class="pedido-flotante abrir-pedido" hidden>{ICONO_BOLSA}<span>Tu pedido</span><b class="pedido-n">0</b><span class="pedido-total"></span></button>
<div class="pedido-panel" id="pedido" role="dialog" aria-modal="true" aria-labelledby="pedido-titulo" hidden>
  <div class="pedido-caja">
    <div class="pedido-cab"><h2 id="pedido-titulo">Tu pedido</h2><button type="button" class="cerrar-pedido" aria-label="Cerrar">✕</button></div>
    <ul class="pedido-lista"></ul>
    <p class="pedido-vacio">Aún no agregas perfumes. Toca <b>+</b> en cualquier perfume para sumarlo y pídelos todos en un solo mensaje.</p>
    <div class="pedido-pie">
      <div class="pedido-suma">Total <b class="pedido-total"></b></div>
      <a class="btn-wsp pedido-enviar" href="{wsp_href}" target="_blank" rel="noopener">{ICONO_WSP}Enviar pedido por WhatsApp</a>
      <button type="button" class="pedido-vaciar">Vaciar pedido</button>
    </div>
  </div>
</div>"""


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
datos = [dict(slug=p["slug"], tam=p["tam"], marca=p["marca"], marcaSlug=p["marca_slug"], nombre=p["nombre"], precio=p["precio"],
              genero=p["genero"], familia=p["familia"], stock=p["stock"],
              img=p["foto"] or p["img_cat"] or p["img_marca"],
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
    lista = [POR_ID[i] for i in preferir if cond(POR_ID[i])]
    lista += [p for p in PRODUCTOS if cond(p) and p not in lista]
    con_img = [p for p in lista if p["img_marca"] or p["foto"] or p["img_cat"]]
    return (con_img + [p for p in lista if p not in con_img])[:n]


ellos = primeros(lambda p: p["genero"] == "hombre", 4, ("lattafa-asad", "armaf-club-de-nuit-intense-man", "rasasi-hawas", "afnan-9pm"))
ellas = primeros(lambda p: p["genero"] == "mujer", 4, ("lattafa-yara-set", "afnan-9am", "lattafa-badee-al-oud-noble-blush", "armaf-club-de-nuit-woman"))
sets = primeros(lambda p: p["es_set"], 4, ("lattafa-yara-set", "armaf-club-de-nuit-intense-set-viaje", "armaf-odyssey-candee-set", "lattafa-badee-al-oud-noble-blush-set"))
todos_sets = [p for p in PRODUCTOS if p["es_set"]]
favoritos = [POR_NUM[n] for n in FAVORITOS]
hasta45 = sorted([p for p in PRODUCTOS if p["precio"] <= 45], key=lambda p: (not (p["img_marca"] or p["foto"] or p["img_cat"]), p["precio"]))
vitrina = [POR_ID["lattafa-asad"], POR_ID["lattafa-yara-set"], POR_ID["rasasi-hawas"]]

vitrina_html = "".join(
    f'<a href="producto/{p["slug"]}.html" aria-label="{esc(p["marca"] + " " + p["nombre"])}">'
    f'<img src="{p["img_cat"] or p["img_marca"]}" alt="{esc(p["marca"] + " " + p["nombre"])} — imagen referencial" referrerpolicy="no-referrer" data-ref></a>'
    for p in vitrina)

confianza = [
    ("sello", "100% originales", "Compradas directo a mayoristas en Miami."),
    ("camara", "Foto real antes de pagar", "Te mostramos la pieza exacta que recibes."),
    ("cuotas", "Paga en cuotas con Cashea", "O con Pago Móvil, Zelle, Binance o efectivo."),
    ("camion", "Caracas y Punto Fijo", "Entrega coordinada en las dos ciudades."),
]
confianza_html = "".join(f'<div>{ICONOS_CONFIANZA[i]}<p style="margin:0"><b>{t}</b><span>{d}</span></p></div>' for i, t, d in confianza)

familias_html = "".join(
    f'<a class="familia" href="catalogo.html?familia={k}" style="background-image:url(assets/img/familia-{k}.webp)">'
    f'<div><b>{n}</b><span>{d} · {sum(1 for p in PRODUCTOS if p["familia"] == k)} perfumes</span></div></a>'
    for k, (n, d) in FAMILIAS.items())

marcas_html = "".join(
    f'<a href="catalogo.html?marca={slugify(m)}"><b>{m}</b><span>{(n := sum(1 for p in PRODUCTOS if p["marca"] == m))} {"fragancia" if n == 1 else "fragancias"}</span></a>'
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
    ("¿Cuánto cuesta la entrega y cuánto tarda?",
     "Depende de la zona de Caracas o de Punto Fijo donde estés. Al escribirnos te decimos el costo y el día de entrega antes de que confirmes; no hay cargos sorpresa."),
    ("¿Puedo pedir varios perfumes juntos?",
     "Sí. Toca el botón + en cada perfume para sumarlo a tu pedido y envíalo completo en un solo mensaje de WhatsApp, con la lista y el total."),
    ("¿Puedo pagar con Cashea?",
     "Sí. Con Cashea pagas una inicial y el resto en cuotas cada 14 días desde la app. Escríbenos por WhatsApp con el perfume que quieres y te explicamos cómo hacer la compra."),
    ("¿Tienen kits de regalo para Navidad?",
     "Sí. Armamos kits para él, para ella y en pareja con perfumes del catálogo, y también tenemos sets que ya vienen listos para regalar. Escríbenos con tu presupuesto y te proponemos opciones."),
    ("¿Cuánto dura un perfume árabe?",
     "Depende de la concentración y de tu piel. Los EDP y extrait de casas como Lattafa, Armaf o Rasasi suelen durar una jornada completa; pregúntanos y te orientamos según el uso que le darás."),
    ("¿Me pueden recomendar uno?",
     "Claro. Cuéntanos qué perfumes te gustan, si es para día o noche y tu presupuesto, y te sugerimos dos o tres opciones."),
]
FAQ_HTML = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ensure_ascii=False, indent=1)

navidad_html = f"""
  <section class="navidad" id="navidad">
    <div class="navidad-txt">
      <div class="etiqueta">Temporada de regalos</div>
      <h2>Regalos de Navidad</h2>
      <p>El regalo que sí van a usar: un perfume árabe original, listo para regalar. Elige un kit y te lo armamos con perfumes del catálogo según tu presupuesto, en cuotas con Cashea si quieres.</p>
      <div class="kits">
        <a href="{wsp_url('Hola Bakhoor, quiero un kit de Navidad PARA ÉL. Mi presupuesto es: ')}" target="_blank" rel="noopener"><b>Para él</b><span>Intensos y amaderados</span></a>
        <a href="{wsp_url('Hola Bakhoor, quiero un kit de Navidad PARA ELLA. Mi presupuesto es: ')}" target="_blank" rel="noopener"><b>Para ella</b><span>Florales y dulces</span></a>
        <a href="{wsp_url('Hola Bakhoor, quiero un kit de Navidad EN PAREJA. Mi presupuesto es: ')}" target="_blank" rel="noopener"><b>En pareja</b><span>Uno para cada uno</span></a>
      </div>
      <p class="fecha-limite">⏰ Pide antes del <b>{NAVIDAD_FECHA}</b> para recibirlo antes de Navidad.</p>
      <a class="btn-wsp btn-grande" href="{wsp_url('Hola Bakhoor, quiero un kit de Navidad. Mi presupuesto es: ')}" target="_blank" rel="noopener">{ICONO_WSP}Quiero un kit de Navidad</a>
    </div>
    <div class="navidad-sets">{carrusel(todos_sets, "", "Sets para regalar")}</div>
  </section>
""" if NAVIDAD else ""

index_body = f"""<section class="hero">
  <div class="wrap">
    <div>
      <div class="kicker">Perfumería árabe · Desde 2026</div>
      <h1>El lujo de Oriente, <em>original</em> y a un mensaje de distancia</h1>
      <p class="sub">Lattafa, Armaf, Rasasi, Afnan y más. Pide hoy, coordina por WhatsApp y recíbelo en Caracas o Punto Fijo. Llévalo en cuotas con Cashea.</p>
      <div class="acciones">
        <a class="btn-wsp btn-grande" href="{WSP_GENERAL}" target="_blank" rel="noopener">{ICONO_WSP}Pídelo por WhatsApp</a>
        <a class="btn-sec btn-grande" href="catalogo.html">Ver las {len(PRODUCTOS)} fragancias</a>
      </div>
      <ul class="hero-beneficios">
        <li>Originales y sellados</li><li>Foto real antes de pagar</li><li>Cuotas con Cashea</li>
      </ul>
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
{navidad_html}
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
    <div class="foto"><img src="assets/bakhoor_logo.png" alt="Logo de Bakhoor" width="220" height="220"></div>
    <div>
      <div class="etiqueta">Nuestra historia</div>
      <h2>Empezamos en 2026 con una promesa: perfumes árabes originales, sin dudas</h2>
      <p>Bakhoor nació en 2026 en Venezuela con una idea sencilla: traer las fragancias árabes que están conquistando el mundo, a buen precio y con la tranquilidad de saber que son originales. Compramos directo a distribuidores mayoristas en Miami, sin intermediarios, y cada botella pasa por nuestras manos antes de llegar a las tuyas.</p>
      <p>Somos una tienda nueva, y por eso cuidamos cada pedido como si fuera el primero. Te atendemos por WhatsApp de principio a fin y entregamos en Caracas y Punto Fijo.</p>
      <ul class="compromisos">
        <li>Originales y sellados de fábrica</li>
        <li>Foto real de tu pieza antes de pagar</li>
        <li>Paga como prefieras, también en cuotas con Cashea</li>
      </ul>
    </div>
  </section>
</div>

<section class="cta-final" id="entregas">
  <div class="wrap">
    <h2>Dinos qué te gusta y te recomendamos tu próxima fragancia</h2>
    <p>Sin compromiso: primero confirmamos disponibilidad y te enviamos la foto real de tu pieza. Pagas al confirmar, también en cuotas con Cashea.</p>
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
  "foundingDate": "2026",
  "paymentAccepted": "{', '.join(PAGOS)}",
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
    pie = ("Imagen referencial. Antes de pagar te enviamos la foto real de tu pieza." if ref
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
    <div class="ficha-cab-movil" aria-hidden="true">
      <div class="marca-link">{p['marca']}</div>
      <div class="titulo">{p['nombre']}</div>
      <div class="tam">{esc(tam_con_genero(p))}</div>
    </div>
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
      </table>
    </div>
    <aside class="buybox" aria-label="Pedir">
      {precio_html(p)}
      <div class="cashea-ficha">o en cuotas con <b>Cashea</b></div>
      {disp}
      {'<div class="regalo-ficha">🎁 Listo para regalar</div>' if p["es_set"] else ''}
      <div class="entrega">Entrega en <b>Caracas</b> y <b>Punto Fijo</b>. Coordinamos día y lugar por WhatsApp.</div>
      <a class="btn-wsp" href="{wsp}" target="_blank" rel="noopener">{ICONO_WSP}Pídelo por WhatsApp</a>
      <p class="sin-compromiso">No pagas nada todavía: primero confirmamos disponibilidad y te enviamos la foto real.</p>
      <button type="button" class="btn-cat" data-agregar="{p['id']}">{ICONO_MAS} Agregar al pedido</button>
      <a class="btn-cat" href="../catalogo.html">Seguir viendo el catálogo</a>
      <p class="pagos"><b>Formas de pago:</b> {lista_pagos()}.</p>
      <p class="tasa-bcv-nota"></p>
      <ul>
        <li>{ICONO_CHECK}Original, comprado directo al mayorista</li>
        <li>{ICONO_CHECK}Te enviamos la foto real antes de pagar</li>
        <li>{ICONO_CHECK}Paga en cuotas con Cashea</li>
      </ul>
    </aside>
  </div>
  <section class="seccion" style="padding-bottom:40px">
    <div class="seccion-cab"><div><h2>También te puede gustar</h2><p>Más de {p['marca']} y de la familia {fam_n.lower()}.</p></div></div>
    {carrusel(relacionados, '../', 'Productos relacionados')}
  </section>
</div>"""

    imagen_ld = (f'{SITE}/{p["foto"]}' if p["foto"] else f'{SITE}/{p["img_cat"]}' if p["img_cat"] else p["img_marca"])
    ld = {
        "@context": "https://schema.org", "@type": "Product",
        "name": f"{p['marca']} {p['nombre']} — {p['tam']}",
        "brand": {"@type": "Brand", "name": p["marca"]},
        "description": p["notas"],
        "offers": {"@type": "Offer", "url": f"{SITE}/producto/{p['slug']}.html", "price": str(p["precio"]),
                   "priceCurrency": "USD",
                   "availability": "https://schema.org/" + ("InStock" if p["stock"] > 0 else "OutOfStock"),
                   "areaServed": ["Caracas", "Punto Fijo"]},
    }
    if imagen_ld:
        ld["image"] = imagen_ld
    product_ld = ('<script type="application/ld+json">\n'
                  + json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/") + "\n</script>")

    (PROD_DIR / f"{p['slug']}.html").write_text(pagina(
        "../", f"{p['marca']} {p['nombre']} — ${p['precio']} en Caracas y Punto Fijo | Bakhoor",
        f"{p['marca']} {p['nombre']} ({p['tam']}): {p['notas']} ${p['precio']} en Bakhoor, entregas en Caracas y Punto Fijo.",
        f"{SITE}/producto/{p['slug']}.html", "product", product_ld, wsp, body), encoding="utf-8")

# ---------- Sitemap ----------
urls = [(f"{SITE}/", "1.0"), (f"{SITE}/catalogo.html", "0.8")] + [(f"{SITE}/producto/{p['slug']}.html", "0.7") for p in PRODUCTOS]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><changefreq>weekly</changefreq><priority>{pr}</priority></url>\n" for u, pr in urls)
    + "</urlset>\n", encoding="utf-8")

# ---------- vercel.json: redirecciones de direcciones viejas + cabeceras ----------
VERCEL = OUT / "vercel.json"
conf = json.loads(VERCEL.read_text(encoding="utf-8")) if VERCEL.exists() else {}
conf["redirects"] = [{"source": f"/producto/{p['antiguo']}.html", "destination": f"/producto/{p['id']}.html", "permanent": True}
                     for p in PRODUCTOS if p.get("antiguo") and p["antiguo"] != p["id"]]
conf.setdefault("headers", [
    {"source": "/(.*)", "headers": [
        {"key": "X-Content-Type-Options", "value": "nosniff"},
        {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
        {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
        {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"}]},
    {"source": "/assets/img/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=2592000, immutable"}]},
    {"source": "/assets/(bakhoor\\.css|bakhoor\\.js|productos\\.js)", "headers": [{"key": "Cache-Control", "value": "public, max-age=86400"}]},
])
VERCEL.write_text(json.dumps(conf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Fichas que ya no corresponden a ningún producto (direcciones viejas): se borran; vercel.json las redirige.
validos = {f"{p['slug']}.html" for p in PRODUCTOS}
for viejo in PROD_DIR.glob("*.html"):
    if viejo.name not in validos:
        viejo.unlink()

print(f"OK: index.html, catalogo.html, {len(PRODUCTOS)} fichas y assets/productos.js (versión {VER})")
