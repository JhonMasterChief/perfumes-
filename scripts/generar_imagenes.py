# -*- coding: utf-8 -*-
"""Genera las imágenes DECORATIVAS de la web (humo de incienso, texturas por familia
olfativa) solo con la paleta de marca. Son ambientación, nunca fotos de producto.
Uso: python3 scripts/generar_imagenes.py  -> escribe assets/img/*.webp"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

NEGRO = np.array([11, 11, 13]); ORO = np.array([201, 162, 75]); ORO_C = np.array([231, 200, 116])
BURDEOS = np.array([107, 30, 43]); CREMA = np.array([245, 237, 224])


def ruido(h, w, escala, rng, octavas=5):
    """Ruido fractal suave (value noise) en [0,1]."""
    total = np.zeros((h, w)); amp = 1.0; norm = 0.0
    for o in range(octavas):
        gh, gw = max(2, int(h / escala * 2 ** o) + 2), max(2, int(w / escala * 2 ** o) + 2)
        g = rng.random((gh, gw))
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        total += np.asarray(img, dtype=float) / 255 * amp
        norm += amp; amp *= 0.5
    return total / norm


def humo(h, w, rng, escala=260, sube=True):
    """Volutas de humo: ruido con 'domain warping' estirado en vertical."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    wx = ruido(h, w, escala, rng) - .5
    wy = ruido(h, w, escala, rng) - .5
    base = ruido(h * 2, w * 2, escala * .6, rng, 6)
    xi = np.clip((x * 2 + wx * 520) + np.sin(y / 90) * 40, 0, w * 2 - 1).astype(int)
    yi = np.clip((y * (1.2 if sube else 2) + wy * 520), 0, h * 2 - 1).astype(int)
    n = base[yi, xi]
    # filamentos: bandas finas del ruido
    fil = np.exp(-((n - .5) * 14) ** 2)
    return np.clip(fil, 0, 1)


def mezclar(fondo, color, a):
    return fondo * (1 - a[..., None]) + color * a[..., None]


def guardar(arr, nombre, q=82):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(OUT / nombre, "WEBP", quality=q, method=6)
    print("ok", nombre)


def resplandor(h, w, cx, cy, r):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    d = np.sqrt(((x - cx) / r) ** 2 + ((y - cy) / r) ** 2)
    return np.clip(1 - d, 0, 1) ** 2


def celosia(h, w, paso=42, grosor=1.0):
    """Motivo de marca: rombo + punto."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    u = (x % paso) - paso / 2; v = (y % paso) - paso / 2
    rombo = np.abs(np.abs(u) + np.abs(v) - paso / 2 + 2) < grosor
    punto = (u ** 2 + v ** 2) < 2.4 ** 2
    return (rombo | punto).astype(float)


def hero():
    rng = np.random.default_rng(7)
    h, w = 760, 1680
    img = np.tile(NEGRO.astype(float), (h, w, 1))
    img = mezclar(img, BURDEOS * .55, resplandor(h, w, w * .78, h * .55, w * .45) * .7)
    img = mezclar(img, ORO, resplandor(h, w, w * .74, h * .9, w * .22) * .35)
    s = humo(h, w, rng)
    # el humo nace abajo a la derecha y se desvanece hacia la izquierda (zona de texto)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    masc = np.clip((x / w - .32) / .4, 0, 1) * np.clip(1.15 - y / h * .35, 0, 1)
    img = mezclar(img, ORO_C, s * masc * .55)
    img = mezclar(img, CREMA, (s ** 3) * masc * .25)
    lat = celosia(h, w)
    img = mezclar(img, ORO, lat * np.clip((x / w - .55) / .45, 0, 1) * .18)
    a = Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))
    guardar(np.asarray(a, dtype=float), "hero-humo.webp")


FAMILIAS = {
    # nombre: (fondo, color humo, color brillo, semilla)
    "amaderado": (np.array([38, 24, 16]), ORO, ORO_C, 11),
    "floral": (BURDEOS * .7, CREMA, ORO_C, 12),
    "oriental": (np.array([30, 10, 16]), ORO, BURDEOS * 1.6, 13),
    "fresco": (np.array([24, 26, 24]), CREMA, ORO_C, 14),
    "gourmand": (np.array([52, 30, 18]), ORO_C, CREMA, 15),
}


def familias():
    h, w = 600, 600
    for nombre, (fondo, c1, c2, semilla) in FAMILIAS.items():
        rng = np.random.default_rng(semilla)
        img = np.tile(fondo.astype(float), (h, w, 1))
        img = mezclar(img, c2, resplandor(h, w, w * .5, h * .45, w * .7) * .35)
        if nombre == "amaderado":
            # vetas de madera
            y, x = np.mgrid[0:h, 0:w].astype(float)
            n = ruido(h, w, 300, rng)
            vetas = (np.sin((x + n * 260) / 9) + 1) / 2
            img = mezclar(img, c1, vetas ** 6 * .35)
            img = mezclar(img, NEGRO, (1 - vetas) ** 8 * .3)
        elif nombre == "floral":
            y, x = np.mgrid[0:h, 0:w].astype(float)
            ang = np.arctan2(y - h * .5, x - w * .5); r = np.hypot(y - h * .5, x - w * .5) / w
            petalo = (np.cos(ang * 6) + 1) / 2
            for k, esc in enumerate((.42, .3, .18)):
                a = np.clip(1 - np.abs(r - esc * (0.75 + .25 * petalo)) * 40, 0, 1)
                img = mezclar(img, c1 if k != 1 else c2, a * .55)
        elif nombre == "fresco":
            y, x = np.mgrid[0:h, 0:w].astype(float)
            ang = np.arctan2(y - h * .5, x - w * .5); r = np.hypot(y - h * .5, x - w * .5) / w
            gajos = (np.cos(ang * 10) + 1) / 2
            disco = (r < .36).astype(float)
            img = mezclar(img, c2, disco * (.25 + gajos ** 4 * .45) * np.clip(1 - r * 1.4, 0, 1))
            img = mezclar(img, c1, (np.abs(r - .37) < .006).astype(float) * .7)
        else:
            s = humo(h, w, rng, escala=200)
            img = mezclar(img, c1, s * .6)
            img = mezclar(img, CREMA, s ** 4 * .25)
        lat = celosia(h, w, 50)
        img = mezclar(img, ORO, lat * .07)
        a = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
        guardar(np.asarray(a, dtype=float), f"familia-{nombre}.webp")


def banda():
    """Textura ancha para banners secundarios (entrega, CTA)."""
    rng = np.random.default_rng(21)
    h, w = 420, 1680
    img = np.tile((BURDEOS * .55).astype(float), (h, w, 1))
    img = mezclar(img, ORO, resplandor(h, w, w * .15, h * .5, w * .3) * .3)
    s = humo(h, w, rng, escala=220)
    img = mezclar(img, ORO_C, s * .28)
    img = mezclar(img, ORO, celosia(h, w) * .08)
    guardar(img, "banda-burdeos.webp")


if __name__ == "__main__":
    hero(); familias(); banda()
