/* ==========================================================================
   shell.js — éléments communs aux pages (0 = accueil) : navigation, pied de page,
   icônes, conteneurs masqués (mesurés mais non dessinés).
   Usage : <body data-page="1"> … <script src="shell.js"></script>
   ========================================================================== */

const SHELL_CONFIG = {
  author: "Jean-Christopher Wamanisa", // pied de page
  vintage: "2024",                     // millésime des données
  dataStatus: "",                      // ex. "Données synthétiques" : badge + mention en pied de page
  sources: ["USGS", "UN Comtrade", "CTCPM (RDC)", "IPIS – International Peace Information Service vzw (ODC-By)"],
  tabs: ["Poids Mondial", "Production", "Chaîne de Valeur", "Enjeux & Mines"],
};

/* Icônes trait 24x24 (stroke = currentColor) */
const ICONS = {
  filter: '<path d="M3 5h18l-7 8v6l-4 2v-8z"/>',
  help: '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.4 2.4c-.6.3-1 .8-1 1.5v.7"/><circle cx="12" cy="17.2" r=".7" fill="currentColor" stroke="none"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3.2 3.6 3.2 14.4 0 18M12 3c-3.2 3.6-3.2 14.4 0 18"/>',
  weight: '<path d="M6.5 8h11l2.5 12H4z"/><circle cx="12" cy="5" r="2"/>',
  value: '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6.5v11"/>',
  mine: '<path d="M3 20l6-10 4 6 3-4 5 8z"/><path d="M9 10l1.5-2.5"/>',
  pin: '<path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
  grid: '<rect x="4" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2"/>',
  bars: '<path d="M4 6h11M4 12h16M4 18h7"/>',
  trend: '<path d="M3 17l5-5 4 3 8-9"/><path d="M15 6h5v5"/>',
  donut: '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/><path d="M12 4v4.5M19.5 15l-4.3-1.6"/>',
  book: '<path d="M5 4.5A1.5 1.5 0 0 1 6.5 3H19v15H6.5A1.5 1.5 0 0 0 5 19.5z"/><path d="M5 19.5A1.5 1.5 0 0 0 6.5 21H19"/>',
  flow: '<path d="M3 6c8 0 10 12 18 12M3 12h18M3 18c8 0 10-12 18-12"/>',
  factory: '<path d="M3 20V10l5 3v-3l5 3V5h4l1 15z"/><path d="M3 20h18"/>',
  phone: '<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/>',
  scale: '<path d="M12 4v16M6 20h12M5 8h14"/><path d="M5 8l-2.5 6a3 3 0 0 0 5 0zM19 8l-2.5 6a3 3 0 0 0 5 0z"/>',
  users: '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M16 4.6a3 3 0 0 1 0 6M18 14.2c1.8.7 3 2.9 3 5.8"/>',
  shield: '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
  alert: '<path d="M12 3.5 2.5 20h19z"/><path d="M12 10v4.5M12 17.2v.3"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.6v.3"/>',
  database: '<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/>',
  chevron: '<path d="M9 6l6 6-6 6"/>',
  play: '<circle cx="12" cy="12" r="9"/><path d="M10 8.5v7l5.5-3.5z"/>',
  arrow: '<path d="M4 12h15M13 6l6 6-6 6"/>',
  close: '<path d="M6 6l12 12M18 6 6 18"/>',
};

function icon(name) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;
}

function buildNav(active) {
  const tabs = SHELL_CONFIG.tabs.map((label, i) => {
    const n = i + 1;
    return `<div class="tab${n === active ? " active" : ""}" data-zone="nav_tab_${n}"
      data-type="Navigation" data-label="Bouton de navigation vers la page ${n} (${label})">
      <span class="num">0${n}.</span>${label}</div>`;
  }).join("");
  return `
    <nav class="nav">
      <div class="brand"${active ? ` data-zone="nav_home" data-type="Navigation"
        data-label="Bouton de navigation vers l'accueil (vidéo)"` : ""}>
        <div class="element-tile"><span class="z">73</span><span class="sym">Ta</span></div>
        <div class="brand-text"><div class="title">COLTAN · RDC</div><div class="sub">Atlas du tantale</div></div>
      </div>
      <div class="tabs">${tabs}</div>
      <div class="nav-spacer"></div>
      ${active ? `<div class="actions">
        <div class="btn btn-ghost" data-zone="btn_filters" data-type="Bouton Afficher/Masquer"
          data-label="Ouvre / ferme le panneau Filtres">${icon("filter")}Filtres</div>
        <div class="btn btn-gold" data-zone="btn_help" data-type="Bouton Afficher/Masquer"
          data-label="Ouvre / ferme le guide d'aide (au-dessus de l'overlay)">${icon("help")}Aide</div>
      </div>` : ""}
    </nav>`;
}

function buildFooter() {
  const c = SHELL_CONFIG;
  const status = c.dataStatus ? `<span class="sep">◆</span><span style="color:#E58A66">${c.dataStatus} — à remplacer avant publication</span>` : "";
  return `
    <footer class="footer">
      <div><strong>Sources :</strong> ${c.sources.join('<span class="sep">·</span>')}${status}</div>
      <div>Réalisation : <strong>${c.author}</strong><span class="sep">·</span>Millésime ${c.vintage}<span class="sep">·</span>Tableau Public</div>
    </footer>`;
}

/* Conteneurs flottants basculés par les boutons Afficher/Masquer : mesurés, jamais dessinés */
function buildGhostZones() {
  return `
    <div class="ghost-zone" style="left:1088px; top:76px; width:320px; height:440px"
      data-zone="dzv_filters_panel" data-type="Conteneur masqué"
      data-label="Panneau Filtres flottant (basculé par btn_filters)"></div>
    <div class="ghost-zone" style="left:0; top:0; width:1440px; height:900px"
      data-zone="dzv_help_overlay" data-type="Conteneur masqué"
      data-label="Image overlay_tutorial_pN.png dans un conteneur (basculé par btn_help)"></div>`;
}

(function initShell() {
  const page = Number(document.body.dataset.page || 0);
  if (new URLSearchParams(location.search).has("debug")) document.documentElement.classList.add("debug");

  document.body.insertAdjacentHTML("afterbegin", '<div class="ambient"></div>' + buildNav(page));
  // Page 0 (accueil) : ni boutons Filtres / Aide ni conteneurs masqués
  document.body.insertAdjacentHTML("beforeend", buildFooter() + (page ? buildGhostZones() : ""));

  document.querySelectorAll("[data-icon]").forEach((el) => { el.innerHTML = icon(el.dataset.icon); });
  document.querySelectorAll(".page-header .badges").forEach((el) => {
    el.innerHTML = `<span class="badge badge-gold">Millésime ${SHELL_CONFIG.vintage}</span>` +
      (SHELL_CONFIG.dataStatus ? `<span class="badge badge-earth"><span class="dot"></span>${SHELL_CONFIG.dataStatus}</span>` : "");
  });

  document.fonts.ready.then(() => { document.body.dataset.ready = "1"; });
})();
