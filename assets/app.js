"use strict";

/* ---------- Letra grande: leer mejor, con memoria en este aparato ---------- */
(function () {
  var btn = document.getElementById("letra-grande-btn");
  if (!btn) return;
  function pinta() {
    var activa = document.documentElement.classList.contains("letra-grande");
    btn.setAttribute("aria-pressed", activa ? "true" : "false");
    btn.textContent = activa ? "A Letra normal" : "A+ Letra grande";
    btn.title = activa ? "Volver a la letra normal" : "Poner la letra más grande para leer mejor";
  }
  btn.addEventListener("click", function () {
    var activa = document.documentElement.classList.toggle("letra-grande");
    try { localStorage.setItem("aurora-letra-grande", activa ? "1" : "0"); } catch (e) {}
    pinta();
  });
  pinta();
})();

/* ---------- Pestañas: marcar la sección visible ---------- */
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll(".tabs a"));
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
  if (!("IntersectionObserver" in window)) return;
  var obs = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting && byId[e.target.id]) {
        links.forEach(function (a) { a.classList.remove("is-active"); });
        byId[e.target.id].classList.add("is-active");
      }
    });
  }, { rootMargin: "-35% 0px -55% 0px" });
  document.querySelectorAll("main section[id]").forEach(function (s) { obs.observe(s); });
})();

/* ---------- Fondo animado del héroe: red de nodos ---------- */
(function () {
  var canvas = document.getElementById("hero-canvas");
  if (!canvas) return;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var ctx = canvas.getContext("2d");
  var nodes = [], W = 0, H = 0, raf = null;

  function resize() {
    var r = canvas.parentElement.getBoundingClientRect();
    W = canvas.width = Math.max(320, Math.floor(r.width));
    H = canvas.height = Math.max(320, Math.floor(r.height));
    var n = Math.min(64, Math.floor(W * H / 26000));
    nodes = [];
    for (var i = 0; i < n; i++) {
      nodes.push({
        x: Math.random() * W, y: Math.random() * H,
        vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35,
        r: 1.6 + Math.random() * 2.4, amber: Math.random() < 0.22
      });
    }
  }
  function draw() {
    ctx.clearRect(0, 0, W, H);
    var i, j, a, b, dx, dy, d;
    for (i = 0; i < nodes.length; i++) {
      for (j = i + 1; j < nodes.length; j++) {
        a = nodes[i]; b = nodes[j];
        dx = a.x - b.x; dy = a.y - b.y; d = dx * dx + dy * dy;
        if (d < 150 * 150) {
          ctx.strokeStyle = "rgba(45,212,191," + (0.20 * (1 - d / 22500)).toFixed(3) + ")";
          ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
        }
      }
    }
    nodes.forEach(function (p) {
      ctx.fillStyle = p.amber ? "rgba(245,158,11,.9)" : "rgba(45,212,191,.85)";
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > W) p.vx *= -1;
      if (p.y < 0 || p.y > H) p.vy *= -1;
    });
    if (!reduce) raf = requestAnimationFrame(draw);
  }
  resize(); draw();
  window.addEventListener("resize", function () {
    if (raf) cancelAnimationFrame(raf);
    resize(); draw();
  });
})();

/* ---------- Recorrido paso a paso ---------- */
(function () {
  var steps = [
    {
      title: "1. Crear el proyecto: pregunta e hipótesis",
      body: "Todo empieza con una pregunta clara. En el proyecto se registran la pregunta de investigación, la hipótesis, el protocolo y el análisis previsto, antes de tocar ningún dato. Así, el resultado final siempre puede contrastarse con lo que se quería comprobar.",
      recorded: "<strong>Queda registrado:</strong> pregunta, hipótesis, protocolo, fecha de creación y responsables del proyecto."
    },
    {
      title: "2. Importar el CSV con origen y versión",
      body: "La tabla de datos se importa indicando su origen. Aurora Cell calcula su huella SHA-256 y la guarda como una versión identificada: si el archivo cambia después, la huella cambia y nadie confunde una versión con otra.",
      recorded: "<strong>Queda registrado:</strong> archivo, origen, fecha de importación, huella SHA-256 y número de filas."
    },
    {
      title: "3. Ejecutar y comparar dos simulaciones A/B",
      body: "Se confirman los parámetros y se ejecutan dos condiciones comparables, por ejemplo dos constantes de tiempo de un circuito RC. La comparación se hace con las mismas unidades y queda vinculada a la versión exacta de los datos.",
      recorded: "<strong>Queda registrado:</strong> parámetros de cada condición, fecha de ejecución, resultados y tabla de comparación A/B."
    },
    {
      title: "4. Revisar y dejar constancia",
      body: "Otra persona —o el propio autor días después— revisa el caso y deja su nota vinculada a esa ejecución concreta, no a un archivo suelto. La revisión forma parte del historial del proyecto.",
      recorded: "<strong>Queda registrado:</strong> nota de revisión, autor, fecha y ejecución a la que se refiere."
    },
    {
      title: "5. Generar el informe con procedencia",
      body: "El informe reúne pregunta, hipótesis, fuentes con su huella, parámetros, comparación, revisión y fechas. Quien lo recibe puede recuperar el contexto, repetir el caso y comprobar cómo se llegó al resultado.",
      recorded: "<strong>Queda registrado:</strong> informe exportable (Markdown, CSV, JSON y, según el módulo, DOCX o PDF) con referencias completas."
    }
  ];
  var panel = document.getElementById("flow-panel");
  var buttons = Array.prototype.slice.call(document.querySelectorAll(".flow-step"));
  var progress = document.getElementById("flow-progress");
  var current = 0;

  function show(i) {
    current = Math.max(0, Math.min(steps.length - 1, i));
    var s = steps[current];
    panel.innerHTML = "<h3>" + s.title + "</h3><p>" + s.body + "</p><p class=\"recorded\">" + s.recorded + "</p>";
    buttons.forEach(function (b, j) {
      b.classList.toggle("is-active", j === current);
      b.setAttribute("aria-selected", j === current ? "true" : "false");
    });
    progress.style.width = ((current + 1) / steps.length * 100) + "%";
    document.getElementById("flow-prev").disabled = current === 0;
    document.getElementById("flow-next").textContent =
      current === steps.length - 1 ? "Volver al paso 1" : "Siguiente paso →";
  }
  buttons.forEach(function (b) {
    b.addEventListener("click", function () { show(parseInt(b.dataset.step, 10)); });
  });
  document.getElementById("flow-prev").addEventListener("click", function () { show(current - 1); });
  document.getElementById("flow-next").addEventListener("click", function () {
    show(current === steps.length - 1 ? 0 : current + 1);
  });
  show(0);
})();

/* ---------- Demostración A/B: circuito RC ---------- */
(function () {
  var els = {
    vs: document.getElementById("in-vs"), ta: document.getElementById("in-ta"),
    tb: document.getElementById("in-tb"), tmax: document.getElementById("in-tmax"),
    ovs: document.getElementById("out-vs"), ota: document.getElementById("out-ta"),
    otb: document.getElementById("out-tb"), otmax: document.getElementById("out-tmax"),
    chart: document.getElementById("chart"), verdict: document.getElementById("demo-verdict")
  };
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var anim = null;

  function fmt(n, dec) {
    return n.toFixed(dec).replace(".", ",");
  }
  function params() {
    return {
      vs: parseFloat(els.vs.value), ta: parseFloat(els.ta.value),
      tb: parseFloat(els.tb.value), tmax: parseFloat(els.tmax.value)
    };
  }
  function voltage(vs, tau, t) { return vs * (1 - Math.exp(-t / tau)); }

  /* Serie completa A/B: 51 puntos por condición. */
  function series(p) {
    var rows = [];
    for (var i = 0; i <= 50; i++) {
      var t = p.tmax * i / 50;
      rows.push({ t: t, a: voltage(p.vs, p.ta, t), b: voltage(p.vs, p.tb, t) });
    }
    return rows;
  }

  /* Prueba de capacidad: repetir el cálculo desde los parámetros y
     comparar punto por punto, midiendo el tiempo y sellando el
     resultado con su huella SHA-256. */
  var lastProof = null, proofToken = 0;
  function verifyProof(p) {
    var token = ++proofToken;
    var start = performance.now();
    var first = series(p), second = series(p);
    var checked = 0, matches = 0;
    first.forEach(function (row, i) {
      ["a", "b"].forEach(function (k) {
        checked++;
        if (row[k] === second[i][k]) matches++;
      });
    });
    var elapsed = performance.now() - start;
    var payload = JSON.stringify({
      parametros: p,
      puntos: first.map(function (r) {
        return [r.t.toFixed(3), r.a.toFixed(6), r.b.toFixed(6)];
      })
    });
    lastProof = { params: p, rows: first, checked: checked, matches: matches,
                  elapsed: elapsed, hash: null };
    document.getElementById("proof-badge").textContent =
      matches === checked ? "✓ Repetible" : "✗ No coincide";
    document.getElementById("proof-points").textContent = checked;
    document.getElementById("proof-match").textContent =
      fmt(matches / checked * 100, 0) + " %";
    document.getElementById("proof-time").textContent =
      fmt(elapsed, elapsed < 10 ? 2 : 1) + " ms";
    var hashEl = document.getElementById("proof-hash");
    hashEl.textContent = "calculando…";
    if (window.crypto && crypto.subtle && window.TextEncoder) {
      crypto.subtle.digest("SHA-256", new TextEncoder().encode(payload))
        .then(function (buf) {
          if (token !== proofToken) return;
          var hex = Array.from(new Uint8Array(buf)).map(function (b) {
            return b.toString(16).padStart(2, "0");
          }).join("");
          lastProof.hash = hex;
          hashEl.textContent = hex.slice(0, 16) + "…";
        })
        .catch(function () {
          if (token === proofToken) hashEl.textContent = "no disponible";
        });
    } else {
      hashEl.textContent = "no disponible";
    }
  }

  function draw(p, upto) {
    var c = els.chart, ctx = c.getContext("2d");
    var W = c.width, H = c.height, padL = 56, padR = 18, padT = 18, padB = 42;
    var iw = W - padL - padR, ih = H - padT - padB;
    ctx.clearRect(0, 0, W, H);
    ctx.font = "13px system-ui, sans-serif";

    /* rejilla y ejes */
    ctx.strokeStyle = "rgba(148,197,220,.25)"; ctx.fillStyle = "#a9c2d1"; ctx.lineWidth = 1;
    for (var i = 0; i <= 4; i++) {
      var y = padT + ih - (ih * i / 4), v = p.vs * i / 4;
      ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(padL + iw, y); ctx.stroke();
      ctx.textAlign = "right"; ctx.fillText(fmt(v, 1) + " V", padL - 8, y + 4);
    }
    for (var j = 0; j <= 5; j++) {
      var x = padL + iw * j / 5, t = p.tmax * j / 5;
      ctx.textAlign = "center";
      ctx.fillText(fmt(t, t % 1 ? 1 : 0) + " s", x, padT + ih + 22);
    }
    ctx.textAlign = "left";
    ctx.fillText("Tensión del condensador", padL, padT - 4);

    function curve(tau, color) {
      ctx.strokeStyle = color; ctx.lineWidth = 3; ctx.beginPath();
      var steps = 160, tEnd = p.tmax * upto;
      for (var k = 0; k <= steps; k++) {
        var tt = tEnd * k / steps;
        var xx = padL + iw * tt / p.tmax;
        var yy = padT + ih - ih * voltage(p.vs, tau, tt) / p.vs;
        if (k === 0) ctx.moveTo(xx, yy); else ctx.lineTo(xx, yy);
      }
      ctx.stroke();
      var vy = padT + ih - ih * voltage(p.vs, tau, tEnd) / p.vs;
      ctx.fillStyle = color;
      ctx.beginPath(); ctx.arc(padL + iw * upto, vy, 5, 0, Math.PI * 2); ctx.fill();
    }
    curve(p.ta, "#2dd4bf");
    curve(p.tb, "#f59e0b");
  }

  function update(animate) {
    var p = params();
    els.ovs.textContent = fmt(p.vs, 1) + " V";
    els.ota.textContent = fmt(p.ta, 1) + " s";
    els.otb.textContent = fmt(p.tb, 1) + " s";
    els.otmax.textContent = fmt(p.tmax, 0) + " s";

    var va = voltage(p.vs, p.ta, p.tmax), vb = voltage(p.vs, p.tb, p.tmax);
    document.getElementById("cell-ta").textContent = fmt(p.ta, 1);
    document.getElementById("cell-tb").textContent = fmt(p.tb, 1);
    document.getElementById("cell-va").textContent = fmt(va, 3);
    document.getElementById("cell-vb").textContent = fmt(vb, 3);
    document.getElementById("cell-pa").textContent = fmt(va / p.vs * 100, 2) + " %";
    document.getElementById("cell-pb").textContent = fmt(vb / p.vs * 100, 2) + " %";

    var faster = p.ta < p.tb ? "A" : (p.tb < p.ta ? "B" : null);
    els.verdict.innerHTML = faster
      ? "La condición <strong>" + faster + "</strong> carga más rápido (menor τ). " +
        "Diferencia de tensión final: <strong>" + fmt(Math.abs(va - vb), 3) + " V</strong>. " +
        "En Aurora Cell, esta comparación y su procedencia quedan guardadas en el informe del proyecto."
      : "Ambas condiciones tienen la misma τ: las curvas coinciden. Prueba a separar los valores para ver la comparación A/B.";

    verifyProof(p);

    if (anim) cancelAnimationFrame(anim);
    if (animate && !reduce) {
      var start = null;
      var frame = function (ts) {
        if (!start) start = ts;
        var k = Math.min(1, (ts - start) / 1100);
        draw(p, k);
        if (k < 1) anim = requestAnimationFrame(frame);
      };
      anim = requestAnimationFrame(frame);
    } else {
      draw(p, 1);
    }
  }

  ["vs", "ta", "tb", "tmax"].forEach(function (k) {
    els[k].addEventListener("input", function () { update(false); });
  });
  document.getElementById("btn-run").addEventListener("click", function () { update(true); });

  function download(name, text, type) {
    var blob = new Blob([text], { type: type });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
  }

  document.getElementById("btn-csv").addEventListener("click", function () {
    var p = params();
    var rows = ["tiempo_s,tension_A_V,tension_B_V,fuente_V,tau_A_s,tau_B_s"];
    series(p).forEach(function (r) {
      rows.push([r.t.toFixed(3), r.a.toFixed(6), r.b.toFixed(6),
                 p.vs, p.ta, p.tb].join(","));
    });
    download("aurora-cell-simulaciones.csv", rows.join("\n") + "\n",
             "text/csv;charset=utf-8");
  });

  document.getElementById("btn-report").addEventListener("click", function () {
    var p = params();
    if (!lastProof) verifyProof(p);
    var va = voltage(p.vs, p.ta, p.tmax), vb = voltage(p.vs, p.tb, p.tmax);
    var lines = [
      "# Aurora Cell — Informe de demostración comprobable",
      "",
      "Generado el " + new Date().toLocaleString("es-ES") +
        " desde la demostración pública de Aurora Cell.",
      "Datos sintéticos (carga de un circuito RC); sin datos de personas.",
      "",
      "## Parámetros",
      "- Tensión de la fuente: " + fmt(p.vs, 1) + " V",
      "- Constante de tiempo τ, condición A: " + fmt(p.ta, 1) + " s",
      "- Constante de tiempo τ, condición B: " + fmt(p.tb, 1) + " s",
      "- Duración de la simulación: " + fmt(p.tmax, 0) + " s",
      "",
      "## Comparación A/B",
      "| Condición | τ (s) | Tensión final (V) | % de la fuente |",
      "|---|---|---|---|",
      "| A | " + fmt(p.ta, 1) + " | " + fmt(va, 3) + " | " + fmt(va / p.vs * 100, 2) + " % |",
      "| B | " + fmt(p.tb, 1) + " | " + fmt(vb, 3) + " | " + fmt(vb / p.vs * 100, 2) + " % |",
      "",
      "## Prueba de repetibilidad",
      "- Puntos repetidos y comparados: " + lastProof.checked,
      "- Coincidencia punto por punto: " +
        fmt(lastProof.matches / lastProof.checked * 100, 0) + " %",
      "- Tiempo de cálculo y comprobación: " + fmt(lastProof.elapsed, 2) + " ms",
      "- Huella SHA-256 de parámetros y resultados: " +
        (lastProof.hash || "calculándose; vuelve a descargar en unos segundos"),
      "",
      "## Qué demuestra",
      "El resultado no hay que creerlo: con los parámetros guardados se repite",
      "y se comprueba punto por punto, y la huella delata cualquier cambio.",
      "Eso es lo que Aurora Cell conserva para cada proyecto: documentos,",
      "datos, simulaciones, revisiones e informes enlazados en tu ordenador.",
      "",
      "Página: https://chirivellaguillermo6-ux.github.io/aurora-cell/",
      ""
    ];
    download("aurora-cell-informe-comprobable.md", lines.join("\n"),
             "text/markdown;charset=utf-8");
  });

  update(true);
})();

/* ---------- Novedades desde novedades.json ---------- */
(function () {
  var list = document.getElementById("timeline");
  var months = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
                "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
  function pretty(iso) {
    var parts = iso.split("-");
    return parseInt(parts[2], 10) + " de " + months[parseInt(parts[1], 10) - 1] + " de " + parts[0];
  }
  function render(data) {
    list.innerHTML = "";
    (data.novedades || []).forEach(function (n) {
      var li = document.createElement("li");
      var time = document.createElement("time");
      time.dateTime = n.fecha; time.textContent = pretty(n.fecha);
      var h = document.createElement("h3"); h.textContent = n.titulo;
      var p = document.createElement("p"); p.textContent = n.descripcion;
      li.appendChild(time); li.appendChild(h); li.appendChild(p);
      if (n.etiqueta) {
        var tag = document.createElement("span");
        tag.className = "tag"; tag.textContent = n.etiqueta;
        li.appendChild(tag);
      }
      list.appendChild(li);
    });
    if (data.actualizado) {
      document.getElementById("last-updated").textContent = pretty(data.actualizado);
    }
  }
  fetch("novedades.json", { cache: "no-cache" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(render)
    .catch(function () {
      list.innerHTML = "<li><h3>Novedades en el repositorio</h3>" +
        "<p>Consulta las mejoras recientes en el historial del " +
        "<a href=\"https://github.com/chirivellaguillermo6-ux/aurora-cell/commits/main\">repositorio de GitHub</a>.</p></li>";
    });
})();

/* ---------- Vídeos incrustados por fragmentos (explicativo + Ada y Leo) ---------- */
(function () {
  function decodeBase64(text) {
    var binary = window.atob(text.replace(/\s/g, ""));
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }
  document.querySelectorAll("[data-video-load]").forEach(function (button) {
    var video = document.getElementById(button.getAttribute("data-video-load"));
    if (!video) return;
    var status = document.querySelector('[data-video-status="' + video.id + '"]');
    var base = video.getAttribute("data-video-base") || "";
    function chunkUrl(n) {
      var padded = ("00" + n).slice(-3);
      return base + padded + ".txt";
    }
    button.addEventListener("click", function () {
      var total = parseInt(video.getAttribute("data-video-chunks"), 10) || 0;
      var parts = new Array(total);
      var done = 0;
      button.disabled = true;
      button.querySelector("span:last-child").textContent = "Cargando el vídeo…";
      if (status) status.textContent = "Cargando el vídeo, un momento…";
      var requests = [];
      for (var n = 1; n <= total; n++) {
        (function (index) {
          requests.push(fetch(chunkUrl(index))
            .then(function (r) {
              if (!r.ok) throw new Error("parte no encontrada aquí");
              return r.text();
            })
            .catch(function () {
              /* Respaldo: la copia gemela en GitHub Pages guarda los mismos fragmentos */
              return fetch("https://chirivellaguillermo6-ux.github.io/aurora-cell/" + chunkUrl(index))
                .then(function (r) {
                  if (!r.ok) throw new Error("No se pudo cargar una parte del vídeo");
                  return r.text();
                });
            })
            .then(function (text) {
              parts[index - 1] = decodeBase64(text);
              done += 1;
              if (status) status.textContent = "Cargando el vídeo… " + Math.round(done / total * 100) + " %";
            }));
        })(n);
      }
      Promise.all(requests)
        .then(function () {
          var blob = new Blob(parts, { type: "video/mp4" });
          video.src = URL.createObjectURL(blob);
          video.load();
          button.hidden = true;
          if (status) status.textContent = "Vídeo listo. Pulsa reproducir cuando quieras.";
          var play = video.play();
          if (play && play.catch) play.catch(function () {
            if (status) status.textContent = "Vídeo listo. Pulsa el botón de reproducir del reproductor.";
          });
        })
        .catch(function () {
          button.disabled = false;
          button.querySelector("span:last-child").textContent = "Intentar cargar el vídeo otra vez";
          if (status) status.textContent = "No se pudo cargar el vídeo aquí. Inténtalo otra vez en un momento.";
        });
    });
  });

  /* Copiar mensaje navideño para compartir */
  var copyBtn = document.getElementById("navidad-copy");
  var copied = document.getElementById("navidad-copied");
  if (copyBtn) {
    copyBtn.addEventListener("click", function () {
      var text = "🎄 Regala curiosidad esta Navidad: dos vídeos cortos de Ada y Leo explican el ADN en lenguaje sencillo, con Aurora Cell. https://aurora-cell.vercel.app/#ada-y-leo";
      function done() { if (copied) copied.textContent = "Mensaje copiado. Pégalo donde quieras compartirlo."; }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () {
          if (copied) copied.textContent = text;
        });
      } else if (copied) {
        copied.textContent = text;
      }
    });
  }
})();

/* Pruebas en vivo: comprobaciones reales en el navegador con datos sintéticos */
(function () {
  var runBtn = document.getElementById("btn-live-tests");
  if (!runBtn) return;
  var status = document.getElementById("live-status");
  var bar = document.getElementById("live-progress-bar");
  var summary = document.getElementById("live-summary");
  var csvBtn = document.getElementById("btn-live-csv");
  var reportBtn = document.getElementById("btn-live-report");
  var chart = document.getElementById("live-chart");
  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var lastCsv = "", lastReport = "";

  function wait(ms) { return new Promise(function (r) { setTimeout(r, reduced ? 30 : ms); }); }
  function fmt(n, d) { return n.toFixed(d).replace(".", ","); }
  function voltage(vs, tau, t) { return vs * (1 - Math.exp(-t / tau)); }
  function series() {
    var rows = [];
    for (var i = 0; i <= 100; i++) {
      var t = i * 0.05;
      rows.push({ t: t, a: voltage(5, 1, t), b: voltage(5, 2, t) });
    }
    return rows;
  }
  function findAnomalies(rows) {
    var found = [], leader = null;
    ["a", "b"].forEach(function (key) {
      for (var i = 1; i < rows.length; i++) {
        if (rows[i - 1][key] - rows[i][key] > 1e-9) {
          found.push({ label: key.toUpperCase(), t: rows[i].t, from: rows[i - 1][key], to: rows[i][key] });
        }
      }
    });
    rows.forEach(function (r) {
      var current = r.a - r.b > 1e-9 ? "A" : (r.b - r.a > 1e-9 ? "B" : null);
      if (current && leader && current !== leader) found.push({ label: current, t: r.t, from: r.a, to: r.b });
      if (current) leader = current;
    });
    return found;
  }
  function growthFinal(rate) {
    var initial = 1, capacity = 10, days = 10;
    return capacity / (1 + ((capacity - initial) / initial) * Math.exp(-rate * days));
  }
  function sensitivity() {
    function check(rate) {
      return { menos: growthFinal(rate * 0.9), base: growthFinal(rate), mas: growthFinal(rate * 1.1) };
    }
    var a = check(0.55), b = check(0.35);
    return { a: a, b: b, holds: a.menos > b.mas, margin: a.menos - b.mas,
             deltaA: a.mas - a.base, deltaB: b.mas - b.base };
  }
  function toCsv(rows) {
    var lines = ["tiempo_s,condicion_a_v,condicion_b_v"];
    rows.forEach(function (r) { lines.push(r.t.toFixed(2) + "," + r.a.toFixed(6) + "," + r.b.toFixed(6)); });
    return lines.join("\n") + "\n";
  }
  function sha256(text) {
    if (!window.crypto || !crypto.subtle) return Promise.reject(new Error("sin crypto"));
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(function (buf) {
      return Array.from(new Uint8Array(buf)).map(function (b) { return b.toString(16).padStart(2, "0"); }).join("");
    });
  }
  function setState(id, state, label, detail) {
    var el = document.getElementById(id);
    el.classList.remove("is-running", "is-pass", "is-fail");
    if (state) el.classList.add(state);
    el.querySelector(".live-result").textContent = label;
    if (detail) el.querySelector(".live-detail").textContent = detail;
  }
  function drawChart(rows, upto) {
    var ctx = chart.getContext("2d"), W = chart.width, H = chart.height, pad = 34;
    ctx.clearRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(148,197,220,.35)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(pad, 12); ctx.lineTo(pad, H - pad); ctx.lineTo(W - 12, H - pad); ctx.stroke();
    ctx.fillStyle = "#a9c2d1"; ctx.font = "15px system-ui, sans-serif";
    ctx.fillText("5 V", 2, 24); ctx.fillText("0", 12, H - pad + 4); ctx.fillText("5 s", W - 42, H - 8);
    function curve(key, color) {
      ctx.strokeStyle = color; ctx.lineWidth = 4; ctx.lineJoin = "round"; ctx.beginPath();
      rows.slice(0, upto).forEach(function (r, i) {
        var x = pad + (r.t / 5) * (W - pad - 18), y = (H - pad) - (r[key] / 5) * (H - pad - 18);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();
    }
    curve("a", "#2dd4bf"); curve("b", "#f59e0b");
    ctx.fillStyle = "#2dd4bf"; ctx.fillText("A (τ=1 s)", pad + 14, 28);
    ctx.fillStyle = "#f59e0b"; ctx.fillText("B (τ=2 s)", pad + 120, 28);
  }
  function download(name, text, type) {
    var url = URL.createObjectURL(new Blob([text], { type: type }));
    var a = document.createElement("a"); a.href = url; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
  }
  csvBtn.addEventListener("click", function () { if (lastCsv) download("aurora-cell-prueba-en-vivo.csv", lastCsv, "text/csv"); });
  reportBtn.addEventListener("click", function () { if (lastReport) download("aurora-cell-informe-prueba-en-vivo.md", lastReport, "text/markdown"); });

  runBtn.addEventListener("click", function () {
    runBtn.disabled = true; csvBtn.disabled = true; reportBtn.disabled = true;
    summary.textContent = ""; bar.style.width = "0%";
    ["live-test-repeat", "live-test-hash", "live-test-compare", "live-test-report", "live-test-anomaly", "live-test-sensitivity"].forEach(function (id) {
      setState(id, "", "En espera", "Todavía no ejecutada.");
    });
    drawChart(series(), 0);
    var passed = 0, totalStart = performance.now(), rows = series(), csv = toCsv(rows), hash = "";

    status.textContent = "Ejecutando la prueba 1 de 6: repetibilidad A/B…";
    setState("live-test-repeat", "is-running", "Ejecutando…", "Calculando dos veces y comparando punto por punto…");
    wait(650).then(function () {
      var t0 = performance.now(), again = series(), mismatches = 0;
      rows.forEach(function (r, i) { if (r.a !== again[i].a || r.b !== again[i].b) mismatches++; });
      var ms = performance.now() - t0, ok = mismatches === 0;
      if (ok) passed++;
      setState("live-test-repeat", ok ? "is-pass" : "is-fail", ok ? "✓ Pasa" : "✗ No pasa",
        "101 puntos repetidos · " + (ok ? "coincidencia 100 %" : mismatches + " diferencias") + " · " + fmt(ms, 1) + " ms");
      bar.style.width = "17%";
      status.textContent = "Ejecutando la prueba 2 de 6: huella SHA-256…";
      setState("live-test-hash", "is-running", "Ejecutando…", "Calculando la huella del CSV sintético…");
      return wait(650);
    }).then(function () {
      var t0 = performance.now();
      return sha256(csv).then(function (h) {
        hash = h; passed++;
        setState("live-test-hash", "is-pass", "✓ Pasa",
          "SHA-256: " + h.slice(0, 16) + "… · " + fmt(performance.now() - t0, 1) + " ms");
      }).catch(function () {
        setState("live-test-hash", "is-fail", "✗ No pasa", "Tu navegador no permitió calcular SHA-256 aquí.");
      });
    }).then(function () {
      bar.style.width = "33%";
      status.textContent = "Ejecutando la prueba 3 de 6: comparación A/B…";
      setState("live-test-compare", "is-running", "Ejecutando…", "Dibujando las curvas A y B…");
      var step = 0;
      return new Promise(function (resolve) {
        (function frame() {
          step += reduced ? 101 : 4;
          drawChart(rows, Math.min(step, 101));
          if (step < 101) requestAnimationFrame(frame); else resolve();
        })();
      });
    }).then(function () {
      var last = rows[rows.length - 1], diff = last.a - last.b, ok = last.a > last.b;
      if (ok) passed++;
      setState("live-test-compare", ok ? "is-pass" : "is-fail", ok ? "✓ Pasa" : "✗ No pasa",
        "A final " + fmt(last.a, 3) + " V · B final " + fmt(last.b, 3) + " V · diferencia " + fmt(diff, 3) + " V");
      bar.style.width = "50%";
      status.textContent = "Ejecutando la prueba 4 de 6: informe con procedencia…";
      setState("live-test-report", "is-running", "Ejecutando…", "Generando el informe al momento…");
      return wait(650);
    }).then(function () {
      var t0 = performance.now(), last = rows[rows.length - 1];
      lastCsv = csv;
      lastReport = [
        "# Informe de prueba en vivo — Aurora Cell", "",
        "Generado en el navegador el " + new Date().toLocaleString("es-ES") + " con datos sintéticos.", "",
        "## Pregunta", "¿Qué condición carga antes el condensador, A (τ=1 s) o B (τ=2 s)?", "",
        "## Parámetros", "- Fuente: 5 V", "- Duración: 5 s", "- Puntos: 101", "",
        "## Resultados", "- A final: " + fmt(last.a, 6) + " V", "- B final: " + fmt(last.b, 6) + " V",
        "- Diferencia final: " + fmt(last.a - last.b, 6) + " V", "",
        "## Procedencia", "- Repetibilidad: cálculo repetido y comparado punto por punto en el navegador.",
        "- Huella SHA-256 del CSV: " + (hash || "no calculada"),
        "- Anomalías a estudiar: ninguna en la serie normal; lo que salga al contrario de lo esperado se señalaría aquí con sus números.",
        "- Sensibilidad ±10 % (crecimiento sintético, cambiando solo el ritmo): A final " + fmt(sensitivity().a.menos, 3) + " / " + fmt(sensitivity().a.base, 3) + " / " + fmt(sensitivity().a.mas, 3) + " y B final " + fmt(sensitivity().b.menos, 3) + " / " + fmt(sensitivity().b.base, 3) + " / " + fmt(sensitivity().b.mas, 3) + "; A sigue delante incluso en el peor cruce, por " + fmt(sensitivity().margin, 3) + ".",
        "- Creado por Juan Miguel Guillem Chirivella. Datos sintéticos; sin datos de personas.", ""
      ].join("\n");
      var ok = lastReport.indexOf("Procedencia") > -1 && hash.length === 64;
      if (ok) passed++;
      setState("live-test-report", ok ? "is-pass" : "is-fail", ok ? "✓ Pasa" : "✗ No pasa",
        "Informe generado con pregunta, parámetros, resultados y huella · " + fmt(performance.now() - t0, 1) + " ms");
      bar.style.width = "67%";
      status.textContent = "Ejecutando la prueba 5 de 6: anomalías a estudiar…";
      setState("live-test-anomaly", "is-running", "Ejecutando…", "Buscando bajadas contrarias y cambios de quién va delante…");
      return wait(650);
    }).then(function () {
      var t0 = performance.now(), normal = findAnomalies(rows);
      var planted = rows.map(function (r) { return { t: r.t, a: r.a, b: r.b }; });
      var before = planted[49].a;
      planted[50].a = 4;
      var caught = findAnomalies(planted), ok = normal.length === 0 && caught.length === 1;
      if (ok) passed++;
      setState("live-test-anomaly", ok ? "is-pass" : "is-fail", ok ? "✓ Pasa" : "✗ No pasa",
        "Serie normal: " + normal.length + " anomalías · bajada plantada a propósito en A (de " + fmt(before, 3) + " V a 4,000 V en t=2,50 s): detectada " + caught.length + " de 1, con sus números · " + fmt(performance.now() - t0, 1) + " ms");
      bar.style.width = "83%";
      status.textContent = "Ejecutando la prueba 6 de 6: ¿y si cambia solo una cosa?…";
      setState("live-test-sensitivity", "is-running", "Ejecutando…", "Repitiendo A y B con el ritmo un 10 % menos y un 10 % más…");
      return wait(650);
    }).then(function () {
      var t0 = performance.now(), s = sensitivity(), ok = s.holds && s.deltaA < s.deltaB;
      if (ok) passed++;
      setState("live-test-sensitivity", ok ? "is-pass" : "is-fail", ok ? "✓ Pasa" : "✗ No pasa",
        "A final: " + fmt(s.a.menos, 3) + " (−10 %) · " + fmt(s.a.base, 3) + " (base) · " + fmt(s.a.mas, 3) + " (+10 %). B final: " + fmt(s.b.menos, 3) + " · " + fmt(s.b.base, 3) + " · " + fmt(s.b.mas, 3) + ". Peor cruce: A con −10 % (" + fmt(s.a.menos, 3) + ") sigue delante de B con +10 % (" + fmt(s.b.mas, 3) + ") por " + fmt(s.margin, 3) + ": la conclusión aguanta. Y lo contrario a lo esperado: el mismo +10 % mueve a A solo +" + fmt(s.deltaA, 3) + " y a B +" + fmt(s.deltaB, 3) + ", porque A ya está cerca del tope de 10 y se frena contra él · " + fmt(performance.now() - t0, 1) + " ms");
      bar.style.width = "100%";
      status.textContent = "Pruebas terminadas.";
      summary.textContent = passed + " de 6 pruebas en vivo superadas en " + fmt((performance.now() - totalStart) / 1000, 1) + " segundos, delante de ti y sin enviar ningún dato.";
      csvBtn.disabled = false; reportBtn.disabled = false; runBtn.disabled = false;
      runBtn.textContent = "▶ Repetir las pruebas en vivo";
    });
  });
  drawChart(series(), 0);

  /* Un solo toque desde la portada: baja a las pruebas y las ejecuta */
  document.querySelectorAll(".js-autorun-live").forEach(function (link) {
    link.addEventListener("click", function () {
      setTimeout(function () { if (!runBtn.disabled) runBtn.click(); }, reduced ? 60 : 650);
    });
  });
})();

/* ---------- Tu camino: ruta según el visitante ---------- */
(function () {
  var buttons = document.querySelectorAll(".path-btn");
  if (!buttons.length) return;
  var title = document.getElementById("path-title");
  var intro = document.getElementById("path-intro");
  var steps = document.getElementById("path-steps");
  var cta = document.getElementById("path-cta");
  var copyBtn = document.getElementById("path-copy");
  var copied = document.getElementById("path-copied");
  var current = "curioso";

  var paths = {
    curioso: {
      title: "Tu ruta si tienes curiosidad",
      intro: "No necesitas saber de investigación. Aurora Cell también es biblioteca y escuela: aprender en lenguaje sencillo y practicar sin miedo a equivocarte.",
      steps: [
        ["Lee una ficha de la biblioteca", "Célula, ADN, médula ósea o placenta, explicados en sencillo y con fuentes.", "#biblioteca", "Ir a la biblioteca"],
        ["Mira las pruebas en vivo", "Cuatro comprobaciones reales delante de ti, en unos segundos y sin instalar nada.", "#pruebas-en-vivo", "Ver las pruebas"],
        ["Empieza tu primera investigación", "La tabla de las doce casillas te guía paso a paso, aunque partas de cero.", "#empezar-investigar", "Empezar paso a paso"]
      ],
      cta: ["Empezar por la biblioteca", "#biblioteca"],
      share: "Estoy mirando Aurora Cell, una biblioteca, laboratorio y escuela para aprender a investigar desde cero, en lenguaje sencillo. Puedes probarlo en un minuto: https://aurora-cell.vercel.app/"
    },
    estudiante: {
      title: "Tu ruta si eres estudiante o docente",
      intro: "Aprender investigando, no solo leyendo: un caso sintético, dos condiciones comparadas y un informe con procedencia que se puede corregir y repetir.",
      steps: [
        ["Haz la demostración A/B", "Mueve los controles, compara las curvas y descarga el informe comprobable.", "#demostracion", "Hacer la demostración"],
        ["Usa la guía de las doce casillas", "Pregunta, hipótesis, variables y revisión, en orden y en lenguaje sencillo.", "#empezar-investigar", "Ver la guía"],
        ["Valora un piloto en clase", "Un grupo, datos sintéticos y medición de tiempo de revisión y repetibilidad.", "#piloto", "Ver la propuesta de piloto"]
      ],
      cta: ["Hacer la demostración A/B", "#demostracion"],
      share: "Aurora Cell sirve para aprender y enseñar a investigar con método: demostración A/B, informe con procedencia y guía desde cero. Pruébalo en un minuto: https://aurora-cell.vercel.app/"
    },
    laboratorio: {
      title: "Tu ruta si trabajas en un laboratorio",
      intro: "Lo que más cuesta no es calcular: es reconstruir qué datos, qué parámetros y qué versión produjeron cada resultado. Eso es lo que Aurora Cell deja enlazado y comprobable.",
      steps: [
        ["Ejecuta las pruebas en vivo", "Repetibilidad punto por punto, huella SHA-256 e informe generado al momento.", "#pruebas-en-vivo", "Ejecutar las pruebas"],
        ["Mira las líneas de investigación", "Placenta y médula ósea/leucemia como escenarios sintéticos para explorar con especialistas, sin prometer resultados médicos.", "#investigacion", "Ver las líneas"],
        ["Propón un piloto pequeño", "Datos sintéticos, comparación con vuestro flujo habitual y métricas claras.", "#piloto", "Ver el piloto"]
      ],
      cta: ["Ejecutar las pruebas en vivo", "#pruebas-en-vivo"],
      share: "Aurora Cell es un laboratorio local para que cada resultado pueda recuperarse, repetirse y comprobarse, con huella SHA-256 y repetibilidad automática. Pruébalo en un minuto: https://aurora-cell.vercel.app/"
    },
    universidad: {
      title: "Tu ruta si vienes de una universidad",
      intro: "Docencia técnica y grupos de investigación en la misma herramienta: casos sintéticos para el aula, método trazable para el grupo y un piloto medible antes de decidir nada.",
      steps: [
        ["Recorre la demostración y las pruebas", "Lo que vería un alumno o un grupo en su primera sesión, sin instalar nada.", "#pruebas-en-vivo", "Ver las pruebas en vivo"],
        ["Revisa biblioteca y guía", "Fichas con fuentes, glosario y ruta desde cero para quien empieza a investigar.", "#biblioteca", "Ver la biblioteca"],
        ["Valora el piloto universitario", "Grupo docente o de laboratorio, datos sintéticos y comparación con el flujo habitual.", "#piloto", "Ver la propuesta de piloto"]
      ],
      cta: ["Ver la propuesta de piloto", "#piloto"],
      share: "Aurora Cell para docencia e investigación universitaria: biblioteca, laboratorio y escuela con método trazable y piloto con datos sintéticos. Pruébalo en un minuto: https://aurora-cell.vercel.app/"
    },
    empresa: {
      title: "Tu ruta si eres empresa o equipo de I+D",
      intro: "Orden y trazabilidad sin montar infraestructura: todo en vuestro ordenador, con procedencia en cada informe y sin nube obligatoria.",
      steps: [
        ["Comprueba el método en vivo", "Repetibilidad, huella e informe delante de ti, en unos segundos.", "#pruebas-en-vivo", "Ejecutar las pruebas"],
        ["Compara frente a carpetas y hojas", "Qué aporta frente a trabajar con archivos sueltos o una hoja de cálculo sola.", "#demostracion", "Ver la comparación"],
        ["Pide una demostración guiada", "Y valora un piloto acotado midiendo tiempo de revisión y repetibilidad.", "#colaboracion", "Ir a colaboración"]
      ],
      cta: ["Ejecutar las pruebas en vivo", "#pruebas-en-vivo"],
      share: "Aurora Cell ayuda a equipos de I+D a que cada resultado quede recuperable, repetible y comprobable, en su propio ordenador. Pruébalo en un minuto: https://aurora-cell.vercel.app/"
    }
  };

  function show(key) {
    var p = paths[key];
    if (!p) return;
    current = key;
    buttons.forEach(function (b) {
      var active = b.dataset.path === key;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    title.textContent = p.title;
    intro.textContent = p.intro;
    steps.innerHTML = "";
    p.steps.forEach(function (s) {
      var li = document.createElement("li");
      var strong = document.createElement("strong");
      strong.textContent = s[0];
      li.appendChild(strong);
      li.appendChild(document.createTextNode(s[1] + " "));
      var a = document.createElement("a");
      a.href = s[2];
      a.textContent = s[3] + " →";
      li.appendChild(a);
      steps.appendChild(li);
    });
    cta.textContent = p.cta[0];
    cta.href = p.cta[1];
    copied.textContent = "";
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () { show(b.dataset.path); });
  });

  copyBtn.addEventListener("click", function () {
    var text = paths[current].share;
    function done() { copied.textContent = "Mensaje copiado. Pégalo donde quieras compartirlo."; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () {
        copied.textContent = text;
      });
    } else {
      copied.textContent = text;
    }
  });

  show("curioso");
})();

/* ---------- Sorpresa: caza el dato cambiado ---------- */
(function () {
  var grid = document.getElementById("surprise-grid");
  var startBtn = document.getElementById("surprise-start");
  var copyBtn = document.getElementById("surprise-copy");
  var status = document.getElementById("surprise-status");
  var seal = document.getElementById("surprise-seal");
  var hashBefore = document.getElementById("surprise-hash-before");
  var hashAfter = document.getElementById("surprise-hash-after");
  var copied = document.getElementById("surprise-copied");
  if (!grid || !startBtn || !status) return;

  var labels = ["Muestra 1", "Muestra 2", "Muestra 3", "Muestra 4", "Muestra 5", "Muestra 6"];
  var original = [], current = [], changedIndex = -1, startedAt = 0, state = "ready", resultText = "";

  function fmt(n) { return n.toFixed(2).replace(".", ","); }
  function canonical(values) {
    return labels.map(function (label, i) { return label + "=" + values[i].toFixed(2) + " V"; }).join("\n");
  }
  function sha256(text) {
    if (!window.crypto || !crypto.subtle || !window.TextEncoder) return Promise.resolve(null);
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(function (buf) {
      return Array.prototype.map.call(new Uint8Array(buf), function (b) {
        return ("0" + b.toString(16)).slice(-2);
      }).join("");
    }).catch(function () { return null; });
  }
  function shortHash(hash) { return hash ? hash.slice(0, 18) + "…" : "no disponible en este navegador"; }

  function render(enabled) {
    grid.innerHTML = "";
    current.forEach(function (value, i) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "surprise-card";
      btn.disabled = !enabled;
      btn.setAttribute("aria-label", labels[i] + ": " + fmt(value) + " voltios" + (enabled ? ". Tocar si crees que este dato cambió" : ""));
      btn.innerHTML = "<span>" + labels[i] + "</span><strong>" + fmt(value) + "</strong><small>voltios</small>";
      btn.addEventListener("click", function () { guess(i, btn); });
      grid.appendChild(btn);
    });
  }

  function newRound() {
    var base = 4.86 + Math.random() * 0.08;
    original = labels.map(function (_, i) { return Math.round((base + [0.04, 0.01, 0.06, 0.02, 0.05, 0.03][i]) * 100) / 100; });
    current = original.slice();
    changedIndex = -1;
    state = "ready";
    resultText = "";
    seal.textContent = "🔒 Sellado";
    seal.classList.remove("is-broken");
    hashAfter.textContent = "Todavía coincide";
    copied.textContent = "";
    copyBtn.hidden = true;
    startBtn.disabled = false;
    startBtn.textContent = "🕵️ Que alguien toque un dato";
    status.textContent = "Datos sellados. Míralos bien… Cuando estés listo, que alguien toque uno.";
    render(false);
    sha256(canonical(original)).then(function (hash) { hashBefore.textContent = shortHash(hash); });
  }

  function confetti() {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var box = document.createElement("div");
    box.className = "surprise-confetti";
    var colors = ["#2dd4bf", "#f59e0b", "#a78bfa", "#38bdf8", "#fb7185"];
    for (var i = 0; i < 42; i++) {
      var piece = document.createElement("i");
      piece.style.left = Math.random() * 100 + "%";
      piece.style.background = colors[i % colors.length];
      piece.style.animationDelay = (Math.random() * 0.35) + "s";
      piece.style.transform = "rotate(" + Math.random() * 180 + "deg)";
      box.appendChild(piece);
    }
    grid.parentElement.appendChild(box);
    window.setTimeout(function () { box.remove(); }, 2200);
  }

  function guess(index, btn) {
    if (state !== "guessing") return;
    state = "revealed";
    var seconds = Math.max(0.1, (performance.now() - startedAt) / 1000);
    var cards = grid.querySelectorAll(".surprise-card");
    cards.forEach(function (card, i) {
      card.disabled = true;
      if (i === changedIndex) card.classList.add("is-changed");
      if (i === index) card.classList.add("is-guessed");
      if (i === index && i === changedIndex) card.classList.add("is-correct");
    });
    seal.textContent = "⚠️ Sello roto";
    seal.classList.add("is-broken");
    var before = fmt(original[changedIndex]), after = fmt(current[changedIndex]);
    if (index === changedIndex) {
      status.innerHTML = "🎉 <strong>¡Lo cazaste en " + fmt(seconds) + " segundos!</strong> La " + labels[changedIndex] + " pasó de " + before + " a " + after + " V. Aurora Cell lo confirma: la huella ya no coincide.";
      resultText = "He cazado el dato cambiado en Aurora Cell en " + fmt(seconds) + " segundos: la " + labels[changedIndex] + " pasó de " + before + " a " + after + " V y la huella SHA-256 lo delató. Pruébalo: https://aurora-cell.vercel.app/#sorpresa";
      confetti();
    } else {
      status.innerHTML = "👀 <strong>Casi.</strong> El dato tocado era la " + labels[changedIndex] + ": pasó de " + before + " a " + after + " V. Tú señalaste la " + labels[index] + ", pero Aurora Cell no duda: la huella lo delata.";
      resultText = "Aurora Cell me ha enseñado cómo caza un dato cambiado: la " + labels[changedIndex] + " pasó de " + before + " a " + after + " V y la huella SHA-256 dejó de coincidir. Pruébalo: https://aurora-cell.vercel.app/#sorpresa";
    }
    startBtn.disabled = false;
    startBtn.textContent = "↻ Otra ronda";
    copyBtn.hidden = false;
  }

  startBtn.addEventListener("click", function () {
    if (state === "revealed") { newRound(); return; }
    if (state !== "ready") return;
    state = "changing";
    startBtn.disabled = true;
    status.textContent = "🕵️ Alguien está tocando un dato sin avisar…";
    var cards = grid.querySelectorAll(".surprise-card");
    cards.forEach(function (card) { card.classList.add("is-shuffling"); });
    window.setTimeout(function () {
      changedIndex = Math.floor(Math.random() * current.length);
      var delta = [0.03, 0.04, 0.05, 0.06][Math.floor(Math.random() * 4)] * (Math.random() < 0.5 ? -1 : 1);
      current[changedIndex] = Math.round((current[changedIndex] + delta) * 100) / 100;
      render(true);
      startedAt = performance.now();
      state = "guessing";
      status.innerHTML = "⚠️ <strong>Un dato ha cambiado.</strong> Toca la tarjeta sospechosa. Aurora Cell ya sabe cuál es por la huella… ¿y tú?";
      sha256(canonical(current)).then(function (hash) { hashAfter.textContent = shortHash(hash); });
    }, 650);
  });

  copyBtn.addEventListener("click", function () {
    function done() { copied.textContent = "Resultado copiado. Pégalo donde quieras compartirlo."; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(resultText).then(done).catch(function () { copied.textContent = resultText; });
    } else {
      copied.textContent = resultText;
    }
  });

  newRound();
})();


/* ---------- El reto Aurora: dos niveles, sencillo y con experiencia ---------- */
(function () {
  var grid = document.getElementById("reto-grid");
  var startBtn = document.getElementById("reto-start");
  var downloadBtn = document.getElementById("reto-download");
  var status = document.getElementById("reto-status");
  var seal = document.getElementById("reto-seal");
  var hashBefore = document.getElementById("reto-hash-before");
  var hashAfter = document.getElementById("reto-hash-after");
  var report = document.getElementById("reto-report");
  var reportText = document.getElementById("reto-report-text");
  var copied = document.getElementById("reto-copied");
  if (!grid || !startBtn || !status) return;

  function el(id){ return document.getElementById(id); }
  var lead = el("reto-lead"), help = el("reto-level-help"), why = el("reto-why");
  var dataTitle = el("reto-data-title"), dataNote = el("reto-data-note");
  var hashBeforeLabel = el("reto-hash-before-label"), hashAfterLabel = el("reto-hash-after-label");
  var reportTitle = el("reto-report-title"), next = el("reto-next"), tech = el("reto-tech"), nextLink = el("reto-next-link");
  var levelBtns = Array.prototype.slice.call(document.querySelectorAll("[data-reto-level]"));

  var labels = ["Número 1","Número 2","Número 3","Número 4","Número 5","Número 6"];
  var level = "facil";
  var original = [], current = [], changedIndex = -1, state = "ready";
  var reportBody = "", hashOriginal = "", hashCurrent = "", lastDelta = 0;

  var copy = {
    facil: {
      lead: "Imagina que guardas seis números en un sobre cerrado. Si alguien cambia uno sin avisar, Aurora Cell puede darse cuenta. <strong>Tú solo tienes que tocar y mirar qué pasa.</strong> Son números inventados para practicar y no se envía nada.",
      help: "<strong>No necesitas saber de ordenadores.</strong> Te decimos en cada paso qué tocar. Si fallas, no pasa nada: la respuesta te enseña cuál era.",
      steps: [["Mira los números","Están guardados como en un sobre"],["Busca el cambiado","Toca la tarjeta que creas"],["Mira la respuesta","Te decimos qué número cambió"]],
      why: "<strong>¿Para qué sirve esto?</strong> Si un trabajo importante usa unos números, Aurora Cell ayuda a comprobar después que nadie los cambió por el camino.",
      dataTitle: "Seis números inventados", dataNote: "Solo para practicar · no son tuyos",
      hashBefore: "Código al guardar", hashAfter: "Código al comprobar", same: "Todavía es el mismo",
      sealReady: "🔒 Guardado", sealBroken: "⚠️ Algo cambió",
      start: "Empezar: cambia un número sin decirme cuál", repeat: "↻ Jugar otra vez",
      ready: "Paso 1 de 3: mira los seis números. Después toca el botón grande y uno cambiará sin decirte cuál.",
      changing: "Espera un momento… un número está cambiando sin avisar.",
      guessing: "Paso 2 de 3: <strong>un número ya cambió.</strong> Toca la tarjeta que creas que es. Si fallas, no pasa nada.",
      reportTitle: "✅ Respuesta del reto", download: "Guardar mi respuesta",
      next: "Ya lo has visto: si un número cambia, su código también cambia y Aurora Cell se da cuenta. Puedes jugar otra vez o seguir mirando la página a tu ritmo.",
      nextLink: "Seguir mirando pruebas", nextHref: "#pruebas-en-vivo"
    },
    experto: {
      lead: "Seis mediciones sintéticas quedan registradas con un código de control SHA-256. Después se altera una sola, con un cambio pequeño, y tienes que localizarla antes de ver el informe. <strong>La pregunta no es solo acertar: es qué demuestra y qué no demuestra la huella.</strong>",
      help: "<strong>Nivel con experiencia:</strong> el cambio será de solo 0,01 a 0,03 voltios. Al final verás la diferencia, el porcentaje y los límites de usar una huella para detectar cambios.",
      steps: [["Registra y sella","Seis valores y huella SHA-256"],["Localiza la alteración","Cambio pequeño, sin pista visual"],["Audita el informe","Diferencia, huellas y límites"]],
      why: "<strong>La idea de fondo:</strong> recuperar qué datos entraron, repetir la comprobación y demostrar si el contenido sigue siendo el mismo. Detectar no es lo mismo que saber quién cambió algo.",
      dataTitle: "Mediciones sintéticas", dataNote: "Datos de práctica · sin datos personales",
      hashBefore: "Huella SHA-256 original", hashAfter: "Huella SHA-256 actual", same: "Aún coincide",
      sealReady: "🔒 Sellado", sealBroken: "⚠️ Huella distinta",
      start: "Alterar una medición sin revelar cuál", repeat: "↻ Repetir con otro cambio",
      ready: "Paso 1 de 3: revisa los seis valores y la huella original. Cuando quieras, altera una medición.",
      changing: "Alterando una medición…",
      guessing: "Paso 2 de 3: <strong>una medición cambió entre 0,01 y 0,03 V.</strong> Selecciona la que creas alterada.",
      reportTitle: "✅ Informe de comprobación", download: "Descargar informe técnico",
      next: "¿Te quedas con ganas de sacarle más? Sigue con las seis pruebas en vivo: repetición, comparación A/B, anomalías y sensibilidad ±10 %. Si encaja con tu laboratorio o tu clase, mira después cómo sería un piloto acotado, sin promesas cerradas.",
      nextLink: "Ver las seis pruebas en vivo", nextHref: "#pruebas-en-vivo"
    }
  };

  function fmt(n){ return n.toFixed(2).replace(".", ","); }
  function canonical(v){ return labels.map(function(l,i){ return l+"="+v[i].toFixed(2)+" V"; }).join("\n"); }
  function sha256(text){
    if (!window.crypto || !crypto.subtle || !window.TextEncoder) return Promise.resolve(null);
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(function(buf){
      return Array.prototype.map.call(new Uint8Array(buf), function(b){ return ("0"+b.toString(16)).slice(-2); }).join("");
    }).catch(function(){ return null; });
  }
  function shortHash(h){
    if (!h) return "no disponible en este navegador";
    return level === "experto" ? h.slice(0,24)+"…" : h.slice(0,10)+"…";
  }
  function setStep(n){
    document.querySelectorAll("[data-reto-step]").forEach(function(li){
      var step = Number(li.getAttribute("data-reto-step"));
      li.classList.toggle("is-current", step === n);
      li.classList.toggle("is-done", step < n);
    });
  }
  function applyCopy(){
    var c = copy[level];
    if (lead) lead.innerHTML = c.lead;
    if (help) help.innerHTML = c.help;
    if (why) why.innerHTML = c.why;
    c.steps.forEach(function(step,i){
      var t = el("reto-step"+(i+1)+"-title"), s = el("reto-step"+(i+1)+"-small");
      if (t) t.textContent = step[0];
      if (s) s.textContent = step[1];
    });
    if (dataTitle) dataTitle.textContent = c.dataTitle;
    if (dataNote) dataNote.textContent = c.dataNote;
    if (hashBeforeLabel) hashBeforeLabel.textContent = c.hashBefore;
    if (hashAfterLabel) hashAfterLabel.textContent = c.hashAfter;
    if (reportTitle) reportTitle.textContent = c.reportTitle;
    if (next) next.textContent = c.next;
    if (tech) tech.hidden = level !== "experto";
    if (nextLink) { nextLink.textContent = c.nextLink; nextLink.setAttribute("href", c.nextHref); }
    downloadBtn.textContent = c.download;
    levelBtns.forEach(function(btn){
      var active = btn.getAttribute("data-reto-level") === level;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }
  function render(enabled){
    grid.innerHTML = "";
    current.forEach(function(value,i){
      var btn = document.createElement("button");
      btn.type = "button"; btn.className = "surprise-card"; btn.disabled = !enabled;
      btn.setAttribute("aria-label", labels[i]+": "+fmt(value)+(level === "facil" ? "" : " voltios")+(enabled ? ". Tocar si crees que cambió" : ""));
      btn.innerHTML = "<span>"+labels[i]+"</span><strong>"+fmt(value)+"</strong><small>"+(level === "facil" ? "número de práctica" : "voltios")+"</small>";
      btn.addEventListener("click", function(){ guess(i); });
      grid.appendChild(btn);
    });
  }
  function newRound(){
    var c = copy[level];
    var base = 3.82 + Math.random()*0.08;
    original = labels.map(function(_,i){ return Math.round((base+[0.05,0.02,0.07,0.03,0.06,0.04][i])*100)/100; });
    current = original.slice(); changedIndex = -1; state = "ready"; reportBody = ""; hashCurrent = ""; lastDelta = 0;
    seal.textContent = c.sealReady; seal.classList.remove("is-broken");
    hashAfter.textContent = c.same; report.hidden = true; downloadBtn.hidden = true; copied.textContent = "";
    startBtn.disabled = false; startBtn.textContent = c.start;
    status.textContent = c.ready;
    setStep(1); render(false);
    sha256(canonical(original)).then(function(h){ hashOriginal = h || ""; hashBefore.textContent = shortHash(h); });
  }
  function guess(index){
    if (state !== "guessing") return;
    var c = copy[level];
    state = "revealed"; setStep(3);
    grid.querySelectorAll(".surprise-card").forEach(function(card,i){
      card.disabled = true;
      if (i === changedIndex) card.classList.add("is-changed");
      if (i === index) card.classList.add("is-guessed");
      if (i === index && i === changedIndex) card.classList.add("is-correct");
    });
    seal.textContent = c.sealBroken; seal.classList.add("is-broken");
    var before = original[changedIndex], after = current[changedIndex];
    var acierto = index === changedIndex;
    if (level === "facil") {
      status.innerHTML = acierto
        ? "🎉 <strong>¡Muy bien, lo encontraste!</strong> Ahora mira la respuesta de abajo."
        : "👀 <strong>No era ese, y no pasa nada.</strong> Mira la respuesta: te señalamos el que cambió.";
      reportText.textContent = "El "+labels[changedIndex].toLowerCase()+" era "+fmt(before)+" y pasó a "+fmt(after)+". Como el número ya no es el mismo, el código de abajo también cambió. Por eso Aurora Cell se da cuenta.";
    } else {
      var pct = Math.abs(lastDelta) / before * 100;
      status.innerHTML = acierto
        ? "🎉 <strong>Alteración localizada.</strong> Revisa el informe y el detalle técnico."
        : "👀 <strong>No era esa medición.</strong> El informe identifica la alterada y cuantifica el cambio.";
      reportText.textContent = labels[changedIndex]+" cambió de "+fmt(before)+" V a "+fmt(after)+" V: diferencia de "+fmt(Math.abs(lastDelta))+" V ("+pct.toFixed(2).replace(".", ",")+" %). La huella actual no coincide con la original, así que el contenido registrado ya no es el mismo.";
    }
    reportBody = "EL RETO AURORA — INFORME DE PRÁCTICA\nNivel: "+(level === "facil" ? "Para empezar" : "Con experiencia")+"\nDatos sintéticos, sin datos personales.\nDato cambiado: "+labels[changedIndex]+" ("+fmt(before)+" V -> "+fmt(after)+" V).\nHuella SHA-256 al guardar: "+(hashOriginal || "no disponible")+"\nHuella SHA-256 al comprobar: "+(hashCurrent || "no disponible")+"\nConclusión: las huellas no coinciden; el cambio queda detectado. La huella por sí sola no dice quién lo cambió ni cuándo.\n\nAurora Cell — https://aurora-cell.vercel.app/#reto\nCreado por Juan Miguel Guillem Chirivella.\n";
    report.hidden = false; downloadBtn.hidden = false;
    startBtn.disabled = false; startBtn.textContent = c.repeat;
  }
  levelBtns.forEach(function(btn){
    btn.addEventListener("click", function(){
      var chosen = btn.getAttribute("data-reto-level");
      if (chosen === level && state === "ready") return;
      level = chosen;
      applyCopy();
      newRound();
    });
  });
  startBtn.addEventListener("click", function(){
    if (state === "revealed") { newRound(); return; }
    if (state !== "ready") return;
    var c = copy[level];
    state = "changing"; setStep(2); startBtn.disabled = true;
    status.textContent = c.changing;
    grid.querySelectorAll(".surprise-card").forEach(function(card){ card.classList.add("is-shuffling"); });
    window.setTimeout(function(){
      changedIndex = Math.floor(Math.random()*current.length);
      var options = level === "experto" ? [0.01,0.02,0.03] : [0.08,0.10,0.12];
      lastDelta = options[Math.floor(Math.random()*options.length)] * (Math.random()<0.5 ? -1 : 1);
      current[changedIndex] = Math.round((current[changedIndex]+lastDelta)*100)/100;
      render(true); state = "guessing";
      status.innerHTML = c.guessing;
      sha256(canonical(current)).then(function(h){ hashCurrent = h || ""; hashAfter.textContent = shortHash(h); });
    }, 650);
  });
  downloadBtn.addEventListener("click", function(){
    var blob = new Blob([reportBody], {type:"text/plain;charset=utf-8"});
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "informe-reto-aurora.txt";
    document.body.appendChild(a); a.click(); a.remove();
    window.setTimeout(function(){ URL.revokeObjectURL(a.href); }, 1000);
    copied.textContent = level === "facil" ? "Respuesta guardada en tu móvil u ordenador." : "Informe descargado en tu dispositivo.";
  });
  applyCopy();
  newRound();
})();

/* ---------- Volver arriba: botón que aparece al bajar por la página ---------- */
(function () {
  var btn = document.getElementById("volver-arriba");
  if (!btn) return;
  var ticking = false;
  function pinta() {
    ticking = false;
    btn.hidden = window.scrollY < 600;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(pinta); }
  }, { passive: true });
  btn.addEventListener("click", function () {
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
  });
  pinta();
})();
