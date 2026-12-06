"""
04_build_twb.py — Génère le classeur Tableau tableau/coltan_rdc.twb, prêt à ouvrir dans
Tableau Public Desktop (Fichier → Ouvrir).

Contenu généré :
  * 8 sources de données (1 fichier CSV chacune, sans relation entre tables) ;
  * le paramètre Année ;
  * les champs calculés de tableau/FORMULAS.md ;
  * les palettes « Coltan RDC » intégrées au classeur ;
  * une feuille vide « Contrôle » (pour vérifier les sources) et les 21 feuilles des graphiques ;
  * les 4 tableaux de bord 1440 × 900 (module twb_dashboards.py) ;
  * un extrait .hyper par source dans tableau/extraits/ (Tableau Public refuse les connexions
    directes) — créé avec tableauhyperapi.

Notes de format (Tableau Public 2026.3) : format moderne (manifeste, modèle objet), <layout> sans pourcentages ;
<extract> avec object-id. L'ancien format perdait les palettes de couleurs à la conversion.

Le script vérifie que chaque formule ne référence que des colonnes, champs calculés ou
paramètres existants dans sa source.

Usage : python scripts/04_build_twb.py      (après 01 et 02)
        python scripts/04_build_twb.py --apercu   -> tableau/apercu_150.twb : sur un écran réglé à 150 %,
        Tableau Desktop agrandit les polices mais pas la mise en page ; cet aperçu les réduit d'autant
        pour juger du rendu de Tableau Public en ligne (ne pas publier ce fichier).
"""

from __future__ import annotations

import copy
import hashlib
import re
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

import twb_dashboards as dash
import twb_finish as finish

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "tableau" / "coltan_rdc.twb"
EXTRACTS = ROOT / "tableau" / "extraits"   # extraits .hyper (Tableau Public exige des extraits)


def build_hyper(df: pd.DataFrame, path: Path) -> None:
    """Écrit df dans un extrait Tableau (.hyper), table [Extract].[Extract]."""
    from tableauhyperapi import (Connection, CreateMode, HyperProcess, Inserter, Nullability,
                                 SqlType, TableDefinition, TableName, Telemetry)
    sql = {"integer": SqlType.big_int(), "real": SqlType.double(),
           "boolean": SqlType.bool(), "string": SqlType.text()}
    types = [tableau_type(df[c]) for c in df.columns]
    table = TableDefinition(TableName("Extract", "Extract"),
                            [TableDefinition.Column(c, sql[t], Nullability.NULLABLE)
                             for c, t in zip(df.columns, types)])
    rows = []
    for rec in df.itertuples(index=False):
        row = []
        for v, t in zip(rec, types):
            if pd.isna(v):
                row.append(None)
            elif t == "integer":
                row.append(int(v))
            elif t == "real":
                row.append(float(v))
            elif t == "boolean":
                row.append(bool(v))
            else:
                row.append(str(v))
        rows.append(row)
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp:
        with Connection(hp.endpoint, str(path), CreateMode.CREATE_AND_REPLACE) as con:
            con.catalog.create_schema("Extract")
            con.catalog.create_table(table)
            with Inserter(con, table) as ins:
                ins.add_rows(rows)
                ins.execute()

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Paramètres  (caption -> définition)
# ---------------------------------------------------------------------------
PARAMS = {
    "Année": {"datatype": "integer", "value": "2024", "members": None},   # rempli avec les années
}

# ---------------------------------------------------------------------------
# Sources : (nom affiché, fichier CSV, champs calculés)
# Champ calculé : (caption, datatype, role, formule) — formules avec [Champ] et [Paramètre]
# role : "measure" (agrégé) ou "dimension"
# ---------------------------------------------------------------------------
M, D = "measure", "dimension"


def var_split(name: str) -> list[tuple]:
    """Variation scindée selon le signe, pour la colorer dans un même texte (FORMULAS.md §4)."""
    return [(f"{name} Hausse", "real", M, f"IF [{name}] >= 0 THEN [{name}] END"),
            (f"{name} Baisse", "real", M, f"IF [{name}] < 0 THEN [{name}] END")]


SOURCES = [
    ("Production", "world_production.csv", [
        ("Prod RDC", "real", M, "SUM(IF [Is_DRC] AND [Year] = [Année] THEN [Production_t] END)"),
        ("Prod RDC N-1", "real", M, "SUM(IF [Is_DRC] AND [Year] = [Année] - 1 THEN [Production_t] END)"),
        ("Prod Monde", "real", M, "SUM(IF [Year] = [Année] THEN [Production_t] END)"),
        ("Prod Monde N-1", "real", M, "SUM(IF [Year] = [Année] - 1 THEN [Production_t] END)"),
        ("Part RDC", "real", M, "[Prod RDC] / [Prod Monde]"),
        ("Part RDC N-1", "real", M, "[Prod RDC N-1] / [Prod Monde N-1]"),
        ("Var Prod RDC", "real", M,
         "IF [Prod RDC N-1] > 0 THEN ([Prod RDC] - [Prod RDC N-1]) / [Prod RDC N-1] END"),
        ("Var Part RDC", "real", M,
         "IF NOT ISNULL([Part RDC N-1]) THEN ([Part RDC] - [Part RDC N-1]) * 100 END"),
        ("Est Estimation", "boolean", M,
         "MAX(IF [Is_DRC] AND [Year] = [Année] AND [Is_Estimate] THEN 1 ELSE 0 END) = 1"),
        ("KPI Var Texte", "string", M,
         'IF ISNULL([Var Prod RDC]) THEN "—"\n'
         'ELSEIF [Var Prod RDC] >= 0 THEN "▲ +" + STR(ROUND([Var Prod RDC] * 100, 1)) + "%"\n'
         'ELSE "▼ " + STR(ROUND([Var Prod RDC] * 100, 1)) + "%"\nEND'),
        ("KPI Var Couleur", "string", M, 'IF [Var Prod RDC] >= 0 THEN "Hausse" ELSE "Baisse" END'),
        *var_split("Var Prod RDC"), *var_split("Var Part RDC"),
        ("Top 5 Filtre", "boolean", D, "[Year] = [Année] AND [Rank] <= 5"),
        ("Zéro", "integer", M, "MIN(0)"),
        # année choisie, à citer dans un texte (Tableau n'y affiche pas un paramètre)
        ("Année Choisie", "integer", M, "MIN([Year]) * 0 + [Année]"),
        ("Groupe Pays", "string", D, 'IF [Is_DRC] THEN "RD Congo" ELSE "Reste du monde" END'),
        # barre pleine hauteur : haut de l'axe Y fixe commun à « P2 Courbe » et « P2 Jalons »
        ("Repère Jalon", "integer", M,
         f"IF MAX(IIF([Show_Event], 1, 0)) = 1 THEN {finish.TIMELINE_Y_MAX} END"),
    ]),
    ("Waffle", "waffle_by_year.csv", [
        ("Filtre Année Waffle", "boolean", D, "[Year] = [Année]"),
        ("Couleur Waffle", "string", M,
         'IF MIN([Percentage]) <= MIN([DRC_Share_Rounded]) THEN "RD Congo" ELSE "Reste du monde" END'),
        ("Part RDC Waffle", "real", M, "MIN([DRC_Share])"),
        ("Année Waffle", "integer", M, "MIN([Year])"),   # la feuille est filtrée sur l'année choisie
        ("Ligne Affichage", "integer", D, "11 - [Row]"),   # remplissage du bas vers le haut
    ]),
    ("Exports", "drc_exports.csv", [
        ("Valeur Export M USD", "real", M,
         'SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total]\n'
         "    THEN [Value_USD] END) / 1000000"),
        ("Valeur Export N-1 M USD", "real", M,
         'SUM(IF [Year] = [Année] - 1 AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total]\n'
         "    THEN [Value_USD] END) / 1000000"),
        ("Var Valeur Export", "real", M,
         "IF [Valeur Export N-1 M USD] > 0\n"
         "THEN ([Valeur Export M USD] - [Valeur Export N-1 M USD]) / [Valeur Export N-1 M USD] END"),
        *var_split("Var Valeur Export"),
        ("Prix Export USD/kg", "real", M,
         'SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Value_USD] END)\n'
         '/ (SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Qty_t] END) * 1000)'),
        ("Écart Miroir", "real", M,
         'SUM(IF [Year] = [Année] AND CONTAINS([Flow_View], "miroir") AND [Is_Total] THEN [Qty_t] END)\n'
         '/ SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Qty_t] END)'),
    ]),
    ("Production coltan", "coltan_production_mode.csv", []),
    ("Chaîne de valeur", "value_chain.csv", [
        (f"Valeur Étape {i}", "real", M, f"MAX(IF [Step] = {i} THEN [Value] END)") for i in range(1, 7)
    ]),
    ("Prix", "tantalum_prices.csv", []),
    ("Mines IPIS", "ipis_mines_rdc.csv", [
        ("Nb Sites", "integer", M, "COUNTD([Site_ID])"),
        ("Statut Traçabilité", "string", D,
         'IF [Armed_Presence] AND NOT [Is_Traced] THEN "Ingérence armée · non tracé"\n'
         'ELSEIF [Armed_Presence] THEN "Ingérence armée · tracé"\n'
         'ELSEIF [Is_Traced] THEN "Sans ingérence · tracé"\n'
         'ELSE "Sans ingérence · non tracé"\nEND'),
        ("Visite Récente", "boolean", D, "[Visit_Year] >= 2020"),
        ("Province Groupe", "string", D, 'IF [Is_Focus_Province] THEN [Province] ELSE "Autres provinces" END'),
        ("Jitter", "real", M, "([Longitude] * 1000 - FLOOR([Longitude] * 1000)) - 0.5"),
        ("% Sites Présence Armée", "real", M, "SUM(IIF([Armed_Presence], 1, 0)) / COUNT([Site_ID])"),
        ("% Sites Coltan Tracés", "real", M,
         "SUM(IIF([Is_Coltan] AND [Is_Traced], 1, 0)) / SUM(IIF([Is_Coltan], 1, 0))"),
        ("% Sites 3T Tracés", "real", M, "SUM(IIF([Is_3T] AND [Is_Traced], 1, 0)) / SUM(IIF([Is_3T], 1, 0))"),
        ("Creuseurs Total", "real", M, "SUM([Workers])"),
        ("Creuseurs Zones Armées", "real", M, "SUM(IF [Armed_Presence] THEN [Workers] END) / SUM([Workers])"),
    ]),
    ("Sankey", "trade_sankey.csv", [
        ("Couleur Sankey", "string", D,
         'IF [Element_Type] = "Node" THEN "Nœud"\n'
         'ELSEIF [Data_Status] = "estimation" THEN "Usages finaux (répartition mondiale)"\n'
         "ELSE [Target]\nEND"),
        ("Statut Lien", "string", D,
         'IF [Data_Status] = "estimation"\n'
         'THEN "Estimation : répartition mondiale des usages en 2020 (USGS) appliquée à cette destination"\n'
         'ELSE "Exports déclarés par la RDC — UN Comtrade"\nEND'),
        ("Y Libellé", "real", M,
         'IF [Element_Type] = "Node" AND [Point_Order] = 2 THEN {FIXED [Path_ID] : AVG([Y])} END'),
    ]),
]

PALETTES = [
    ("Coltan RDC — catégoriel", "regular", ["#C98B20", "#C85A32", "#E8B85A", "#A39E93", "#8A6A2E", "#5F4519"]),
    ("Coltan RDC — séquentiel or", "ordered-sequential", ["#241E17", "#5F4519", "#C98B20", "#E8B85A"]),
    ("Coltan RDC — divergent", "ordered-diverging", ["#C85A32", "#241E17", "#E8B85A"]),
]

TABLEAU_FUNCS = {"SUM", "MIN", "MAX", "AVG", "COUNT", "COUNTD", "IF", "THEN", "ELSE", "ELSEIF", "END",
                 "AND", "OR", "NOT", "ISNULL", "IIF", "STR", "ROUND", "CONTAINS", "FLOOR", "FIXED",
                 "TRUE", "FALSE"}


def log(msg: str) -> None:
    print(f"[04] {msg}")


def short_id(*parts: str) -> str:
    return hashlib.sha1("|".join(parts).encode()).hexdigest()[:28]


def tableau_type(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_integer_dtype(series):
        return "integer"
    if pd.api.types.is_float_dtype(series):
        return "real"
    return "string"


def translate(formula: str, calc_ids: dict[str, str], param_ids: dict[str, str],
              columns: set[str], source: str, caption: str) -> str:
    """Remplace [Caption] par les noms internes Tableau et vérifie chaque référence."""
    def repl(m: re.Match) -> str:
        name = m.group(1)
        if name in calc_ids:
            return f"[{calc_ids[name]}]"
        if name in param_ids:
            return f"[Parameters].[{param_ids[name]}]"
        if name in columns:
            return f"[{name}]"
        raise ValueError(f"{source} / {caption} : référence inconnue [{name}]")
    # Ne pas toucher au texte entre guillemets
    parts = re.split(r'("(?:[^"]|"")*")', formula)
    return "".join(p if p.startswith('"') else re.sub(r"\[([^\]]+)\]", repl, p) for p in parts)


# ---------------------------------------------------------------------------
# Feuilles
# Champ : "dérivation:Nom:type" — dérivation none|sum|avg|min|max|ctd|usr|attr
#         (usr = champ calculé déjà agrégé), type nk (discret) | ok (ordinal) | qk (continu)
# ---------------------------------------------------------------------------
# MapboxVectorStylesAndLayers : sans cette entrée, Tableau ignore le style de fond (map-style) des cartes
# Tableaux de bord : boutons Navigation (BasicButton*), boutons Afficher/Masquer (CollapsiblePane)
# et fonds transparents (*BackgroundTransparency)
MANIFEST = ["AccessibleZoneTabOrder", "AnimationOnByDefault", "BasicButtonObject", "BasicButtonObjectTextSupport",
            "CollapsiblePane", "MapboxVectorStylesAndLayers", "MarkAnimation",
            "ObjectModelEncapsulateLegacy", "ObjectModelExtractV2", "ObjectModelTableType",
            "SchemaViewerObjectModel", "SheetIdentifierTracking",
            "VConnDownstreamExtractsWithWarnings", "WindowsPersistSimpleIdentifiers",
            "WorksheetBackgroundTransparency", "ZoneBackgroundTransparency"]
OBJECT_ID = "Migrated Data"
REMOTE_TYPE = {"integer": "20", "real": "5", "string": "129", "boolean": "11"}
GEO_ROLES = {"Latitude": "[Geographical].[Latitude]", "Longitude": "[Geographical].[Longitude]"}
# Fond de carte : « Tableau » = Mapbox intégré (Mapsources/Tableau.tms). Un nom vide désactive le
# fond de carte et Tableau dessine alors un simple nuage de points Longitude × Latitude.
MAP_SOURCE = "Tableau"
MAP_STYLE = "dark"          # Carte → Cartes d'arrière-plan → Foncé
DIMENSION_NUMERICS = {"Year", "Row", "Col", "Rank", "Step", "Point_Order", "Visit_Year"}
DERIV = {"none": "None", "sum": "Sum", "avg": "Avg", "min": "Min", "max": "Max",
         "ctd": "CountD", "usr": "User", "attr": "Attribute"}
FTYPE = {"nk": "nominal", "ok": "ordinal", "qk": "quantitative"}

# Couleurs par valeur (Design System, FORMULAS.md §5 à §10) — source -> champ -> {valeur: couleur}
GOLD, GOLD_L, EARTH, COPPER, GREY, BRONZE, IVORY = ("#C98B20", "#E8B85A", "#C85A32", "#5F4519",
                                                     "#A39E93", "#8A6A2E", "#F4F2EE")
COLORS = {
    "Production": {
        "none:Is_DRC:nk": {True: GOLD, False: GREY},
        "none:Groupe Pays:nk": {"RD Congo": GOLD, "Reste du monde": COPPER},
    },
    "Waffle": {"usr:Couleur Waffle:nk": {"RD Congo": GOLD, "Reste du monde": COPPER}},
    "Production coltan": {
        "none:Province:nk": {"Tanganyika": GOLD, "Maniema": GOLD_L, "Haut-Lomami": EARTH,
                             "Sud-Kivu": BRONZE, "Nord-Kivu": COPPER},
        "none:Mode:nk": {"Artisanale": GOLD, "Industrielle": COPPER},
    },
    "Mines IPIS": {"none:Statut Traçabilité:nk": {
        "Ingérence armée · non tracé": EARTH, "Ingérence armée · tracé": GOLD_L,
        "Sans ingérence · tracé": GOLD, "Sans ingérence · non tracé": GREY}},
    "Sankey": {"none:Couleur Sankey:nk": {
        "Nœud": IVORY, "Chine (raffinage)": GOLD, "Émirats arabes unis (négoce)": EARTH,
        "Maurice (négoce)": GOLD_L, "Mauritanie": GREY, "Autres destinations": COPPER,
        "Usages finaux (répartition mondiale)": "#4A443C"}},
}

# Formats des nombres (FORMULAS.md §4 et §9) — « * » = format personnalisé Tableau
VAR_PCT = "*▲ +0.0%;▼ -0.0%;● 0.0%"
VAR_PTS = '*▲ +0.0" pts";▼ -0.0" pts";● 0.0" pts"'
NB2 = "\u00a0\u00a0"   # variations des KPI : écartées du chiffre par deux espaces insécables
KPI_VAR_PCT = f'*"{NB2}"▲ +0.0%;"{NB2}"▼ -0.0%;"{NB2}"● 0.0%'
KPI_VAR_PTS = f'*"{NB2}"▲ +0.0" pts";"{NB2}"▼ -0.0" pts";"{NB2}"● 0.0" pts"'
FORMATS = {
    ("Production", "Year"): "*0",          # années sans séparateur de milliers (infobulles)
    ("Production", "Production_t"): '*#,##0" t"',
    ("Production", "Prod RDC"): '*#,##0" t"',
    ("Production", "Part RDC"): "p0.0%",
    ("Production", "Var Prod RDC"): VAR_PCT,
    ("Production", "Var Part RDC"): VAR_PTS,
    ("Production", "Var Prod RDC Hausse"): KPI_VAR_PCT,
    ("Production", "Var Prod RDC Baisse"): KPI_VAR_PCT,
    ("Production", "Var Part RDC Hausse"): KPI_VAR_PTS,
    ("Production", "Var Part RDC Baisse"): KPI_VAR_PTS,
    ("Production", "Repère Jalon"): '*#,##0" t"',
    ("Production", "Année Choisie"): "*0",
    ("Waffle", "Année Waffle"): "*0",     # axe identique à celui de « P2 Courbe »
    ("Waffle", "Part RDC Waffle"): "p0.0%",
    ("Exports", "Valeur Export M USD"): '*#,##0.0" M$"',
    ("Exports", "Var Valeur Export"): VAR_PCT,
    ("Exports", "Var Valeur Export Hausse"): KPI_VAR_PCT,
    ("Exports", "Var Valeur Export Baisse"): KPI_VAR_PCT,
    ("Exports", "Prix Export USD/kg"): '*#,##0.00" $/kg"',
    ("Production coltan", "Production_t"): '*#,##0.0" t"',
    ("Chaîne de valeur", "Valeur Étape 1"): '*#,##0.00" $/kg"',
    ("Chaîne de valeur", "Valeur Étape 3"): '*#,##0" $/kg"',
    ("Chaîne de valeur", "Valeur Étape 4"): '*"≈ "0" mg"',
    ("Chaîne de valeur", "Valeur Étape 5"): '*0.00" ¢"',
    ("Chaîne de valeur", "Valeur Étape 6"): '*"× "0',
    ("Mines IPIS", "Nb Sites"): "n#,##0",
    ("Mines IPIS", "% Sites Présence Armée"): "p0.0%",
    ("Mines IPIS", "% Sites Coltan Tracés"): "p0.0%",
    ("Mines IPIS", "% Sites 3T Tracés"): "p0.0%",
    ("Mines IPIS", "Creuseurs Zones Armées"): "p0.0%",
    ("Mines IPIS", "Creuseurs Total"): "n#,##0",
    ("Sankey", "Value_t"): '*#,##0" t"',
    ("Sankey", "Share_Of_Source"): "p0%",
    ("Mines IPIS", "Workers"): "n#,##0",
    ("Mines IPIS", "Visit_Year"): "*0",
}

# Noms affichés des colonnes brutes (titres des cartes de filtre, infobulles par défaut)
CAPTIONS = {("Mines IPIS", "Primary_Mineral"): "Minerai principal"}

ANNEE_WAFFLE = ("none:Filtre Année Waffle:nk", "true")

SHEETS = [
    {"name": "Contrôle", "source": None},
    # --- Page 1 ---------------------------------------------------------------------------
    {"name": "P1 KPI Part", "source": "Production", "mark": "Text",
     "text": ["usr:Part RDC:qk", "usr:Var Part RDC:qk"]},
    {"name": "P1 KPI Production", "source": "Production", "mark": "Text",
     "text": ["usr:Prod RDC:qk", "usr:Var Prod RDC:qk"]},
    {"name": "P1 KPI Exports", "source": "Exports", "mark": "Text",
     "text": ["usr:Valeur Export M USD:qk", "usr:Var Valeur Export:qk"]},
    {"name": "P1 KPI Sites", "source": "Mines IPIS", "mark": "Text", "text": ["usr:Nb Sites:qk"]},
    {"name": "P1 Carte", "source": "Mines IPIS", "mark": "Circle",
     "cols": ["avg:Longitude:qk"], "rows": ["avg:Latitude:qk"], "detail": ["none:Site_ID:nk"],
     "color": "none:Statut Traçabilité:nk", "size": "sum:Workers:qk",
     "tooltip": ["none:Site_Name:nk", "none:Province:nk", "none:Primary_Mineral:nk", "none:Visit_Year:ok"]},
    {"name": "P1 Waffle", "source": "Waffle", "mark": "Square",
     "cols": ["none:Col:ok"], "rows": ["none:Ligne Affichage:ok"],
     "color": "usr:Couleur Waffle:nk", "filters": [ANNEE_WAFFLE]},
    {"name": "P1 Waffle Légende", "source": "Waffle", "mark": "Text",
     "text": ["usr:Part RDC Waffle:qk"], "filters": [ANNEE_WAFFLE]},
    {"name": "P1 Top 5", "source": "Production", "mark": "Bar",
     "rows": ["none:Rank:ok", "none:Country_FR:nk"], "cols": ["sum:Production_t:qk"],
     "color": "none:Is_DRC:nk", "text": ["sum:Production_t:qk"],
     "filters": [("none:Top 5 Filtre:nk", "true")]},
    # --- Page 2 ---------------------------------------------------------------------------
    # Double axe : une seule feuille, pour que le survol atteigne la courbe (une feuille superposée
    # capterait la souris). Le 2ᵉ calque est dessiné devant : l'aire masque le bas des barres de jalons.
    {"name": "P2 Courbe", "source": "Production", "cols": ["none:Year:qk"], "layers": [
        {"name": "P2 Jalons", "mark": "Bar", "rows": "usr:Repère Jalon:qk", "text": ["attr:Event_Label:nk"]},
        {"name": "P2 Aire", "mark": "Area", "rows": "sum:Production_t:qk", "color": "none:Groupe Pays:nk"},
    ]},
    {"name": "P2 Donut Provinces", "source": "Production coltan", "mark": "Pie",
     "angle": "sum:Production_t:qk", "color": "none:Province:nk",
     "tooltip": ["sum:Production_t:qk"]},
    {"name": "P2 Donut Mode", "source": "Production coltan", "mark": "Pie",
     "angle": "sum:Production_t:qk", "color": "none:Mode:nk",
     "tooltip": ["sum:Production_t:qk"]},
    {"name": "P2 À retenir", "source": "Production", "mark": "Text",
     "text": ["usr:Prod RDC:qk", "usr:Part RDC:qk", "usr:Var Prod RDC:qk"]},
    # --- Page 3 ---------------------------------------------------------------------------
    # Double axe : rubans, puis libellés des nœuds devant (cercles invisibles au bord droit du nœud,
    # seul point où [Y Libellé] n'est pas nul)
    {"name": "P3 Sankey", "source": "Sankey", "cols": ["avg:X:qk"], "layers": [
        {"name": "P3 Sankey Rubans", "mark": "Polygon", "rows": "avg:Y:qk", "detail": ["none:Path_ID:nk"],
         "path": "none:Point_Order:ok", "color": "none:Couleur Sankey:nk",
         "tooltip": ["none:Source:nk", "none:Target:nk", "avg:Value_t:qk", "none:Statut Lien:nk"]},
        {"name": "P3 Sankey Libellés", "mark": "Circle", "rows": "avg:Y Libellé:qk",
         "detail": ["none:Path_ID:nk", "none:Point_Order:ok"], "text": ["none:Node:nk", "avg:Value_t:qk"]},
    ]},
    {"name": "P3 Prix Export", "source": "Chaîne de valeur", "mark": "Text", "text": ["usr:Valeur Étape 1:qk"]},
    {"name": "P3 Prix Brut", "source": "Chaîne de valeur", "mark": "Text", "text": ["usr:Valeur Étape 3:qk"]},
    {"name": "P3 Smartphone", "source": "Chaîne de valeur", "mark": "Text",
     "text": ["usr:Valeur Étape 4:qk", "usr:Valeur Étape 5:qk"]},
    {"name": "P3 Multiplicateur", "source": "Chaîne de valeur", "mark": "Text", "text": ["usr:Valeur Étape 6:qk"]},
    # --- Page 4 ---------------------------------------------------------------------------
    {"name": "P4 Bulles", "source": "Mines IPIS", "mark": "Circle",
     "rows": ["none:Statut Traçabilité:nk", "avg:Jitter:qk"], "cols": ["avg:Workers:qk"],
     "detail": ["none:Site_ID:nk"], "size": "sum:Workers:qk", "color": "none:Statut Traçabilité:nk",
     "tooltip": ["none:Site_Name:nk", "none:Province:nk", "none:Armed_Actor_Type:nk"]},
    {"name": "P4 Synthèse", "source": "Mines IPIS", "mark": "Text",
     "text": ["usr:Nb Sites:qk", "usr:% Sites Présence Armée:qk", "usr:Creuseurs Zones Armées:qk",
              "usr:% Sites Coltan Tracés:qk"],
     "filters": [("none:Is_Coltan:nk", "true")]},
]


def field_instance(spec_field: str, I: dict) -> tuple[str, str, ET.Element]:
    """Retourne (nom interne de colonne, nom d'instance, élément column de dépendance)."""
    d, name, t = spec_field.split(":")
    if name in I["calc_ids"]:
        internal = I["calc_ids"][name]
        dep = I["calc_cols"][name]
    elif name in I["raw"]:
        internal = name
        dep = ET.Element("column", I["raw"][name])
    else:
        raise ValueError(f"Champ inconnu « {name} »")
    return internal, f"[{d}:{internal}:{t}]", dep


MARK_KEYS = ("color", "size", "path", "angle")


def prepare_card(card: dict, rows: list, cols: list) -> dict:
    """Carte Repères d'une feuille ou d'un calque : y ajoute les champs cités dans le libellé et
    l'infobulle mis en forme."""
    card = dict(card)
    # Champs cités dans le libellé mis en forme : ils doivent être sur la carte Texte / Détail
    label_fields = finish.label_fields(card)
    on_card = card.get("text", []) + card.get("detail", []) + card.get("tooltip", [])
    card["text"] = card.get("text", []) + [f for f in dict.fromkeys(label_fields) if f not in on_card]
    # Champs cités dans l'infobulle : sur la carte Infobulle s'ils ne sont pas déjà dans la vue
    in_view = (card["text"] + card.get("detail", []) + card.get("tooltip", []) + rows + cols
               + [card[k] for k in MARK_KEYS if card.get(k)])
    card["tooltip"] = card.get("tooltip", []) + [f for f in dict.fromkeys(finish.tooltip_fields(card))
                                                 if f not in in_view]
    # Un champ non agrégé en infobulle doit passer par ATTR() (sinon avertissement dans la feuille)
    card["tooltip"] = [("attr:" + f.split(":", 1)[1]) if f.startswith("none:") else f
                       for f in card.get("tooltip", [])]
    return card


def card_fields(card: dict) -> list:
    return (card.get("text", []) + card.get("detail", []) + card.get("tooltip", [])
            + [card[k] for k in MARK_KEYS if card.get(k)])


def build_pane(panes: ET.Element, card: dict, shelf: dict, attrs: dict) -> None:
    pane = ET.SubElement(panes, "pane", attrs)
    pv = ET.SubElement(pane, "view")
    ET.SubElement(pv, "breakdown", {"value": "auto"})
    ET.SubElement(pane, "mark", {"class": card.get("mark", "Automatic")})
    enc = [(k, card[k]) for k in ("color", "size") if card.get(k)]
    enc += [("wedge-size", card["angle"])] if card.get("angle") else []
    enc += [("text", f) for f in card.get("text", [])] + [("lod", f) for f in card.get("detail", [])]
    enc += [("path", card["path"])] if card.get("path") else []
    enc += [("tooltip", f) for f in card.get("tooltip", [])]
    if enc:
        encs = ET.SubElement(pane, "encodings")
        for tag, f in enc:
            ET.SubElement(encs, tag, {"column": shelf[f]})
    if card.get("source_ok"):
        finish.pane_extras(pane, card, shelf)


def build_worksheet(wss: ET.Element, spec: dict, info: dict) -> None:
    spec = dict(spec)
    # Double axe (« layers ») : un calque par mesure en lignes, chacun avec sa carte Repères ;
    # le dernier est dessiné devant
    layers = spec.get("layers")
    if layers:
        spec["rows"] = [layer["rows"] for layer in layers]
        layers = [prepare_card({**layer, "rows": [layer["rows"]]}, [layer["rows"]], spec["cols"])
                  for layer in layers]
    else:
        spec = prepare_card(spec, spec.get("rows", []), spec.get("cols", []))
    is_map = any(f.split(":")[1] in GEO_ROLES for f in spec.get("rows", []) + spec.get("cols", []))
    ws = ET.SubElement(wss, "worksheet", {"name": spec["name"]})
    tbl = ET.SubElement(ws, "table")
    view = ET.SubElement(tbl, "view")
    dsx = ET.SubElement(view, "datasources")
    shelf = {}
    src = spec.get("source")
    if src:
        I = info[src]
        dsn = I["name"]
        ET.SubElement(dsx, "datasource", {"caption": src, "name": dsn})
        if is_map:
            # active le fond de carte (comme Tableau l'écrit lui-même)
            ET.SubElement(ET.SubElement(view, "mapsources"), "mapsource", {"name": MAP_SOURCE})
        deps = ET.SubElement(view, "datasource-dependencies", {"datasource": dsn})
        shared = dash.SHARED_FILTERS.get(src, [])
        wanted = (spec.get("rows", []) + spec.get("cols", []) + [f for f, _ in spec.get("filters", [])]
                  + shared + [f for card in (layers or [spec]) for f in card_fields(card)])
        columns, instances = {}, {}
        for f in wanted:
            internal, inst, dep = field_instance(f, I)
            columns[internal] = dep
            d, _, t = f.split(":")
            instances[inst] = {"column": f"[{internal}]", "derivation": DERIV[d], "name": inst,
                               "pivot": "key", "type": FTYPE[t]}
            shelf[f] = f"[{dsn}].{inst}"
        for internal in sorted(columns):
            deps.append(columns[internal])
        for inst in sorted(instances):
            ET.SubElement(deps, "column-instance", instances[inst])
        for f, member in spec.get("filters", []):
            inst = shelf[f].split("].", 1)[1]
            flt = ET.SubElement(view, "filter", {"class": "categorical", "column": shelf[f]})
            ET.SubElement(flt, "groupfilter", {"function": "member", "level": inst, "member": member,
                                               "user:ui-domain": "database", "user:ui-enumeration": "inclusive",
                                               "user:ui-marker": "enumerate"})
        if spec.get("filters") or shared:
            # filtres partagés (panneau Filtres) d'abord, comme Tableau les écrit
            sl = ET.SubElement(view, "slices")
            for f in shared + [f for f, _ in spec.get("filters", []) if f not in shared]:
                ET.SubElement(sl, "column").text = shelf[f]
    ET.SubElement(view, "aggregation", {"value": "true"})
    style = ET.SubElement(tbl, "style")
    # Ombrage de la feuille : Aucun (le fond PNG du tableau de bord reste visible)
    rule = ET.SubElement(style, "style-rule", {"element": "table"})
    ET.SubElement(rule, "format", {"attr": "background-color", "value": "#00000000"})
    if is_map:
        # fond Mapbox « Foncé », sans voile (washout 0) : accordé au fond minéral #0F1012
        rule = ET.SubElement(style, "style-rule", {"element": "map"})
        ET.SubElement(rule, "format", {"attr": "washout", "value": "0.0"})
        ET.SubElement(rule, "format", {"attr": "map-style", "value": MAP_STYLE})
    if src:
        finish.table_style(style, spec, shelf, is_map)
    if spec["name"] in dash.FILTER_HOST.values():
        dash.control_style(style, "quick-filter")     # cartes de filtre du panneau Filtres
    panes = ET.SubElement(tbl, "panes")
    relax = {"selection-relaxation-option": "selection-relaxation-allow"}
    if layers:
        # carte « Tout », puis une carte par mesure (pane id, y-axis-name), comme Tableau les écrit
        build_pane(panes, {}, shelf, relax)
        for i, layer in enumerate(layers, start=1):
            build_pane(panes, {**layer, "source_ok": bool(src)}, shelf,
                       {"id": str(i), **relax, "y-axis-name": shelf[layer["rows"][0]]})
    else:
        build_pane(panes, {**spec, "source_ok": bool(src)}, shelf, relax)
    for shelf_name in ("rows", "cols"):
        fields = [shelf[f] for f in spec.get(shelf_name, [])]
        sep = " + " if layers and shelf_name == "rows" else " / "     # « + » : double axe
        text = None if not fields else fields[0] if len(fields) == 1 else "(" + sep.join(fields) + ")"
        ET.SubElement(tbl, shelf_name).text = text
    ET.SubElement(ws, "simple-id", {"uuid": stable_uuid("worksheet", spec["name"])})


def stable_uuid(*parts: str) -> str:
    """UUID déterministe (le classeur régénéré reste identique d'une exécution à l'autre)."""
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "coltan-rdc/" + "/".join(parts))).upper() + "}"


def build_window(wins: ET.Element, name: str, active: bool) -> None:
    attrs = {"class": "worksheet", "name": name}
    if active:
        attrs["maximized"] = "true"
    win = ET.SubElement(wins, "window", attrs)
    cards = ET.SubElement(win, "cards")
    left = ET.SubElement(cards, "edge", {"name": "left"})
    strip = ET.SubElement(left, "strip", {"size": "160"})
    for t in ("pages", "filters", "marks"):
        ET.SubElement(strip, "card", {"type": t})
    top = ET.SubElement(cards, "edge", {"name": "top"})
    for t, size in (("columns", "2147483647"), ("rows", "2147483647"), ("title", "31")):
        ET.SubElement(ET.SubElement(top, "strip", {"size": size}), "card", {"type": t})
    ET.SubElement(win, "simple-id", {"uuid": stable_uuid("window", name)})


def build() -> ET.ElementTree:
    years = sorted(pd.read_csv(PROCESSED / "world_production.csv")["Year"].unique())
    PARAMS["Année"]["members"] = [str(y) for y in years]

    # Format moderne (calqué sur un classeur enregistré par Tableau Public 2026.3) : sans ce manifeste,
    # Tableau convertit le classeur depuis l'ancien format et perd, entre autres, les palettes de couleurs.
    wb = ET.Element("workbook", {
        "source-build": "2026.3.2 (20263.26.1120.1648)", "source-platform": "win",
        "version": "18.1", "xmlns:user": "http://www.tableausoftware.com/xml/user",
    })
    manifest = ET.SubElement(wb, "document-format-change-manifest")
    for feature in MANIFEST:
        ET.SubElement(manifest, feature)
    prefs = ET.SubElement(wb, "preferences")
    for name, ptype, colors in PALETTES:
        pal = ET.SubElement(prefs, "color-palette", {"name": name, "type": ptype})
        for c in colors:
            ET.SubElement(pal, "color").text = c

    dss = ET.SubElement(wb, "datasources")

    # Paramètres
    param_ids = {cap: f"Parameter {i}" for i, cap in enumerate(PARAMS, start=1)}
    pds = ET.SubElement(dss, "datasource", {"hasconnection": "false", "inline": "true",
                                            "name": "Parameters", "version": "18.1"})
    ET.SubElement(pds, "aliases", {"enabled": "yes"})
    param_cols = {}
    for cap, p in PARAMS.items():
        col = param_cols[cap] = ET.SubElement(pds, "column", {
            "caption": cap, "datatype": p["datatype"], "name": f"[{param_ids[cap]}]",
            "param-domain-type": "list", "role": "measure",
            "type": "quantitative" if p["datatype"] == "integer" else "nominal", "value": p["value"],
        })
        ET.SubElement(col, "calculation", {"class": "tableau", "formula": p["value"]})
        members = ET.SubElement(col, "members")
        for v in p["members"]:
            ET.SubElement(members, "member", {"value": v})

    first_ds = None
    n_calcs = 0
    info: dict[str, dict] = {}
    for k, (caption, filename, calcs) in enumerate(SOURCES):
        df = pd.read_csv(PROCESSED / filename)
        ds_name = f"federated.{short_id('ds', filename)}"
        conn_name = f"textscan.{short_id('tx', filename)}"
        first_ds = first_ds or ds_name
        ds = ET.SubElement(dss, "datasource", {"caption": caption, "inline": "true",
                                               "name": ds_name, "version": "18.1"})
        conn = ET.SubElement(ds, "connection", {"class": "federated"})
        ncs = ET.SubElement(conn, "named-connections")
        nc = ET.SubElement(ncs, "named-connection", {"caption": "processed", "name": conn_name})
        ET.SubElement(nc, "connection", {"class": "textscan", "directory": PROCESSED.as_posix(),
                                         "filename": filename, "password": "", "server": ""})
        table = f"[{filename.replace('.', '#')}]"
        rel = ET.SubElement(conn, "relation", {"connection": conn_name, "name": filename,
                                               "table": table, "type": "table"})
        cols = ET.SubElement(rel, "columns", {"character-set": "UTF-8", "header": "yes",
                                              "locale": "en_US", "separator": ","})
        for i, c in enumerate(df.columns):
            ET.SubElement(cols, "column", {"datatype": tableau_type(df[c]), "name": c, "ordinal": str(i)})
        ET.SubElement(ds, "aliases", {"enabled": "yes"})

        raw = {}
        declared = set()       # colonnes déclarées dans la source (réglage non standard)
        for c in df.columns:
            dt = tableau_type(df[c])
            role = M if dt in ("integer", "real") and c not in DIMENSION_NUMERICS else D
            attrs = {"caption": CAPTIONS[(caption, c)]} if (caption, c) in CAPTIONS else {}
            attrs |= {"datatype": dt, "name": f"[{c}]", "role": role,
                     "type": "quantitative" if role == M else ("ordinal" if dt == "integer" else "nominal")}
            if c in GEO_ROLES:
                attrs["semantic-role"] = GEO_ROLES[c]
            if (caption, c) in FORMATS:
                attrs["default-format"] = FORMATS[(caption, c)]
            raw[c] = attrs
            if (c in GEO_ROLES or c in DIMENSION_NUMERICS or (caption, c) in FORMATS
                    or (caption, c) in CAPTIONS):
                ET.SubElement(ds, "column", attrs)            # réglage non standard : déclaré dans la source
                declared.add(c)

        calc_ids = {cap: f"Calculation_{int(short_id('calc', caption, cap), 16) % 10**19:019d}"
                    for cap, *_ in calcs}
        calc_cols = {}
        for cap, dtype, role, formula in calcs:
            f = translate(formula, calc_ids, param_ids, set(df.columns), caption, cap)
            ctype = "quantitative" if dtype in ("real", "integer") and role == M else "nominal"
            col = ET.SubElement(ds, "column", {"caption": cap, "datatype": dtype,
                                               "name": f"[{calc_ids[cap]}]", "role": role, "type": ctype})
            if (caption, cap) in FORMATS:
                col.set("default-format", FORMATS[(caption, cap)])
            ET.SubElement(col, "calculation", {"class": "tableau", "formula": f})
            calc_cols[cap] = col
            n_calcs += 1
        info[caption] = {"name": ds_name, "raw": raw, "calc_ids": calc_ids, "calc_cols": calc_cols}

        # Extrait .hyper (Tableau Public refuse les connexions directes)
        hyper = EXTRACTS / filename.replace(".csv", ".hyper")
        if not hyper.exists() or hyper.stat().st_mtime < (PROCESSED / filename).stat().st_mtime:
            try:
                build_hyper(df, hyper)
            except Exception as e:   # fichier ouvert dans Tableau : on garde l'extrait existant
                if not hyper.exists():
                    raise
                log(f"  ATTENTION extrait {hyper.name} non mis à jour (fermer Tableau puis relancer) : "
                    f"{str(e).splitlines()[0][:120]}")
        # Champs colorés : Tableau n'applique une palette que si la source déclare le champ ET son instance
        color_instances = []
        for fspec in COLORS.get(caption, {}):
            d, fname, t = fspec.split(":")
            internal, inst, _ = field_instance(fspec, info[caption])
            if fname in raw and fname not in declared:
                ET.SubElement(ds, "column", raw[fname])
            color_instances.append({"column": f"[{internal}]", "derivation": DERIV[d], "name": inst,
                                    "pivot": "key", "type": FTYPE[t]})
        ET.SubElement(ds, "column", {"caption": "Migrated Data", "datatype": "table",
                                     "name": f"[__tableau_internal_object_id__].[{OBJECT_ID}]",
                                     "role": "measure", "type": "quantitative"})
        for ci in color_instances:
            ET.SubElement(ds, "column-instance", ci)
        ext = ET.SubElement(ds, "extract", {"count": "-1", "enabled": "true", "object-id": OBJECT_ID,
                                            "units": "records", "user-specific": "false"})
        ec = ET.SubElement(ext, "connection", {
            "access_mode": "readonly", "authentication": "auth-none", "author-locale": "en_US",
            "class": "hyper", "dbname": hyper.as_posix(), "default-settings": "yes",
            "schema": "Extract", "sslmode": "", "tablename": "Extract",
            "update-time": pd.Timestamp.now().strftime("%m/%d/%Y %I:%M:%S %p"),
            "username": "tableau_internal_user"})
        ET.SubElement(ec, "relation", {"name": "Extract", "table": "[Extract].[Extract]", "type": "table"})
        mrs = ET.SubElement(ec, "metadata-records")
        for i, c in enumerate(df.columns):
            dt = tableau_type(df[c])
            rec = ET.SubElement(mrs, "metadata-record", {"class": "column"})
            for tag, val in (("remote-name", c), ("remote-type", REMOTE_TYPE[dt]), ("local-name", f"[{c}]"),
                             ("parent-name", "[Extract]"), ("remote-alias", c), ("ordinal", str(i)),
                             ("local-type", dt), ("aggregation", "Sum" if dt in ("integer", "real") else "Count"),
                             ("contains-null", "true")):
                ET.SubElement(rec, tag).text = val
            if dt == "string":
                ET.SubElement(rec, "collation", {"flag": "0", "name": "binary"})
            ET.SubElement(rec, "object-id").text = f"[{OBJECT_ID}]"
        # Format moderne : pas de dim-percentage / measure-percentage (refusés par Tableau 2026.3)
        ET.SubElement(ds, "layout", {"dim-ordering": "alphabetic", "measure-ordering": "alphabetic",
                                     "show-structure": "true"})
        if COLORS.get(caption):                               # palettes par valeur
            rule = ET.SubElement(ET.SubElement(ds, "style"), "style-rule", {"element": "mark"})
            for fspec, buckets in COLORS[caption].items():
                _, inst, _ = field_instance(fspec, info[caption])
                enc = ET.SubElement(rule, "encoding", {"attr": "color", "field": inst, "type": "palette"})
                for value, color in buckets.items():
                    bucket = str(value).lower() if isinstance(value, bool) else f'"{value}"'
                    ET.SubElement(ET.SubElement(enc, "map", {"to": color}), "bucket").text = bucket
        # Modèle objet (une table logique) : connexion directe + contexte extrait
        obj = ET.SubElement(ET.SubElement(ET.SubElement(ds, "object-graph"), "objects"), "object",
                            {"caption": "Migrated Data", "id": OBJECT_ID})
        ET.SubElement(obj, "properties", {"context": ""}).append(copy.deepcopy(rel))
        ET.SubElement(ET.SubElement(obj, "properties", {"context": "extract"}), "relation",
                      {"name": "Extract", "table": "[Extract].[Extract]", "type": "table"})
        log(f"source « {caption} » : {filename}, {len(df.columns)} colonnes, {len(calcs)} champs calculés")

    # Source de carte du classeur : Tableau.tms (Mapbox), comme Tableau l'écrit lui-même
    ET.SubElement(ET.SubElement(wb, "mapsources"), "mapsource", {"name": MAP_SOURCE})

    ctx = dash.Ctx(ROOT, info, param_ids, param_cols, stable_uuid, field_instance)
    dash.build_shared_views(wb, ctx)

    # Feuilles
    wss = ET.SubElement(wb, "worksheets")
    wins = ET.Element("windows", {"source-height": "30"})
    for spec in SHEETS:
        build_worksheet(wss, spec, info)
        build_window(wins, spec["name"], active=False)
    log(f"{len(SHEETS)} feuilles : {', '.join(s['name'] for s in SHEETS)}")

    # Tableaux de bord (le premier s'ouvre au lancement), puis fenêtres
    toggles = dash.build_dashboards(wb, wins, ctx)
    wb.append(wins)
    log(f"{len(dash.DASHBOARDS) + 1} tableaux de bord : {', '.join([dash.INTRO[0]] + [d[0] for d in dash.DASHBOARDS])} "
        f"({toggles} boutons Afficher/Masquer)")

    log(f"{len(SOURCES)} sources, {len(PARAMS)} paramètres, {n_calcs} champs calculés")
    return ET.ElementTree(wb)


def main() -> None:
    EXTRACTS.mkdir(parents=True, exist_ok=True)
    tree = build()
    out = OUT
    if "--apercu" in sys.argv:
        # Aperçu pour un écran à 150 % : polices et tailles de marques × 96/144 (voir twb_finish)
        finish.scale_for_preview(tree.getroot(), 96 / 144)
        out = OUT.with_name("apercu_150.twb")
    ET.indent(tree, space="  ")
    out.parent.mkdir(parents=True, exist_ok=True)
    tree.write(out, encoding="utf-8", xml_declaration=True)
    ET.parse(out)   # relecture : XML bien formé
    log(f"-> {out.relative_to(ROOT).as_posix()} ({out.stat().st_size // 1024} Ko, XML valide)")


if __name__ == "__main__":
    main()
