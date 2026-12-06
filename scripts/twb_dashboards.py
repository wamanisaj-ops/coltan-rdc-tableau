"""
twb_dashboards.py — Les tableaux de bord du classeur (appelé par 04_build_twb.py) :
l'accueil vidéo « 00 Accueil », ouvert en premier, puis les 4 pages.

Accueil plein écran : fond page0_intro.png (image fixe de la vidéo, visible pendant le chargement),
objet Page Web 1440 × 900 (lecteur docs/intro/index.html?ui=none, sans bouton, servi en https à
l'adresse INTRO_VIDEO_URL : Tableau Public ne lit pas de fichier vidéo local) et, au-dessus, le seul
bouton visible : Navigation « Explorer le dashboard » (image intro_cta.png) vers la page 1.

Chaque page est un tableau de bord fixe 1440 × 900 entièrement flottant :
  * l'image de fond assets/backgrounds_png/pageN_xxx.png (x 0 · y 0 · 1440 × 900) ;
  * les feuilles aux coordonnées de tableau/layout_coords.json (titre masqué, marges 0) ;
  * 4 boutons Navigation transparents (nav_tab_1 à 4) ;
  * le panneau Filtres et l'overlay d'aide, deux conteneurs masqués au départ ;
  * 2 boutons Afficher/Masquer transparents (btn_filters, btn_help), au-dessus de tout, qui
    basculent ces conteneurs (les boutons sont dessinés dans le fond PNG).

Pourquoi des boutons Afficher/Masquer plutôt qu'une visibilité dynamique pilotée par paramètre :
la feuille-bouton + action de paramètre laissait la marque sélectionnée (rectangle bleu) et il
fallait deux clics pour refermer ; l'astuce de désélection (action de filtre Vrai -> Faux) n'agit
pas dans Tableau Public 2026.3 (vérifié le 2026-12-04).

Format calqué sur un classeur enregistré par Tableau Public 2026.3 :
  * coordonnées des zones en 1/100 000 de la largeur et de la hauteur du tableau de bord ;
  * l'ordre des zones dans le XML est l'ordre des calques (la première est tout en dessous) ;
  * un bouton Afficher/Masquer porte une <toggle-action> qui nomme la fenêtre du tableau de bord,
    son propre id de zone et l'id du conteneur ; l'état masqué est active-visual-state-index='1'
    sur le bouton et hidden-by-user='true' sur le
    conteneur et sur chacun de ses enfants ; deux images d'état (affiché, puis masqué) ;
  * un bouton Navigation cible l'identifiant (simple-id) de la fenêtre du tableau de bord visé ;
  * un filtre « appliqué à toutes les feuilles de la source » est une <shared-view>.
"""

from __future__ import annotations

import copy
import json
import os
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

W, H = 1440, 900

# Adresse https du lecteur vidéo docs/intro/ une fois publié (GitHub Pages : réglages du dépôt ->
# Pages -> branche main, dossier /docs). La variable d'environnement COLTAN_INTRO_URL la remplace
# (ex. http://localhost:8765/intro/ pour un essai local dans Tableau Public).
INTRO_VIDEO_URL = "https://wamanisaj-ops.github.io/coltan-rdc-tableau/intro/"
INTRO = ("00 Accueil", "page0", "page0_intro.png")
INTRO_CTA_PNG = "intro_cta.png"      # rendu par 03_render_backgrounds.py
INTRO_PLAYER_QUERY = "?ui=none"      # lecteur sans bouton Pause / Son (clic sur la vidéo = pause)

# (nom du tableau de bord, clé dans layout_coords.json, fond, overlay d'aide, {zone: [feuilles]})
DASHBOARDS = [
    ("01 Poids Mondial", "page1", "page1_overview.png", "overlay_tutorial_p1.png", {
        "p1_kpi_1": ["P1 KPI Part"], "p1_kpi_2": ["P1 KPI Production"],
        "p1_kpi_3": ["P1 KPI Exports"], "p1_kpi_4": ["P1 KPI Sites"],
        "p1_map": ["P1 Carte"], "p1_waffle": ["P1 Waffle"],
        "p1_waffle_legend": ["P1 Waffle Légende"], "p1_top5": ["P1 Top 5"],
    }),
    ("02 Production", "page2", "page2_production.png", "overlay_tutorial_p2.png", {
        "p2_timeline": ["P2 Courbe"],
        "p2_donut_province": ["P2 Donut Provinces"], "p2_donut_mode": ["P2 Donut Mode"],
        "p2_narrative": ["P2 À retenir"],
    }),
    ("03 Chaîne de Valeur", "page3", "page3_value_chain.png", "overlay_tutorial_p3.png", {
        "p3_sankey": ["P3 Sankey"],
        "p3_value_mine": ["P3 Prix Export"], "p3_value_refined": ["P3 Prix Brut"],
        "p3_value_phone": ["P3 Smartphone"], "p3_value_ratio": ["P3 Multiplicateur"],
    }),
    ("04 Enjeux & Mines", "page4", "page4_impact.png", "overlay_tutorial_p4.png", {
        "p4_bubbles": ["P4 Bulles"], "p4_summary": ["P4 Synthèse"],
    }),
]

# Filtres du panneau, appliqués à toutes les feuilles de la source (shared-view)
SHARED_FILTERS = {"Mines IPIS": ["none:Province:nk", "none:Primary_Mineral:nk",
                                 "none:Statut Traçabilité:nk", "none:Visite Récente:nk"]}
# Feuille qui porte les cartes de filtre du panneau, par page (aucune source IPIS en pages 2 et 3)
FILTER_HOST = {"page1": "P1 Carte", "page4": "P4 Bulles"}
LEGENDS = {"page4": [("p4_bubbles_legend", "P4 Bulles", "color", "none:Statut Traçabilité:nk")]}

METHOD_TEXT = [  # (mot-clé en Semibold, suite en Book) ; None = ligne vide
    ("Production : ", "USGS, Mineral Commodity Summaries 2007–2026 (t de tantale contenu, 2025 estimé)."),
    ("Exports : ", "UN Comtrade, SH 261590 (t de concentré, déclarations de la RDC et des importateurs)."),
    ("Production par mode et par province : ", "CTCPM, Ministère des Mines de la RDC, 2025."),
    ("Sites miniers : ", "IPIS, état à la dernière visite (2009–2026). « Ingérence armée » au sens de l'IPIS."),
    None,
    ("Limites : ", "une large part du coltan circule hors des circuits officiels et n'apparaît dans aucune "
                   "de ces sources. Les unités diffèrent selon les sources (tantale, concentré, Ta₂O₅) et ne "
                   "doivent pas être additionnées. Les déclarations de la RDC et de ses partenaires divergent. "
                   "Les visites IPIS les plus anciennes décrivent une situation qui a pu changer."),
    None,
    ("Source : ", "IPIS – International Peace Information Service vzw (licence ODC-By 1.0)."),
]

TEXT_PRIMARY, TEXT_SECONDARY = "#f4f2ee", "#a39e93"
PANEL_BG, PANEL_BORDER = "#241e17", "#5f4519"
TRANSPARENT = "#00000000"
# Cartes de filtre et commande du paramètre : texte ivoire sur fond minéral (par défaut : gris sur gris)
CONTROL_STYLE = {"text": TEXT_PRIMARY, "title": "#e8b85a", "bg": "#0f1012"}
CLEAR_PNG = "button_transparent.png"   # boutons Afficher/Masquer : 4 × 4 px, alpha 1/255 (un pixel
#                                        d'alpha 0 ne capte pas le clic)


def units(x: int, y: int, w: int, h: int) -> dict[str, str]:
    """Pixels -> unités Tableau (1/100 000 de la largeur et de la hauteur)."""
    return {"x": str(round(x * 100000 / W)), "y": str(round(y * 100000 / H)),
            "w": str(round(w * 100000 / W)), "h": str(round(h * 100000 / H))}


def zone_style(parent: ET.Element, bg: str | None = None, border: str | None = None,
               padding: int = 0) -> None:
    st = ET.SubElement(parent, "zone-style")
    fmt = [("border-color", border or "#000000"), ("border-style", "solid" if border else "none"),
           ("border-width", "1" if border else "0"), ("margin", "0"), ("padding", str(padding))]
    if bg:
        fmt.append(("background-color", bg))
    for attr, value in fmt:
        ET.SubElement(st, "format", {"attr": attr, "value": value})


def formatted_text(zone: ET.Element, lines: list, size: int = 10) -> None:
    ft = ET.SubElement(zone, "formatted-text")
    for i, line in enumerate(lines):
        if i:
            ET.SubElement(ft, "run").text = "Æ\n"
        if line is None:
            continue
        key, rest = line
        if True:
            if key:
                ET.SubElement(ft, "run", {"fontcolor": TEXT_PRIMARY, "fontname": "Tableau Semibold",
                                          "fontsize": str(size)}).text = key
            if rest:
                ET.SubElement(ft, "run", {"fontcolor": TEXT_SECONDARY, "fontname": "Tableau Book",
                                          "fontsize": str(size)}).text = rest


class Ctx:
    """Ce dont les tableaux de bord ont besoin dans le classeur déjà construit."""

    def __init__(self, root: Path, info: dict, param_ids: dict, param_cols: dict, stable_uuid, field_instance):
        self.root, self.info, self.param_ids, self.param_cols = root, info, param_ids, param_cols
        self.stable_uuid, self.field_instance = stable_uuid, field_instance
        self.coords = json.loads((root / "tableau" / "layout_coords.json").read_text(encoding="utf-8"))

    def instance(self, src: str, field: str) -> tuple[str, str, ET.Element]:
        """(nom complet [ds].[instance], nom d'instance, colonne de dépendance)."""
        internal, inst, dep = self.field_instance(field, self.info[src])
        return f"[{self.info[src]['name']}].{inst}", inst, copy.deepcopy(dep)


def build_shared_views(wb: ET.Element, ctx: Ctx) -> None:
    views = ET.SubElement(wb, "shared-views")
    for src, fields in SHARED_FILTERS.items():
        ds = ctx.info[src]["name"]
        sv = ET.SubElement(views, "shared-view", {"name": ds})
        ET.SubElement(ET.SubElement(sv, "datasources"), "datasource", {"caption": src, "name": ds})
        deps = ET.SubElement(sv, "datasource-dependencies", {"datasource": ds})
        cols, insts = {}, []
        for f in fields:
            full, inst, dep = ctx.instance(src, f)
            cols[dep.get("name")] = dep
            d, _, t = f.split(":")
            insts.append({"column": dep.get("name"), "derivation": "None", "name": inst, "pivot": "key",
                          "type": "nominal"})
        for name in sorted(cols):
            deps.append(cols[name])
        for i in insts:
            ET.SubElement(deps, "column-instance", i)
        for f in fields:
            full, inst, _ = ctx.instance(src, f)
            flt = ET.SubElement(sv, "filter", {"class": "categorical", "column": full})
            ET.SubElement(flt, "groupfilter", {"function": "level-members", "level": inst,
                                               "user:ui-enumeration": "all", "user:ui-marker": "enumerate"})


def control_style(style: ET.Element, kind: str) -> None:
    """Mise en forme des cartes (Mise en forme → Filtres / Paramètres) : kind = quick-filter (style de
    la feuille qui porte les filtres) ou parameter-ctrl (style du tableau de bord), relevé dans Tableau."""
    rule = ET.SubElement(style, "style-rule", {"element": kind})
    ET.SubElement(rule, "format", {"attr": "color", "value": CONTROL_STYLE["text"]})
    ET.SubElement(rule, "format", {"attr": "background-color", "value": CONTROL_STYLE["bg"]})
    rule = ET.SubElement(style, "style-rule", {"element": kind + "-title"})
    ET.SubElement(rule, "format", {"attr": "color", "value": CONTROL_STYLE["title"]})


def write_clear_png(path: Path) -> None:
    """PNG 4 × 4 quasi transparent (RGBA, alpha 1/255), sans dépendance."""
    import struct
    import zlib

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + b"\x00\x00\x00\x01" * 4 for _ in range(4))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 4, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def hide(zone: ET.Element) -> None:
    """État « masqué » d'un conteneur Afficher/Masquer : le conteneur et tous ses enfants."""
    for z in zone.iter("zone"):
        z.set("hidden-by-user", "true")


def nav_button(z: ET.Element, ctx: Ctx, target: str) -> None:
    """Bouton Navigation transparent (le visuel est dessiné dans le fond PNG)."""
    btn = ET.SubElement(z, "button", {
        "action": f'tabdoc:goto-sheet window-id="{ctx.stable_uuid("window", target)}"',
        "button-type": "text"})
    vs = ET.SubElement(btn, "button-visual-state")
    ET.SubElement(vs, "button-caption-font-style", {"fontcolor": TRANSPARENT,
                                                    "fontname": "Tableau Bold", "fontsize": "1"})
    ET.SubElement(vs, "format", {"attr": "background-color", "value": TRANSPARENT})
    zone_style(z)


def intro_url() -> str:
    url = os.environ.get("COLTAN_INTRO_URL") or INTRO_VIDEO_URL
    if "VOTRE-COMPTE" in url:
        print("[04] ATTENTION accueil : INTRO_VIDEO_URL n'est pas renseignée (scripts/twb_dashboards.py), "
              "la vidéo ne s'affichera pas")
    return url + INTRO_PLAYER_QUERY


def build_intro(dbs: ET.Element, wins: ET.Element, ctx: Ctx) -> None:
    """Tableau de bord d'accueil : fond, vidéo (objet Page Web) et boutons Navigation."""
    dash, page, bg = INTRO
    coords = {z["id"]: z for z in ctx.coords[page]}
    bg_dir = ctx.root / "assets" / "backgrounds_png"
    db = ET.SubElement(dbs, "dashboard", {"enable-sort-zone-taborder": "true", "name": dash})
    ET.SubElement(db, "style")
    ET.SubElement(db, "size", {"maxheight": str(H), "maxwidth": str(W), "minheight": str(H),
                               "minwidth": str(W), "sizing-mode": "fixed"})
    zones = ET.SubElement(db, "zones")
    next_id = iter(range(3, 1000))

    def zone(attrs: dict, zid: str | None = None) -> ET.Element:
        xywh = (0, 0, W, H) if zid is None else tuple(coords[zid][k] for k in ("x", "y", "w", "h"))
        return ET.SubElement(zones, "zone", {**attrs, "id": str(next(next_id)), **units(*xywh)})

    zone({"is-centered": "0", "is-scaled": "1", "param": (bg_dir / bg).as_posix(), "type-v2": "bitmap"})
    zone_style(zone({"param": intro_url(), "type-v2": "web"}, "intro_video"))
    # Bouton Navigation image, au-dessus de la vidéo (l'ordre des zones est l'ordre des calques)
    z = zone({"type-v2": "dashboard-object"}, "intro_cta")
    btn = ET.SubElement(z, "button", {
        "action": f'tabdoc:goto-sheet window-id="{ctx.stable_uuid("window", DASHBOARDS[0][0])}"'})
    ET.SubElement(ET.SubElement(btn, "button-visual-state"), "image-path").text = (bg_dir / INTRO_CTA_PNG).as_posix()
    zone_style(z)
    ET.SubElement(db, "simple-id", {"uuid": ctx.stable_uuid("dashboard", dash)})

    # Première fenêtre du classeur, active à l'enregistrement : la vue qui s'ouvre sur Tableau Public
    win = ET.SubElement(wins, "window", {"class": "dashboard", "maximized": "true", "name": dash})
    ET.SubElement(win, "viewpoints")
    ET.SubElement(win, "active", {"id": "-1"})
    ET.SubElement(win, "simple-id", {"uuid": ctx.stable_uuid("window", dash)})


def build_dashboards(wb: ET.Element, wins: ET.Element, ctx: Ctx) -> int:
    """Ajoute <dashboards> et les fenêtres ; renvoie le nombre de boutons Afficher/Masquer."""
    dbs = ET.SubElement(wb, "dashboards")
    build_intro(dbs, wins, ctx)
    bg_dir = ctx.root / "assets" / "backgrounds_png"
    clear_png = bg_dir / CLEAR_PNG
    write_clear_png(clear_png)
    n_toggles = 0
    for dash, page, bg, overlay, sheet_zones in DASHBOARDS:
        coords = {z["id"]: z for z in ctx.coords[page]}
        db = ET.SubElement(dbs, "dashboard", {"enable-sort-zone-taborder": "true", "name": dash})
        control_style(ET.SubElement(db, "style"), "parameter-ctrl")
        ET.SubElement(db, "size", {"maxheight": str(H), "maxwidth": str(W), "minheight": str(H),
                                   "minwidth": str(W), "sizing-mode": "fixed"})
        host = FILTER_HOST.get(page)
        dsx = ET.SubElement(db, "datasources")
        ET.SubElement(dsx, "datasource", {"caption": "Paramètres", "name": "Parameters"})
        ipis = ctx.info["Mines IPIS"]
        if host:
            ET.SubElement(dsx, "datasource", {"caption": "Mines IPIS", "name": ipis["name"]})
        pdeps = ET.SubElement(db, "datasource-dependencies", {"datasource": "Parameters"})
        pdeps.append(copy.deepcopy(ctx.param_cols["Année"]))
        if host or page in LEGENDS:
            ideps = ET.SubElement(db, "datasource-dependencies", {"datasource": ipis["name"]})
            fields = SHARED_FILTERS["Mines IPIS"] + [f for *_, f in LEGENDS.get(page, [])]
            cols, insts = {}, {}
            for f in fields:
                full, inst, dep = ctx.instance("Mines IPIS", f)
                cols[dep.get("name")] = dep
                insts[inst] = {"column": dep.get("name"), "derivation": "None", "name": inst,
                               "pivot": "key", "type": "nominal"}
            for name in sorted(cols):
                ideps.append(cols[name])
            for inst in sorted(insts):
                ET.SubElement(ideps, "column-instance", insts[inst])

        zones = ET.SubElement(db, "zones")
        next_id = iter(range(3, 1000))

        def zone(attrs: dict, xywh: tuple, parent: ET.Element = zones) -> ET.Element:
            return ET.SubElement(parent, "zone", {**attrs, "id": str(next(next_id)), **units(*xywh)})

        def xywh(zid: str) -> tuple:
            z = coords[zid]
            return z["x"], z["y"], z["w"], z["h"]

        # 1. Fond
        zone({"is-centered": "0", "is-scaled": "1", "param": (bg_dir / bg).as_posix(), "type-v2": "bitmap"},
             (0, 0, W, H))
        # 2. Feuilles (titre masqué, fond transparent, marges 0)
        viewpoints = []
        for zid, names in sheet_zones.items():
            for name in names:
                z = zone({"name": name, "show-title": "false"}, xywh(zid))
                zone_style(z)
                viewpoints.append(name)
        for zid, sheet, kind, field in LEGENDS.get(page, []):
            full, _, _ = ctx.instance("Mines IPIS", field)
            z = zone({"name": sheet, "param": full, "type-v2": kind}, xywh(zid))
            zone_style(z)
        if page == "page4":   # texte méthodologique (objet Texte statique)
            z = zone({"type-v2": "text"}, xywh("p4_method"))
            formatted_text(z, METHOD_TEXT)
            zone_style(z)
        # 3. Navigation (boutons transparents : les onglets sont dessinés dans le fond)
        for i, (target, *_rest) in enumerate(DASHBOARDS, start=1):
            nav_button(zone({"type-v2": "dashboard-object"}, xywh(f"nav_tab_{i}")), ctx, target)
        nav_button(zone({"type-v2": "dashboard-object"}, xywh("nav_home")), ctx, INTRO[0])   # logo
        # 4. Panneau Filtres (masqué au départ)
        px, py, pw, ph = xywh("dzv_filters_panel")
        panel = zone({"param": "vert", "type-v2": "layout-flow"}, (px, py, pw, ph))
        pad, y = 16, py + 16
        t = zone({"type-v2": "text"}, (px + pad, y, pw - 2 * pad, 28), panel)
        ft = ET.SubElement(t, "formatted-text")
        ET.SubElement(ft, "run", {"fontcolor": TEXT_PRIMARY, "fontname": "Tableau Semibold",
                                  "fontsize": "15"}).text = "Filtres"
        zone_style(t)
        y += 36
        p = zone({"mode": "compact", "param": f"[Parameters].[{ctx.param_ids['Année']}]",
                  "type-v2": "paramctrl"}, (px + pad, y, pw - 2 * pad, 52), panel)
        zone_style(p)
        y += 60
        if host:
            for f in SHARED_FILTERS["Mines IPIS"]:
                full, _, _ = ctx.instance("Mines IPIS", f)
                c = zone({"mode": "checkdropdown", "name": host, "param": full, "type-v2": "filter",
                          "values": "database"}, (px + pad, y, pw - 2 * pad, 52), panel)
                zone_style(c)
                y += 60
        zone_style(panel, bg=PANEL_BG, border=PANEL_BORDER, padding=pad)
        hide(panel)
        # 5. Overlay d'aide (masqué au départ)
        ov = zone({"param": "vert", "type-v2": "layout-flow"}, xywh("dzv_help_overlay"))
        img = zone({"is-centered": "0", "is-scaled": "1", "param": (bg_dir / overlay).as_posix(),
                    "type-v2": "bitmap"}, xywh("dzv_help_overlay"), ov)
        zone_style(img)
        zone_style(ov)
        hide(ov)
        # 6. Boutons Afficher/Masquer transparents, au-dessus de tout (le bouton Aide referme l'overlay)
        window_id = ctx.stable_uuid("window", dash)
        for target, zid in ((panel, "btn_filters"), (ov, "btn_help")):
            z = zone({"type-v2": "dashboard-object"}, xywh(zid))
            # active-visual-state-index 1 : état « masqué » (sinon le bouton croit le conteneur affiché)
            btn = ET.SubElement(z, "button", {"action": "", "active-visual-state-index": "1"})
            ET.SubElement(btn, "toggle-action").text = (
                f'tabdoc:toggle-button-click-action window-id="{window_id}" zone-id="{z.get("id")}" '
                f'zone-ids=[{target.get("id")}]')
            for _state in ("affiché", "masqué"):
                vs = ET.SubElement(btn, "button-visual-state")
                ET.SubElement(vs, "image-path").text = clear_png.as_posix()
            zone_style(z)
            n_toggles += 1
        ET.SubElement(db, "simple-id", {"uuid": ctx.stable_uuid("dashboard", dash)})

        # Fenêtre du tableau de bord (l'accueil, construit avant, s'ouvre au lancement)
        attrs = {"class": "dashboard", "name": dash}
        win = ET.SubElement(wins, "window", attrs)
        vps = ET.SubElement(win, "viewpoints")
        for name in sorted(set(viewpoints)):
            # Ajustement « Vue entière » : pas de barre de défilement dans les zones
            vp = ET.SubElement(vps, "viewpoint", {"name": name})
            ET.SubElement(vp, "zoom", {"type": "entire-view"})
        ET.SubElement(win, "active", {"id": "-1"})
        ET.SubElement(win, "simple-id", {"uuid": window_id})
    return n_toggles
