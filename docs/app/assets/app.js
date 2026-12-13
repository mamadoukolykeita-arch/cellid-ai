/* CELL-ID AI — station d'analyse (PWA).
 * Tout est local : profils, analyses, laboratoire et modèle vivent dans le navigateur.
 */
(function () {
  "use strict";

  const CD = window.CellID;
  const KEY = "cellid.pwa.v1";
  const THEME_KEY = "cellid.theme";
  const APP_VERSION = "2.0.2";
  const view = document.getElementById("view");
  const toastEl = document.getElementById("toast");
  const netStatus = document.getElementById("net-status");
  const crumbEl = document.getElementById("crumb");
  const statusCounts = document.getElementById("status-counts");
  const statusMessage = document.getElementById("status-message");
  const statusDataset = document.getElementById("status-dataset");
  const datasetName = document.getElementById("dataset-name");
  const paletteEl = document.getElementById("palette");
  const paletteInput = document.getElementById("palette-input");
  const paletteList = document.getElementById("palette-list");

  const state = {
    frequencies: null,
    demo: [],
    model: null,
    store: null,
    defaultPopulation: null,
    lab: null,
    installEvent: null,
  };

  const isDesktop = /electron/i.test(navigator.userAgent);
  const isIOS = /iphone|ipad|ipod/i.test(navigator.userAgent)
    || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const isAndroid = /android/i.test(navigator.userAgent);

  function isStandalone() {
    return isDesktop
      || (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches)
      || navigator.standalone === true;
  }

  const VERDICT_SHORT = {
    strong: "Forte",
    probable: "Probable",
    one_divergence: "1 divergence",
    kinship: "Parenté",
    exclusion: "Exclusion",
    mixed: "Mixte",
    insufficient: "Insuffisant",
  };

  const LAB_SCENARIOS = [
    { id: "same", label: "Même personne", hint: "Deux prélèvements identiques" },
    { id: "degraded", label: "ADN dégradé", hint: "28 % de loci perdus" },
    { id: "parent", label: "Parent-enfant", hint: "Un allèle transmis par locus" },
    { id: "different", label: "Personnes différentes", hint: "Deux tirages indépendants" },
    { id: "contaminated", label: "Contamination", hint: "Mélange à 20 %" },
  ];

  /* ------------------------------------------------------------------ */
  /* Utilitaires                                                         */
  /* ------------------------------------------------------------------ */
  const esc = (value) =>
    String(value == null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  function toast(message) {
    toastEl.textContent = message;
    toastEl.classList.add("show");
    clearTimeout(toast._timer);
    toast._timer = setTimeout(() => toastEl.classList.remove("show"), 2800);
  }

  function setStatus(message) {
    if (statusMessage) statusMessage.textContent = message || "Prêt";
  }

  function fmtDate(iso) {
    try {
      return new Date(iso).toLocaleDateString("fr-FR", {
        day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit",
      });
    } catch {
      return iso;
    }
  }

  function fmtLogLR(value) {
    const v = Number(value) || 0;
    const sign = v > 0 ? "+" : "";
    return `${sign}${v.toFixed(2)}`;
  }

  function lrRatio(value) {
    const v = Number(value) || 0;
    if (v > 6 || v < -6) return `10^${v.toFixed(1)}`;
    const ratio = Math.pow(10, v);
    return ratio >= 100 ? Math.round(ratio).toLocaleString("fr-FR") : ratio.toFixed(2).replace(".", ",");
  }

  function pct(value) {
    return value == null ? "—" : `${Number(value).toFixed(1).replace(".", ",")} %`;
  }

  function thetaText(value) {
    return String(Number(value)).replace(".", ",");
  }

  function shortPop(name) {
    return String(name || "").replace(/\s*\(.*\)\s*$/, "");
  }

  function qualityBadge(quality) {
    const cls = quality >= 90 ? "badge-success" : quality >= 60 ? "badge-warning" : "badge-danger";
    return `<span class="badge ${cls}">${String(quality).replace(".", ",")} %</span>`;
  }

  function verdictBadge(code, text) {
    const color = CD.VERDICT_COLORS[code] || "secondary";
    return `<span class="badge badge-${color}">${esc(text || CD.VERDICT_FR[code] || code)}</span>`;
  }

  function statusBadge(status) {
    const map = {
      match: "badge-success", partial: "badge-info", mismatch: "badge-danger",
      mixture: "badge-mixte", nodata: "badge-secondary",
    };
    return `<span class="badge ${map[status] || "badge-secondary"}">${esc(CD.STATUS_FR[status] || status)}</span>`;
  }

  function profileVector(profile) {
    return CD.NAMES.map((loc) => (profile.genotypes && profile.genotypes[loc]) || "-");
  }

  function profileQuality(profile) {
    return CD.quality(profile.genotypes || {});
  }

  function findProfile(id) {
    return state.store.profiles.find((p) => p.id === Number(id));
  }

  function findAnalysis(id) {
    return state.store.analyses.find((a) => a.id === Number(id));
  }

  function nextId(list) {
    return list.reduce((max, item) => Math.max(max, Number(item.id) || 0), 0) + 1;
  }

  function pickAllele(dist) {
    const alleles = Object.keys(dist);
    const total = alleles.reduce((sum, a) => sum + dist[a], 0);
    let r = Math.random() * total;
    for (const a of alleles) {
      r -= dist[a];
      if (r <= 0) return a;
    }
    return alleles[alleles.length - 1];
  }

  async function sha256Hex(text) {
    if (!(globalThis.crypto && crypto.subtle)) return null;
    const data = new TextEncoder().encode(text);
    const digest = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(digest)).map((b) => b.toString(16).padStart(2, "0")).join("");
  }

  function sealPayload(analysis) {
    return JSON.stringify({
      app: "CELL-ID AI",
      version: APP_VERSION,
      id: analysis.id,
      created: analysis.created,
      population: analysis.population,
      theta: analysis.theta,
      a: analysis.a,
      b: analysis.b,
      result: analysis.result,
    });
  }

  /* ------------------------------------------------------------------ */
  /* Thème                                                              */
  /* ------------------------------------------------------------------ */
  function applyTheme(theme) {
    const value = theme === "light" ? "light" : "dark";
    document.documentElement.dataset.theme = value;
    try { localStorage.setItem(THEME_KEY, value); } catch { /* stockage indisponible */ }
    const icon = document.getElementById("theme-icon");
    const label = document.getElementById("theme-label");
    if (icon) icon.textContent = value === "dark" ? "◐" : "○";
    if (label) label.textContent = value === "dark" ? "Sombre" : "Clair";
    const meta = document.getElementById("theme-color");
    if (meta) meta.setAttribute("content", value === "dark" ? "#0a100e" : "#eef2f0");
  }

  function toggleTheme() {
    applyTheme(document.documentElement.dataset.theme === "light" ? "dark" : "light");
  }

  /* ------------------------------------------------------------------ */
  /* Graphiques SVG                                                     */
  /* ------------------------------------------------------------------ */
  function sparklineSvg(values) {
    if (!values.length) {
      return `<p class="tiny muted mt-2">L'histogramme apparaîtra après vos premières analyses.</p>`;
    }
    const w = 340, h = 54, pad = 4;
    const min = Math.min(0, ...values);
    const max = Math.max(0, ...values);
    const span = max - min || 1;
    const step = values.length > 1 ? (w - 2 * pad) / (values.length - 1) : 0;
    const pts = values.map((v, i) => [pad + i * step, h - pad - ((v - min) / span) * (h - 2 * pad)]);
    const line = pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
    const area = `${line} L${pts[pts.length - 1][0].toFixed(1)},${h - pad} L${pts[0][0].toFixed(1)},${h - pad} Z`;
    return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" role="img" aria-label="Évolution des log₁₀ LR">
      <line x1="${pad}" y1="${h - pad}" x2="${w - pad}" y2="${h - pad}"></line>
      <path class="area" d="${area}"></path>
      <path class="line" d="${line}"></path>
    </svg>`;
  }

  function curveSvg(points, currentTheta) {
    if (!points.length) return "";
    const w = 520, h = 150, padX = 34, padY = 16;
    const values = points.map((p) => p.log10_lr);
    const min = Math.min(0, ...values);
    const max = Math.max(0, ...values);
    const span = max - min || 1;
    const x = (i) => padX + (i * (w - 2 * padX)) / Math.max(1, points.length - 1);
    const y = (v) => h - padY - ((v - min) / span) * (h - 2 * padY);
    const line = points.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.log10_lr).toFixed(1)}`).join(" ");
    const area = `${line} L${x(points.length - 1).toFixed(1)},${h - padY} L${x(0).toFixed(1)},${h - padY} Z`;
    const zeroY = y(0).toFixed(1);
    let marker = "";
    let best = 0;
    points.forEach((p, i) => { if (Math.abs(p.theta - currentTheta) < Math.abs(points[best].theta - currentTheta)) best = i; });
    marker = `<circle cx="${x(best).toFixed(1)}" cy="${y(points[best].log10_lr).toFixed(1)}" r="4" fill="var(--accent)" stroke="var(--bg)" stroke-width="2"></circle>`;
    return `<svg class="spark" style="height:150px" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none" role="img" aria-label="LR en fonction de thêta">
      <line x1="${padX}" y1="${zeroY}" x2="${w - 8}" y2="${zeroY}" stroke-dasharray="3 3"></line>
      <path class="area" d="${area}"></path>
      <path class="line" d="${line}"></path>
      ${marker}
      <text x="4" y="${padY + 4}" font-size="9" fill="currentColor" opacity=".55">${max.toFixed(0)}</text>
      <text x="4" y="${h - padY}" font-size="9" fill="currentColor" opacity=".55">${min.toFixed(0)}</text>
      <text x="${padX}" y="${h - 3}" font-size="9" fill="currentColor" opacity=".55">θ = 0</text>
      <text x="${w - 46}" y="${h - 3}" font-size="9" fill="currentColor" opacity=".55">θ = 0,05</text>
    </svg>`;
  }

  /* ------------------------------------------------------------------ */
  /* Stockage local                                                      */
  /* ------------------------------------------------------------------ */
  function defaultStore() {
    return { v: 2, seeded: false, cleanup2: true, profiles: [], analyses: [] };
  }

  function purgeDemoStore() {
    const demoIds = new Set(state.store.profiles.filter((p) => p.demo).map((p) => p.id));
    if (demoIds.size) {
      state.store.profiles = state.store.profiles.filter((p) => !p.demo);
      state.store.analyses = state.store.analyses.filter(
        (a) => !demoIds.has(a.a.profileId) && !demoIds.has(a.b.profileId)
      );
    }
    state.store.cleanup2 = true;
    state.store.v = 2;
  }

  function loadStore() {
    try {
      const raw = localStorage.getItem(KEY);
      const parsed = raw ? JSON.parse(raw) : null;
      if (parsed && Array.isArray(parsed.profiles) && Array.isArray(parsed.analyses)) {
        state.store = parsed;
        if (!state.store.cleanup2) {
          purgeDemoStore();
          saveStore();
        }
      } else {
        state.store = defaultStore();
      }
    } catch {
      state.store = defaultStore();
    }
  }

  function saveStore() {
    try {
      localStorage.setItem(KEY, JSON.stringify(state.store));
    } catch (error) {
      toast("Stockage local saturé : exportez puis supprimez d'anciennes analyses.");
      console.error(error);
    }
  }

  function demoLoaded() {
    return state.store.profiles.some((p) => p.demo);
  }

  function loadDemoProfiles(silent) {
    if (!state.demo.length) return 0;
    let next = nextId(state.store.profiles);
    let added = 0;
    state.demo.forEach((item) => {
      if (state.store.profiles.some((p) => String(p.code).toLowerCase() === String(item.code).toLowerCase())) return;
      state.store.profiles.push({
        id: next,
        code: item.code,
        nom: item.nom,
        tissu: item.tissu,
        origine: item.origine,
        created: new Date(Date.now() - (state.demo.length - added) * 3600 * 1000).toISOString(),
        demo: true,
        genotypes: item.genotypes,
      });
      next += 1;
      added += 1;
    });
    state.store.seeded = true;
    if (added) saveStore();
    if (!silent) {
      toast(added ? `${added} profils de démonstration chargés.` : "Les profils de démonstration sont déjà présents.");
    }
    return added;
  }

  /* ------------------------------------------------------------------ */
  /* Navigation                                                          */
  /* ------------------------------------------------------------------ */
  function currentRoute() {
    const hash = (location.hash || "#/dashboard").replace(/^#\/?/, "");
    const parts = hash.split("/").filter(Boolean);
    if (!parts.length) return { name: "dashboard" };
    if (parts[0] === "profiles") {
      if (parts[1] === "new") return { name: "profile-new" };
      if (parts[1]) return { name: "profile", id: Number(parts[1]) };
      return { name: "profiles" };
    }
    if (parts[0] === "analyses") {
      if (parts[1] === "new") return { name: "analysis-new", a: parts[2] ? Number(parts[2]) : null };
      if (parts[1]) return { name: "analysis", id: Number(parts[1]) };
      return { name: "analyses" };
    }
    if (parts[0] === "data") return { name: "data" };
    if (parts[0] === "mali") return { name: "mali" };
    if (parts[0] === "lab") return { name: "lab" };
    return { name: "dashboard" };
  }

  function setActiveNav(name) {
    const map = {
      dashboard: "dashboard",
      profiles: "profiles", "profile-new": "profiles", profile: "profiles",
      analyses: "analyses", "analysis-new": "analyses", analysis: "analyses",
      data: "data", mali: "mali", lab: "lab",
    };
    document.querySelectorAll("[data-nav]").forEach((link) => {
      link.classList.toggle("active", link.dataset.nav === map[name]);
    });
  }

  function go(path) {
    if (location.hash === `#${path}`) render();
    else location.hash = path;
  }

  function render() {
    const r = currentRoute();
    setActiveNav(r.name);
    updateStatus(r);
    const renderers = {
      dashboard: renderDashboard,
      profiles: renderProfiles,
      "profile-new": renderProfileForm,
      profile: () => renderProfile(r.id),
      analyses: renderAnalyses,
      "analysis-new": () => renderAnalysisForm(r.a),
      analysis: () => renderAnalysis(r.id),
      data: renderData,
      mali: renderMali,
      lab: renderLab,
    };
    (renderers[r.name] || renderDashboard)();
    setStatus("Prêt");
  }

  function updateStatus(r) {
    const crumb = {
      dashboard: "Tableau de bord",
      profiles: "Profils",
      "profile-new": "Profils / Nouveau profil",
      profile: "Profils / Fiche",
      analyses: "Analyses",
      "analysis-new": "Analyses / Nouvelle comparaison",
      analysis: "Analyses / Rapport",
      data: "Données et paramètres",
      mali: "Réalités du Mali",
      lab: "Laboratoire de scénarios",
    }[r.name] || "Tableau de bord";

    if (r.name === "profile") {
      const profile = findProfile(r.id);
      crumbEl.textContent = profile ? `Profils / ${profile.code}` : "Profils / Introuvable";
    } else if (r.name === "analysis") {
      const analysis = findAnalysis(r.id);
      crumbEl.textContent = analysis ? `Analyses / #${analysis.id}` : "Analyses / Introuvable";
    } else {
      crumbEl.textContent = crumb;
    }

    statusCounts.textContent = `${state.store.profiles.length} profils · ${state.store.analyses.length} analyses`;
    if (statusMessage) statusMessage.textContent = isDesktop ? "Poste de travail local" : "Session locale";

    if (state.defaultPopulation && statusDataset) {
      const loci = Object.keys(state.frequencies.populations[state.defaultPopulation] || {}).length;
      statusDataset.textContent = `${shortPop(state.defaultPopulation)} · ${loci}/20 loci`;
      if (datasetName) datasetName.textContent = shortPop(state.defaultPopulation);
    }
  }

  function route() {
    render();
    view.scrollTop = 0;
  }

  /* ------------------------------------------------------------------ */
  /* Tableau de bord                                                     */
  /* ------------------------------------------------------------------ */
  function renderDashboard() {
    const profiles = state.store.profiles;
    const analyses = state.store.analyses;
    const recent = analyses.slice().sort((a, b) => b.created.localeCompare(a.created)).slice(0, 6);
    const last = recent[0];
    const demoA = profiles.find((p) => p.code === "DEMO-A1");
    const demoB = profiles.find((p) => p.code === "DEMO-B");
    const demoA2 = profiles.find((p) => p.code === "DEMO-A2");
    const demoChild = profiles.find((p) => p.code === "DEMO-ENFANT");
    const demoC = profiles.find((p) => p.code === "DEMO-C");
    const demoD = profiles.find((p) => p.code === "DEMO-D");
    const sorted = profiles.slice().sort((a, b) => a.code.localeCompare(b.code));
    const options = sorted.map((p) => `<option value="${p.id}">${esc(p.code)} — ${esc(p.nom)}</option>`).join("");
    const second = sorted[1] ? sorted[1].id : (sorted[0] ? sorted[0].id : "");
    const loci = Object.keys(state.frequencies.populations[state.defaultPopulation] || {}).length;
    const series = analyses.slice()
      .sort((a, b) => a.created.localeCompare(b.created))
      .slice(-14)
      .map((a) => a.result.log10_lr);
    const empty = profiles.length === 0;
    if (empty) {
      renderEmptyDashboard(loci);
      return;
    }

    const scenarios = [
      [demoA, demoA2, "Même personne — deux prélèvements"],
      [demoA, demoB, "Deux personnes différentes"],
      [demoA, demoChild, "Lien de parenté parent-enfant"],
      [demoA, demoC, "ADN dégradé (allèles manquants)"],
      [demoA, demoD, "Échantillon contaminé (mélange)"],
    ].filter(([a, b]) => a && b);

    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Vue d'ensemble</p>
          <h1>Tableau de bord</h1>
          <p class="lead">Comparaison de profils STR, rapport de vraisemblance, robustesse et contrôle
          qualité. Tous les calculs restent sur ce poste.</p>
        </div>
        <div class="actions">
          <a class="btn" href="#/profiles/new">Nouveau profil</a>
          <a class="btn btn-primary" href="#/analyses/new">Nouvelle analyse</a>
        </div>
      </div>

      <div class="context-strip">
        <span class="chip accent"><span class="led"></span>${esc(shortPop(state.defaultPopulation))}</span>
        <span class="chip">${loci}/20 loci utiles</span>
        <span class="chip">θ = 0,01 par défaut</span>
        <span class="chip">μ = 0,002</span>
        <span class="chip">${isDesktop ? "Poste de bureau" : "PWA hors ligne"}</span>
      </div>

      <section class="grid grid-4 mb-3">
        <div class="card stat"><span class="stat-icon">▤</span><span class="stat-label">Profils locaux</span><strong>${profiles.length}</strong><span class="stat-sub">${profiles.length ? `dont ${profiles.filter((p) => p.demo).length} synthétiques` : "base vierge"}</span></div>
        <div class="card stat"><span class="stat-icon">⌁</span><span class="stat-label">Analyses</span><strong>${analyses.length}</strong><span class="stat-sub">historique conservé</span></div>
        <div class="card stat"><span class="stat-icon">◎</span><span class="stat-label">Loci exploitables</span><strong>${loci}</strong><span class="stat-sub">sur 20 loci CODIS</span></div>
        <div class="card stat"><span class="stat-icon">✓</span><span class="stat-label">Dernier log₁₀ LR</span><strong>${last ? fmtLogLR(last.result.log10_lr) : "—"}</strong><span class="stat-sub">${last ? esc(VERDICT_SHORT[last.result.verdict] || "") : "aucune analyse"}</span></div>
      </section>

      <section class="dash-grid">
        <div class="card">
          <div class="flex spread mb-2">
            <h2>Dernières analyses</h2>
            <a class="small" href="#/analyses">Tout l'historique</a>
          </div>
          ${recent.length ? `
            <div class="table-wrap">
              <table>
                <thead><tr><th>Date</th><th>Profils</th><th>Verdict</th><th class="num">log₁₀ LR</th></tr></thead>
                <tbody>
                ${recent.map((a) => `
                  <tr>
                    <td class="nowrap small">${esc(fmtDate(a.created))}</td>
                    <td><a href="#/analyses/${a.id}">${esc(a.a.code)} ↔ ${esc(a.b.code)}</a></td>
                    <td>${verdictBadge(a.result.verdict, VERDICT_SHORT[a.result.verdict])}</td>
                    <td class="num mono">${fmtLogLR(a.result.log10_lr)}</td>
                  </tr>`).join("")}
                </tbody>
              </table>
            </div>
            <div class="mt-2">
              <div class="flex spread"><span class="tiny muted">Tendance des log₁₀ LR</span><span class="tiny muted">${series.length} dernière(s)</span></div>
              ${sparklineSvg(series)}
            </div>` : `<div class="empty"><strong>Aucune analyse</strong>
              Lancez une comparaison pour afficher le verdict et le rapport de vraisemblance.</div>`}
        </div>

        <div class="dash-side">
          <div class="card glow">
            <h2 class="mb-2">Comparaison rapide</h2>
            ${profiles.length >= 2 ? `
              <div class="field mb-2"><label for="quick-a">Profil A</label><select id="quick-a">${options}</select></div>
              <div class="field mb-2"><label for="quick-b">Profil B</label><select id="quick-b">${options.replace(`value="${second}"`, `value="${second}" selected`)}</select></div>
              <button class="btn btn-primary" id="quick-run" style="width:100%">Comparer les profils</button>
              <p class="tiny muted mt-2">Référence : ${esc(state.defaultPopulation)} · θ = 0,01.
              <a href="#/mali">Contexte Mali</a></p>
            ` : `<p class="small muted mt-0">Un second profil est nécessaire pour comparer.</p>
              <a class="btn" href="#/profiles/new" style="width:100%">Créer un profil</a>
              ${demoLoaded() ? "" : `<button class="btn btn-light mt-2" id="load-demo-3" style="width:100%">Charger la démonstration</button>`}`}
          </div>

          <div class="card">
            <div class="flex spread mb-2"><h2>Jeux d'essai</h2><a class="tiny" href="#/lab">Laboratoire →</a></div>
            ${scenarios.length ? `
              <div class="scenario-list">
                ${scenarios.map(([a, b, label]) => `
                  <button class="scenario-row" data-a="${a.id}" data-b="${b.id}">
                    <span>${esc(label)}</span><span class="arrow">→</span>
                  </button>`).join("")}
              </div>` : `<p class="small muted mt-0">Aucun profil de démonstration chargé. Les jeux d'essai
              s'ajoutent à la demande, sans toucher à vos propres profils.</p>
              <button class="btn btn-light mt-2" id="load-demo-3" style="width:100%">Charger la démonstration</button>`}
            <p class="tiny muted mt-2">Chaque jeu d'essai est calculé localement, puis conservé dans l'historique.</p>
          </div>
        </div>
      </section>
    `;

    document.querySelectorAll(".scenario-row").forEach((button) => {
      button.addEventListener("click", () => runAndOpen(Number(button.dataset.a), Number(button.dataset.b)));
    });
    const quickRun = document.getElementById("quick-run");
    if (quickRun) {
      quickRun.addEventListener("click", () => {
        const a = Number(document.getElementById("quick-a").value);
        const b = Number(document.getElementById("quick-b").value);
        if (a === b) return toast("Choisissez deux profils différents.");
        runAndOpen(a, b);
      });
    }
    const loadDemo = document.getElementById("load-demo-3");
    if (loadDemo) {
      loadDemo.addEventListener("click", () => {
        loadDemoProfiles();
        render();
      });
    }
  }

  function renderEmptyDashboard(loci) {
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Vue d'ensemble</p>
          <h1>Tableau de bord</h1>
          <p class="lead">Base vierge : 0 profil, 0 analyse. Saisissez vos propres profils
          synthétiques ou chargez la démonstration pour explorer l'outil. Tout reste sur ce poste.</p>
        </div>
        <div class="actions">
          <button class="btn" id="load-demo">Charger la démonstration</button>
          <a class="btn btn-primary" href="#/profiles/new">Créer mon premier profil</a>
        </div>
      </div>

      <div class="context-strip">
        <span class="chip accent"><span class="led"></span>${esc(shortPop(state.defaultPopulation))}</span>
        <span class="chip">${loci}/20 loci utiles</span>
        <span class="chip">θ = 0,01 par défaut</span>
        <span class="chip">μ = 0,002</span>
        <span class="chip">${isDesktop ? "Poste de bureau" : "PWA hors ligne"}</span>
      </div>

      <section class="grid grid-4 mb-3">
        <div class="card stat"><span class="stat-icon">▤</span><span class="stat-label">Profils locaux</span><strong>0</strong><span class="stat-sub">base vierge</span></div>
        <div class="card stat"><span class="stat-icon">⌁</span><span class="stat-label">Analyses</span><strong>0</strong><span class="stat-sub">aucun historique</span></div>
        <div class="card stat"><span class="stat-icon">◎</span><span class="stat-label">Loci exploitables</span><strong>${loci}</strong><span class="stat-sub">sur 20 loci CODIS</span></div>
        <div class="card stat"><span class="stat-icon">✓</span><span class="stat-label">Dernier log₁₀ LR</span><strong>—</strong><span class="stat-sub">aucune analyse</span></div>
      </section>

      <section class="dash-grid">
        <div class="card glow">
          <span class="tag">Démarrage</span>
          <h2 class="mt-2">Trois étapes, base à zéro</h2>
          <ol class="start-steps">
            <li><span class="step-num">1</span><div><strong>Saisir un profil</strong>
              <p>20 loci CODIS, format <span class="mono">13/15</span> ou <span class="mono">14</span>
              pour un homozygote. Un locus non lu reste <span class="mono">-</span>.</p></div></li>
            <li><span class="step-num">2</span><div><strong>Comparer deux profils</strong>
              <p>Le rapport de vraisemblance Balding–Nichols est calculé localement, θ = 0,01 par défaut.</p></div></li>
            <li><span class="step-num">3</span><div><strong>Lire la robustesse</strong>
              <p>Chaque rapport balaie θ de 0 à 0,05 et retire un locus à la fois (jackknife), puis
              génère une note d'analyse et une empreinte SHA-256.</p></div></li>
          </ol>
          <div class="actions mt-3">
            <a class="btn btn-primary" href="#/profiles/new">Créer un profil</a>
            <button class="btn" id="load-demo-2">Charger 6 profils de démonstration</button>
            <a class="btn btn-ghost" href="#/lab">Ouvrir le laboratoire</a>
          </div>
          <p class="tiny muted mt-2">Les profils de démonstration sont synthétiques et restent facultatifs :
          la base peut demeurer vide.</p>
        </div>

        <div class="dash-side">
          <div class="card">
            <h2 class="mb-2">Référence active</h2>
            <dl class="kv">
              <dt>Population</dt><dd>${esc(state.defaultPopulation)}</dd>
              <dt>Loci</dt><dd>${loci} / 20</dd>
              <dt>θ</dt><dd>0,01 (réglable 0–0,05)</dd>
              <dt>Mutation μ</dt><dd>0,002</dd>
            </dl>
            <p class="tiny muted mt-2">Les loci absents de la référence sont exclus du calcul, jamais
            imputés. <a href="#/mali">Réalités du Mali</a></p>
          </div>
          <div class="card">
            <h2 class="mb-2">Laboratoire</h2>
            <p class="small muted mt-0">Aucun profil requis : générez un scénario synthétique et faites
            varier θ en direct pour voir réagir le LR.</p>
            <a class="btn btn-primary" href="#/lab" style="width:100%">Ouvrir le laboratoire</a>
          </div>
        </div>
      </section>
    `;
    ["load-demo", "load-demo-2"].forEach((id) => {
      const button = document.getElementById(id);
      if (!button) return;
      button.addEventListener("click", () => {
        loadDemoProfiles();
        render();
      });
    });
  }

  /* ------------------------------------------------------------------ */
  /* Profils                                                             */
  /* ------------------------------------------------------------------ */
  function renderProfiles() {
    const profiles = state.store.profiles
      .slice()
      .sort((a, b) => b.created.localeCompare(a.created));
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Base locale</p>
          <h1>Profils STR</h1>
          <p class="lead">${profiles.length} profil(s) enregistré(s) sur cet appareil. Les profils de démonstration sont synthétiques.</p>
        </div>
        <div class="actions">
          <input id="profile-search" class="field search" type="search" placeholder="Rechercher un code ou un nom…" aria-label="Rechercher un profil">
          <a class="btn btn-primary" href="#/profiles/new">Nouveau profil</a>
        </div>
      </div>
      <div id="profiles-table"></div>
    `;
    const draw = (query = "") => {
      const q = query.trim().toLowerCase();
      const filtered = profiles.filter((p) => !q || p.code.toLowerCase().includes(q) || p.nom.toLowerCase().includes(q));
      const target = document.getElementById("profiles-table");
      if (!filtered.length) {
        target.innerHTML = `<div class="card empty"><strong>Aucun profil trouvé</strong>
          ${q ? "Essayez un autre terme de recherche." : "Créez un profil, ou chargez la démonstration depuis le tableau de bord."}</div>`;
        return;
      }
      target.innerHTML = `
        <div class="table-wrap">
          <table>
            <thead><tr><th>Code</th><th>Nom</th><th>Tissu</th><th>Qualité</th><th>Créé le</th><th></th></tr></thead>
            <tbody>
            ${filtered.map((p) => `
              <tr>
                <td class="mono nowrap">${esc(p.code)} ${p.demo ? '<span class="tag demo">démo</span>' : ""}</td>
                <td><a href="#/profiles/${p.id}">${esc(p.nom)}</a></td>
                <td>${esc(p.tissu || "—")}</td>
                <td>${qualityBadge(profileQuality(p))}</td>
                <td class="small nowrap">${esc(fmtDate(p.created))}</td>
                <td class="num nowrap">
                  <a class="btn btn-ghost btn-sm" href="#/analyses/new/${p.id}">Comparer</a>
                  <a class="btn btn-light btn-sm" href="#/profiles/${p.id}">Détail</a>
                </td>
              </tr>`).join("")}
            </tbody>
          </table>
        </div>`;
    };
    draw();
    document.getElementById("profile-search").addEventListener("input", (event) => draw(event.target.value));
  }

  function renderProfileForm() {
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Nouveau profil</p>
          <h1>Saisir 20 loci CODIS</h1>
          <p class="lead">Format libre : <span class="mono">13/15</span>, homozygote <span class="mono">14</span>,
          allèle manquant <span class="mono">13/-</span>, locus non lu <span class="mono">-</span>. Les microvariants
          (<span class="mono">9.3</span>) sont acceptés.</p>
        </div>
        <a class="btn btn-ghost" href="#/profiles">Annuler</a>
      </div>
      <form id="profile-form" class="card form-card">
        <div class="form-grid mb-3">
          <div class="field"><label for="p-code">Code anonyme *</label><input id="p-code" name="code" required maxlength="40" placeholder="LAB-2026-001"></div>
          <div class="field"><label for="p-nom">Nom du profil *</label><input id="p-nom" name="nom" required maxlength="120" placeholder="Sujet E — référence"></div>
          <div class="field"><label for="p-tissu">Type de tissu</label>
            <select id="p-tissu" name="tissu"><option value="joue">Joue</option><option value="sang">Sang</option><option value="trace">Trace</option><option value="autre">Autre</option></select>
          </div>
          <div class="field"><label for="p-origine">Origine</label>
            <select id="p-origine" name="origine"><option value="synthetique">Synthétique</option><option value="controle">Contrôle qualité</option></select>
          </div>
          <div class="field"><label for="p-pop">Population de tirage</label>
            <select id="p-pop">${Object.keys(state.frequencies.populations).map((name) => `<option ${name === state.defaultPopulation ? "selected" : ""}>${esc(name)}</option>`).join("")}</select>
          </div>
          <div class="field"><label>Qualité de lecture</label><div class="progress mt-1"><span id="quality-bar" style="width:0%"></span></div><span class="hint" id="quality-text">0 % (0/20 loci renseignés)</span></div>
        </div>
        <div class="flex spread mb-2">
          <h2>Génotypes</h2>
          <div class="actions">
            <button type="button" class="btn btn-light btn-sm" id="fill-random">Tirer un profil synthétique</button>
            <button type="button" class="btn btn-ghost btn-sm" id="clear-loci">Tout vider</button>
          </div>
        </div>
        <div class="loci-grid">
          ${CD.NAMES.map((loc) => `<div class="locus-input"><label for="loc-${loc}">${loc}</label><input id="loc-${loc}" data-locus="${loc}" inputmode="decimal" placeholder="13/15" autocomplete="off"></div>`).join("")}
        </div>
        <p class="tiny muted mt-2">Avec la référence Mali, D1S1656, D10S1248 et D22S1045 restent sans donnée :
        ils sont exclus du calcul, jamais imputés.</p>
        <div class="actions mt-3">
          <button class="btn btn-primary btn-lg" type="submit">Enregistrer le profil</button>
          <a class="btn btn-ghost btn-lg" href="#/profiles">Annuler</a>
        </div>
      </form>
    `;

    const inputs = Array.from(document.querySelectorAll("[data-locus]"));
    const qualityBar = document.getElementById("quality-bar");
    const qualityText = document.getElementById("quality-text");
    const refreshQuality = () => {
      const genotypes = {};
      inputs.forEach((input) => { genotypes[input.dataset.locus] = input.value; });
      const q = CD.quality(genotypes);
      const count = CD.NAMES.filter((loc) => CD.parse(genotypes[loc]) !== null).length;
      qualityBar.style.width = `${q}%`;
      qualityText.textContent = `${String(q).replace(".", ",")} % (${count}/20 loci renseignés)`;
    };
    inputs.forEach((input) => input.addEventListener("input", refreshQuality));

    document.getElementById("fill-random").addEventListener("click", () => {
      const name = document.getElementById("p-pop").value;
      const freqs = CD.prepareFreqs(state.frequencies.populations[name]);
      const profile = CD.randomProfile(freqs);
      inputs.forEach((input) => { input.value = profile[input.dataset.locus] || "-"; });
      refreshQuality();
    });
    document.getElementById("clear-loci").addEventListener("click", () => {
      inputs.forEach((input) => { input.value = ""; });
      refreshQuality();
    });

    document.getElementById("profile-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const code = document.getElementById("p-code").value.trim();
      const nom = document.getElementById("p-nom").value.trim();
      const genotypes = {};
      inputs.forEach((input) => { genotypes[input.dataset.locus] = input.value.trim() || "-"; });
      const readable = CD.NAMES.some((loc) => CD.parse(genotypes[loc]) !== null);
      if (!code || !nom) return toast("Le code anonyme et le nom sont obligatoires.");
      if (!readable) return toast("Renseignez au moins un locus lisible.");
      if (state.store.profiles.some((p) => p.code.toLowerCase() === code.toLowerCase())) {
        return toast("Ce code anonyme existe déjà.");
      }
      const profile = {
        id: nextId(state.store.profiles),
        code, nom,
        tissu: document.getElementById("p-tissu").value,
        origine: document.getElementById("p-origine").value,
        created: new Date().toISOString(),
        genotypes,
      };
      state.store.profiles.push(profile);
      saveStore();
      toast(`Profil « ${nom} » enregistré.`);
      go(`/profiles/${profile.id}`);
    });

    if (window.matchMedia("(min-width: 820px)").matches) document.getElementById("p-code").focus();
  }

  function renderProfile(id) {
    const profile = findProfile(id);
    if (!profile) return notFound("Profil introuvable.");
    const quality = profileQuality(profile);
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Profil #${profile.id} ${profile.demo ? "· démonstration" : ""}</p>
          <h1>${esc(profile.nom)}</h1>
          <div class="pill-row mt-2">
            <span class="badge badge-success mono">${esc(profile.code)}</span>
            <span class="badge">${esc(profile.tissu || "—")}</span>
            <span class="badge">${esc(profile.origine || "—")}</span>
            ${qualityBadge(quality)}
          </div>
        </div>
        <div class="actions">
          <a class="btn btn-primary" href="#/analyses/new/${profile.id}">Comparer ce profil</a>
          <button class="btn btn-danger" id="delete-profile">Supprimer</button>
          <a class="btn btn-ghost" href="#/profiles">Retour</a>
        </div>
      </div>
      <div class="grid grid-2">
        <div class="card">
          <h2 class="mb-2">Qualité de lecture</h2>
          <div class="progress"><span style="width:${quality}%"></span></div>
          <p class="small muted">${String(quality).replace(".", ",")} % des 20 loci contiennent au moins un allèle lisible.</p>
          <dl class="kv mt-3">
            <dt>Créé le</dt><dd>${esc(fmtDate(profile.created))}</dd>
            <dt>Loci renseignés</dt><dd>${CD.NAMES.filter((loc) => CD.parse(profile.genotypes[loc]) !== null).length} / 20</dd>
            <dt>Tissu</dt><dd>${esc(profile.tissu || "—")}</dd>
            <dt>Origine</dt><dd>${esc(profile.origine || "—")}</dd>
          </dl>
        </div>
        <div class="card">
          <h2 class="mb-2">Profil allélique</h2>
          <div class="table-wrap">
            <table class="table-locus">
              <thead><tr><th>Locus</th><th>Génotype</th><th>Lecture</th></tr></thead>
              <tbody>
                ${CD.NAMES.map((loc) => {
                  const parsed = CD.parse(profile.genotypes[loc]);
                  return `<tr><td>${loc}</td><td class="mono">${esc(profile.genotypes[loc] || "—")}</td>
                    <td>${parsed === null ? '<span class="badge badge-secondary">non lu</span>' : parsed.part ? '<span class="badge badge-warning">partiel</span>' : '<span class="badge badge-success">complet</span>'}</td></tr>`;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
    document.getElementById("delete-profile").addEventListener("click", () => {
      const used = state.store.analyses.some((a) => a.a.profileId === profile.id || a.b.profileId === profile.id);
      if (used) return toast("Suppression impossible : ce profil est utilisé par une analyse.");
      if (!confirm(`Supprimer définitivement « ${profile.nom} » ?`)) return;
      state.store.profiles = state.store.profiles.filter((p) => p.id !== profile.id);
      saveStore();
      toast("Profil supprimé.");
      go("/profiles");
    });
  }

  /* ------------------------------------------------------------------ */
  /* Analyses                                                            */
  /* ------------------------------------------------------------------ */
  function renderAnalyses() {
    const analyses = state.store.analyses.slice().sort((a, b) => b.created.localeCompare(a.created));
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Historique local</p>
          <h1>Analyses</h1>
          <p class="lead">${analyses.length} analyse(s) conservée(s) sur cet appareil.</p>
        </div>
        <a class="btn btn-primary" href="#/analyses/new">Nouvelle analyse</a>
      </div>
      ${analyses.length ? `
        <div class="table-wrap">
          <table>
            <thead><tr><th>#</th><th>Date</th><th>Profil A</th><th>Profil B</th><th>Verdict</th><th class="num">log₁₀ LR</th><th class="num">Loci</th><th></th></tr></thead>
            <tbody>
              ${analyses.map((a) => `
                <tr>
                  <td class="mono">${a.id}</td>
                  <td class="small nowrap">${esc(fmtDate(a.created))}</td>
                  <td>${esc(a.a.code)}</td>
                  <td>${esc(a.b.code)}</td>
                  <td>${verdictBadge(a.result.verdict, VERDICT_SHORT[a.result.verdict])}</td>
                  <td class="num mono">${fmtLogLR(a.result.log10_lr)}</td>
                  <td class="num">${a.result.n}</td>
                  <td class="num"><a class="btn btn-light btn-sm" href="#/analyses/${a.id}">Ouvrir</a></td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>` : `<div class="card empty"><strong>Aucune analyse</strong>Lancez votre première comparaison de profils.</div>`}
    `;
  }

  function renderAnalysisForm(preselectA) {
    if (state.store.profiles.length < 2) {
      view.innerHTML = `
        <div class="page-head">
          <div>
            <p class="eyebrow">Comparaison</p>
            <h1>Nouvelle analyse</h1>
            <p class="lead">Une comparaison exige deux profils enregistrés.</p>
          </div>
          <a class="btn btn-ghost" href="#/analyses">Retour</a>
        </div>
        <div class="card empty"><strong>Deux profils sont nécessaires</strong>
          Créez au moins deux profils, ou chargez la démonstration pour essayer immédiatement.
          <div class="actions mt-2" style="justify-content:center">
            <a class="btn btn-primary" href="#/profiles/new">Créer un profil</a>
            <button class="btn" id="load-demo-analysis">Charger la démonstration</button>
          </div>
        </div>`;
      document.getElementById("load-demo-analysis").addEventListener("click", () => {
        loadDemoProfiles();
        render();
      });
      return;
    }
    const options = state.store.profiles
      .slice()
      .sort((a, b) => a.code.localeCompare(b.code))
      .map((p) => `<option value="${p.id}" ${Number(preselectA) === p.id ? "selected" : ""}>${esc(p.code)} — ${esc(p.nom)}</option>`)
      .join("");
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Comparaison</p>
          <h1>Nouvelle analyse</h1>
          <p class="lead">Le calcul est effectué localement, sans envoi de données.</p>
        </div>
        <a class="btn btn-ghost" href="#/analyses">Annuler</a>
      </div>
      <form id="analysis-form" class="card form-card">
        <div class="form-grid">
          <div class="field"><label for="a-profile">Profil A</label><select id="a-profile">${options}</select></div>
          <div class="field"><label for="b-profile">Profil B</label><select id="b-profile">${options}</select></div>
          <div class="field"><label for="a-population">Population de référence</label>
            <select id="a-population">${Object.keys(state.frequencies.populations).map((name) => `<option ${name === state.defaultPopulation ? "selected" : ""}>${esc(name)}</option>`).join("")}</select>
            <span class="hint">Les fréquences conditionnent le rapport de vraisemblance.</span>
          </div>
          <div class="field"><label for="a-theta">Correction de sous-structure (θ)</label>
            <select id="a-theta">
              <option value="0.01" selected>0,01 — valeur par défaut</option>
              <option value="0.02">0,02 — population endogame</option>
              <option value="0.03">0,03 — forte endogamie</option>
            </select>
            <span class="hint">Au Mali, la sous-structure peut justifier 0,02 ou 0,03 (voir « Réalités du Mali »).</span>
          </div>
        </div>
        <div class="notice mt-3">Une divergence n'est pas une preuve d'exclusion absolue : mutation, erreur technique
        ou dégradation peuvent l'expliquer. Le verdict et le LR sont toujours présentés avec leurs limites.</div>
        <div class="actions mt-3">
          <button class="btn btn-primary btn-lg" type="submit">Lancer l'analyse</button>
          <a class="btn btn-ghost btn-lg" href="#/analyses">Annuler</a>
        </div>
      </form>
    `;
    const selects = [document.getElementById("a-profile"), document.getElementById("b-profile")];
    if (selects[0].options.length > 1 && selects[0].value === selects[1].value) selects[1].selectedIndex = 1;
    document.getElementById("analysis-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const a = Number(selects[0].value);
      const b = Number(selects[1].value);
      if (a === b) return toast("Choisissez deux profils différents.");
      runAndOpen(a, b, document.getElementById("a-population").value, document.getElementById("a-theta").value);
    });
  }

  function runAndOpen(aId, bId, population, theta) {
    const a = findProfile(aId);
    const b = findProfile(bId);
    if (!a || !b) return toast("Profil introuvable.");
    if (a.id === b.id) return toast("Choisissez deux profils différents.");
    const pop = population || state.defaultPopulation;
    const th = Number(theta) || 0.01;
    const freqs = CD.prepareFreqs(state.frequencies.populations[pop]);
    const baseline = state.frequencies.baselines[pop];
    const result = CD.compare(profileVector(a), profileVector(b), freqs, baseline, th);
    const ia = CD.predict(result, state.model);
    const analysis = {
      id: nextId(state.store.analyses),
      created: new Date().toISOString(),
      population: pop,
      theta: th,
      a: { profileId: a.id, code: a.code, nom: a.nom, genotypes: { ...a.genotypes } },
      b: { profileId: b.id, code: b.code, nom: b.nom, genotypes: { ...b.genotypes } },
      result,
      ia,
      anomalies: CD.anomalies(result),
    };
    state.store.analyses.push(analysis);
    saveStore();
    go(`/analyses/${analysis.id}`);
  }

  function buildNote(analysis) {
    const r = analysis.result;
    const meta = (state.frequencies.meta && state.frequencies.meta.populations[analysis.population]) || {};
    const loci = Object.keys(state.frequencies.populations[analysis.population] || {}).length;
    const lines = [
      "NOTE D'ANALYSE — CELL-ID AI",
      `Analyse #${analysis.id} · ${fmtDate(analysis.created)}`,
      "",
      `Profils : ${analysis.a.code} (${analysis.a.nom}) ↔ ${analysis.b.code} (${analysis.b.nom})`,
      `Population : ${analysis.population}`,
      `Correction de sous-structure : θ = ${thetaText(analysis.theta)}`,
      "",
      `Verdict : ${CD.VERDICT_FR[r.verdict]}`,
      `log10 LR = ${fmtLogLR(r.log10_lr)}  |  LR ≈ ${lrRatio(r.log10_lr)}  |  probabilité a posteriori = ${pct(r.posterior_pct)}`,
      `Loci comparés : ${r.n}/${loci}  |  concordants : ${r.rows.filter((x) => x.status === "match").length}` +
        `  |  partiels : ${r.partial}  |  divergents : ${r.mismatch}  |  mixtes : ${r.mixture}`,
      `Allèles manquants : ${(r.dropout_rate * 100).toFixed(1).replace(".", ",")} %  |  IBS moyen : ${r.mean_ibs == null ? "—" : r.mean_ibs.toFixed(3).replace(".", ",")}`,
      "",
    ];
    if (/^Mali/.test(analysis.population)) {
      lines.push(
        "Référence : Burkina Faso 2024 (396 individus), substitut documenté au Mali.",
        "Loci sans donnée exclus du calcul : D1S1656, D10S1248, D22S1045.",
        ""
      );
    }
    if (meta.source) lines.push(`Source des fréquences : ${meta.source}`, "");
    lines.push(
      "Limites : le LR n'est pas une probabilité de culpabilité ; il ne remplace ni un laboratoire",
      "accrédité, ni une expertise contradictoire. Pas de déconvolution de mélanges, pas de stabilité",
      "analytique, pas de modélisation du stutter.",
      "",
      "Document généré automatiquement par CELL-ID AI. Application pédagogique, profils synthétiques.",
      "Ne constitue pas une expertise judiciaire."
    );
    return lines.join("\n");
  }

  function renderAnalysis(id) {
    const analysis = findAnalysis(id);
    if (!analysis) return notFound("Analyse introuvable.");
    const r = analysis.result;
    const theta = Number(analysis.theta) || 0.01;
    const popFreqs = state.frequencies.populations[analysis.population] || {};
    const lociAvailable = Object.keys(popFreqs).length || 20;
    const maliRef = /^Mali/.test(analysis.population);
    const color = CD.VERDICT_COLORS[r.verdict] || "secondary";
    const ia = analysis.ia;
    const risky = ["kinship", "mixed"].includes(r.verdict);
    const vectorA = profileVector(analysis.a);
    const vectorB = profileVector(analysis.b);
    const freqs = CD.prepareFreqs(popFreqs);
    const baseline = state.frequencies.baselines[analysis.population];
    const note = buildNote(analysis);

    const sweep = CD.sweepTheta(vectorA, vectorB, freqs, baseline, [0, 0.01, 0.02, 0.03, 0.05]);
    const maxSweep = Math.max(0.001, ...sweep.map((s) => Math.abs(s.log10_lr)));
    const sweepRows = sweep.map((s) => {
      const value = s.log10_lr;
      const width = Math.min(100, (Math.abs(value) / maxSweep) * 100);
      return `<div class="robust-row ${value < 0 ? "negative" : ""}">
        <span class="mono">${thetaText(s.theta)}</span>
        <div class="robust-bar"><span style="width:${width.toFixed(1)}%"></span></div>
        <span class="num mono">${fmtLogLR(value)}</span>
        ${verdictBadge(s.verdict, VERDICT_SHORT[s.verdict])}
      </div>`;
    }).join("");

    const loo = CD.leaveOneOut(vectorA, vectorB, freqs, baseline, theta)
      .map((item) => ({ ...item, delta: item.log10_lr - r.log10_lr }))
      .sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta))
      .slice(0, 5);
    const maxDelta = Math.max(0.001, ...loo.map((l) => Math.abs(l.delta)));
    const looRows = loo.map((l) => {
      const width = Math.min(100, (Math.abs(l.delta) / maxDelta) * 100);
      return `<div class="robust-row ${l.delta < 0 ? "negative" : ""}">
        <span class="mono">${l.locus}</span>
        <div class="robust-bar"><span style="width:${width.toFixed(1)}%"></span></div>
        <span class="num mono">${fmtLogLR(l.delta)}</span>
        ${verdictBadge(l.verdict, VERDICT_SHORT[l.verdict])}
      </div>`;
    }).join("");

    const maxContrib = Math.max(0.001, ...r.rows.map((row) => Math.abs(row.log10_lr)));

    view.innerHTML = `
      <div class="page-head no-print">
        <div>
          <p class="eyebrow">Analyse #${analysis.id} · ${esc(fmtDate(analysis.created))}</p>
          <h1>${esc(analysis.a.code)} ↔ ${esc(analysis.b.code)}</h1>
          <p class="lead">${esc(analysis.a.nom)} · ${esc(analysis.b.nom)} · ${esc(analysis.population)}</p>
        </div>
        <div class="actions">
          <button class="btn btn-primary" id="print-report">Rapport PDF</button>
          <a class="btn btn-light" href="#/analyses/new">Nouvelle analyse</a>
          <button class="btn btn-danger" id="delete-analysis">Supprimer</button>
        </div>
      </div>

      <section class="verdict verdict-${color} mb-3">
        <p class="eyebrow">Verdict</p>
        <h1>${esc(CD.VERDICT_FR[r.verdict])}</h1>
        <div class="verdict-meta">
          <div class="metric"><strong>${fmtLogLR(r.log10_lr)}</strong><span>log₁₀ LR</span></div>
          <div class="metric"><strong>${esc(lrRatio(r.log10_lr))}</strong><span>rapport de vraisemblance</span></div>
          <div class="metric"><strong>${pct(r.posterior_pct)}</strong><span>probabilité a posteriori</span></div>
          <div class="metric"><strong>${r.n}/20</strong><span>loci comparés</span></div>
        </div>
      </section>

      ${maliRef ? `<div class="notice mb-3"><strong>Référence Mali / Afrique de l'Ouest.</strong>
        Table de population : Burkina Faso 2024 (396 individus) — substitut au Mali, faute de table
        publiée. ${lociAvailable}/20 loci disponibles : D1S1656, D10S1248 et D22S1045 sont exclus du
        calcul, jamais imputés. Voir <a href="#/mali">Réalités du Mali</a>.</div>` : ""}
      ${risky ? `<div class="notice warn mb-3"><strong>LR non applicable au verdict affiché.</strong>
        Un lien de parenté ou un mélange ne se résume pas à un rapport de vraisemblance d'identité.
        Le chiffre est conservé à titre indicatif.</div>` : ""}
      ${r.verdict === "one_divergence" ? `<div class="notice warn mb-3"><strong>Une divergence unique.</strong>
        Une mutation (μ = 0,002) ou une erreur technique peut expliquer ce résultat. Le LR élevé plaide pour
        une origine commune, mais une confirmation est recommandée.</div>` : ""}
      ${r.verdict === "exclusion" ? `<div class="notice danger mb-3"><strong>Profils non concordants.</strong>
        Deux divergences ou plus affaiblissent fortement l'hypothèse d'une origine commune. Vérifiez toutefois
        la qualité des profils et l'absence d'inversion d'échantillons.</div>` : ""}

      <section class="grid grid-3 mb-3">
        <div class="card">
          <h2 class="mb-2">Synthèse</h2>
          <dl class="kv">
            <dt>Loci comparés</dt><dd>${r.n} / ${lociAvailable}</dd>
            <dt>Concordants</dt><dd>${r.rows.filter((x) => x.status === "match").length}</dd>
            <dt>Compatibles</dt><dd>${r.partial}</dd>
            <dt>Divergents</dt><dd>${r.mismatch}</dd>
            <dt>Mixtes</dt><dd>${r.mixture}</dd>
            <dt>Sans donnée</dt><dd>${r.nodata}</dd>
            <dt>Allèles manquants</dt><dd>${(r.dropout_rate * 100).toFixed(1).replace(".", ",")} %</dd>
            <dt>IBS moyen</dt><dd>${r.mean_ibs == null ? "—" : `${r.mean_ibs.toFixed(3).replace(".", ",")} (z = ${r.z.toFixed(2).replace(".", ",")})`}</dd>
          </dl>
        </div>
        <div class="card">
          <h2 class="mb-1">Module IA expérimental</h2>
          <p class="small muted mt-0">Forêt aléatoire (400 arbres), test externe Norvège : 90,1 %.</p>
          ${ia ? `<div class="ia-card mt-2">
            <div><div class="ia-score">${esc(ia.label)}</div><div class="small muted">classe prédite</div></div>
            <div style="min-width:130px"><div class="flex spread small"><span>Confiance</span><strong>${pct(ia.confidence)}</strong></div>
            <div class="progress mt-1"><span style="width:${ia.confidence}%"></span></div></div>
          </div>` : `<p class="small muted">Modèle non chargé.</p>`}
          <div class="notice mt-2 small">Indicateur d'incertitude, <strong>pas un décisionnaire</strong>. Sur fréquences
          réelles, l'IA n'apporte pas de gain significatif par rapport aux règles.${maliRef ? " Modèle entraîné sur données européennes : sa sortie est encore plus indicative sur la référence ouest-africaine." : ""}</div>
        </div>
        <div class="card">
          <h2 class="mb-2">Anomalies</h2>
          ${analysis.anomalies.length ? analysis.anomalies.map((a) => `
            <div class="anomaly ${esc(a.gravite)}"><span class="dot"></span><div>${esc(a.message)}</div></div>`).join("")
            : `<p class="small muted">Aucune anomalie détectée.</p>`}
          <h3 class="mt-3 mb-1">Limites</h3>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li>Pas de déconvolution des mélanges ni de stutter.</li>
            <li>Fréquences de population, pas de sous-population individuelle.</li>
            <li>Pas de seuils analytiques de laboratoire.</li>
          </ul>
        </div>
      </section>

      <section class="report-grid mb-3">
        <div class="card">
          <h2 class="mb-1">Robustesse du résultat</h2>
          <p class="small muted mt-0">Le LR dépend du choix de θ et de chaque locus. Un verdict qui change
          avec ces paramètres doit être présenté avec prudence.</p>
          <div class="flex spread mt-2"><span class="tiny muted">Sensibilité à θ</span><span class="tiny muted">log₁₀ LR</span></div>
          ${sweepRows}
          <div class="divider"></div>
          <div class="flex spread"><span class="tiny muted">Retirer un locus (jackknife) — 5 plus influents</span><span class="tiny muted">Δ log₁₀ LR</span></div>
          ${looRows}
          <p class="tiny muted mt-2">Un Δ proche de zéro indique un résultat réparti sur l'ensemble des loci,
          donc plus stable. Un Δ important signale une dépendance à un locus unique.</p>
        </div>

        <div class="card">
          <div class="flex spread mb-2">
            <h2>Note d'analyse</h2>
            <div class="actions">
              <button class="btn btn-light btn-sm" id="copy-note">Copier</button>
              <button class="btn btn-ghost btn-sm" id="download-note">Télécharger</button>
              <button class="btn btn-ghost btn-sm" id="print-note">Imprimer</button>
            </div>
          </div>
          <pre class="note-box" id="analysis-note">${esc(note)}</pre>
          <div class="flex spread mt-2">
            <span class="tiny muted">Empreinte SHA-256 du dossier</span>
            <span class="seal" id="analysis-seal">calcul local…</span>
          </div>
          <p class="tiny muted mt-2">Texte prêt à coller dans un mémoire ou un rapport de stage.
          Il reprend le verdict, les paramètres et les limites. L'empreinte rend le dossier
          vérifiable : toute modification des données produit une autre empreinte.</p>
        </div>
      </section>

      <div class="card">
        <div class="flex spread mb-2">
          <h2>Détail par locus</h2>
          <span class="small muted">Contribution au log₁₀ LR</span>
        </div>
        <div class="table-wrap">
          <table class="table-locus">
            <thead><tr><th>Locus</th><th>Profil A</th><th>Profil B</th><th>Statut</th><th class="num">log₁₀ LR</th></tr></thead>
            <tbody>
              ${r.rows.map((row) => {
                const width = Math.min(100, (Math.abs(row.log10_lr) / maxContrib) * 100);
                const tint = row.log10_lr > 0 ? "var(--accent)" : row.log10_lr < 0 ? "var(--danger)" : "var(--muted)";
                return `<tr>
                  <td>${row.locus}</td>
                  <td class="mono">${esc(row.A)}</td>
                  <td class="mono">${esc(row.B)}</td>
                  <td>${statusBadge(row.status)}</td>
                  <td class="num mono" style="color:${tint}">${fmtLogLR(row.log10_lr)}
                    <div class="contrib"><span style="width:${width.toFixed(1)}%;background:${tint}"></span></div>
                  </td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
        <p class="tiny muted mt-2">Rapport de vraisemblance Balding–Nichols (θ = ${thetaText(theta)}), mutation μ = 0,002,
        fréquence plancher 0,002. Le LR global n'est pas une probabilité de culpabilité.</p>
      </div>

      <div class="card mt-3 no-print">
        <div class="flex spread">
          <div><h2>Conserver une trace</h2><p class="small muted mt-1">Le bouton « Rapport PDF » ouvre l'impression
          du navigateur : choisissez « Enregistrer au format PDF ».</p></div>
          <button class="btn btn-primary" id="print-report-2">Imprimer / PDF</button>
        </div>
      </div>
    `;
    document.getElementById("print-report").addEventListener("click", printReport);
    document.getElementById("print-report-2").addEventListener("click", printReport);
    document.getElementById("print-note").addEventListener("click", printReport);
    const noteEl = document.getElementById("analysis-note");
    document.getElementById("copy-note").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(noteEl.textContent);
        toast("Note copiée dans le presse-papiers.");
      } catch {
        toast("Copie impossible : sélectionnez le texte manuellement.");
      }
    });
    document.getElementById("download-note").addEventListener("click", () => {
      const blob = new Blob([noteEl.textContent], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `cellid-analyse-${analysis.id}.txt`;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      toast("Note téléchargée.");
    });
    sha256Hex(sealPayload(analysis)).then((hash) => {
      const seal = document.getElementById("analysis-seal");
      if (!seal) return;
      if (!hash) {
        seal.textContent = "indisponible hors contexte sécurisé";
        return;
      }
      seal.textContent = hash.slice(0, 32).replace(/(.{8})/g, "$1 ").trim();
      seal.title = hash;
      if (noteEl) noteEl.textContent = `${note}\n\nEmpreinte SHA-256 : ${hash}`;
    }).catch(() => {
      const seal = document.getElementById("analysis-seal");
      if (seal) seal.textContent = "empreinte indisponible";
    });
    document.getElementById("delete-analysis").addEventListener("click", () => {
      if (!confirm(`Supprimer l'analyse #${analysis.id} ?`)) return;
      state.store.analyses = state.store.analyses.filter((a) => a.id !== analysis.id);
      saveStore();
      toast("Analyse supprimée.");
      go("/analyses");
    });
  }

  function notFound(message) {
    view.innerHTML = `<div class="card empty"><strong>${esc(message)}</strong>
      <a class="btn btn-primary mt-2" href="#/dashboard">Retour au tableau de bord</a></div>`;
  }

  /* ------------------------------------------------------------------ */
  /* Laboratoire de scénarios                                            */
  /* ------------------------------------------------------------------ */
  function labPair() {
    const lab = state.lab;
    const freqs = CD.prepareFreqs(state.frequencies.populations[lab.population]);
    const A = CD.randomProfile(freqs);
    let B;
    if (lab.scenario === "same") {
      B = { ...A };
    } else if (lab.scenario === "degraded") {
      B = {};
      CD.NAMES.forEach((loc) => {
        B[loc] = freqs[loc] && Math.random() > 0.28 ? A[loc] : "-";
      });
    } else if (lab.scenario === "parent") {
      B = {};
      CD.NAMES.forEach((loc) => {
        if (!freqs[loc]) { B[loc] = "-"; return; }
        const parsed = CD.parse(A[loc]);
        const fromA = parsed && parsed.set.length ? parsed.set[Math.floor(Math.random() * parsed.set.length)] : pickAllele(freqs[loc]);
        B[loc] = `${fromA}/${pickAllele(freqs[loc])}`;
      });
    } else if (lab.scenario === "different") {
      B = CD.randomProfile(freqs);
    } else {
      const C = CD.randomProfile(freqs);
      B = {};
      CD.NAMES.forEach((loc) => {
        if (!freqs[loc]) { B[loc] = "-"; return; }
        if (Math.random() < 0.4) {
          const base = CD.parse(A[loc]);
          const other = CD.parse(C[loc]);
          const alleles = base ? base.set.slice() : [];
          if (other) other.set.forEach((x) => { if (!alleles.includes(x)) alleles.push(x); });
          let guard = 0;
          while (alleles.length < 3 && guard < 20) {
            const extra = Number(pickAllele(freqs[loc]));
            if (!alleles.includes(extra)) alleles.push(extra);
            guard += 1;
          }
          B[loc] = alleles.slice(0, 3).join("/");
        } else {
          B[loc] = A[loc];
        }
      });
    }
    lab.a = A;
    lab.b = B;
    lab.created = new Date().toISOString();
  }

  function labContext() {
    const lab = state.lab;
    const freqs = CD.prepareFreqs(state.frequencies.populations[lab.population]);
    const baseline = state.frequencies.baselines[lab.population];
    const A = CD.NAMES.map((loc) => lab.a[loc] || "-");
    const B = CD.NAMES.map((loc) => lab.b[loc] || "-");
    return { freqs, baseline, A, B, theta: Number(lab.theta) || 0.01 };
  }

  function renderLab() {
    if (!state.lab) {
      state.lab = {
        scenario: "same",
        population: state.defaultPopulation,
        theta: 0.01,
        a: null,
        b: null,
      };
      labPair();
    }
    const lab = state.lab;
    const ctx = labContext();
    const result = CD.compare(ctx.A, ctx.B, ctx.freqs, ctx.baseline, ctx.theta);
    const meta = (state.frequencies.meta && state.frequencies.meta.populations[lab.population]) || {};
    const loci = Object.keys(state.frequencies.populations[lab.population] || {}).length;

    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Bac à sable</p>
          <h1>Laboratoire de scénarios</h1>
          <p class="lead">Générez des profils synthétiques, faites varier θ en direct et observez la
          réaction du rapport de vraisemblance. Aucun profil n'est enregistré.</p>
        </div>
        <div class="actions">
          <a class="btn" href="#/analyses/new">Analyse avec mes profils</a>
        </div>
      </div>

      <div class="lab-grid">
        <div class="stack">
          <div class="card">
            <h2 class="mb-2">Scénario</h2>
            <div class="preset-row">
              ${LAB_SCENARIOS.map((s) => `<button class="btn ${s.id === lab.scenario ? "btn-primary" : "btn-light"}" data-scenario="${s.id}" title="${esc(s.hint)}">${esc(s.label)}</button>`).join("")}
            </div>
            <p class="tiny muted mt-2">${esc((LAB_SCENARIOS.find((s) => s.id === lab.scenario) || {}).hint || "")}</p>

            <div class="field mt-3"><label for="lab-population">Population de référence</label>
              <select id="lab-population">${Object.keys(state.frequencies.populations).map((name) => `<option ${name === lab.population ? "selected" : ""}>${esc(name)}</option>`).join("")}</select>
            </div>

            <div class="field mt-3">
              <label for="lab-theta">Correction de sous-structure (θ) — <span class="lab-value" id="lab-theta-value">${thetaText(lab.theta)}</span></label>
              <input id="lab-theta" type="range" min="0" max="0.05" step="0.005" value="${lab.theta}">
              <div class="theta-scale"><span>0</span><span>0,01</span><span>0,02</span><span>0,03</span><span>0,05</span></div>
            </div>

            <div class="actions mt-3">
              <button class="btn btn-light" id="lab-regenerate" style="width:100%">Régénérer le tirage</button>
            </div>
            <p class="tiny muted mt-2">Tirage depuis les fréquences publiques. Le laboratoire ne conserve
            rien : il sert à comprendre, pas à produire une preuve.</p>
          </div>

          <div class="card">
            <h2 class="mb-1">Paramètres du calcul</h2>
            <dl class="kv">
              <dt>Population</dt><dd>${esc(lab.population)}</dd>
              <dt>Loci disponibles</dt><dd>${loci} / 20</dd>
              <dt>θ courant</dt><dd id="lab-theta-readout">${thetaText(lab.theta)}</dd>
              <dt>Mutation μ</dt><dd>0,002</dd>
              <dt>Fréquence plancher</dt><dd>0,002</dd>
            </dl>
            ${meta.source ? `<p class="tiny muted mt-2">${esc(meta.source)}</p>` : ""}
          </div>
        </div>

        <div class="stack">
          <div id="lab-output">${labOutput(result, ctx)}</div>
          <div class="card">
            <div class="flex spread mb-1"><h2>LR en fonction de θ</h2><span class="tiny muted">courbe recalculée en direct</span></div>
            <div id="lab-curve">${labCurve(ctx)}</div>
            <p class="tiny muted mt-2">Si la courbe reste du même côté de zéro et que le verdict ne change
            pas, la conclusion résiste au choix de θ. Dans le cas contraire, présentez la sensibilité.</p>
          </div>
        </div>
      </div>
    `;

    document.querySelectorAll("[data-scenario]").forEach((button) => {
      button.addEventListener("click", () => {
        state.lab.scenario = button.dataset.scenario;
        labPair();
        renderLab();
        setStatus(`Scénario : ${button.textContent.trim()}`);
      });
    });
    document.getElementById("lab-regenerate").addEventListener("click", () => {
      labPair();
      renderLab();
      toast("Nouveau tirage synthétique.");
    });
    document.getElementById("lab-population").addEventListener("change", (event) => {
      state.lab.population = event.target.value;
      labPair();
      renderLab();
    });
    const slider = document.getElementById("lab-theta");
    slider.addEventListener("input", () => {
      state.lab.theta = Number(slider.value);
      const valueEl = document.getElementById("lab-theta-value");
      const readout = document.getElementById("lab-theta-readout");
      if (valueEl) valueEl.textContent = thetaText(state.lab.theta);
      if (readout) readout.textContent = thetaText(state.lab.theta);
      const nextCtx = labContext();
      const nextResult = CD.compare(nextCtx.A, nextCtx.B, nextCtx.freqs, nextCtx.baseline, nextCtx.theta);
      document.getElementById("lab-output").innerHTML = labOutput(nextResult, nextCtx);
      document.getElementById("lab-curve").innerHTML = labCurve(nextCtx);
    });
  }

  function labOutput(result, ctx) {
    const color = CD.VERDICT_COLORS[result.verdict] || "secondary";
    return `
      <section class="verdict verdict-${color}">
        <p class="eyebrow">Verdict simulé</p>
        <h1>${esc(CD.VERDICT_FR[result.verdict])}</h1>
        <div class="verdict-meta" style="grid-template-columns:repeat(3,minmax(0,1fr))">
          <div class="metric"><strong>${fmtLogLR(result.log10_lr)}</strong><span>log₁₀ LR</span></div>
          <div class="metric"><strong>${esc(lrRatio(result.log10_lr))}</strong><span>rapport de vraisemblance</span></div>
          <div class="metric"><strong>${pct(result.posterior_pct)}</strong><span>probabilité a posteriori</span></div>
        </div>
      </section>
      <div class="lab-readout mt-2">
        <div class="metric"><span>Loci comparés</span><strong>${result.n}</strong></div>
        <div class="metric"><span>Divergents</span><strong>${result.mismatch}</strong></div>
        <div class="metric"><span>Allèles manquants</span><strong>${(result.dropout_rate * 100).toFixed(0)} %</strong></div>
      </div>
      <div class="card mt-2">
        <div class="flex spread"><span class="small muted">θ courant</span><span class="mono">${thetaText(ctx.theta)}</span></div>
        <div class="flex spread mt-1"><span class="small muted">Concordants</span><span class="mono">${result.rows.filter((r) => r.status === "match").length}</span></div>
        <div class="flex spread mt-1"><span class="small muted">Compatibles</span><span class="mono">${result.partial}</span></div>
        <div class="flex spread mt-1"><span class="small muted">Mixtes</span><span class="mono">${result.mixture}</span></div>
      </div>
    `;
  }

  function labCurve(ctx) {
    const thetas = [];
    for (let i = 0; i <= 10; i += 1) thetas.push(Number((i * 0.005).toFixed(3)));
    const points = thetas.map((t) => ({
      theta: t,
      log10_lr: CD.compare(ctx.A, ctx.B, ctx.freqs, ctx.baseline, t).log10_lr,
    }));
    return curveSvg(points, ctx.theta);
  }

  /* ------------------------------------------------------------------ */
  /* Réalités du Mali                                                    */
  /* ------------------------------------------------------------------ */
  function renderMali() {
    const maliKey = Object.keys(state.frequencies.populations).find((name) => name.startsWith("Mali"));
    const info = (state.frequencies.meta && state.frequencies.meta.populations[maliKey]) || {};
    const available = maliKey ? Object.keys(state.frequencies.populations[maliKey]).length : 0;
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Contexte d'usage</p>
          <h1>Réalités du Mali</h1>
          <p class="lead">Ce que l'application suppose, ce qu'elle ne peut pas savoir, et comment
          l'utiliser avec des profils d'Afrique de l'Ouest.</p>
        </div>
        <div class="actions">
          <a class="btn" href="#/analyses/new">Nouvelle analyse</a>
          <a class="btn btn-ghost" href="#/lab">Laboratoire</a>
        </div>
      </div>

      <div class="grid grid-2">
        <div class="card">
          <h2 class="mb-2">Pourquoi une référence burkinabè ?</h2>
          <p class="small mt-0">Une recherche bibliographique (PubMed, Europe PMC, OpenAlex, Crossref)
          n'a pas permis d'identifier de table de fréquences autosomal STR publiée pour le Mali.
          La base ouverte la plus proche est celle du <strong>Burkina Faso</strong> : 396 individus
          non apparentés, 20 loci, publiée en 2024 dans <em>Scientific Reports</em>.</p>
          <dl class="kv">
            <dt>Population chargée</dt><dd>${esc(maliKey || "absente")}</dd>
            <dt>Loci disponibles</dt><dd>${available} / 20</dd>
            <dt>Loci exclus</dt><dd>D1S1656, D10S1248, D22S1045</dd>
            <dt>Échantillon source</dt><dd>${esc(info.echantillon || "396 individus (Burkina Faso)")}</dd>
          </dl>
          <p class="small muted mt-2">Ce n'est <strong>pas</strong> une table malienne. C'est une
          approximation régionale, utilisée faute de mieux et signalée comme telle dans chaque rapport.
          Les trois loci absents sont marqués « sans donnée » et exclus du calcul, jamais imputés.</p>
          <p class="tiny muted">Source : ${esc(info.source || "Zeye et al. 2024")} —
          <a href="https://doi.org/${esc(info.doi || "10.1038/s41598-024-58179-4")}">doi:${esc(info.doi || "10.1038/s41598-024-58179-4")}</a>.</p>
        </div>

        <div class="card">
          <h2 class="mb-2">Sous-structure : le point critique</h2>
          <p class="small mt-0">Le Mali compte une vingtaine de groupes linguistiques et culturels
          (bambara, peul, soninké, songhaï, dogon, tamasheq, malinké, sénoufo, bobo…), avec des
          degrés d'endogamie très variables selon les régions et les familles.</p>
          <p class="small">Une table unique — a fortiori celle d'un pays voisin — ne représente pas
          cette diversité. La correction de sous-structure θ atténue le biais sans le supprimer.</p>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li><strong>θ = 0,01</strong> : valeur par défaut, usage général.</li>
            <li><strong>θ = 0,02 à 0,03</strong> : à essayer pour une population endogame ; si le
            verdict change, concluez avec prudence et signalez la sensibilité.</li>
            <li>Un LR élevé ne devient jamais une probabilité de culpabilité.</li>
          </ul>
          <p class="tiny muted mt-2">Le <a href="#/lab">laboratoire</a> affiche la courbe du LR en
          fonction de θ ; chaque rapport calcule aussi un jackknife par locus.</p>
        </div>

        <div class="card">
          <h2 class="mb-2">Usages réalistes</h2>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li>Formation des officiers de police judiciaire, magistrats et étudiants : comprendre
            ce qu'un LR dit et ne dit pas.</li>
            <li>Contrôle de cohérence entre deux prélèvements d'une même personne (identité,
            doublon, inversion d'étiquettes).</li>
            <li>Appui indicatif au regroupement familial ou à l'identification de mineurs —
            jamais comme preuve suffisante à elle seule.</li>
            <li>Préparation de dossiers de disparition, de catastrophe ou de migration, en amont
            d'une analyse par un laboratoire accrédité.</li>
            <li>Sensibilisation à la chaîne de conservation et à la qualité des profils.</li>
          </ul>
        </div>

        <div class="card">
          <h2 class="mb-2">Contraintes de terrain</h2>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li><strong>Chaleur</strong> : 40–45 °C à Kayes, Gao ou Tombouctou ; privilégier les
            cartes FTA ou des écouvillons séchés avec dessiccant plutôt qu'un transport à +4 °C
            incertain.</li>
            <li><strong>Logistique</strong> : délais de transport vers Bamako, coupures
            d'électricité, envoi éventuel des échantillons à un laboratoire étranger.</li>
            <li><strong>Consentement</strong> : expliquer en bambara, peul, songhaï ou tamasheq
            avec un interprète formé ; tracer le consentement et le droit de retrait.</li>
            <li><strong>Confidentialité</strong> : pseudonymiser dès le prélèvement ; ne jamais
            saisir de nom, de numéro de dossier réel ou de données de santé dans cet outil de
            démonstration.</li>
          </ul>
        </div>

        <div class="card">
          <h2 class="mb-2">Cadre institutionnel et juridique</h2>
          <p class="small mt-0">À notre connaissance, le Mali ne dispose pas d'un laboratoire de
          génétique forensique accrédité réalisant en routine les analyses ADN judiciaires ; les
          prélèvements seraient adressés à des laboratoires étrangers. <strong>Cette situation doit
          être vérifiée auprès des autorités compétentes</strong> avant tout usage réel.</p>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li>La preuve scientifique est appréciée par le juge ; un logiciel ne remplace ni un
            laboratoire accrédité, ni une expertise contradictoire.</li>
            <li>Protection des données : loi n° 2013-015 du 21 mai 2013 relative à la protection des
            données à caractère personnel (à vérifier dans sa version en vigueur).</li>
            <li>Principes : nécessité, proportionnalité, consentement, intérêt supérieur de
            l'enfant, droit d'accès et de rectification.</li>
            <li>Toute analyse réelle exige un cadre habilitant, une chaîne de conservation documentée
            et une lecture critique par un expert.</li>
          </ul>
        </div>

        <div class="card">
          <h2 class="mb-2">Ce que l'outil ne fait pas</h2>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li>Pas de déconvolution de mélanges, pas de stutter, pas de seuils analytiques.</li>
            <li>Pas de LR de parenté : le verdict « lien de parenté possible » est indicatif et
            repose sur les règles, pas sur un calcul de kinship dédié.</li>
            <li>Pas de base de données nationale, pas de recherche en fichier, pas de
            rapprochement automatique.</li>
            <li>Pas de validation judiciaire : application pédagogique, profils synthétiques
            uniquement.</li>
            <li>Module IA expérimental, entraîné sur données européennes : sur la référence
            ouest-africaine, sa sortie est encore plus indicative.</li>
          </ul>
        </div>
      </div>

      <div class="card mt-3">
        <h2 class="mb-2">Sources et pour aller plus loin</h2>
        <ul class="small muted" style="margin:0;padding-left:18px">
          <li>Zeye M.M.J. et al. (2024). Forensic autosomal and gonosomal STR marker reference
          database for populations in Burkina Faso. <em>Scientific Reports</em> 14: 7369.
          <a href="https://doi.org/10.1038/s41598-024-58179-4">doi:10.1038/s41598-024-58179-4</a></li>
          <li>Vigeland M.D. (2023). norSTR : allele frequencies from published databases (CRAN),
          licence GPL-3 — Europe et Norvège.</li>
          <li>Note méthodologique complète :
          <a href="https://github.com/mamadoukolykeita-arch/cellid-ai/blob/main/docs/mali.md">docs/mali.md</a>
          (limites, choix de la référence, sensibilité à θ, usages).</li>
        </ul>
        <p class="tiny muted mt-2">Application pédagogique. Aucune donnée personnelle réelle.
        Pour tout dossier réel : laboratoire accrédité, expert habilité et décision judiciaire.</p>
      </div>
    `;
  }

  /* ------------------------------------------------------------------ */
  /* Impression                                                          */
  /* ------------------------------------------------------------------ */
  function printReport() {
    if (isIOS) {
      toast("Sur iPhone/iPad : téléchargez la note d'analyse, ou utilisez Partager → Imprimer dans Safari.");
      return;
    }
    window.print();
  }

  /* ------------------------------------------------------------------ */
  /* Données                                                             */
  /* ------------------------------------------------------------------ */
  function renderData() {
    const usage = (() => {
      try { return new Blob([localStorage.getItem(KEY) || ""]).size; } catch { return 0; }
    })();
    view.innerHTML = `
      <div class="page-head">
        <div>
          <p class="eyebrow">Poste de travail</p>
          <h1>Données et paramètres</h1>
          <p class="lead">Profils, analyses et sauvegardes sur cet appareil. Aucun serveur, aucun compte,
          aucun envoi.</p>
        </div>
      </div>
      <div class="grid grid-2">
        <div class="card">
          <h2 class="mb-2">Sauvegarde</h2>
          <dl class="kv mb-3">
            <dt>Profils</dt><dd>${state.store.profiles.length}</dd>
            <dt>Analyses</dt><dd>${state.store.analyses.length}</dd>
            <dt>Espace utilisé</dt><dd>${(usage / 1024).toFixed(1).replace(".", ",")} Ko</dd>
            <dt>Version</dt><dd>${APP_VERSION}</dd>
          </dl>
          <div class="actions">
            <button class="btn btn-primary" id="export-data">Exporter mes données</button>
            <label class="btn btn-light" for="import-file">Importer une sauvegarde</label>
            <input id="import-file" type="file" accept="application/json,.json" hidden>
            ${demoLoaded() ? "" : `<button class="btn" id="load-demo-data">Charger la démonstration</button>`}
            <button class="btn btn-danger" id="reset-data">Tout effacer</button>
          </div>
          <p class="tiny muted mt-2">À l'installation, la base est vide : 0 profil, 0 analyse. La démonstration
          est facultative. « Tout effacer » remet la base à zéro ; exportez d'abord une sauvegarde.</p>
        </div>
        <div class="card">
          <h2 class="mb-2">Poste de travail</h2>
          <dl class="kv mb-3">
            <dt>Mode</dt><dd>${isDesktop ? "Application de bureau" : (isStandalone() ? "Application installée" : "Navigateur")}</dd>
            <dt>Version</dt><dd>${APP_VERSION}</dd>
            <dt>Stockage</dt><dd>local à l'appareil</dd>
            <dt>Thème</dt><dd>${document.documentElement.dataset.theme === "light" ? "clair" : "sombre"}</dd>
            <dt>Connexion</dt><dd>${navigator.onLine ? "disponible" : "hors ligne"}</dd>
          </dl>
          <p class="small muted mt-0">Après le chargement, l'application ne fait aucune requête réseau.
          Les données ne quittent pas la machine.</p>
          <div class="actions mt-2">
            ${isStandalone() ? "" : `<button class="btn btn-primary" id="install-data">Installer sur cet appareil</button>`}
            <a class="btn" href="#/dashboard">Retour au tableau de bord</a>
            ${isDesktop ? "" : `<a class="btn" href="https://github.com/mamadoukolykeita-arch/cellid-ai/releases/latest">Version macOS (Apple Silicon)</a>`}
          </div>
        </div>

        <div class="card">
          <h2 class="mb-2">Sciences et limites</h2>
          <ul class="small muted" style="margin:0;padding-left:18px">
            <li>Mali / Afrique de l'Ouest : Burkina Faso 2024 (396 individus, 17/20 loci) — substitut
            documenté, voir <a href="#/mali">Réalités du Mali</a>.</li>
            <li>Europe et Norvège : norSTR 2023, 20 loci CODIS.</li>
            <li>LR Balding–Nichols (θ réglable 0,01–0,03), mutation μ = 0,002, fréquence plancher 0,002.</li>
            <li>Seuil de conclusion : 8 loci minimum ; refus de conclure si données insuffisantes.</li>
            <li>Robustesse : balayage θ et jackknife par locus, calculés à chaque rapport.</li>
            <li>Forêt aléatoire 400 arbres exportée depuis le modèle Python (mêmes variables),
            entraînée sur données européennes.</li>
            <li>Aucune donnée personnelle réelle ; profils synthétiques uniquement.</li>
            <li>Pas une expertise judiciaire.</li>
          </ul>
        </div>
        <div class="card">
          <h2 class="mb-2">Interface et raccourcis</h2>
          <p class="small mt-0">Palette de commandes : <span class="kbd">⌘</span> <span class="kbd">K</span>
          ou <span class="kbd">Ctrl</span> <span class="kbd">K</span>. Elle donne accès aux pages, aux
          scénarios de démonstration et aux actions courantes.</p>
          <div class="actions mt-2">
            <button class="btn" id="theme-toggle-2">Basculer le thème</button>
            <button class="btn btn-light" id="palette-open-2">Ouvrir la palette</button>
          </div>
          <p class="small muted mt-3">CELL-ID AI — Mamadou Koly Keita, 2026. Application autonome dérivée de la
          plateforme FastAPI/MySQL du projet de soutenance.</p>
          <p class="small muted">Code source, mémoire, cahier des charges et support :
          <a href="https://mamadoukolykeita-arch.github.io/cellid-ai/">page des livrables</a>.</p>
          <p class="tiny muted">Licence MIT pour le code ; fréquences norSTR sous GPL-3, citation obligatoire.</p>
        </div>
      </div>
    `;
    document.getElementById("export-data").addEventListener("click", exportData);
    document.getElementById("import-file").addEventListener("change", importData);
    document.getElementById("theme-toggle-2").addEventListener("click", () => { toggleTheme(); renderData(); });
    document.getElementById("palette-open-2").addEventListener("click", openPalette);
    const installData = document.getElementById("install-data");
    if (installData) installData.addEventListener("click", installApp);
    document.getElementById("reset-data").addEventListener("click", () => {
      if (!confirm("Effacer tous les profils et analyses de cet appareil ? La base reviendra à zéro.")) return;
      localStorage.removeItem(KEY);
      state.store = defaultStore();
      saveStore();
      toast("Base remise à zéro.");
      go("/dashboard");
    });
    const loadDemoData = document.getElementById("load-demo-data");
    if (loadDemoData) {
      loadDemoData.addEventListener("click", () => {
        loadDemoProfiles();
        renderData();
      });
    }
  }

  function exportData() {
    const payload = {
      app: "CELL-ID AI",
      version: APP_VERSION,
      exportedAt: new Date().toISOString(),
      profiles: state.store.profiles,
      analyses: state.store.analyses,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    const stamp = new Date().toISOString().slice(0, 10);
    link.href = url;
    link.download = `cellid-sauvegarde-${stamp}.json`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast("Sauvegarde exportée.");
  }

  function importData(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const payload = JSON.parse(reader.result);
        if (!Array.isArray(payload.profiles) || !Array.isArray(payload.analyses)) throw new Error("format");
        if (!confirm(`Remplacer les données actuelles par ${payload.profiles.length} profil(s) et ${payload.analyses.length} analyse(s) ?`)) return;
        state.store = {
          v: 2,
          seeded: false,
          cleanup2: true,
          profiles: payload.profiles.filter((p) => p && p.code && p.genotypes),
          analyses: payload.analyses.filter((a) => a && a.result && a.a && a.b),
        };
        saveStore();
        toast("Sauvegarde importée.");
        go("/dashboard");
      } catch {
        toast("Fichier invalide : utilisez un export CELL-ID AI.");
      } finally {
        event.target.value = "";
      }
    };
    reader.readAsText(file);
  }

  /* ------------------------------------------------------------------ */
  /* Installation (PWA)                                                  */
  /* ------------------------------------------------------------------ */
  function installSteps() {
    if (isIOS) {
      return [
        "Ouvrez cette page dans Safari : sur iPhone et iPad, l'installation passe par Safari.",
        "Touchez le bouton Partager (le carré avec une flèche vers le haut).",
        "Choisissez « Sur l'écran d'accueil », puis « Ajouter ».",
        "Lancez CELL-ID AI depuis son icône : plein écran, et hors ligne.",
      ];
    }
    if (isAndroid) {
      return [
        "Ouvrez cette page dans Chrome.",
        "Touchez le menu ⋮ en haut à droite.",
        "Choisissez « Installer l'application » ou « Ajouter à l'écran d'accueil ».",
        "Confirmez : CELL-ID AI s'ouvre comme une application, hors ligne.",
      ];
    }
    if (/Macintosh/.test(navigator.userAgent) && /Safari/.test(navigator.userAgent) && !/Chrome|Chromium|Edg/.test(navigator.userAgent)) {
      return [
        "Dans Safari, menu Fichier → « Ajouter au Dock ».",
        "Ou ouvrez cette page dans Chrome ou Edge : l'icône d'installation apparaît dans la barre d'adresse.",
        "CELL-ID AI s'ouvre alors dans sa propre fenêtre et fonctionne hors ligne.",
      ];
    }
    return [
      "Dans Chrome ou Edge, cliquez sur l'icône d'installation de la barre d'adresse.",
      "Ou menu ⋮ → « Applications » → « Installer ce site ».",
      "CELL-ID AI s'ouvre dans sa propre fenêtre et fonctionne hors ligne.",
    ];
  }

  function updateInstallButton() {
    const button = document.getElementById("install-app");
    if (button) button.hidden = isStandalone();
  }

  function openInstallHelp() {
    const list = document.getElementById("install-steps");
    if (!list) return;
    list.innerHTML = installSteps().map((step, index) => `
      <div class="install-step"><span class="step-num">${index + 1}</span><p>${esc(step)}</p></div>
    `).join("");
    document.getElementById("install-modal").hidden = false;
  }

  function closeInstallHelp() {
    const modal = document.getElementById("install-modal");
    if (modal) modal.hidden = true;
  }

  async function installApp() {
    if (state.installEvent) {
      try {
        state.installEvent.prompt();
        const choice = await state.installEvent.userChoice;
        if (choice && choice.outcome === "accepted") toast("Installation lancée.");
        else toast("Installation reportée : vous pouvez réessayer depuis le menu du navigateur.");
      } catch {
        openInstallHelp();
      }
      state.installEvent = null;
      updateInstallButton();
      return;
    }
    openInstallHelp();
  }

  window.addEventListener("beforeinstallprompt", (event) => {
    event.preventDefault();
    state.installEvent = event;
    updateInstallButton();
  });
  window.addEventListener("appinstalled", () => {
    state.installEvent = null;
    updateInstallButton();
    toast("CELL-ID AI est installée sur cet appareil.");
  });

  /* ------------------------------------------------------------------ */
  /* Palette de commandes                                                */
  /* ------------------------------------------------------------------ */
  let paletteItems = [];
  let paletteIndex = 0;

  function paletteCommands() {
    const commands = [
      { label: "Tableau de bord", kind: "Page", keywords: "accueil dashboard", run: () => go("/dashboard") },
      { label: "Profils", kind: "Page", keywords: "profils base", run: () => go("/profiles") },
      { label: "Analyses", kind: "Page", keywords: "historique rapports", run: () => go("/analyses") },
      { label: "Laboratoire de scénarios", kind: "Page", keywords: "labo simulation theta", run: () => go("/lab") },
      { label: "Données et paramètres", kind: "Page", keywords: "sauvegarde export", run: () => go("/data") },
      { label: "Réalités du Mali", kind: "Page", keywords: "mali contexte", run: () => go("/mali") },
      { label: "Nouveau profil", kind: "Action", keywords: "créer saisir", run: () => go("/profiles/new") },
      { label: "Nouvelle analyse", kind: "Action", keywords: "comparer", run: () => go("/analyses/new") },
      ...(isStandalone() ? [] : [{
        label: "Installer l'application sur cet appareil", kind: "Action",
        keywords: "installer application pwa écran accueil bureau", run: () => installApp(),
      }]),
      ...(demoLoaded() ? [] : [{
        label: "Charger les profils de démonstration", kind: "Action", keywords: "démo exemples synthétiques",
        run: () => { loadDemoProfiles(); render(); },
      }]),
      { label: "Basculer le thème clair / sombre", kind: "Action", keywords: "apparence", run: toggleTheme },
      { label: "Exporter mes données", kind: "Action", keywords: "sauvegarde json", run: exportData },
    ];
    const demo = state.store.profiles;
    [
      ["DEMO-A1", "DEMO-A2", "Scénario — même personne"],
      ["DEMO-A1", "DEMO-B", "Scénario — personnes différentes"],
      ["DEMO-A1", "DEMO-ENFANT", "Scénario — parent-enfant"],
      ["DEMO-A1", "DEMO-C", "Scénario — ADN dégradé"],
      ["DEMO-A1", "DEMO-D", "Scénario — contamination"],
    ].forEach(([ca, cb, label]) => {
      const a = demo.find((p) => p.code === ca);
      const b = demo.find((p) => p.code === cb);
      if (a && b) {
        commands.push({
          label, kind: "Scénario", keywords: "démo comparer",
          run: () => runAndOpen(a.id, b.id),
        });
      }
    });
    state.store.analyses.slice().sort((a, b) => b.created.localeCompare(a.created)).slice(0, 4).forEach((a) => {
      commands.push({
        label: `Rouvrir l'analyse #${a.id} — ${a.a.code} ↔ ${a.b.code}`,
        kind: "Analyse", keywords: "rapport",
        run: () => go(`/analyses/${a.id}`),
      });
    });
    return commands;
  }

  function renderPalette(query) {
    const q = query.trim().toLowerCase();
    paletteItems = paletteCommands().filter((cmd) =>
      !q || `${cmd.label} ${cmd.kind} ${cmd.keywords || ""}`.toLowerCase().includes(q)
    );
    paletteIndex = 0;
    if (!paletteItems.length) {
      paletteList.innerHTML = `<div class="palette-empty">Aucune commande ne correspond.</div>`;
      return;
    }
    paletteList.innerHTML = paletteItems.map((cmd, index) => `
      <button class="palette-item ${index === 0 ? "active" : ""}" data-index="${index}" role="option">
        <span>${esc(cmd.label)}</span><span class="kind">${esc(cmd.kind)}</span>
      </button>`).join("");
    paletteList.querySelectorAll(".palette-item").forEach((item) => {
      item.addEventListener("click", () => runPaletteItem(Number(item.dataset.index)));
    });
  }

  function highlightPalette(index) {
    if (!paletteItems.length) return;
    paletteIndex = (index + paletteItems.length) % paletteItems.length;
    paletteList.querySelectorAll(".palette-item").forEach((item, i) => {
      item.classList.toggle("active", i === paletteIndex);
    });
    const active = paletteList.querySelector(".palette-item.active");
    if (active) active.scrollIntoView({ block: "nearest" });
  }

  function runPaletteItem(index) {
    const cmd = paletteItems[index];
    if (!cmd) return;
    closePalette();
    cmd.run();
  }

  function openPalette() {
    paletteEl.hidden = false;
    paletteInput.value = "";
    renderPalette("");
    paletteInput.focus();
  }

  function closePalette() {
    paletteEl.hidden = true;
  }

  function togglePalette() {
    if (paletteEl.hidden) openPalette();
    else closePalette();
  }

  paletteInput.addEventListener("input", () => renderPalette(paletteInput.value));
  paletteInput.addEventListener("keydown", (event) => {
    if (event.key === "ArrowDown") { event.preventDefault(); highlightPalette(paletteIndex + 1); }
    else if (event.key === "ArrowUp") { event.preventDefault(); highlightPalette(paletteIndex - 1); }
    else if (event.key === "Enter") { event.preventDefault(); runPaletteItem(paletteIndex); }
  });
  paletteEl.addEventListener("click", (event) => {
    if (event.target === paletteEl) closePalette();
  });

  document.addEventListener("keydown", (event) => {
    const key = event.key.toLowerCase();
    if ((event.metaKey || event.ctrlKey) && key === "k") {
      event.preventDefault();
      togglePalette();
    } else if (event.key === "Escape" && !paletteEl.hidden) {
      closePalette();
    } else if (event.key === "Escape") {
      const installModal = document.getElementById("install-modal");
      if (installModal && !installModal.hidden) closeInstallHelp();
    }
  });

  /* ------------------------------------------------------------------ */
  /* Réseau / mode hors ligne                                            */
  /* ------------------------------------------------------------------ */
  function updateNetStatus() {
    const online = navigator.onLine;
    netStatus.textContent = online ? "en ligne" : "hors ligne";
    netStatus.classList.toggle("accent", online);
    netStatus.title = online ? "Connexion disponible" : "Fonctionne hors ligne";
  }

  async function registerServiceWorker() {
    if (!("serviceWorker" in navigator)) return;
    if (location.protocol === "file:") return;
    try {
      const registration = await navigator.serviceWorker.register("sw.js");
      const checkUpdate = () => registration.update().catch(() => {});
      window.addEventListener("online", checkUpdate);
      document.addEventListener("visibilitychange", () => {
        if (!document.hidden) checkUpdate();
      });
      registration.addEventListener("updatefound", () => {
        const worker = registration.installing;
        if (worker) worker.addEventListener("statechange", () => {
          if (worker.state === "installed" && navigator.serviceWorker.controller) {
            toast("Mise à jour prête : rechargez l'application.");
          }
        });
      });
    } catch (error) {
      console.warn("Service worker indisponible", error);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Démarrage                                                           */
  /* ------------------------------------------------------------------ */
  async function boot() {
    try {
      const savedTheme = (() => {
        try { return localStorage.getItem(THEME_KEY); } catch { return null; }
      })();
      applyTheme(savedTheme === "light" ? "light" : "dark");
      document.getElementById("theme-toggle").addEventListener("click", toggleTheme);
      document.getElementById("palette-open").addEventListener("click", openPalette);

      const installButton = document.getElementById("install-app");
      if (installButton) installButton.addEventListener("click", installApp);
      const installClose = document.getElementById("install-close");
      if (installClose) installClose.addEventListener("click", closeInstallHelp);
      const installModal = document.getElementById("install-modal");
      if (installModal) {
        installModal.addEventListener("click", (event) => {
          if (event.target === installModal) closeInstallHelp();
        });
      }
      updateInstallButton();
      if (window.matchMedia) {
        const standaloneQuery = window.matchMedia("(display-mode: standalone)");
        if (standaloneQuery.addEventListener) standaloneQuery.addEventListener("change", updateInstallButton);
      }

      const [frequencies, demo, model] = await Promise.all([
        fetch("assets/frequencies.json").then((r) => { if (!r.ok) throw new Error("fréquences"); return r.json(); }),
        fetch("assets/demo.json").then((r) => { if (!r.ok) throw new Error("démo"); return r.json(); }),
        fetch("assets/model_rf.json").then((r) => { if (!r.ok) throw new Error("modèle"); return r.json(); }),
      ]);
      state.frequencies = frequencies;
      state.demo = demo;
      state.model = model;
      state.defaultPopulation = Object.keys(frequencies.populations).find((name) => name.startsWith("Mali"))
        || (Object.keys(frequencies.populations).includes("Europe (norSTR 2023)")
          ? "Europe (norSTR 2023)"
          : Object.keys(frequencies.populations)[0]);
      loadStore();
      updateNetStatus();
      window.addEventListener("online", updateNetStatus);
      window.addEventListener("offline", updateNetStatus);
      window.addEventListener("hashchange", route);
      document.getElementById("app-version").textContent = APP_VERSION;
      registerServiceWorker();
      if (!location.hash) location.hash = "#/dashboard";
      route();
      if (new URLSearchParams(location.search).get("install")) openInstallHelp();
    } catch (error) {
      console.error(error);
      view.innerHTML = `<div class="card empty"><strong>Impossible de charger l'application</strong>
        <p>Les fichiers de données sont absents ou corrompus. Rechargez la page ; si le problème persiste,
        réinstallez l'application.</p><p class="tiny muted">${esc(error.message)}</p></div>`;
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
