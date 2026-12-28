const D = JSON.parse(document.getElementById("data").textContent);
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)];
const fmt = n => Math.round(n).toLocaleString("en-US"), clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
const MONTHS = D.months.map(m => { const [y, k] = m.split("-").map(Number); return {y, m: k - 1, name: `${MON[k - 1]} ${y}`}; });
const net = D.joined.map((v, i) => v - D.left[i]), running = net.reduce((a, v) => (a.push((a.at(-1) || 0) + v), a), []);
const PROMO = ["2018-02", "2018-03", "2018-04"].map(m => D.months.indexOf(m)), PLANE = new Path2D(D.plane);

function el(name, attrs, parent, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", name);
  for (const k in attrs) node.setAttribute(k, attrs[k]);
  if (text !== undefined) node.textContent = text;
  parent.append(node);
  return node;
}
function chips(box, names, pick) {
  const all = names.map((name, i) => {
    const b = document.createElement("button"); b.type = "button"; b.className = "chip"; b.textContent = name;
    b.onclick = () => pick(i, true); box.append(b); return b;
  });
  return i => all.forEach((b, k) => b.setAttribute("aria-pressed", k === i));
}
function playButton(button, what, playing) {
  button.innerHTML = playing ? '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 5h4v14H7zM14 5h4v14h-4z"/></svg>' : '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l11 7-11 7z"/></svg>';
  button.setAttribute("aria-label", (playing ? "Pause " : "Play ") + what);
}
const onSeen = (node, enter, leave) => new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? enter() : leave())).observe(node);

/* ---------- Page: reveals, progress, menu, tabs, copy ---------- */
const reveal = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); reveal.unobserve(e.target); } }), {rootMargin: "0px 0px -12% 0px"});
$$(".rv,.go").forEach(n => reveal.observe(n));
const links = $$(".nav a[href^='#']:not(.brand)"), parts = [...new Set(links.map(a => a.hash))].map(h => $(h));
function onScroll() {
  $("#prog").style.transform = `scaleX(${scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight)})`;
  const here = parts.filter(s => s.getBoundingClientRect().top < innerHeight * .4).at(-1);
  links.forEach(a => here && a.hash === "#" + here.id ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current"));
}
addEventListener("scroll", onScroll, {passive: true}); onScroll();
$$(".menu a").forEach(a => a.addEventListener("click", () => $(".menu").open = false));
$$(".copy").forEach(b => b.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(b.closest(".code").querySelector("pre").textContent); b.textContent = "Copied"; }
  catch { b.textContent = "Copy failed"; }
  setTimeout(() => b.textContent = "Copy", 1600);
}));
const tabs = $$("[role=tab]");
function openTab(i) { tabs.forEach((t, k) => { t.setAttribute("aria-selected", k === i); t.tabIndex = k === i ? 0 : -1; $("#" + t.getAttribute("aria-controls")).hidden = k !== i; }); }
tabs.forEach((t, i) => {
  t.onclick = () => openTab(i);
  t.onkeydown = e => { const go = {ArrowLeft: -1, ArrowRight: 1}[e.key]; if (go) { e.preventDefault(); const to = (i + go + tabs.length) % tabs.length; openTab(to); tabs[to].focus(); } };
});
$$(".preview tbody").forEach(b => [...b.rows].forEach((r, n) => r.style.setProperty("--n", n)));

/* ---------- Hero: the membership climb, flown once ---------- */
(() => {
  const cv = $("#sky"), c = cv.getContext("2d"), N = MONTHS.length, END = N + 3, TOP = running.at(-1), MOST = Math.max(...D.joined);
  let W, H, T = still ? END : 0, playing = !still, seen = false, last = 0, frame = 0;

  function size() {
    const r = cv.getBoundingClientRect(), k = Math.min(2, devicePixelRatio || 1);
    W = r.width; H = r.height; cv.width = W * k; cv.height = H * k; c.setTransform(k, 0, 0, k, 0, 0); draw();
  }
  const X = i => 28 + (W - 64) * i / (N - 1), Y = v => H * (.66 - .5 * v / TOP);
  const at = t => { const i = clamp(Math.floor(t), 0, N - 1), j = Math.min(N - 1, i + 1); return running[i] + (running[j] - running[i]) * clamp(t - i); };
  function draw() {
    if (!W) return;
    const base = H - 30, tall = H * .24, cw = Math.max(1.5, (W - 50) / N * .62), t = Math.min(T, N - 1);
    c.clearRect(0, 0, W, H);
    const teal = c.createLinearGradient(0, base - tall, 0, base), gold = c.createLinearGradient(0, base - tall, 0, base);
    teal.addColorStop(0, "#a9d8d1"); teal.addColorStop(1, "#2c4d50"); gold.addColorStop(0, "#fff3d3"); gold.addColorStop(1, "#c9a862");
    D.joined.forEach((v, i) => {
      const h = v / MOST * tall, promo = PROMO.includes(i);
      c.fillStyle = promo ? gold : teal; if (promo) { c.shadowColor = "rgba(220,196,141,.8)"; c.shadowBlur = 14; }
      c.beginPath(); c.roundRect(X(i) - cw / 2, base - h, cw, h, [2, 2, 0, 0]); c.fill(); c.shadowBlur = 0;
    });
    c.fillStyle = "rgba(143,196,189,.55)"; c.fillRect(0, base, W, 1);
    c.font = "400 13px Manrope,system-ui,sans-serif"; c.textAlign = "center"; c.fillStyle = "#a6bab8";
    MONTHS.forEach((m, i) => { if (m.m === 0) c.fillText(m.y, X(i), H - 8); });

    // Route still to fly, then the trail behind the plane
    c.setLineDash([2, 7]); c.strokeStyle = "rgba(233,240,238,.3)"; c.lineWidth = 1.5; c.beginPath(); running.forEach((v, i) => c.lineTo(X(i), Y(v))); c.stroke(); c.setLineDash([]);
    const x = X(t), y = Y(at(t)), trail = c.createLinearGradient(X(0), 0, Math.max(x, X(0) + 1), 0);
    trail.addColorStop(0, "rgba(143,196,189,.15)"); trail.addColorStop(.7, "#8fc4bd"); trail.addColorStop(1, "#f6ebcd");
    c.strokeStyle = trail; c.lineWidth = 3; c.lineCap = c.lineJoin = "round"; c.beginPath(); for (let i = 0; i < t; i++) c.lineTo(X(i), Y(running[i])); c.lineTo(x, y); c.stroke();
    c.save(); c.translate(x, y); c.rotate(Math.atan2(Y(TOP) - Y(0), X(N - 1) - X(0)));
    const s = clamp(W / 620, .85, 1.3); c.scale(s, s); c.shadowColor = "rgba(246,235,205,.9)"; c.shadowBlur = 24; c.fillStyle = "#fff6dd"; c.fill(PLANE); c.restore();

    const a = clamp((T - N) / 2);
    if (a) {
      c.globalAlpha = a; c.textAlign = "right"; c.fillStyle = "#fff"; c.font = "700 19px 'Bricolage Grotesque',system-ui,sans-serif"; c.fillText(fmt(TOP) + " members", x - 34, y - 6);
      const px = X(PROMO[1]), py = base - tall; c.fillStyle = c.strokeStyle = "#dcc48d"; c.font = "600 25px Caveat,cursive"; c.fillText("the promotion", px - 58, py - 6);
      c.lineWidth = 2; c.beginPath(); c.moveTo(px - 50, py - 12); c.quadraticCurveTo(px - 26, py - 20, px - 12, py - 3); c.moveTo(px - 21, py - 5); c.lineTo(px - 12, py - 3); c.lineTo(px - 11, py - 13); c.stroke(); c.globalAlpha = 1;
    }
    const i = clamp(Math.floor(T), 0, N - 1);
    $("#when").textContent = MONTHS[i].name; $("#month").value = i; $("#month").setAttribute("aria-valuetext", MONTHS[i].name);
    [running[i], D.joined[i], D.left[i]].forEach((v, n) => $("#t" + n).textContent = fmt(v));
  }
  function tick(now) {
    T = Math.min(END, T + Math.min(.05, (now - last) / 1000) * 16); last = now;  // about five seconds, then it rests
    draw(); T < END ? loop() : set(false);
  }
  function loop() { cancelAnimationFrame(frame); if (playing && seen) frame = requestAnimationFrame(tick); }
  const set = on => { playing = on; last = performance.now(); playButton($("#pp"), "animation", on); loop(); };
  $("#pp").onclick = () => { if (!playing && T >= END) T = 0; set(!playing); };
  $("#month").addEventListener("input", e => { T = +e.target.value === N - 1 ? END : +e.target.value + .999; set(false); draw(); });
  set(playing);
  onSeen(cv, () => { seen = true; last = performance.now(); loop(); }, () => { seen = false; });
  new ResizeObserver(size).observe(cv); document.fonts?.load('600 25px Caveat', 'the promotion').then(draw, () => {});
})();

/* ---------- Objective 1: boarding pass ---------- */
(() => {
  const pass = $("#pass"), date = d => d ? `${d[0]}-${String(d[1]).padStart(2, "0")}-01` : "blank";
  const mark = chips($("#people"), D.members.map(m => m.label), show);
  function show(i) {
    mark(i);
    const m = D.members[i], put = (id, v) => { const n = $("#p-" + id); n.textContent = v ?? "blank"; n.classList.toggle("none", v == null || v === "blank"); };
    put("id", m.id); put("info", `${m.city} · ${m.card} card · ${m.type}`);
    put("ey", m.enrolled[0]); put("em", m.enrolled[1]); put("es", date(m.enrolled));
    put("cy", m.cancelled?.[0]); put("cm", m.cancelled?.[1]); put("cs", date(m.cancelled));
    put("flag", m.cancelled ? 1 : 0); put("word", m.cancelled ? "Cancelled" : "Active member");
    pass.classList.remove("go-now"); void pass.offsetWidth; pass.classList.add("go-now");
  }
  show(0);
})();

/* ---------- Objective 2: data model ---------- */
(() => {
  const svg = $("#model"), spark = $("#spark"), sum = a => a.reduce((x, y) => x + y, 0);
  const y17 = D.months.indexOf("2017-01"), f17 = D.flights.slice(y17, y17 + 12), f18 = D.flights.slice(y17 + 12);
  // links: 0 calendar-flights, 1 member-flights, 2 calendar-enrollment, 3 calendar-cancellation
  const measures = [
    ["Total Enrollments", [2], D.joined, sum(D.joined), "Counts loyalty numbers by the month they enrolled."],
    ["Total Cancellations", [3], D.left, sum(D.left), "Adds up the cancelled flag by the month of cancellation."],
    ["Net Loyalty Members", [2, 3], net, sum(net), "Enrollments minus cancellations. It needs both date links."],
    ["Running Total Net Members", [2, 3], running, running.at(-1), "Everyone who has joined so far, minus everyone who has left."],
    ["Total Flights Booked", [0], D.booked, sum(D.booked), "Every flight in the 2017 and 2018 records."],
    ["Loyalty Flights Booked", [0, 1], f18, sum(f18), "2018 total. The member link shows whether the customer had enrolled yet."],
    ["Loyalty Flights Booked PY", [0, 1], f17, sum(f17), "The same measure one year earlier, shown beside 2018."],
  ];
  const mark = chips($("#measures"), measures.map(m => m[0]), i => { now = i; draw(); });
  let now = 0;
  function draw() {
    const w = svg.clientWidth, [name, used, series, value, note] = measures[now];
    if (!w) return;
    mark(now);
    const small = w < 520, H = small ? 420 : 390, bw = small ? Math.min(158, (w - 24) / 2) : 220;
    svg.setAttribute("viewBox", `0 0 ${w} ${H}`); svg.setAttribute("height", H); svg.replaceChildren();
    svg.setAttribute("aria-label", `Data model. ${name} uses ${used.map(k => ["Calendar to Flight Activity", "Loyalty History to Flight Activity", "Calendar to Enrollment Start of Month", "Calendar to Cancellation Start of Month"][k]).join(" and ")}.`);
    const rx = w - bw - 2, fx = (w - bw) / 2, fy = H - 130, row = 26;
    const wires = [
      [`M${2 + bw * .3} 86V${fy + 57}H${fx}`], [`M${rx + bw * .7} 138V${fy + 83}H${fx + bw}`],
      [`M${2 + bw} 48C${(2 + bw + rx) / 2} 48 ${(2 + bw + rx) / 2} 74 ${rx} 74`], [`M${2 + bw} 60C${(2 + bw + rx) / 2} 60 ${(2 + bw + rx) / 2} 100 ${rx} 100`]];
    wires.forEach(([d], k) => {
      const on = used.includes(k);
      el("path", {d, class: `wire ${on ? "on" : k > 1 ? "off" : ""}`}, svg);
      if (on && !still) {
        const dot = el("circle", {r: 4, fill: "#fff6dd"}, svg); el("animateMotion", {dur: "4s", repeatCount: "indefinite", path: d}, dot);
      }
    });
    const field = {Date: used.some(k => k !== 1), "Loyalty Number": used.includes(1), "Enrollment month": used.includes(2) || used.includes(1), "Cancellation month": used.includes(3), "Flight month": used.includes(0), "Loyalty number": used.includes(1), "Total Flights": used.includes(0)};
    [["Calendar", 2, 10, ["Date"]], ["Loyalty History", rx, 10, ["Loyalty Number", "Enrollment month", "Cancellation month"]], ["Flight Activity", fx, fy, ["Flight month", "Loyalty number", "Total Flights"]]].forEach(([title, x, y, fields]) => {
      const lit = fields.some(f => field[f]), g = el("g", {class: lit ? "lit" : ""}, svg);
      el("rect", {x, y, width: bw, height: 42 + fields.length * row + 8, rx: 12, "stroke-width": 1.5}, g);
      el("text", {class: "t", x: x + 14, y: y + 26}, g, title);
      fields.forEach((f, i) => el("text", {class: field[f] ? "use" : "", x: x + 14, y: y + 26 + (i + 1) * row}, g, f));
    });
    $("#m-label").textContent = name; $("#m-value").textContent = fmt(value); $("#m-note").textContent = note;

    const sw = spark.clientWidth, sh = 130, max = Math.max(...series), pv = series.map((v, i) => [2 + (sw - 8) * i / (series.length - 1), sh - 22 - v / max * (sh - 32)]);
    spark.setAttribute("viewBox", `0 0 ${sw} ${sh}`); spark.replaceChildren();
    const first = now === 6 ? "Jan 2017" : now === 5 ? "Jan 2018" : now === 4 ? "Jan 2017" : MONTHS[0].name, end = now === 6 ? "Dec 2017" : "Dec 2018";
    spark.setAttribute("aria-label", `${name} by month, ${first} to ${end}`);
    const g = el("linearGradient", {id: "sg", x1: 0, x2: 0, y1: 0, y2: 1}, el("defs", {}, spark)); el("stop", {"stop-color": "#dcc48d", "stop-opacity": .4}, g); el("stop", {offset: 1, "stop-color": "#8fc4bd", "stop-opacity": 0}, g);
    const line = pv.map(p => p.map(n => n.toFixed(1)).join(" ")).join("L");
    el("path", {d: `M${line}V${sh - 22}H2Z`, fill: "url(#sg)"}, spark); el("path", {d: "M" + line, fill: "none", stroke: "#dcc48d", "stroke-width": 2, "stroke-linejoin": "round"}, spark);
    el("text", {x: 2, y: sh - 4}, spark, first); el("text", {x: sw - 2, y: sh - 4, "text-anchor": "end"}, spark, end);
  }
  new ResizeObserver(draw).observe(svg);
  document.fonts?.ready.then(draw);
})();

/* ---------- Objective 3: flights per member as a fleet ---------- */
(() => {
  const types = ["Standard", "2018 Promotion"], colors = ["#8fc4bd", "#dcc48d"], names = ["May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const mark = chips($("#rate-months"), names, show);
  function show(i) {
    mark(i);
    const rates = types.map(t => D.rate[t][i]);
    rates.forEach((v, k) => {
      const svg = $("#lane" + k), defs = (svg.replaceChildren(), el("defs", {}, svg));
      svg.setAttribute("aria-label", `${v.toFixed(1)} flights per ${types[k]} member in ${names[i]} 2018`);
      $("#f" + k).textContent = v.toFixed(1);
      for (let n = 0; n < 9; n++) {
        const part = clamp(v - n), spot = el("g", {transform: `translate(${28 + n * 55} 28)`}, svg);
        el("path", {d: D.plane, fill: "none", stroke: "rgba(143,196,189,.28)"}, spot);
        if (!part) continue;
        const clip = el("clipPath", {id: `c${k}-${n}`}, defs); el("rect", {x: -18, y: -17, width: 40 * part, height: 34}, clip);
        const move = el("g", {style: `animation-delay:${n * 60}ms`}, spot), bob = el("g", {style: `animation-delay:${-n * .4}s`}, move);
        el("path", {d: D.plane, fill: colors[k], "clip-path": `url(#c${k}-${n})`}, bob);
      }
    });
    $("#f-note").textContent = `${names[i]} 2018: the average promotion member booked ${(rates[1] / rates[0]).toFixed(1)} times as many flights as the average Standard member.`;
  }
  show(2);
})();
