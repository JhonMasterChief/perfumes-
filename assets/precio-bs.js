/* Precio en bolívares a tasa oficial BCV, bajo cada precio en dólares.
   Fuente: /api/tasa-bcv (automática). Respaldo: /tasa-manual.json.
   Si no hay tasa, la página se queda solo con dólares, sin errores visibles. */
(function () {
  var base = (document.currentScript && document.currentScript.getAttribute("data-base")) || "";

  var css = ".precio-bs{display:block;font-family:'Inter',sans-serif;font-size:13px;font-weight:500;color:var(--bkh-texto-suave);margin-top:2px;letter-spacing:0}" +
    ".tasa-bcv-nota{font-size:12.5px;color:var(--bkh-texto-suave);margin:0}" +
    ".tasa-bcv-nota:empty{display:none}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  function bs(n) {
    return "Bs " + n.toLocaleString("es-VE", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  function fechaCorta(f) {
    if (!f) return "";
    var d = new Date(f.length === 10 ? f + "T12:00:00" : f);
    if (isNaN(d)) return "";
    return d.toLocaleDateString("es-VE", { day: "2-digit", month: "2-digit", year: "numeric", timeZone: "America/Caracas" });
  }
  function pintar(t) {
    if (!t || !t.tasa) return;
    document.querySelectorAll(".precio").forEach(function (el) {
      if (el.querySelector(".precio-bs")) return;
      // El precio viene en data-precio (lo pone el generador); el texto "$45" queda como respaldo.
      var v = el.getAttribute("data-precio");
      var m = v ? [null, v] : el.textContent.match(/\$\s*(\d+(?:\.\d+)?)/);
      if (!m) return;
      var s = document.createElement("span");
      s.className = "precio-bs";
      s.textContent = "≈ " + bs(parseFloat(m[1]) * t.tasa);
      el.appendChild(s);
    });
    var f = fechaCorta(t.fecha);
    var nota = "Precio en Bs referencial a tasa BCV" + (f ? " del " + f : "") + ": " + bs(t.tasa) + " por dólar.";
    document.querySelectorAll(".tasa-bcv-nota").forEach(function (el) { el.textContent = nota; });
  }
  function pedir(url) {
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    }).then(function (j) { if (!j || !j.tasa) throw new Error("sin tasa"); return j; });
  }
  pedir(base + "api/tasa-bcv")
    .catch(function () { return pedir(base + "tasa-manual.json"); })
    .then(pintar)
    .catch(function () { /* sin tasa: se muestran solo dólares */ });
})();
