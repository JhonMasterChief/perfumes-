/* Bakhoor — buscador con sugerencias, carruseles y filtros del catálogo.
   Los datos vienen de assets/productos.js (generado por scripts/build_productos.py). */
(function () {
  var BASE = document.documentElement.getAttribute("data-base") || "";
  var PRODUCTOS = window.BKH_PRODUCTOS || [];

  function norm(s) {
    return (s || "").toString().toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  function coincide(p, q) {
    if (!q) return true;
    var texto = norm(p.buscar);
    return norm(q).split(/\s+/).filter(Boolean).every(function (t) { return texto.indexOf(t) !== -1; });
  }

  /* ---------- Buscador con sugerencias ---------- */
  var form = document.querySelector(".buscador");
  if (form) {
    var input = form.querySelector("input");
    var sel = form.querySelector("select");
    var caja = document.createElement("div");
    caja.className = "sugerencias"; caja.hidden = true; caja.id = "sugerencias"; caja.setAttribute("role", "listbox");
    form.appendChild(caja);
    input.setAttribute("aria-controls", "sugerencias");
    var activa = -1;

    function pintar() {
      var q = input.value.trim();
      var g = sel ? sel.value : "";
      if (q.length < 2) { caja.hidden = true; return; }
      var res = PRODUCTOS.filter(function (p) { return (!g || p.genero === g) && coincide(p, q); }).slice(0, 6);
      var html = res.map(function (p, i) {
        var src = p.img && !/^https?:/.test(p.img) ? BASE + p.img : p.img;
        var img = p.img ? '<span class="s-img" style="background-image:url(\'' + src + '\')"></span>' : '<span class="s-img ph"></span>';
        return '<a role="option" href="' + BASE + 'producto/' + p.slug + '.html" aria-selected="false">' + img +
          '<span><small>' + p.marca + '</small>' + p.nombre + '</span><span class="s-precio">$' + p.precio + '</span></a>';
      }).join("");
      html += '<a class="s-todo" href="' + BASE + 'catalogo.html?q=' + encodeURIComponent(q) + (g ? "&genero=" + g : "") + '">' +
        (res.length ? 'Ver todos los resultados de “' + q.replace(/</g, "&lt;") + '”' : 'Sin coincidencias exactas: ver catálogo') + '</a>';
      caja.innerHTML = html; caja.hidden = false; activa = -1;
    }
    input.addEventListener("input", pintar);
    input.addEventListener("focus", pintar);
    input.addEventListener("keydown", function (e) {
      var items = caja.querySelectorAll("a");
      if (caja.hidden || !items.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        activa = (activa + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        items.forEach(function (a, i) { a.setAttribute("aria-selected", String(i === activa)); });
      } else if (e.key === "Enter" && activa >= 0) {
        e.preventDefault(); location.href = items[activa].href;
      } else if (e.key === "Escape") { caja.hidden = true; }
    });
    document.addEventListener("click", function (e) { if (!form.contains(e.target)) caja.hidden = true; });
    form.addEventListener("submit", function (e) {
      // En el catálogo se filtra sin recargar.
      if (window.BKH_FILTRAR) { e.preventDefault(); caja.hidden = true; window.BKH_FILTRAR({ q: input.value.trim(), genero: sel ? sel.value : "" }); }
    });
  }

  /* ---------- Carruseles ---------- */
  document.querySelectorAll(".carrusel").forEach(function (c) {
    var pista = c.querySelector(".pista");
    c.querySelectorAll(".flecha").forEach(function (b) {
      b.addEventListener("click", function () {
        pista.scrollBy({ left: (b.classList.contains("der") ? 1 : -1) * pista.clientWidth * 0.9, behavior: "smooth" });
      });
    });
  });

  /* ---------- Fotos que no cargan: volver al marcador de marca ---------- */
  document.querySelectorAll("img[data-ref]").forEach(function (img) {
    function fallo() { var c = img.parentNode; c.classList.add("sin-foto"); img.remove(); }
    if (img.complete && img.naturalWidth === 0) fallo(); else img.addEventListener("error", fallo);
  });

  /* ---------- Catálogo ---------- */
  var grid = document.getElementById("cat-grid");
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".pcard"));
  var ordenOriginal = cards.slice();
  var porSlug = {};
  PRODUCTOS.forEach(function (p) { porSlug[p.slug] = p; });
  var panel = document.getElementById("filtros");
  var selOrden = document.getElementById("orden");
  var conteo = document.getElementById("conteo");
  var activos = document.getElementById("chips-activos");
  var vacio = document.getElementById("sin-resultados");
  var titulo = document.getElementById("cat-h1");
  var tituloBase = titulo.textContent;
  var NOMBRES = { genero: {}, marca: {}, familia: {}, precio: {}, stock: {} };
  panel.querySelectorAll("input").forEach(function (i) { NOMBRES[i.name][i.value] = i.getAttribute("data-nombre"); });
  var RANGOS = { "0-30": [0, 30], "0-45": [0, 45], "45-60": [45.01, 60], "60-999": [60.01, 9999] };
  var est = { q: "", genero: "", marca: [], familia: [], precio: "", stock: false, orden: "" };

  function leerURL() {
    var u = new URLSearchParams(location.search);
    est.q = u.get("q") || "";
    est.genero = u.get("genero") || "";
    est.marca = (u.get("marca") || "").split(",").filter(Boolean);
    est.familia = (u.get("familia") || "").split(",").filter(Boolean);
    est.precio = u.get("precio") || "";
    est.stock = u.get("stock") === "1";
    est.orden = u.get("orden") || "";
  }
  function escribirURL() {
    var u = new URLSearchParams();
    if (est.q) u.set("q", est.q);
    if (est.genero) u.set("genero", est.genero);
    if (est.marca.length) u.set("marca", est.marca.join(","));
    if (est.familia.length) u.set("familia", est.familia.join(","));
    if (est.precio) u.set("precio", est.precio);
    if (est.stock) u.set("stock", "1");
    if (est.orden) u.set("orden", est.orden);
    var s = u.toString();
    history.replaceState(null, "", location.pathname + (s ? "?" + s : ""));
  }
  function sincronizarControles() {
    panel.querySelectorAll("input").forEach(function (i) {
      if (i.name === "genero") i.checked = i.value === est.genero;
      else if (i.name === "precio") i.checked = i.value === est.precio;
      else if (i.name === "stock") i.checked = est.stock;
      else i.checked = est[i.name].indexOf(i.value) !== -1;
    });
    selOrden.value = est.orden;
    if (form) { form.querySelector("input").value = est.q; var s = form.querySelector("select"); if (s) s.value = est.genero; }
  }
  function chip(texto, quitar) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = texto + "  ✕"; b.setAttribute("aria-label", "Quitar filtro " + texto);
    b.addEventListener("click", function () { quitar(); aplicar(); });
    activos.appendChild(b);
  }
  function aplicar() {
    escribirURL(); sincronizarControles();
    var visibles = 0;
    cards.forEach(function (el) {
      var p = porSlug[el.getAttribute("data-slug")];
      var r = RANGOS[est.precio];
      var ok = coincide(p, est.q) &&
        (!est.genero || p.genero === est.genero) &&
        (!est.marca.length || est.marca.indexOf(p.marcaSlug) !== -1) &&
        (!est.familia.length || est.familia.indexOf(p.familia) !== -1) &&
        (!r || (p.precio >= r[0] && p.precio <= r[1])) &&
        (!est.stock || p.stock > 0);
      el.hidden = !ok; if (ok) visibles++;
    });
    var orden = ordenOriginal.slice();
    if (est.orden === "precio-asc") orden.sort(function (a, b) { return porSlug[a.dataset.slug].precio - porSlug[b.dataset.slug].precio; });
    if (est.orden === "precio-desc") orden.sort(function (a, b) { return porSlug[b.dataset.slug].precio - porSlug[a.dataset.slug].precio; });
    if (est.orden === "nombre") orden.sort(function (a, b) { return porSlug[a.dataset.slug].nombre.localeCompare(porSlug[b.dataset.slug].nombre); });
    orden.forEach(function (el) { grid.appendChild(el); });

    conteo.innerHTML = "<b>" + visibles + "</b> de " + cards.length + " fragancias" + (est.q ? " para “" + est.q.replace(/</g, "&lt;") + "”" : "");
    vacio.hidden = visibles !== 0;
    activos.innerHTML = "";
    if (est.q) chip("“" + est.q + "”", function () { est.q = ""; });
    if (est.genero) chip(NOMBRES.genero[est.genero] || est.genero, function () { est.genero = ""; });
    est.marca.forEach(function (m) { chip(NOMBRES.marca[m] || m, function () { est.marca = est.marca.filter(function (x) { return x !== m; }); }); });
    est.familia.forEach(function (f) { chip(NOMBRES.familia[f] || f, function () { est.familia = est.familia.filter(function (x) { return x !== f; }); }); });
    if (est.precio) chip(NOMBRES.precio[est.precio], function () { est.precio = ""; });
    if (est.stock) chip("Disponible ahora", function () { est.stock = false; });

    var t = est.genero ? "Perfumes para " + (NOMBRES.genero[est.genero] || "").toLowerCase() :
      est.marca.length === 1 ? "Perfumes " + NOMBRES.marca[est.marca[0]] :
      est.familia.length === 1 ? "Familia " + (NOMBRES.familia[est.familia[0]] || "").toLowerCase() : tituloBase;
    titulo.textContent = t;
  }
  panel.addEventListener("change", function (e) {
    var i = e.target;
    if (i.name === "genero") est.genero = i.checked ? i.value : "";
    else if (i.name === "precio") est.precio = i.checked ? i.value : "";
    else if (i.name === "stock") est.stock = i.checked;
    else {
      var lista = est[i.name].filter(function (x) { return x !== i.value; });
      if (i.checked) lista.push(i.value);
      est[i.name] = lista;
    }
    aplicar();
  });
  // Permite desmarcar un radio volviendo a pulsarlo
  panel.querySelectorAll('input[type="radio"]').forEach(function (r) {
    r.addEventListener("click", function () {
      if (r.getAttribute("data-estaba") === "1") { r.checked = false; est[r.name] = ""; aplicar(); }
      panel.querySelectorAll('input[name="' + r.name + '"]').forEach(function (o) { o.setAttribute("data-estaba", o.checked ? "1" : "0"); });
    });
  });
  selOrden.addEventListener("change", function () { est.orden = selOrden.value; aplicar(); });
  document.getElementById("limpiar").addEventListener("click", function () {
    est = { q: "", genero: "", marca: [], familia: [], precio: "", stock: false, orden: est.orden }; aplicar();
  });
  var btnF = document.getElementById("btn-filtros");
  btnF.addEventListener("click", function () {
    var abierto = panel.classList.toggle("abierto");
    btnF.setAttribute("aria-expanded", String(abierto));
  });
  window.BKH_FILTRAR = function (o) { est.q = o.q; est.genero = o.genero; aplicar(); };
  leerURL();
  aplicar();
})();

/* ---------- Pedido con varios perfumes (un solo mensaje de WhatsApp) ----------
   Se guarda en el navegador (localStorage); no hay carrito ni pago en la web. */
(function () {
  var BASE = document.documentElement.getAttribute("data-base") || "";
  var PRODUCTOS = window.BKH_PRODUCTOS || [];
  var porSlug = {};
  PRODUCTOS.forEach(function (p) { porSlug[p.slug] = p; });
  var CLAVE = "bkh-pedido";
  var panel = document.getElementById("pedido");
  if (!panel) return;
  var lista = panel.querySelector(".pedido-lista");
  var enviar = panel.querySelector(".pedido-enviar");
  var flotante = document.querySelector(".pedido-flotante");
  var WSP = enviar.getAttribute("href").split("?")[0];
  var ultimoFoco = null;

  function leer() {
    try { return (JSON.parse(localStorage.getItem(CLAVE)) || []).filter(function (x) { return porSlug[x.s] && x.c > 0; }); }
    catch (e) { return []; }
  }
  function guardar(items) { try { localStorage.setItem(CLAVE, JSON.stringify(items)); } catch (e) {} pintar(); }
  function total(items) { return items.reduce(function (t, x) { return t + porSlug[x.s].precio * x.c; }, 0); }
  function unidades(items) { return items.reduce(function (t, x) { return t + x.c; }, 0); }

  function pintar() {
    var items = leer();
    var n = unidades(items), t = total(items);
    document.querySelectorAll(".pedido-n").forEach(function (b) { b.textContent = n; b.hidden = n === 0; });
    document.querySelectorAll(".pedido-total").forEach(function (b) { b.textContent = n ? "$" + t : ""; });
    if (flotante) flotante.hidden = n === 0;
    panel.classList.toggle("vacio", n === 0);
    lista.innerHTML = items.map(function (x) {
      var p = porSlug[x.s];
      return '<li><a href="' + BASE + 'producto/' + p.slug + '.html"><small>' + p.marca + '</small>' + p.nombre + '</a>' +
        '<div class="cant"><button type="button" data-menos="' + p.slug + '" aria-label="Quitar uno">−</button><span>' + x.c +
        '</span><button type="button" data-mas="' + p.slug + '" aria-label="Agregar uno">+</button></div>' +
        '<b>$' + p.precio * x.c + '</b></li>';
    }).join("");
    var lineas = items.map(function (x) {
      var p = porSlug[x.s];
      return "• " + (x.c > 1 ? x.c + " x " : "") + p.marca + " " + p.nombre + " (" + p.tam + "), $" + p.precio * x.c;
    });
    var texto = "Hola Bakhoor, quiero hacer este pedido:\n" + lineas.join("\n") + "\nTotal: $" + t + ". ¿Están disponibles?";
    enviar.setAttribute("href", WSP + "?text=" + encodeURIComponent(texto));
    document.querySelectorAll("[data-agregar]").forEach(function (b) {
      var en = items.some(function (x) { return x.s === b.getAttribute("data-agregar"); });
      b.classList.toggle("en-pedido", en);
    });
  }
  function cambiar(slug, d) {
    var items = leer(), it = items.filter(function (x) { return x.s === slug; })[0];
    if (it) it.c += d; else if (d > 0) items.push({ s: slug, c: 1 });
    guardar(items.filter(function (x) { return x.c > 0; }));
  }
  function avisar(btn, p) {
    var t = document.createElement("div");
    t.className = "aviso-pedido"; t.setAttribute("role", "status");
    t.innerHTML = "<span>✓ Agregado al pedido</span><button type='button'>Ver pedido</button>";
    t.querySelector("button").addEventListener("click", abrir);
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add("sale"); }, 2600);
    setTimeout(function () { t.remove(); }, 3100);
  }
  function abrir() {
    ultimoFoco = document.activeElement;
    document.querySelectorAll(".aviso-pedido").forEach(function (x) { x.remove(); });
    panel.hidden = false; document.body.classList.add("con-panel");
    panel.querySelector(".cerrar-pedido").focus();
  }
  function cerrar() {
    panel.hidden = true; document.body.classList.remove("con-panel");
    if (ultimoFoco) ultimoFoco.focus();
  }
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-agregar]");
    if (b) { e.preventDefault(); cambiar(b.getAttribute("data-agregar"), 1); avisar(b, porSlug[b.getAttribute("data-agregar")]); return; }
    if (e.target.closest(".abrir-pedido")) { abrir(); return; }
    if (e.target.closest(".cerrar-pedido") || e.target === panel) { cerrar(); return; }
    var m = e.target.closest("[data-mas]"); if (m) { cambiar(m.getAttribute("data-mas"), 1); return; }
    var n = e.target.closest("[data-menos]"); if (n) { cambiar(n.getAttribute("data-menos"), -1); return; }
    if (e.target.closest(".pedido-vaciar")) { guardar([]); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) cerrar(); });
  window.addEventListener("storage", pintar);
  pintar();
})();
