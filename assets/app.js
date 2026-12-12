"use strict";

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

/* ---------- Vídeo explicativo incrustado ---------- */
(function () {
  var video = document.getElementById("aurora-video");
  var button = document.getElementById("video-load");
  var status = document.getElementById("video-status");
  if (!video || !button) return;

  function chunkUrl(n) {
    var padded = ("00" + n).slice(-3);
    return "assets/video-chunks/aurora-cell-video-explicativo.mp4.b64-" + padded + ".txt";
  }
  function decodeBase64(text) {
    var binary = window.atob(text.replace(/\s/g, ""));
    var bytes = new Uint8Array(binary.length);
    for (var i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return bytes;
  }
  function loadVideo() {
    var total = parseInt(video.getAttribute("data-video-chunks"), 10) || 0;
    var parts = new Array(total);
    var done = 0;
    button.disabled = true;
    button.querySelector("span:last-child").textContent = "Cargando el vídeo…";
    status.textContent = "Cargando el vídeo, un momento…";

    var requests = [];
    for (var n = 1; n <= total; n++) {
      (function (index) {
        requests.push(fetch(chunkUrl(index))
          .then(function (r) {
            if (!r.ok) throw new Error("No se pudo cargar una parte del vídeo");
            return r.text();
          })
          .then(function (text) {
            parts[index - 1] = decodeBase64(text);
            done += 1;
            status.textContent = "Cargando el vídeo… " + Math.round(done / total * 100) + " %";
          }));
      })(n);
    }

    Promise.all(requests)
      .then(function () {
        var blob = new Blob(parts, { type: "video/mp4" });
        video.src = URL.createObjectURL(blob);
        video.load();
        button.hidden = true;
        status.textContent = "Vídeo listo. Pulsa reproducir cuando quieras.";
        var play = video.play();
        if (play && play.catch) play.catch(function () {
          status.textContent = "Vídeo listo. Pulsa el botón de reproducir del reproductor.";
        });
      })
      .catch(function () {
        button.disabled = false;
        button.querySelector("span:last-child").textContent = "Intentar cargar el vídeo otra vez";
        status.textContent = "No se pudo cargar el vídeo aquí. Puedes verlo también en Facebook con el enlace de esta sección.";
      });
  }

  button.addEventListener("click", loadVideo);
})();
