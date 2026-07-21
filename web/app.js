/* QTR — front-end controller. Talks to the stdlib JSON API (qtr.server) and
   drives the SVG charts in charts.js. */
(function () {
  "use strict";
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const C = window.DTCharts;
  const state = { config: null, params: {}, lastRun: null, lastMC: null, tab: "history" };

  // event kind -> {color,label}; unknown kinds get a palette colour.
  const EVENT_META = {
    breakthrough:  { color: "#3987e5", label: "Breakthrough" },
    colonization:  { color: "#008300", label: "Colonization" },
    gate_crossing: { color: "#d55181", label: "Conformal crossover" },
    gate_failure:  { color: "#c98500", label: "Crossover failure" },
    collapse:      { color: "#d95926", label: "Collapse" },
    extinction:    { color: "#e66767", label: "Extinction" },
    war:           { color: "#d03b3b", label: "War" },
    merge:         { color: "#199e70", label: "Merger" },
    fragmentation: { color: "#fab219", label: "Fragmentation" },
  };
  const EXTRA_COLORS = ["#9085e9", "#eda100", "#1baf7a", "#eb6834", "#e34948"];

  const HIST_METRICS = [
    { key: "level_max", title: "Civilizational level", color: "#eda100", note: "frontier era 1–7" },
    { key: "K_max", title: "Kardashev index K", color: "#3987e5", note: "max over civilizations" },
    { key: "Phi_max", title: "Field mastery Φ", color: "#9085e9", note: "max over civilizations" },
    { key: "N_total", title: "Population", color: "#008300", note: "total active minds", ylog: true },
    { key: "n_civ", title: "Living civilizations", color: "#d55181", note: "count" },
    { key: "stars_total", title: "Star systems held", color: "#199e70", note: "colonized nodes" },
  ];
  const MC_METRICS = [
    { key: "level_max", title: "Civilizational level", color: "#eda100" },
    { key: "K_max", title: "Kardashev index K", color: "#3987e5" },
    { key: "Phi_max", title: "Field mastery Φ", color: "#9085e9" },
    { key: "survival", title: "P(survival)", color: "#199e70" },
    { key: "empire", title: "P(stable galactic empire)", color: "#d55181" },
  ];

  async function init() {
    try { state.config = await (await fetch("api/config")).json(); }
    catch (e) { $("#status").textContent = "Cannot reach server."; return; }
    state.params = Object.assign({}, state.config.defaults);
    buildParamControls();
    buildModelTab();
    loadModelDoc();
    $("#btn-run").addEventListener("click", runHistory);
    $("#btn-mc").addEventListener("click", runMonteCarlo);
    $("#btn-reset").addEventListener("click", () => { state.params = Object.assign({}, state.config.defaults); buildParamControls(); });
    $$(".tab").forEach(t => t.addEventListener("click", () => switchTab(t.dataset.tab)));
    window.addEventListener("resize", debounce(() => {
      if (state.tab === "history" && state.lastRun) renderHistory();
      if (state.tab === "montecarlo" && state.lastMC) renderMC();
    }, 180));
  }

  function switchTab(name) {
    state.tab = name;
    $$(".tab").forEach(t => t.classList.toggle("tab-active", t.dataset.tab === name));
    $$(".tab-panel").forEach(p => p.classList.add("hidden"));
    $("#panel-" + name).classList.remove("hidden");
    if (name === "history" && state.lastRun) renderHistory();
    if (name === "montecarlo" && state.lastMC) renderMC();
  }

  // ---------- parameters ----------
  function buildParamControls() {
    const meta = state.config.meta, groups = {};
    for (const key in meta) (groups[meta[key].group] = groups[meta[key].group] || []).push(key);
    const host = $("#param-groups"); host.innerHTML = ""; let first = true;
    for (const g in groups) {
      const det = document.createElement("details"); det.className = "pgroup"; if (first) { det.open = true; first = false; }
      const sum = document.createElement("summary"); sum.textContent = g; det.appendChild(sum);
      const body = document.createElement("div"); body.className = "pgroup-body";
      groups[g].forEach(key => body.appendChild(paramControl(key)));
      det.appendChild(body); host.appendChild(det);
    }
  }
  function paramControl(key) {
    const m = state.config.meta[key];
    const wrap = document.createElement("div"); wrap.className = "param";
    const top = document.createElement("div"); top.className = "param-top";
    const label = document.createElement("span"); label.className = "param-label";
    const tag = document.createElement("span"); tag.className = "tag tag-" + m.tag; tag.textContent = m.tag; tag.title = state.config.tags[m.tag];
    label.appendChild(tag); label.appendChild(document.createTextNode(m.label));
    const val = document.createElement("span"); val.className = "param-val";
    top.appendChild(label); top.appendChild(val);
    const range = document.createElement("input");
    range.type = "range"; range.min = m.min; range.max = m.max;
    range.step = m.step != null ? m.step : (m.int ? 1 : (m.max - m.min) / 100);
    range.value = state.params[key];
    const show = () => { val.textContent = m.int ? String(parseInt(range.value)) : (+range.value).toString(); };
    show();
    range.addEventListener("input", () => { state.params[key] = m.int ? parseInt(range.value) : parseFloat(range.value); show(); });
    wrap.appendChild(top); wrap.appendChild(range);
    return wrap;
  }

  // ---------- single history ----------
  async function runHistory() {
    setBusy("Integrating trajectory…"); $("#btn-run").disabled = true;
    try {
      const res = await fetch("api/simulate", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(state.params) });
      const data = await res.json(); if (data.error) throw new Error(data.error);
      state.lastRun = data;
      $("#history-empty").classList.add("hidden"); $("#history-body").classList.remove("hidden");
      switchTab("history"); renderHistory(); setBusy("Done.");
    } catch (e) { setBusy("Error: " + e.message); } finally { $("#btn-run").disabled = false; }
  }

  function eventKinds(events) {
    const kinds = {}; let ci = 0;
    events.forEach(e => {
      if (kinds[e.kind]) return;
      kinds[e.kind] = EVENT_META[e.kind] || { color: EXTRA_COLORS[ci++ % EXTRA_COLORS.length], label: e.kind.replace(/_/g, " ") };
    });
    return kinds;
  }

  function renderHistory() {
    const d = state.lastRun; if (!d) return;
    const s = d.series, rp = d.params || {}, cfg = state.config;
    const lastCivs = d.civ_table || [];
    const lead = lastCivs[0] || {};
    const bestPhi = lastCivs.reduce((a, c) => Math.max(a, c.Phi || 0), 0);
    const tiles = [
      { k: "Civilizational era", v: lead.era_level ? (lead.era_level + ". " + eraName(lead.era_level)) : "—", sub: lead.era || "leading civ" },
      { k: "Peak Kardashev", v: C.fmt(Math.max(...s.K_max, 0)), sub: "energy tier" },
      { k: "Field mastery", v: C.fmt(bestPhi), sub: lead.vessel ? (lead.vessel + " · " + lead.oct) : "—" },
      { k: "Civilizations (end)", v: String(lastCivs.length), sub: "of " + Math.round(rp.n_civs) + " seeded" },
      { k: "Star systems", v: String(s.stars_total.length ? s.stars_total[s.stars_total.length - 1] : 0), sub: Math.round(rp.n_nodes) + " total" },
      { k: "Events", v: String(d.n_events || 0), sub: "recorded" },
    ];
    $("#stat-row").innerHTML = tiles.map(t => `<div class="stat"><div class="k">${t.k}</div><div class="v">${t.v}</div><div class="sub">${t.sub}</div></div>`).join("");

    // ladder
    const lad = d.ladder || {};
    C.ladderChart($("#ladder"), {
      frontier: lad.frontier || [], per_civ: lad.per_civ || {},
      year0: lad.year0, year_end: lad.year_end, narrativeYear: lad.narrative_year,
      eras: (cfg.civ_eras || []).map(e => ({ level: e.level, name: e.name })),
      milestones: [
        { year: cfg.cosmic.self_ref_year, label: "universal self-reference" },
        { year: cfg.cosmic.trans_year, label: "trans-universal awareness" },
      ],
    });
    // cosmo strip
    C.cosmoStrip($("#cosmo-strip"), { eras: cfg.cosmo_eras, universeAgeNow: cfg.cosmic.universe_age_now, narrativeYear: cfg.cosmic.narrative_year });
    const cos = d.cosmos || {};
    $("#cosmo-note").innerHTML =
      `Horizon: <b>${C.fmtYears(cos.cosmic_year || 0)} yr ahead</b> &middot; cosmological era: <b>${cos.cosmo_era || "—"}</b> &middot; ` +
      `this universe's fate: <b>${cos.fate || "—"}</b> &middot; CCC crossovers: <b>${cos.max_aeon || 0}</b>`;

    // observable charts (append all cards first, then render — avoids first-card width bug)
    const grid = $("#history-charts"); grid.innerHTML = "";
    const cards = HIST_METRICS.map(m => { const c = chartCard(m.title, m.note); grid.appendChild(c.card); return c; });
    HIST_METRICS.forEach((m, i) => {
      const pts = s.cosmic_year.map((cy, k) => [s.t[k], s[m.key][k]]);
      C.lineChart(cards[i].body, { series: [{ name: m.title, color: m.color, points: pts }], ylog: m.ylog, xlabel: "sim time" });
    });

    // network
    C.networkGraph($("#network"), { nodes: d.graph.nodes, edges: d.graph.edges, civName: i => civLabel(lastCivs, i) });
    $("#network-legend").innerHTML = legendHTML(lastCivs.map(c => ({ swatch: C.civColor(c.civ), label: c.name || ("Civ " + c.civ) })).concat([{ swatch: "#3a3a37", label: "uninhabited" }]));

    renderCivTable(lastCivs);

    // timeline
    const kinds = eventKinds(d.events || []);
    C.timeline($("#timeline"), { events: d.events || [], tmax: rp["sim.t_max"] || Math.max(...s.t, 1), kinds: kinds });
    $("#timeline-legend").innerHTML = legendHTML(Object.keys(kinds).map(k => ({ swatch: kinds[k].color, label: kinds[k].label })));
  }

  function renderCivTable(civs) {
    if (!civs.length) { $("#civ-table").innerHTML = "<p class='muted'>No civilizations survived to the horizon.</p>"; return; }
    const rows = civs.map(c =>
      `<tr><td><span class="civ-dot" style="background:${C.civColor(c.civ)}"></span>${c.name || ("Civ " + c.civ)}</td>
        <td style="text-align:left">${c.era_level}. ${eraName(c.era_level)}</td>
        <td style="text-align:left">${c.vessel} <span class="muted">${c.oct}</span></td>
        <td>${c.stars}</td><td>${C.fmt(c.K)}</td><td>${C.fmt(c.Phi)}</td><td>${c.aeon}</td>
        <td style="text-align:left" class="muted">${c.species || ""}</td></tr>`).join("");
    $("#civ-table").innerHTML =
      `<table><thead><tr><th>Civilization</th><th style="text-align:left">Era</th><th style="text-align:left">Vessel · OCT</th>
        <th>Systems</th><th>K</th><th>Φ</th><th>Aeon</th><th style="text-align:left">Species</th></tr></thead><tbody>${rows}</tbody></table>`;
  }

  // ---------- monte carlo ----------
  async function runMonteCarlo() {
    switchTab("montecarlo");
    $("#mc-empty").classList.add("hidden"); $("#mc-body").classList.add("hidden"); $("#mc-progress-wrap").classList.remove("hidden");
    const nRuns = Math.max(2, Math.min(60, parseInt($("#mc-runs").value) || 20));
    setProgress(0, nRuns); $("#btn-mc").disabled = true; setBusy("Sampling ensemble…");
    try {
      const body = Object.assign({}, state.params, { n_runs: nRuns });
      const start = await (await fetch("api/montecarlo", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })).json();
      if (start.error) throw new Error(start.error);
      state.lastMC = await pollJob(start.job_id);
      $("#mc-progress-wrap").classList.add("hidden"); $("#mc-body").classList.remove("hidden"); renderMC(); setBusy("Ensemble complete.");
    } catch (e) { $("#mc-progress-wrap").classList.add("hidden"); setBusy("Error: " + e.message); } finally { $("#btn-mc").disabled = false; }
  }
  function pollJob(jobId) {
    return new Promise((resolve, reject) => {
      const tick = async () => {
        try {
          const j = await (await fetch("api/montecarlo/" + jobId)).json();
          if (j.status === "error") return reject(new Error(j.error || "job failed"));
          setProgress(j.done, j.total);
          if (j.status === "done") return resolve(j.result);
          setTimeout(tick, 500);
        } catch (e) { reject(e); }
      };
      tick();
    });
  }
  function setProgress(done, total) {
    $("#mc-progress-bar").style.width = (total ? Math.round(100 * done / total) : 0) + "%";
    $("#mc-progress-text").textContent = `${done} / ${total} histories`;
  }
  function renderMC() {
    const d = state.lastMC; if (!d) return;
    $("#mc-n").textContent = d.n_runs;
    const host = $("#mc-prob"); host.innerHTML = "";
    Object.keys(d.probabilities).forEach(q => {
      const p = d.probabilities[q], err = d.stderr[q] || 0;
      const row = document.createElement("div"); row.className = "prob-row";
      row.innerHTML = `<div class="prob-label">${q}</div>
        <div class="prob-track"><div class="prob-fill" style="width:${(p * 100).toFixed(1)}%"></div>
          <div class="prob-err" style="left:${Math.max(0, (p - err) * 100).toFixed(1)}%;width:${(2 * err * 100).toFixed(1)}%"></div></div>
        <div class="prob-val">${(p * 100).toFixed(0)}%</div>`;
      host.appendChild(row);
    });
    const grid = $("#mc-charts"); grid.innerHTML = "";
    const cards = MC_METRICS.map(m => { const c = chartCard(m.title, "ensemble mean"); grid.appendChild(c.card); return c; });
    MC_METRICS.forEach((m, i) => {
      const pts = d.cosmic_year.map((cy, k) => [cy, d.mean_series[m.key][k]]);
      const ymax = m.key === "survival" || m.key === "empire" ? 1.0 : undefined;
      C.lineChart(cards[i].body, { series: [{ name: m.title, color: m.color, points: pts }], xlog: true, xlabel: "cosmic year", ymax: ymax });
    });
  }

  // ---------- model tab ----------
  function buildModelTab() {
    const cfg = state.config;
    $("#qtr-layers").innerHTML = (cfg.qtr_layers || []).map(l => tierRow(l.key, `${l.name}<br><span class="gl-desc">${l.answers}</span>`)).join("");
    $("#qtr-postulates").innerHTML = (cfg.qtr_postulates || []).map(p => tierRow(`${p.key} ${p.name}`, `<span class="gl-desc">${p.text}</span>`)).join("");
    $("#qtr-lambda").innerHTML = (cfg.lambda_l || []).map(v => `<span class="chip"><b>${v.sym}</b> ${v.meaning}</span>`).join("");
    $("#oct-ref").innerHTML = (cfg.oct_ladder || []).map(o => tierRow(`${o.oct} · ${o.class}`, `<b>${o.name}</b> <span class="muted">Φ≥${o.phi_min}</span><br><span class="gl-desc">${o.reach}</span>`)).join("");
    $("#nav-ref").innerHTML = (cfg.nav_doors || []).map(n => tierRow(`${n.axis}${n.phi !== "—" ? " · " + n.phi : ""}`, `<b>${n.door}</b><br><span class="gl-desc">${n.text}</span>`)).join("");
    const pct = w => Math.round(w * 100) + "%";
    $("#fates-ref").innerHTML = (cfg.cosmic_fates || []).map(f => tierRow(pct(f.weight), `<b>${f.name}</b> <span class="muted">→ ${f.end_state}</span>`)).join("");
    $("#era-ref").innerHTML = (cfg.civ_eras || []).map(e => tierRow(`${e.level}. ${e.name}`, `<b>${e.era_name}</b> <span class="muted">K ${e.k_lo}–${e.k_hi} · Φ ${e.phi_lo}–${e.phi_hi}</span><br><span class="gl-desc">${(e.attributes || []).join("; ")}</span>`)).join("");
    $("#phi-ref").innerHTML = (cfg.phi_ladder || []).map(l => tierRow("Φ" + l.level, `${l.capability}<br><span class="gl-desc">${l.qtr_name}</span>`)).join("");
    $("#species-ref").innerHTML = (cfg.species || []).map(sp => tierRow(sp.plausibility, `<b>${sp.name}</b> <span class="muted">${sp.body_plan}</span><br><span class="gl-desc">${sp.note}</span>`)).join("");
  }
  async function loadModelDoc() {
    try { const d = await (await fetch("api/model")).json(); $("#model-doc").innerHTML = miniMarkdown(d.markdown || ""); }
    catch (e) { $("#model-doc").textContent = "Lore unavailable."; }
  }

  // ---------- helpers ----------
  function eraName(level) { const e = (state.config.civ_eras || []).find(x => x.level === Math.round(level)); return e ? e.name : ""; }
  function civLabel(civs, i) { const c = civs.find(x => x.civ === i); return c ? (c.name || ("Civ " + i)) : "Civ " + i; }
  function tierRow(rng, html) { return `<div class="tier"><span class="rng">${rng}</span><span>${html}</span></div>`; }
  function chartCard(title, note) {
    const card = document.createElement("div"); card.className = "chart-card";
    const h = document.createElement("h4"); h.textContent = title; card.appendChild(h);
    if (note) { const n = document.createElement("p"); n.className = "chart-note"; n.textContent = note; card.appendChild(n); }
    const body = document.createElement("div"); card.appendChild(body); return { card, body };
  }
  function legendHTML(items) { return items.map(it => `<span class="legend-item"><span class="legend-swatch" style="background:${it.swatch}"></span>${it.label}</span>`).join(""); }
  function setBusy(msg) { $("#status").textContent = msg || ""; }
  function debounce(fn, ms) { let h; return (...a) => { clearTimeout(h); h = setTimeout(() => fn(...a), ms); }; }
  function miniMarkdown(md) {
    const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    let html = "", inTable = false;
    for (const raw of md.split("\n")) {
      const isTable = /^\s*\|.*\|\s*$/.test(raw);
      if (isTable) {
        if (/^\s*\|[\s:|-]+\|\s*$/.test(raw)) continue;
        const cells = raw.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map(c => esc(c.trim()));
        if (!inTable) { html += "<table>"; inTable = true; }
        html += "<tr>" + cells.map(c => `<td>${c}</td>`).join("") + "</tr>"; continue;
      } else if (inTable) { html += "</table>"; inTable = false; }
      if (/^#\s/.test(raw)) html += "<h1>" + esc(raw.slice(2)) + "</h1>";
      else if (/^##\s/.test(raw)) html += "<h2>" + esc(raw.slice(3)) + "</h2>";
      else if (/^###\s/.test(raw)) html += "<h3>" + esc(raw.slice(4)) + "</h3>";
      else if (/^\s*[-*]\s/.test(raw)) html += "<div>• " + esc(raw.replace(/^\s*[-*]\s/, "")) + "</div>";
      else if (raw.trim() === "" || raw.trim() === "---") html += "";
      else html += "<p>" + esc(raw) + "</p>";
    }
    if (inTable) html += "</table>";
    return html;
  }

  init();
})();
