// Tasa oficial BCV (Bs por dólar) para mostrar precios referenciales en bolívares.
// Función serverless de Vercel: la pide al servidor y la deja en caché 1 hora,
// así el navegador del cliente no depende de la API externa ni de CORS.
const FUENTE = "https://ve.dolarapi.com/v1/dolares/oficial";

module.exports = async (req, res) => {
  try {
    // Si la fuente no responde en 4 s se corta, para no dejar la página esperando.
    const r = await fetch(FUENTE, { headers: { accept: "application/json" }, signal: AbortSignal.timeout(4000) });
    if (!r.ok) throw new Error("HTTP " + r.status);
    let data = await r.json();
    if (Array.isArray(data)) data = data.find((d) => d.fuente === "oficial") || data[0];
    const tasa = Number(data && (data.promedio || data.venta || data.compra));
    if (!tasa || !isFinite(tasa)) throw new Error("respuesta sin tasa");
    res.setHeader("Cache-Control", "public, s-maxage=3600, stale-while-revalidate=86400");
    res.status(200).json({ tasa, fecha: data.fechaActualizacion || null, fuente: "BCV" });
  } catch (e) {
    res.setHeader("Cache-Control", "no-store");
    res.status(502).json({ error: "tasa no disponible" });
  }
};
