/* Final-review composition. Every frame is a pure function of t (seconds): window.renderAt(t).
   Timing comes from timeline.json (the narration's word boundaries): an element's data-at is
   "<word>[#n] [+offset]" (the n-th time that word is spoken in its scene) or "<seconds>" into
   the scene; data-fx says how it enters. */
(() => {
  const D = window.DATA, TL = D.timeline, TOTAL = TL.total, IMG = D.image;
  const S = {}; TL.scenes.forEach(s => { S[s.id] = s; s.end = s.start + s.dur; });
  const $ = (q, r = document) => r.querySelector(q);
  const $$ = (q, r = document) => Array.from(r.querySelectorAll(q));
  const NS = "http://www.w3.org/2000/svg";
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const E = {
    out: p => 1 - Math.pow(1 - p, 3),
    inOut: p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2),
    back: p => { const c1 = 1.4, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); },
  };
  const P = (t, a, d) => clamp((t - a) / d);
  const norm = s => s.toLowerCase().replace(/[^a-z0-9\-]/g, "");
  const missing = [];
  function cue(id, word, n = 0) {
    let k = 0;
    for (const w of S[id].words) if (norm(w.w) === norm(word)) { if (k === n) return S[id].start + w.t; k++; }
    missing.push(`${id}:${word}#${n}`);
    return S[id].start + S[id].voice_at;
  }
  window.__missingCues = missing;
  function at(id, spec) {
    const [w0, off] = spec.trim().split(/\s+/);
    const o = off ? parseFloat(off) : 0;
    if (/^\d+(\.\d+)?$/.test(w0)) return S[id].start + parseFloat(w0) + o;
    const [w, n] = w0.split("#");
    return cue(id, w, n ? +n : 0) + o;
  }
  function alphaRange(t, t0, t1, fin = 0.45, fout = 0.4) {
    if (t < t0 || t > t1) return 0;
    return Math.min(clamp((t - t0) / fin), clamp((t1 - t) / fout));
  }
  const svg = (tag, attrs = {}, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const fmtNum = (v, dec) => v.toLocaleString("en-US", { minimumFractionDigits: dec, maximumFractionDigits: dec });

  /* -------------------------------------------------------------- data */
  const teeth = D.teeth.map(t => ({ ...t, cx: (t.box[0] + t.box[2]) / 2, cy: (t.box[1] + t.box[3]) / 2,
    w: t.box[2] - t.box[0], h: t.box[3] - t.box[1], q: Math.floor(t.fdi / 10) }));
  const byFdi = {}; teeth.forEach(t => byFdi[t.fdi] = t);
  const archOrder = [...teeth].sort((a, b) => {
    const row = t => (t.q === 1 || t.q === 2 ? 0 : 1);
    return row(a) - row(b) || a.cx - b.cx;
  });

  /* -------------------------------------------------------------- builders (before anims are collected) */
  // s02: quadrant lines + labels
  (() => {
    const g = $("#p_svg");
    const upper = teeth.filter(t => t.q <= 2), lower = teeth.filter(t => t.q >= 3);
    const midX = (byFdi[11].box[2] + byFdi[21].box[0]) / 2;
    const occY = (Math.max(...upper.map(t => t.box[3])) * 0.5 + Math.min(...lower.map(t => t.box[1])) * 0.5);
    const y0 = Math.min(...upper.map(t => t.box[1])) - 60, y1 = Math.max(...lower.map(t => t.box[3])) + 60;
    const x0 = Math.min(...teeth.map(t => t.box[0])) - 80, x1 = Math.max(...teeth.map(t => t.box[2])) + 80;
    svg("path", { d: `M${midX},${y0} L${midX},${y1}`, stroke: "#f7f7e5", "stroke-width": 5, "stroke-dasharray": "1",
      pathLength: 1, fill: "none", opacity: 0.85, "data-at": "every", "data-fx": "draw", "data-d": "0.9" }, g);
    svg("path", { d: `M${x0},${occY} L${x1},${occY}`, stroke: "#f7f7e5", "stroke-width": 5, pathLength: 1, fill: "none",
      opacity: 0.85, "data-at": "both", "data-fx": "draw", "data-d": "1.0" }, g);
    const lab = (txt, x, y) => { const e = svg("text", { x, y, class: "qlab", "font-size": 76, "data-at": "jaws", "data-fx": "fade" }, g); e.textContent = txt; };
    lab("Q1", x0 + 10, y0 + 90); lab("Q2", x1 - 120, y0 + 90); lab("Q4", x0 + 10, y1 - 30); lab("Q3", x1 - 120, y1 - 30);
  })();

  // s03: tooth 45 box + record values
  (() => {
    const t = byFdi[45], g = $("#g_svg");
    svg("rect", { x: t.box[0] - 12, y: t.box[1] - 12, width: t.w + 24, height: t.h + 24, rx: 18, fill: "rgba(199,211,166,.18)",
      stroke: "#c7d3a6", "stroke-width": 10, pathLength: 1, "data-at": "record", "data-fx": "draw" }, g);
    const lab = svg("text", { x: t.cx, y: t.box[3] + 90, "text-anchor": "middle", fill: "#f7f7e5", "font-size": 72,
      "font-family": "Georgia", "data-at": "number", "data-fx": "fade" }, g);
    lab.textContent = "45";
    const b = D.record.bbox_xyxy;
    $("#g_box").innerHTML = `box [${b.join(", ")}] <small>pixels</small>`;
    $("#g_car").innerHTML = `<b style="color:var(--oliveD)">found</b><small>lesion detector, score ${D.record.caries.gate_confidence.toFixed(2)}</small>`;
    $("#g_sev").innerHTML = `<b>${D.record.caries.severity.replace("_", " ")}</b><small>confidence ${D.record.caries.severity_confidence.toFixed(2)}</small>`;
  })();

  // s04: papers per year
  (() => {
    const host = $("#years"), yrs = [[2021, 1], [2023, 2], [2024, 17], [2025, 25], [2026, 2]];
    yrs.forEach(([y, n], i) => {
      const x = i * 128, h = 18 + n * 9;
      const c = document.createElement("div");
      c.className = "ycol" + (y >= 2024 ? " hot" : ""); c.style.left = `${x + 10}px`; c.style.height = `${h}px`; c.style.bottom = "44px";
      c.dataset.at = `from2021to2026 +${(0.15 * i).toFixed(2)}`; c.dataset.fx = "growy";
      host.appendChild(c);
      const v = document.createElement("div"); v.className = "yval"; v.style.left = `${x}px`; v.style.bottom = `${h + 52}px`; v.textContent = n;
      v.dataset.at = `from2021to2026 +${(0.15 * i + 0.35).toFixed(2)}`; v.dataset.fx = "fade"; host.appendChild(v);
      const l = document.createElement("div"); l.className = "ylab"; l.style.left = `${x}px`; l.style.bottom = "8px"; l.textContent = y; host.appendChild(l);
    });
    const cap = document.createElement("div"); cap.className = "small"; cap.style.position = "absolute"; cap.style.left = "650px"; cap.style.bottom = "50px";
    cap.style.width = "120px"; cap.innerHTML = "papers<br>per year"; host.appendChild(cap);
  })();

  // s06: capability matrix
  (() => {
    const host = $("#mx");
    const cols = ["Tooth<br>detection", "FDI<br>numbering", "Caries", "Periodontal<br>signal", "External<br>cohort", "Image-blind<br>baseline"];
    const colCue = ["detection", "numbering", "capabilities +0.4", "capabilities +0.6", "external", "baseline"];
    cols.forEach((c, i) => {
      const h = document.createElement("div"); h.className = "mhd"; h.style.left = `${420 + i * 218}px`; h.innerHTML = c;
      h.dataset.at = colCue[i]; h.dataset.fx = "fade"; host.appendChild(h);
    });
    const rows = [["Ayhan et al.", "2025", [0, 0, 1, 0, 0, 0]], ["Jundaeng et al.", "2025", [1, 0, 0, 1, 0, 0]],
      ["Chen et al. · CariesXrays", "2024", [0, 0, 1, 0, 0, 0]], ["Zancan et al.", "2025", [0, 1, 1, 0, 0, 0]],
      ["van Nistelrooij et al.", "2024", [1, 1, 1, 0, 0, 0]], ["Bizjak and Robič", "2024", [1, 1, 1, 0, 1, 0]]];
    rows.forEach(([nm, yr, v], k) => {
      const r = document.createElement("div"); r.className = "mrow"; r.style.top = `${k * 82}px`;
      if (k % 2 === 0) r.style.background = "rgba(232,234,212,.55)";
      r.innerHTML = `<div class="nm">${nm}<small>${yr}</small></div>`;
      r.dataset.at = `piece +${(0.18 * k).toFixed(2)}`; r.dataset.fx = "fade";
      v.forEach((y, i) => {
        const d = document.createElement("div"); d.className = "dot " + (y ? "y" : "n");
        d.style.left = `${420 + i * 218 + 89}px`; d.style.top = "17px"; d.textContent = y ? "✓" : "–"; r.appendChild(d);
      });
      host.appendChild(r);
    });
    const u = document.createElement("div"); u.className = "mrow us"; u.style.top = `${6 * 82 + 10}px`; u.style.height = "84px";
    u.innerHTML = `<div class="nm">This project<small style="color:var(--olive)">2026</small></div>`;
    u.dataset.at = "project"; u.dataset.fx = "up";
    for (let i = 0; i < 6; i++) {
      const d = document.createElement("div"); d.className = "dot u"; d.style.left = `${420 + i * 218 + 86}px`; d.style.top = "19px"; d.textContent = "✓";
      d.dataset.at = `only +${(0.14 * i).toFixed(2)}`; d.dataset.fx = "pop"; u.appendChild(d);
    }
    host.appendChild(u);
  })();

  // s07: dental chart, molars lit
  (() => {
    const host = $("#chart");
    const up = [18, 17, 16, 15, 14, 13, 12, 11, 21, 22, 23, 24, 25, 26, 27, 28];
    const lo = [48, 47, 46, 45, 44, 43, 42, 41, 31, 32, 33, 34, 35, 36, 37, 38];
    const molars = new Set([16, 17, 26, 27, 36, 37, 46, 47]);
    let k = 0;
    [[up, 0, ""], [lo, 104, " low"]].forEach(([row, y, cls]) => row.forEach((f, i) => {
      const x = i * 54 + (i >= 8 ? 20 : 0);
      const d = document.createElement("div"); d.className = "tooth" + cls; d.style.left = `${x}px`; d.style.top = `${y}px`;
      if (molars.has(f)) {
        const hl = document.createElement("div");
        hl.style.cssText = "position:absolute;inset:-2px;border-radius:inherit;background:#79909c";
        hl.dataset.at = `eight +${(0.07 * k++).toFixed(2)}`; hl.dataset.fx = "pop"; d.appendChild(hl);
        const n = document.createElement("span"); n.textContent = f; n.style.cssText = "position:relative";
        n.dataset.at = `eight +${(0.07 * (k - 1)).toFixed(2)}`; n.dataset.fx = "color"; d.appendChild(n);
      } else { d.textContent = f; }
      host.appendChild(d);
    }));
    const m = document.createElement("div"); m.style.cssText = "position:absolute;left:451px;top:-14px;width:0;height:206px;border-left:2px dashed #c3c6ae";
    host.appendChild(m);
  })();

  // s09: the demo overlay
  (() => {
    const g = $("#d_svg");
    archOrder.forEach((t, k) => {
      svg("rect", { x: t.box[0], y: t.box[1], width: t.w, height: t.h, rx: 10, fill: "none", stroke: "#f7f7e5",
        "stroke-width": 4, opacity: 0.8, pathLength: 1, "data-at": `Thirty +${(0.035 * k).toFixed(3)}`, "data-fx": "draw", "data-d": "0.5" }, g);
    });
    archOrder.forEach((t, k) => {
      const upper = t.q <= 2, y = upper ? t.box[1] - 14 : t.box[3] + 50;
      const bg = svg("rect", { x: t.cx - 28, y: y - 33, width: 56, height: 40, rx: 10, fill: "#020404", opacity: 0.72,
        "data-at": `distinct +${(0.03 * k).toFixed(3)}`, "data-fx": "fade", "data-max": "0.72" }, g);
      const tx = svg("text", { x: t.cx, y: y - 2, "text-anchor": "middle", fill: "#f7f7e5", "font-size": 29, "font-weight": 700,
        "font-family": "Segoe UI", "data-at": `distinct +${(0.03 * k).toFixed(3)}`, "data-fx": "fade" }, g);
      tx.textContent = t.fdi;
    });
    const flagged = teeth.filter(t => t.caries !== "no_caries").sort((a, b) => a.cx - b.cx);
    flagged.forEach((t, k) => {
      svg("rect", { x: t.box[0], y: t.box[1], width: t.w, height: t.h, rx: 12, fill: "rgba(199,211,166,.30)", stroke: "#c7d3a6",
        "stroke-width": 9, "data-at": `Four +${(0.15 * k).toFixed(2)}`, "data-fx": "fade" }, g);
    });
    flagged.forEach((t, k) => {
      const deep = t.caries === "deep_caries", upper = t.q <= 2;
      const w = Math.min(deep ? 104 : 124, t.w - 10);
      const py = upper ? t.box[3] - (deep ? 72 : 140) : t.box[1] + (deep ? 18 : 86);
      svg("rect", { x: t.cx - w / 2, y: py, width: w, height: 54, rx: 27, fill: deep ? "#55613f" : "#c7d3a6",
        "data-at": `${deep && t.fdi === 45 ? "deep" : "Four"} +${(0.15 * k + 0.1).toFixed(2)}`, "data-fx": "fade" }, g);
      const tx = svg("text", { x: t.cx, y: py + 39, "text-anchor": "middle", fill: deep ? "#f7f7e5" : "#020404", "font-size": 33,
        "font-weight": 700, "font-family": "Segoe UI", "data-at": `${deep && t.fdi === 45 ? "deep" : "Four"} +${(0.15 * k + 0.1).toFixed(2)}`, "data-fx": "fade" }, g);
      tx.textContent = deep ? "deep" : "caries";
    });
    D.gt.filter(p => p.fdi === 26 || p.fdi === 45).forEach((p, k) => {
      svg("polygon", { points: p.pts.map(q => q.join(",")).join(" "), fill: "rgba(247,247,229,.12)", stroke: "#f7f7e5", "stroke-width": 7,
        "stroke-dasharray": "22 14", "data-at": `expert-marked +${(0.2 * k).toFixed(2)}`, "data-fx": "fade" }, g);
      const t = byFdi[p.fdi], cx = t.box[2] + 10, cy = t.q <= 2 ? t.box[1] + 60 : t.box[3] - 60;
      svg("circle", { cx, cy, r: 40, fill: "#79876e", stroke: "#f7f7e5", "stroke-width": 5,
        "data-at": `twenty-six +${(0.9 * k).toFixed(2)}`, "data-fx": "fade" }, g);
      const ck = svg("text", { x: cx, y: cy + 17, "text-anchor": "middle", fill: "#f7f7e5", "font-size": 50, "font-weight": 700,
        "data-at": `twenty-six +${(0.9 * k).toFixed(2)}`, "data-fx": "fade" }, g);
      ck.textContent = "✓";
    });
  })();

  // s10: the JSON record
  (() => {
    let s = JSON.stringify(D.record, null, 2);
    s = s.replace(/\[\s+([^\]]+?)\s+\]/g, (m, inner) => "[" + inner.replace(/\s+/g, " ") + "]");
    $("#json").dataset.text = s;
  })();

  /* -------------------------------------------------------------- collect animations */
  const SCENES = TL.scenes.map(s => {
    const el = document.getElementById(s.id);
    if (!el) { missing.push("scene:" + s.id); return null; }
    const anims = $$("[data-at]", el).map(e => ({
      e, t0: at(s.id, e.dataset.at), fx: e.dataset.fx || "up", d: parseFloat(e.dataset.d || (e.dataset.fx === "count" ? 1.2 : 0.6)),
      dy: parseFloat(e.dataset.dy || 26), dx: parseFloat(e.dataset.dx || 40), from: parseFloat(e.dataset.from || 0),
      to: parseFloat(e.dataset.to || 0), dec: parseInt(e.dataset.dec || 0), pre: e.dataset.pre || "", suf: e.dataset.suf || "",
      max: parseFloat(e.dataset.max || 1), text: e.dataset.text || null, isSvg: e instanceof SVGElement,
    }));
    return { s, el, wrap: $(".wrap", el), anims };
  }).filter(Boolean);

  function fx(a, t) {
    const raw = clamp((t - a.t0) / a.d), e = a.e, st = e.style;
    const on = t >= a.t0 ? 1 : 0;
    switch (a.fx) {
      case "fade": st.opacity = E.out(raw) * a.max; break;
      case "up": { const p = E.out(raw); st.opacity = p; st.transform = `translateY(${a.dy * (1 - p)}px)`; break; }
      case "left": { const p = E.out(raw); st.opacity = p; st.transform = `translateX(${a.dx * (1 - p)}px)`; break; }
      case "right": { const p = E.out(raw); st.opacity = p; st.transform = `translateX(${-a.dx * (1 - p)}px)`; break; }
      case "pop": {
        const p = raw; st.opacity = clamp(p * 2.5);
        if (!a.isSvg) st.transform = `scale(${0.82 + 0.18 * E.back(p)})`;
        break;
      }
      case "stamp": { const p = E.out(raw); st.opacity = clamp(raw * 3); st.transform = `scale(${1.5 - 0.5 * p}) rotate(${-3 * p}deg)`; break; }
      case "grow": st.opacity = on; st.transform = `scaleX(${E.out(raw)})`; break;
      case "growy": st.opacity = on; st.transform = `scaleY(${E.out(raw)})`; break;
      case "draw": st.opacity = on; e.setAttribute("stroke-dashoffset", String(1 - E.inOut(raw))); e.setAttribute("stroke-dasharray", "1 1"); break;
      case "ring": e.setAttribute("stroke-dasharray", "100 100"); e.setAttribute("stroke-dashoffset", String(100 - a.to * E.inOut(raw))); st.opacity = on; break;
      case "count": {
        st.opacity = clamp((t - a.t0) / 0.25);
        const v = lerp(a.from, a.to, E.out(raw));
        const s = a.pre + fmtNum(v, a.dec) + a.suf;
        if (e.textContent !== s) e.textContent = s;
        break;
      }
      case "type": {
        const n = Math.round(a.text.length * raw);
        const s = a.text.slice(0, n);
        if (e.textContent !== s) e.textContent = s;
        st.opacity = 1;
        break;
      }
      case "color": st.color = raw > 0 ? "#f7f7e5" : ""; break;
    }
  }

  /* -------------------------------------------------------------- chrome */
  const PARTS = [
    { n: 1, title: "The problem", a: "s02_problem", b: "s03_goal" },
    { n: 2, title: "What the field has done", a: "s04_survey", b: "s07_floor" },
    { n: 3, title: "Our approach", a: "s08_pipeline", b: "s10_report" },
    { n: 4, title: "Results", a: "s11_floor", b: "s17_compare" },
    { n: 5, title: "Outcome", a: "s18_outcomes", b: "s19_next" },
  ];
  const navs = $$("#nav span");
  function chrome(t) {
    $("#progFill").style.width = `${(100 * t) / TOTAL}%`;
    $("#blobA").style.transform = `translate(${-300 + 260 * Math.sin(t / 21)}px, ${-420 + 160 * Math.cos(t / 27)}px)`;
    $("#blobB").style.transform = `translate(${1300 + 200 * Math.cos(t / 25)}px, ${420 + 160 * Math.sin(t / 19)}px)`;
    let ha = 0, cur = null;
    for (const p of PARTS) {
      const a = alphaRange(t, S[p.a].start, S[p.b].end, 0.5, 0.4);
      if (a > ha) { ha = a; cur = p; }
    }
    const hdr = $("#hdr");
    hdr.style.opacity = ha;
    if (cur) {
      $(".num", hdr).textContent = cur.n;
      const lab = $(".lab", hdr); if (lab.textContent !== cur.title) lab.textContent = cur.title;
      hdr.style.transform = `translateY(${-10 * (1 - ha)}px)`;
    }
    navs.forEach((n, i) => n.classList.toggle("on", !!cur && cur.n === i + 1));
    $("#nav").style.opacity = alphaRange(t, S.s02_problem.start, S.s19_next.end, 0.6, 0.5);
    let src = "", sa = 0;
    for (const s of TL.scenes) {
      const a = alphaRange(t, s.start, s.end, 0.5, 0.4);
      if (a > sa) { sa = a; src = document.getElementById(s.id)?.dataset.source || ""; }
    }
    const se = $("#source");
    if (se.textContent !== src) se.textContent = src;
    se.style.opacity = src ? sa : 0;
  }

  /* -------------------------------------------------------------- per-scene extras */
  function extras(t) {
    // s01 scan line, looping across the radiograph
    { const s = S.s01_title, l = t - s.start - 0.6;
      if (l > -1 && t < s.end) { const ph = ((l % 4.2) + 4.2) % 4.2 / 4.2; $("#t_scan").style.transform = `translateX(${-240 + 1110 * E.inOut(ph)}px)`; } }
    // s02 magnifier
    { const s = S.s02_problem;
      if (t > s.start && t < s.end) {
        const k = 1260 / IMG.w, Z = 2.4, R = 115;
        const pts = [byFdi[46], byFdi[36], byFdi[26]].map(q => [q.cx, q.cy]);
        const ts = [cue("s02_problem", "dentist"), cue("s02_problem", "teeth"), cue("s02_problem", "early")];
        let x, y;
        if (t <= ts[1]) { const p = E.inOut(P(t, ts[0], ts[1] - ts[0])); x = lerp(pts[0][0], pts[1][0], p); y = lerp(pts[0][1], pts[1][1], p); }
        else { const p = E.inOut(P(t, ts[1] + 0.3, ts[2] - ts[1] - 0.3)); x = lerp(pts[1][0], pts[2][0], p); y = lerp(pts[1][1], pts[2][1], p); }
        const m = $("#p_mag");
        m.style.opacity = clamp((t - ts[0]) / 0.4);
        m.style.left = `${x * k - R}px`; m.style.top = `${y * k - R}px`;
        m.style.backgroundImage = `url(${IMG.src})`;
        m.style.backgroundSize = `${1260 * Z}px ${586 * Z}px`;
        m.style.backgroundPosition = `${-(x * k * Z - R)}px ${-(y * k * Z - R)}px`;
      } }
    // s09 camera: ease from the whole radiograph onto the dentition
    { const s = S.s09_demo;
      if (t > s.start && t < s.end) {
        const k = 1340 / IMG.w;
        const x1 = Math.min(...teeth.map(q => q.box[0])), x2 = Math.max(...teeth.map(q => q.box[2]));
        const y1 = Math.min(...teeth.map(q => q.box[1])) - 70, y2 = Math.max(...teeth.map(q => q.box[3])) + 70;
        const cx = (x1 + x2) / 2 * k, cy = (y1 + y2) / 2 * k;
        const Z = Math.min(1290 / ((x2 - x1) * k), 600 / ((y2 - y1) * k));
        const p = E.inOut(P(t, s.start + 0.6, 2.0)), z = lerp(1, Z, p);
        const el = $("#d_zoom");
        el.style.transformOrigin = "0 0";
        el.style.transform = `translate(${lerp(0, 670 - cx * Z, p)}px, ${lerp(0, 311.5 - cy * Z, p)}px) scale(${z})`;
      } }
    // s08 packet along the rail + active node border
    { const s = S.s08_pipeline;
      if (t > s.start && t < s.end) {
        const keys = ["YOLO", "ResNet", "lesion", "second", "abnormality", "last"].map(w => cue("s08_pipeline", w));
        const xs = [0, 1, 2, 3, 4, 5].map(i => 96 + 131 + i * 292 - 13);
        let x = xs[0];
        for (let i = 0; i < 5; i++) if (t >= keys[i]) x = lerp(xs[i], xs[i + 1], E.inOut(P(t, keys[i + 1] - 0.7, 0.7)));
        const pk = $("#packet");
        pk.style.left = `${x}px`; pk.style.opacity = clamp((t - keys[0]) / 0.4);
        for (let i = 0; i < 6; i++) $("#n" + (i + 1)).style.borderColor = t >= keys[i] ? "#79876e" : "";
      } }
  }

  /* -------------------------------------------------------------- frame */
  window.renderAt = t => {
    chrome(t);
    for (const sc of SCENES) {
      const s = sc.s, last = s.id === "s20_close";
      const a = alphaRange(t, s.start, s.end, s.id === "s01_title" ? 0.3 : 0.45, last ? 1.2 : 0.4);
      if (a <= 0) { if (sc.el.style.display !== "none") sc.el.style.display = "none"; continue; }
      sc.el.style.display = "block";
      sc.el.style.opacity = a;
      sc.wrap.style.transform = `scale(${1 + 0.012 * clamp((t - s.start) / s.dur)})`;
      for (const an of sc.anims) fx(an, t);
    }
    extras(t);
  };
  window.TOTAL = TOTAL;
  const imgs = $$("img").map(i => i.complete ? Promise.resolve() : new Promise(r => { i.onload = r; i.onerror = r; }));
  const pre = new Image(); pre.src = IMG.src;
  window.ready = Promise.all([document.fonts.ready, ...imgs, new Promise(r => { pre.onload = r; pre.onerror = r; })]).then(() => {
    const q = new URLSearchParams(location.search);
    window.renderAt(q.has("t") ? parseFloat(q.get("t")) : 0);
    return true;
  });
})();
