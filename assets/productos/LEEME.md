# Fotos reales de producto

Aquí van las fotos reales de las botellas. Una foto por producto, con el mismo
nombre que su página en `/producto` (solo cambia la extensión):

| Producto | Archivo |
|---|---|
| afnan-9am-2 | `afnan-9am-2.jpg` |
| afnan-9pm-1 | `afnan-9pm-1.jpg` |
| armaf-club-de-nuit-4 | `armaf-club-de-nuit-4.jpg` |
| armaf-club-de-nuit-extrait-8 | `armaf-club-de-nuit-extrait-8.jpg` |
| armaf-club-de-nuit-iconic-blue-6 | `armaf-club-de-nuit-iconic-blue-6.jpg` |
| armaf-club-de-nuit-intense-10 | `armaf-club-de-nuit-intense-10.jpg` |
| armaf-club-de-nuit-intense-3 | `armaf-club-de-nuit-intense-3.jpg` |
| armaf-club-de-nuit-intense-overdose-13 | `armaf-club-de-nuit-intense-overdose-13.jpg` |
| armaf-club-de-nuit-untold-7 | `armaf-club-de-nuit-untold-7.jpg` |
| armaf-odyssey-candee-11 | `armaf-odyssey-candee-11.jpg` |
| armaf-odyssey-mandarin-sky-5 | `armaf-odyssey-mandarin-sky-5.jpg` |
| armaf-odyssey-mandarin-sky-elixir-9 | `armaf-odyssey-mandarin-sky-elixir-9.jpg` |
| fragaby-fragaby-2-12 | `fragaby-fragaby-2-12.jpg` |
| fragrance-world-aether-15 | `fragrance-world-aether-15.jpg` |
| fragrance-world-liquid-brun-14 | `fragrance-world-liquid-brun-14.jpg` |
| lattafa-asad-22 | `lattafa-asad-22.jpg` |
| lattafa-asad-elixir-17 | `lattafa-asad-elixir-17.jpg` |
| lattafa-badee-al-oud-noble-blush-18 | `lattafa-badee-al-oud-noble-blush-18.jpg` |
| lattafa-badee-al-oud-noble-blush-21 | `lattafa-badee-al-oud-noble-blush-21.jpg` |
| lattafa-khamrah-qahwa-20 | `lattafa-khamrah-qahwa-20.jpg` |
| lattafa-pride-king-of-arabia-16 | `lattafa-pride-king-of-arabia-16.jpg` |
| lattafa-yara-23 | `lattafa-yara-23.jpg` |
| lattafa-yara-moi-19 | `lattafa-yara-moi-19.jpg` |
| maison-alhambra-philos-centro-24 | `maison-alhambra-philos-centro-24.jpg` |
| rasasi-hawas-27 | `rasasi-hawas-27.jpg` |
| rasasi-hawas-diva-28 | `rasasi-hawas-diva-28.jpg` |
| rasasi-shuhrah-25 | `rasasi-shuhrah-25.jpg` |
| rasasi-shuhrah-26 | `rasasi-shuhrah-26.jpg` |

Formatos aceptados: `.webp`, `.jpg`, `.jpeg` o `.png`. Ideal: cuadrada o vertical,
fondo liso, buena luz, menos de 300 KB (se puede comprimir en squoosh.app).

Después de añadir o cambiar fotos, correr `python3 scripts/build_productos.py`:
la ficha y la tarjeta del catálogo pasan a mostrar la foto real. Si un producto no
tiene foto, sigue saliendo el marcador de marca (nunca una foto genérica).
