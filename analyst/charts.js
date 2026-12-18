// Небольшие SVG-графики без библиотек: столбцы, линии, сгруппированные и горизонтальные столбцы.
// Цвета берутся из CSS-переменных страницы, поэтому тёмная тема работает сама.
// Свечение - CSS drop-shadow цвета ряда (класс .mark / .line), градиенты - в <defs> каждого графика.
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs = {}, parent) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  };
  // Десятичный разделитель: по умолчанию запятая; англоязычная страница задаёт window.VIZ_DEC = "." до подключения файла
  const DEC = window.VIZ_DEC || ",";
  const fmt = (v, unit) => (Math.round(v * 10) / 10).toString().replace(".", DEC) + (unit || "");
  let uid = 0;

  // Градиенты рядов: столбцы светлее сверху, площадь под линией тает к оси
  function defs(svg) {
    const id = "v" + (++uid);
    const d = el("defs", {}, svg);
    ["1", "2", "3"].forEach(k => {
      const g = el("linearGradient", { id: `${id}-bar${k}`, x1: 0, y1: 0, x2: 0, y2: 1 }, d);
      el("stop", { offset: "0", style: `stop-color: color-mix(in srgb, var(--series-${k}) 78%, #fff)` }, g);
      el("stop", { offset: "1", style: `stop-color: var(--series-${k})` }, g);
      const h = el("linearGradient", { id: `${id}-hbar${k}`, x1: 0, y1: 0, x2: 1, y2: 0 }, d);
      el("stop", { offset: "0", style: `stop-color: var(--series-${k})` }, h);
      el("stop", { offset: "1", style: `stop-color: color-mix(in srgb, var(--series-${k}) 78%, #fff)` }, h);
      const a = el("linearGradient", { id: `${id}-area${k}`, x1: 0, y1: 0, x2: 0, y2: 1 }, d);
      el("stop", { offset: "0", style: `stop-color: var(--series-${k}); stop-opacity: .28` }, a);
      el("stop", { offset: "1", style: `stop-color: var(--series-${k}); stop-opacity: 0` }, a);
    });
    return (kind, cls) => `url(#${id}-${kind}${cls.replace("s", "")})`;
  }

  // Всплывающая подсказка: один div на страницу
  const tip = document.createElement("div");
  tip.className = "viz-tip";
  document.body.appendChild(tip);
  const showTip = (e, html) => {
    tip.innerHTML = html;
    tip.style.display = "block";
    const r = tip.getBoundingClientRect();
    let x = e.clientX + 12, y = e.clientY - r.height - 10;
    if (x + r.width > window.innerWidth - 8) x = e.clientX - r.width - 12;
    if (y < 8) y = e.clientY + 14;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  };
  const hideTip = () => { tip.style.display = "none"; };

  const barPath = (x, base, top, bw) => {
    const r = Math.min(4, (base - top) / 2);
    return `M${x},${base} V${top + r} Q${x},${top} ${x + r},${top} H${x + bw - r} Q${x + bw},${top} ${x + bw},${top + r} V${base} Z`;
  };

  function frame(host, H, yMax, unit, labels, every) {
    const W = 760, pad = { l: 44, r: 12, t: 22, b: 30 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "viz", role: "img" }, host);
    const fill = defs(svg);
    const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
    const y = v => pad.t + ih - (v / yMax) * ih;
    const ticks = 4;
    for (let i = 0; i <= ticks; i++) {
      const v = (yMax / ticks) * i;
      el("line", { x1: pad.l, x2: W - pad.r, y1: y(v), y2: y(v), class: i ? "grid" : "axis" }, svg);
      el("text", { x: pad.l - 6, y: y(v) + 4, "text-anchor": "end", class: "tick" }, svg).textContent = fmt(v, unit);
    }
    const step = iw / labels.length;
    labels.forEach((lb, i) => {
      if (i % (every || 1)) return;
      el("text", { x: pad.l + step * (i + 0.5), y: H - 10, "text-anchor": "middle", class: "tick" }, svg).textContent = lb;
    });
    return { svg, y, pad, step, ih, W, H, fill };
  }

  // Столбцы одного ряда.
  // highlight - индексы столбцов второго цвета (подписываются значением);
  // avgs - [{from, to, label}] пунктир среднего по диапазону столбцов с подписью над ним.
  window.vizBars = function (host, { labels, values, unit, yMax, highlight = [], every, note, avgs = [] }) {
    const f = frame(host, 270, yMax, unit, labels, every);
    const bw = Math.min(28, f.step - 6);
    const cx = i => f.pad.l + f.step * (i + 0.5);
    values.forEach((v, i) => {
      const cls = highlight.includes(i) ? "s2" : "s1";
      const x = cx(i) - bw / 2;
      const bar = el("path", { d: barPath(x, f.y(0), f.y(v), bw), class: cls + " mark", style: "fill:" + f.fill("bar", cls) }, f.svg);
      if (highlight.includes(i))
        el("text", { x: cx(i), y: f.y(v) - 7, "text-anchor": "middle", class: "vlabel" }, f.svg).textContent = fmt(v, unit);
      const hit = el("rect", { x: f.pad.l + f.step * i, y: f.pad.t, width: f.step, height: f.ih, class: "hit" }, f.svg);
      hit.addEventListener("mousemove", e => { bar.classList.add("hover"); showTip(e, `<b>${labels[i]}</b><br>${fmt(v, unit)}${note && note[i] ? "<br>" + note[i] : ""}`); });
      hit.addEventListener("mouseleave", () => { bar.classList.remove("hover"); hideTip(); });
    });
    avgs.forEach(a => {
      const span = values.slice(a.from, a.to + 1);
      const avg = span.reduce((s, v) => s + v, 0) / span.length;
      const x1 = f.pad.l + f.step * a.from + 2, x2 = f.pad.l + f.step * (a.to + 1) - 2;
      el("line", { x1, x2, y1: f.y(avg), y2: f.y(avg), class: "avg" }, f.svg);
      const top = f.y(Math.max(...span));
      el("text", { x: (x1 + x2) / 2, y: Math.min(top, f.y(avg)) - 8, "text-anchor": "middle", class: "vlabel" }, f.svg).textContent = a.label;
    });
  };

  // Линии; series = [{name, values, cls}]. Подписаны начало и конец каждого ряда.
  window.vizLines = function (host, { labels, series, unit, yMax, every }) {
    const f = frame(host, 270, yMax, unit, labels, every);
    const xs = i => f.pad.l + f.step * (i + 0.5);
    series.forEach(s => {
      const pts = s.values.map((v, i) => xs(i) + "," + f.y(v));
      const last = s.values.length - 1;
      el("path", { d: `M${xs(0)},${f.y(0)} L` + pts.join(" L") + ` L${xs(last)},${f.y(0)} Z`, class: "area", style: "fill:" + f.fill("area", s.cls) }, f.svg);
    });
    series.forEach(s => {
      const last = s.values.length - 1;
      el("path", { d: s.values.map((v, i) => (i ? "L" : "M") + xs(i) + "," + f.y(v)).join(" "), class: s.cls + " line" }, f.svg);
      [0, last].forEach(i => el("circle", { cx: xs(i), cy: f.y(s.values[i]), r: 4.5, class: s.cls + " end" }, f.svg));
      el("text", { x: xs(0) + 8, y: f.y(s.values[0]) - 9, class: "vlabel" }, f.svg).textContent = fmt(s.values[0], unit);
      const t = el("text", { x: xs(last) - 4, y: f.y(s.values[last]) - 10, "text-anchor": "end", class: "dlabel" }, f.svg);
      t.textContent = s.name + " ";
      el("tspan", { class: "vnum" }, t).textContent = fmt(s.values[last], unit);
    });
    const cross = el("line", { y1: f.pad.t, y2: f.pad.t + f.ih, class: "cross" }, f.svg);
    const dots = series.map(s => el("circle", { r: 4.5, class: s.cls + " dot" }, f.svg));
    labels.forEach((lb, i) => {
      const hit = el("rect", { x: f.pad.l + f.step * i, y: f.pad.t, width: f.step, height: f.ih, class: "hit" }, f.svg);
      hit.addEventListener("mousemove", e => {
        cross.setAttribute("x1", xs(i)); cross.setAttribute("x2", xs(i)); cross.style.display = "block";
        dots.forEach((d, k) => { d.setAttribute("cx", xs(i)); d.setAttribute("cy", f.y(series[k].values[i])); d.style.display = "block"; });
        showTip(e, `<b>${lb}</b>` + series.map(s => `<br><i class="sw ${s.cls}"></i>${s.name}: ${fmt(s.values[i], unit)}`).join(""));
      });
      hit.addEventListener("mouseleave", () => { cross.style.display = "none"; dots.forEach(d => d.style.display = "none"); hideTip(); });
    });
  };

  // Сгруппированные столбцы; series = [{name, values, cls, label}] - label: true подписывает значения ряда
  window.vizGroups = function (host, { labels, series, unit, yMax }) {
    const f = frame(host, 270, yMax, unit, labels, 1);
    const n = series.length, gap = 2, bw = Math.min(26, (f.step - 24) / n - gap);
    labels.forEach((lb, i) => {
      const x0 = f.pad.l + f.step * i + (f.step - (bw + gap) * n + gap) / 2;
      const bars = series.map((s, k) => {
        const v = s.values[i], x = x0 + k * (bw + gap);
        if (s.label)
          el("text", { x: x + bw / 2, y: f.y(v) - 7, "text-anchor": "middle", class: "vlabel" }, f.svg).textContent = fmt(v, unit);
        return el("path", { d: barPath(x, f.y(0), f.y(v), bw), class: s.cls + " mark", style: "fill:" + f.fill("bar", s.cls) }, f.svg);
      });
      const hit = el("rect", { x: f.pad.l + f.step * i, y: f.pad.t, width: f.step, height: f.ih, class: "hit" }, f.svg);
      hit.addEventListener("mousemove", e => { bars.forEach(b => b.classList.add("hover")); showTip(e, `<b>${lb}</b>` + series.map(s => `<br><i class="sw ${s.cls}"></i>${s.name}: ${fmt(s.values[i], unit)}`).join("")); });
      hit.addEventListener("mouseleave", () => { bars.forEach(b => b.classList.remove("hover")); hideTip(); });
    });
  };

  // Горизонтальные столбцы для разложения; items = [{name, value, cls}]
  window.vizHBars = function (host, { items, unit, xMax }) {
    const W = 760, rowH = 44, padL = 250, padR = 80, H = items.length * rowH + 12;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "viz", role: "img" }, host);
    const fill = defs(svg);
    const iw = W - padL - padR;
    items.forEach((it, i) => {
      const y = 10 + i * rowH, w = Math.abs(it.value) / xMax * iw;
      el("text", { x: padL - 10, y: y + 18, "text-anchor": "end", class: "rlabel" }, svg).textContent = it.name;
      const r = Math.min(4, w / 2);
      el("path", { d: `M${padL},${y + 4} H${padL + w - r} Q${padL + w},${y + 4} ${padL + w},${y + 4 + r} V${y + 24 - r} Q${padL + w},${y + 24} ${padL + w - r},${y + 24} H${padL} Z`, class: it.cls + " mark", style: "fill:" + fill("hbar", it.cls) }, svg);
      el("text", { x: padL + w + 10, y: y + 19, class: "vlabel" }, svg).textContent = fmt(it.value, unit);
    });
  };
})();
