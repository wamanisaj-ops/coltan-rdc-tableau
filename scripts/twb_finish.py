"""
twb_finish.py — Finitions des feuilles (étape 3 du guide), appelé par 04_build_twb.py.

Pour chaque feuille :
  * polices du Design System (Tableau Book / Semibold / Bold, FORMULAS.md §12), texte en #A39E93 ;
  * quadrillage, lignes de zéro, séparateurs et graduations à « Aucun » ;
  * libellés de champs masqués (« Rank », « Col »… au-dessus des en-têtes) ;
  * axes fixes, masqués ou logarithmiques, en-têtes masqués ;
  * indicateur « N valeurs null » masqué ;
  * texte mis en forme des feuilles Texte (KPI, légendes, synthèse) : TEXTES.md ;
  * couleur, taille et opacité des marques sans champ de couleur.

Les noms d'attributs sont ceux qu'écrit Tableau Public 2026.3 (relevés dans tabfileformat.dll et
contrôlés dans l'application). Un libellé est une liste de lignes ; une ligne, une liste de segments
(texte, style). Un texte entre accolades est un champ de la feuille : {usr:Part RDC:qk}.
Un paramètre cité tel quel dans un texte de feuille reste vide dans Tableau Public 2026.3 : passer par
un champ calculé ([Année Choisie], [Année Waffle]).
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

GOLD_L, EARTH, GREY, IVORY = "#e8b85a", "#c85a32", "#a39e93", "#f4f2ee"
TRANSPARENT = "#00000000"
NBSP = " "

# Styles de texte : (police, taille en pt, couleur)
HERO = ("Tableau Bold", 24, IVORY)          # KPI héros
HERO_GOLD = ("Tableau Bold", 24, GOLD_L)    # KPI 1 et chiffres mis en avant
BIG = ("Tableau Bold", 15, GOLD_L)          # chiffres de la synthèse
UP = ("Tableau Semibold", 11, GOLD_L)       # variation positive
DOWN = ("Tableau Semibold", 11, EARTH)      # variation négative
STRONG = ("Tableau Semibold", 10, GOLD_L)   # valeur dans une phrase
BODY = ("Tableau Book", 10, IVORY)
NOTE = ("Tableau Book", 9, GREY)
LABEL = ("Tableau Semibold", 9, IVORY)      # libellés des nœuds du Sankey
EVENT = ("Tableau Semibold", 9, GOLD_L)     # jalons de la courbe

AXIS_FONT = ("Tableau Book", 9, GREY)       # axes, en-têtes, légendes

# Haut de l'axe Y de la courbe (t) : la barre de jalon monte jusque-là, les deux feuilles
# superposées partagent les mêmes axes fixes
TIMELINE_Y_MAX = 2800
TIMELINE_X = (2004, 2025)     # Year est entier : Tableau arrondit les bornes de l'axe


def var_runs(field: str) -> list:
    """Variation colorée selon le signe : deux champs (hausse, baisse), un seul est non nul."""
    return [(f"{{usr:{field} Hausse:qk}}", UP), (f"{{usr:{field} Baisse:qk}}", DOWN)]


# ---------------------------------------------------------------------------
# Finitions par feuille
#   label  : texte mis en forme (feuilles Texte, ou étiquettes de marques)
#   align  : (horizontal, vertical) du texte
#   axes   : {champ: {min, max, hide, log, title}}
#   hide_headers : champs discrets dont l'en-tête est masqué
#   mark   : {color, opacity (0-100), size}
#   nulls  : True = garder l'indicateur « N valeurs null » (masqué par défaut)
# ---------------------------------------------------------------------------
FINISH = {
    "P1 KPI Part": {"align": ("left", "center"), "label": [
        [("{usr:Part RDC:qk}", HERO_GOLD)] + var_runs("Var Part RDC")]},
    "P1 KPI Production": {"align": ("left", "center"), "label": [
        [("{usr:Prod RDC:qk}", HERO)] + var_runs("Var Prod RDC")]},
    "P1 KPI Exports": {"align": ("left", "center"), "label": [
        [("{usr:Valeur Export M USD:qk}", HERO)] + var_runs("Var Valeur Export")]},
    "P1 KPI Sites": {"align": ("left", "center"), "label": [
        [("{usr:Nb Sites:qk}", HERO), (NBSP * 2 + "sites · IPIS", NOTE)]]},
    "P1 Carte": {},
    "P1 Waffle": {"hide_headers": ["none:Col:ok", "none:Ligne Affichage:ok"],
                  "mark": {"fixed_size": True, "size": 1.5}},
    "P1 Waffle Légende": {"align": ("left", "center"), "label": [
        [("{usr:Part RDC Waffle:qk}", HERO_GOLD)],
        [("de la production minière mondiale de tantale", BODY)],
        [("vient de RD Congo en ", BODY), ("{usr:Année Waffle:qk}", BODY), (".", BODY)],
        [("", NOTE)],
        [("Carrés dorés : RD Congo · carrés bruns : reste du monde", NOTE)]]},
    "P1 Top 5": {"hide_headers": ["none:Rank:ok"],
                 "axes": {"sum:Production_t:qk": {"hide": True}},
                 "label": [[("{sum:Production_t:qk}", ("Tableau Semibold", 9, IVORY))]]},
    # « P2 Courbe » : double axe. L'axe de gauche (jalons) porte les graduations en t, l'axe de l'aire
    # (à droite) est masqué : mêmes bornes fixes.
    "P2 Aire": {"axes": {"none:Year:qk": {"min": TIMELINE_X[0], "max": TIMELINE_X[1], "title": ""},
                         "sum:Production_t:qk": {"min": 0, "max": TIMELINE_Y_MAX, "hide": True}},
                "mark": {"opacity": 100}},       # opaque : les barres de jalons ne traversent pas l'aire
    "P2 Jalons": {"axes": {"none:Year:qk": {"min": TIMELINE_X[0], "max": TIMELINE_X[1], "title": ""},
                           "usr:Repère Jalon:qk": {"min": 0, "max": TIMELINE_Y_MAX, "title": ""}},
                  "mark": {"color": GOLD_L, "opacity": 40, "size": 0.03},
                  "label": [[("{attr:Event_Label:nk}", EVENT)]]},
    "P2 Donut Provinces": {"mark": {"fixed_size": True, "size": 2},
                           "label": [[("{none:Province:nk}", NOTE)], [("{sum:Production_t:qk}", LABEL)]]},
    "P2 Donut Mode": {"mark": {"fixed_size": True, "size": 2},
                      "label": [[("{none:Mode:nk}", NOTE)], [("{sum:Production_t:qk}", LABEL)]]},
    "P2 À retenir": {"align": ("left", "top"), "label": [
        [("En ", BODY), ("{usr:Année Choisie:qk}", BODY), (", la RD Congo a produit ", BODY),
         ("{usr:Prod RDC:qk}", STRONG), (" de tantale, soit ", BODY), ("{usr:Part RDC:qk}", STRONG),
         (" de l'offre mondiale (", BODY), ("{usr:Var Prod RDC:qk}", STRONG), (" sur un an).", BODY)]]},
    # « P3 Sankey » : double axe, rubans puis libellés (mêmes bornes fixes, axes masqués)
    "P3 Sankey Rubans": {"axes": {"avg:X:qk": {"min": -0.02, "max": 2.45, "hide": True},
                                  "avg:Y:qk": {"min": 0, "max": 1, "hide": True}},
                         "mark": {"opacity": 75}},
    "P3 Sankey Libellés": {"label_align": "right", "mark": {"opacity": 0, "size": 0.05},
                           "axes": {"avg:Y Libellé:qk": {"min": 0, "max": 1, "hide": True}},
                           "label": [[("{none:Node:nk}", LABEL), (NBSP + "·" + NBSP, NOTE), ("{avg:Value_t:qk}", NOTE)]]},
    "P3 Prix Export": {"align": ("left", "center"), "label": [
        [("{usr:Valeur Étape 1:qk}", HERO)],
        [("de concentré exporté par la RDC", BODY)],
        [("UN Comtrade 2024 · SH 261590", NOTE)]]},
    "P3 Prix Brut": {"align": ("left", "center"), "label": [
        [("{usr:Valeur Étape 3:qk}", HERO)],
        [("de tantale brut ou en poudre", BODY)],
        [("Valeur des imports US 2024 · SH 810320", NOTE)]]},
    "P3 Smartphone": {"align": ("left", "center"), "label": [
        [("{usr:Valeur Étape 4:qk}", HERO), (NBSP * 2 + "soit ", UP), ("{usr:Valeur Étape 5:qk}", UP)],
        [("de tantale : moins d'un centime de métal", BODY)],
        [("Un iPhone analysé (Univ. de Plymouth, 2019)", NOTE)]]},
    "P3 Multiplicateur": {"align": ("left", "center"), "label": [
        [("{usr:Valeur Étape 6:qk}", HERO_GOLD)],
        [("entre le kilo exporté et le kilo de métal", BODY)],
        [("Ordre de grandeur, produits différents", NOTE)]]},
    "P4 Bulles": {"axes": {"avg:Jitter:qk": {"min": -0.6, "max": 0.6, "hide": True},
                           "avg:Workers:qk": {"log": True, "title": "Nombre de creuseurs (échelle log)"}},
                  "mark": {"opacity": 70}},
    "P4 Synthèse": {"align": ("left", "center"), "label": [
        [("{usr:Nb Sites:qk}", BIG), (NBSP * 2 + "sites de coltan recensés par l'IPIS dans l'est de la RDC.", BODY)],
        [("", NOTE)],
        [("{usr:% Sites Présence Armée:qk}", BIG), (NBSP * 2 + "présentent une ingérence armée à la dernière visite.", BODY)],
        [("", NOTE)],
        [("{usr:Creuseurs Zones Armées:qk}", BIG), (NBSP * 2 + "des creuseurs travaillent sur un site sous ingérence armée.",
                                                    BODY)],
        [("", NOTE)],
        [("{usr:% Sites Coltan Tracés:qk}", BIG), (NBSP * 2 + "seulement sont couverts par la traçabilité (ITSCI, BSP).",
                                                   BODY)]]},
}


# ---------------------------------------------------------------------------
# Infobulles (TEXTES.md, FORMULAS.md §5 à §11) : le fond de l'infobulle est fixé par Tableau (clair),
# d'où un texte sombre. Liste vide = pas d'infobulle (feuilles de texte et décoratives).
# ---------------------------------------------------------------------------
TT_TITLE = ("Tableau Semibold", 12, "#333333")
TT_BODY = ("Tableau Book", 11, "#333333")
TT_VALUE = ("Tableau Semibold", 11, "#333333")
TT_SOURCE = ("Tableau Book", 9, "#6b6b6b")


def tt_kpi(*lines: str) -> list:
    *body, source = lines
    return [[(t, TT_BODY)] for t in body] + [[(source, TT_SOURCE)]]


def tt_site(extra: list) -> list:
    """Site minier IPIS (carte et bulles)."""
    return [[("{none:Site_Name:nk}", TT_TITLE)],
            [("{none:Territory:nk}", TT_BODY), (", ", TT_BODY), ("{none:Province:nk}", TT_BODY)],
            [("Minerai principal : ", TT_BODY), ("{none:Primary_Mineral:nk}", TT_VALUE)],
            [("{sum:Workers:qk}", TT_VALUE), (" creuseurs · dernière visite ", TT_BODY),
             ("{none:Visit_Year:ok}", TT_BODY)],
            [("Traçabilité : ", TT_BODY), ("{none:Statut Traçabilité:nk}", TT_VALUE)],
            *extra,
            [("Source : IPIS – International Peace Information Service vzw", TT_SOURCE)]]


USGS = "Source : USGS, Mineral Commodity Summaries"
TOOLTIP = {
    "P1 KPI Part": tt_kpi("Part de la RDC dans la production minière mondiale de tantale",
                          "(t de tantale contenu).", USGS),
    "P1 KPI Production": tt_kpi("Tonnes de tantale contenu, production minière. 2025 = estimation USGS.",
                                "Pas de valeur RDC publiée séparément en 2006, 2007, 2009 et 2010.", USGS),
    "P1 KPI Exports": tt_kpi("Valeur des exports déclarés par la RDC, minerais de niobium,",
                             "tantale et vanadium (SH 261590). Disponible pour 2023–2024.",
                             "Source : UN Comtrade"),
    "P1 KPI Sites": tt_kpi("Sites miniers artisanaux visités par l'IPIS ou ses partenaires",
                           "(2009–2026), tous minerais.",
                           "Source : IPIS – International Peace Information Service vzw"),
    "P1 Carte": tt_site([]),
    "P1 Waffle": [[("{usr:Couleur Waffle:nk}", TT_TITLE)],
                  [("Chaque carré = 1 % de la production minière mondiale de tantale", TT_BODY)],
                  [(USGS, TT_SOURCE)]],
    "P1 Waffle Légende": [],
    "P1 Top 5": [[("{none:Country_FR:nk}", TT_TITLE)],
                 [("{sum:Production_t:qk}", TT_VALUE), (" de tantale en ", TT_BODY),
                  ("{usr:Année Choisie:qk}", TT_BODY)],
                 [(USGS, TT_SOURCE)]],
    "P2 Aire": [[("{none:Groupe Pays:nk}", TT_TITLE), (" · ", TT_BODY), ("{none:Year:qk}", TT_BODY)],
                  [("{sum:Production_t:qk}", TT_VALUE), (" de tantale contenu", TT_BODY)],
                  [(USGS, TT_SOURCE)]],
    "P2 Jalons": [[("{none:Year:qk}", TT_TITLE)], [("{attr:Event_Label:nk}", TT_BODY)]],
    "P2 Donut Provinces": [[("{none:Province:nk}", TT_TITLE)],
                           [("{sum:Production_t:qk}", TT_VALUE), (" de coltan (concentré)", TT_BODY)],
                           [("Source : CTCPM, Ministère des Mines de la RDC — Statistiques minières 2025",
                             TT_SOURCE)]],
    "P2 Donut Mode": [[("Production ", TT_TITLE), ("{none:Mode:nk}", TT_TITLE)],
                      [("{sum:Production_t:qk}", TT_VALUE), (" de coltan (concentré)", TT_BODY)],
                      [("Source : CTCPM, Ministère des Mines de la RDC — Statistiques minières 2025",
                        TT_SOURCE)]],
    "P2 À retenir": [],
    "P3 Sankey Rubans": [[("{none:Source:nk}", TT_TITLE), (" → ", TT_TITLE), ("{none:Target:nk}", TT_TITLE)],
                  [("{avg:Value_t:qk}", TT_VALUE), (" de concentré (", TT_BODY),
                   ("{avg:Share_Of_Source:qk}", TT_VALUE), (" du flux sortant)", TT_BODY)],
                  [("{none:Statut Lien:nk}", TT_BODY)],
                  [("Source : UN Comtrade 2024, SH 261590", TT_SOURCE)]],
    "P3 Sankey Libellés": [],
    "P3 Prix Export": tt_kpi("Prix de marché du minerai (tantalite) : 167 $/kg de Ta₂O₅ en 2024 (USGS).",
                             "Le concentré exporté contient une part variable d'oxyde :",
                             "les deux prix ne se comparent pas directement.",
                             "Sources : UN Comtrade 2024 · USGS, Mineral Commodity Summaries 2026"),
    "P3 Prix Brut": tt_kpi("Valeur unitaire des importations américaines de tantale brut",
                           "ou en poudre (SH 810320) : indicateur, pas un cours officiel.",
                           "Source : UN Comtrade 2024"),
    "P3 Smartphone": tt_kpi("Masse de tantale mesurée dans un iPhone broyé, valorisée",
                            "au prix du tantale brut.", "Un seul iPhone analysé : ordre de grandeur, non représentatif.",
                            "Source : Université de Plymouth (2019), rapporté par NotebookCheck"),
    "P3 Multiplicateur": tt_kpi("Rapport entre le prix du kilo de tantale brut et celui du kilo",
                                "de concentré exporté : ordre de grandeur, produits différents.",
                                "Sources : UN Comtrade · USGS"),
    "P4 Bulles": tt_site([[("Acteur armé : ", TT_BODY), ("{none:Armed_Actor_Type:nk}", TT_VALUE)]]),
    "P4 Synthèse": [],
}


def _fields(lines: list) -> list[str]:
    return [text[1:-1] for line in lines for text, _ in line if text.startswith("{") and text.endswith("}")]


def finish_for(spec: dict) -> dict:
    """Finitions d'une feuille ; à double axe, axes réunis de ses calques."""
    if not spec.get("layers"):
        return FINISH.get(spec["name"], {})
    axes = {}
    for layer in spec["layers"]:
        axes.update(FINISH.get(layer["name"], {}).get("axes", {}))
    return {"axes": axes}


def label_fields(spec: dict) -> list[str]:
    """Champs de la feuille cités dans le libellé."""
    return _fields(FINISH.get(spec["name"], {}).get("label", []))


def tooltip_fields(spec: dict) -> list[str]:
    """Champs de la feuille cités dans l'infobulle."""
    return _fields(TOOLTIP.get(spec["name"], []))


def write_text(parent: ET.Element, tag: str, lines: list, shelf: dict) -> None:
    """<customized-label> / <customized-tooltip> : lignes de segments (texte, style)."""
    # infobulle sans boutons de commande (« Inclure les boutons de commande » décoché)
    attrs = {"show-buttons": "false"} if tag == "customized-tooltip" else {}
    ft = ET.SubElement(ET.SubElement(parent, tag, attrs), "formatted-text")
    for i, line in enumerate(lines):
        if i:
            ET.SubElement(ft, "run").text = "Æ\n"
        for text, (font, size, color) in line:
            if text.startswith("{") and text.endswith("}"):
                key = text[1:-1]
                # un champ non agrégé passe en ATTR() sur la carte Infobulle (04_build_twb.py)
                key = key if key in shelf else "attr:" + key.split(":", 1)[1]
                text = f"<{shelf[key]}>"
            ET.SubElement(ft, "run", {"fontcolor": color, "fontname": font, "fontsize": str(size)}).text = text


def fmt(rule: ET.Element, attr: str, value, **kw) -> None:
    attrs = {"attr": attr}
    attrs.update({k.rstrip("_").replace("_", "-"): str(v) for k, v in kw.items()})
    attrs["value"] = str(value)
    ET.SubElement(rule, "format", attrs)


def num(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else repr(float(v))


def table_style(style: ET.Element, spec: dict, shelf: dict, is_map: bool) -> None:
    """Règles de style de la feuille (à la suite de l'ombrage déjà écrit)."""
    fin = finish_for(spec)
    font, size, color = AXIS_FONT
    rule = ET.SubElement(style, "style-rule", {"element": "worksheet"})
    fmt(rule, "font-family", font)
    fmt(rule, "font-size", size)
    fmt(rule, "color", color)
    for scope in ("rows", "cols"):
        fmt(rule, "display-field-labels", "false", scope=scope)
    if not fin.get("nulls"):
        fmt(rule, "show-null-value-warning", "false")
    # Lignes : quadrillage, zéro, séparateurs de lignes / colonnes, graduations à « Aucun »
    for element in ("gridline", "zeroline", "table-div", "header-div"):
        rule = ET.SubElement(style, "style-rule", {"element": element})
        for scope in ("rows", "cols"):
            fmt(rule, "stroke-size", "0", scope=scope)
            fmt(rule, "line-visibility", "off", scope=scope)
    axis = ET.SubElement(style, "style-rule", {"element": "axis"})
    # graduations transparentes, règles de l'axe (trait le long de l'axe) à « Aucun »
    axis_formats = [("tick-color", TRANSPARENT, {}), ("stroke-size", "0", {}), ("line-visibility", "off", {})]
    # double axe : fold='true' sur l'axe de chaque mesure après la première (relevé dans Tableau)
    folded = spec["rows"][1:] if spec.get("layers") else []
    for f, a in fin.get("axes", {}).items():
        scope = "cols" if f in spec.get("cols", []) else "rows"
        field = shelf[f]
        enc = {"attr": "space", "class": "0", "field": field, "field-type": "quantitative"}
        if f in folded:
            enc["fold"] = "true"
        if "min" in a:
            enc.update({"max": num(a["max"]), "min": num(a["min"]), "range-type": "fixed"})
        if a.get("log"):
            enc["scale"] = "log"
        enc.update({"scope": scope, "type": "space"})
        if len(enc) > 6:
            ET.SubElement(axis, "encoding", enc)
        if a.get("hide"):
            axis_formats.append(("display", "false", {"class_": "0", "field": field, "scope": scope}))
        if "title" in a:
            axis_formats.append(("title", a["title"], {"class_": "0", "field": field, "scope": scope}))
    for attr, value, kw in axis_formats:              # Tableau écrit les <encoding> avant les <format>
        fmt(axis, attr, value, **kw)
    if is_map:
        return
    if fin.get("hide_headers"):
        rule = ET.SubElement(style, "style-rule", {"element": "header"})
        for f in fin["hide_headers"]:
            scope = "cols" if f in spec.get("cols", []) else "rows"
            fmt(rule, "display", "false", field=shelf[f], scope=scope)
        # sans cette règle « label », Tableau garde les libellés de l'en-tête (relevé dans l'application)
        rule = ET.SubElement(style, "style-rule", {"element": "label"})
        for f in fin["hide_headers"]:
            fmt(rule, "display", "false", field=shelf[f])
    if fin.get("align"):
        h, v = fin["align"]
        rule = ET.SubElement(style, "style-rule", {"element": "cell"})
        fmt(rule, "text-align", h)
        fmt(rule, "vertical-align", v)


def pane_extras(pane: ET.Element, spec: dict, shelf: dict) -> None:
    """Libellé mis en forme et style des marques (à la fin de <pane>)."""
    fin = FINISH.get(spec["name"], {})
    if spec["name"] in TOOLTIP:          # Tableau écrit l'infobulle avant le libellé
        write_text(pane, "customized-tooltip", TOOLTIP[spec["name"]], shelf)
    if fin.get("label"):
        write_text(pane, "customized-label", fin["label"], shelf)
    mark = fin.get("mark", {})
    if mark.get("fixed_size"):
        # taille absolue (curseur Taille) : <mark-sizing> juste après <mark>
        idx = list(pane).index(pane.find("mark")) + 1
        pane.insert(idx, ET.Element("mark-sizing", {"mark-sizing-setting": "marks-scaling-off"}))
    if not (fin.get("label") or mark or fin.get("label_align")):
        return
    pst = ET.SubElement(pane, "style")
    if fin.get("label_align"):
        # alignement des étiquettes de marques ; sur un cercle, « right » = texte à droite du point
        fmt(ET.SubElement(pst, "style-rule", {"element": "cell"}), "text-align", fin["label_align"])
    rule = ET.SubElement(pst, "style-rule", {"element": "mark"})
    if fin.get("label"):
        fmt(rule, "mark-labels-show", "true")
        fmt(rule, "mark-labels-cull", "false")
    if mark.get("color"):
        fmt(rule, "mark-color", mark["color"])
    if "opacity" in mark:
        fmt(rule, "mark-transparency", round(mark["opacity"] * 255 / 100))
    if "size" in mark:
        fmt(rule, "size", mark["size"])


def scale_for_preview(root: ET.Element, k: float) -> None:
    """Aperçu d'un écran à haute densité : Tableau Desktop y agrandit polices et marques (en points)
    mais pas la mise en page (en pixels). Les multiplier par k (96/144 pour un écran à 150 %) montre
    sur ce poste les proportions de Tableau Public en ligne."""
    for el in root.iter():
        if el.get("fontsize"):
            el.set("fontsize", str(max(1, round(float(el.get("fontsize")) * k))))
        if el.tag == "format" and el.get("attr") in ("font-size", "size") and el.get("value"):
            v = float(el.get("value")) * k
            el.set("value", str(max(1, round(v))) if el.get("attr") == "font-size" else f"{v:.4f}")
