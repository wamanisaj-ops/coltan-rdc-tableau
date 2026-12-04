"""
04_build_twb.py — Génère le classeur Tableau tableau/coltan_rdc.twb, prêt à ouvrir dans
Tableau Public Desktop (Fichier → Ouvrir).

Contenu généré :
  * 8 sources de données (1 fichier CSV chacune, sans relation entre tables) ;
  * les 3 paramètres (Année, Afficher Aide, Afficher Filtres) ;
  * les champs calculés de tableau/FORMULAS.md ;
  * les palettes « Coltan RDC » intégrées au classeur ;
  * une feuille vide « Contrôle » (pour vérifier les sources) ;
  * un extrait .hyper par source dans tableau/extraits/ (Tableau Public refuse les connexions
    directes) — créé avec tableauhyperapi.

Notes de format (Tableau Public 2026.3) : <layout> exige dim-percentage et measure-percentage ;
<extract> sans attribut object-id (fonctionnalité non déclarée dans un classeur sans manifeste).

Le script vérifie que chaque formule ne référence que des colonnes, champs calculés ou
paramètres existants dans sa source.

Usage : python scripts/04_build_twb.py      (après 01 et 02)
"""

from __future__ import annotations

import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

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
    "Afficher Aide": {"datatype": "boolean", "value": "false", "members": ["true", "false"]},
    "Afficher Filtres": {"datatype": "boolean", "value": "false", "members": ["true", "false"]},
}

# ---------------------------------------------------------------------------
# Sources : (nom affiché, fichier CSV, champs calculés)
# Champ calculé : (caption, datatype, role, formule) — formules avec [Champ] et [Paramètre]
# role : "measure" (agrégé) ou "dimension"
# ---------------------------------------------------------------------------
M, D = "measure", "dimension"

SOURCES = [
    ("Production", "world_production.csv", [
        ("Aide Bascule", "boolean", D, "NOT [Afficher Aide]"),
        ("Filtres Bascule", "boolean", D, "NOT [Afficher Filtres]"),
        ("Vrai", "boolean", D, "TRUE"),
        ("Faux", "boolean", D, "FALSE"),
        ("Zone Bouton", "integer", M, "MIN(1)"),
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
        ("Top 5 Filtre", "boolean", D, "[Year] = [Année] AND [Rank] <= 5"),
        ("Zéro", "integer", M, "MIN(0)"),
        ("Groupe Pays", "string", D, 'IF [Is_DRC] THEN "RD Congo" ELSE "Reste du monde" END'),
        ("Repère Jalon", "integer", M, "IF MAX(IIF([Show_Event], 1, 0)) = 1 THEN 1 END"),
    ]),
    ("Waffle", "waffle_by_year.csv", [
        ("Filtre Année Waffle", "boolean", D, "[Year] = [Année]"),
        ("Couleur Waffle", "string", M,
         'IF MIN([Percentage]) <= MIN([DRC_Share_Rounded]) THEN "RD Congo" ELSE "Reste du monde" END'),
        ("Part RDC Waffle", "real", M, "MIN([DRC_Share])"),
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
        ("X Libellé", "real", M, 'IF [Element_Type] = "Node" AND [Point_Order] = 2 THEN [X] + 0.015 END'),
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


def build() -> ET.ElementTree:
    years = sorted(pd.read_csv(PROCESSED / "world_production.csv")["Year"].unique())
    PARAMS["Année"]["members"] = [str(y) for y in years]

    wb = ET.Element("workbook", {
        "source-build": "2020.1.0 (20201.20.0220.0225)", "source-platform": "win",
        "version": "18.1", "xmlns:user": "http://www.tableausoftware.com/xml/user",
    })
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
    for cap, p in PARAMS.items():
        col = ET.SubElement(pds, "column", {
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

        calc_ids = {cap: f"Calculation_{int(short_id('calc', caption, cap), 16) % 10**19:019d}"
                    for cap, *_ in calcs}
        for cap, dtype, role, formula in calcs:
            f = translate(formula, calc_ids, param_ids, set(df.columns), caption, cap)
            ctype = "quantitative" if dtype in ("real", "integer") and role == M else "nominal"
            col = ET.SubElement(ds, "column", {"caption": cap, "datatype": dtype,
                                               "name": f"[{calc_ids[cap]}]", "role": role, "type": ctype})
            ET.SubElement(col, "calculation", {"class": "tableau", "formula": f})
            n_calcs += 1

        # Extrait .hyper (Tableau Public refuse les connexions directes)
        hyper = EXTRACTS / filename.replace(".csv", ".hyper")
        build_hyper(df, hyper)
        ext = ET.SubElement(ds, "extract", {"count": "-1", "enabled": "true",
                                            "units": "records"})
        ec = ET.SubElement(ext, "connection", {
            "access_mode": "readonly", "authentication": "auth-none", "author-locale": "en_US",
            "class": "hyper", "dbname": hyper.as_posix(), "default-settings": "yes",
            "schema": "Extract", "sslmode": "", "tablename": "Extract",
            "update-time": pd.Timestamp.now().strftime("%m/%d/%Y %I:%M:%S %p"),
            "username": "tableau_internal_user"})
        ET.SubElement(ec, "relation", {"name": "Extract", "table": "[Extract].[Extract]", "type": "table"})
        ET.SubElement(ds, "layout", {"dim-ordering": "alphabetic", "dim-percentage": "0.5",
                                     "measure-ordering": "alphabetic", "measure-percentage": "0.4",
                                     "show-structure": "true"})
        log(f"source « {caption} » : {filename}, {len(df.columns)} colonnes, {len(calcs)} champs calculés")

    # Feuille vide « Contrôle »
    wss = ET.SubElement(wb, "worksheets")
    ws = ET.SubElement(wss, "worksheet", {"name": "Contrôle"})
    tbl = ET.SubElement(ws, "table")
    view = ET.SubElement(tbl, "view")
    ET.SubElement(view, "datasources")
    ET.SubElement(view, "aggregation", {"value": "true"})
    ET.SubElement(tbl, "style")
    panes = ET.SubElement(tbl, "panes")
    pane = ET.SubElement(panes, "pane", {"selection-relaxation-option": "selection-relaxation-allow"})
    pv = ET.SubElement(pane, "view")
    ET.SubElement(pv, "breakdown", {"value": "auto"})
    ET.SubElement(pane, "mark", {"class": "Automatic"})
    ET.SubElement(tbl, "rows")
    ET.SubElement(tbl, "cols")

    wins = ET.SubElement(wb, "windows", {"source-height": "30"})
    win = ET.SubElement(wins, "window", {"class": "worksheet", "maximized": "true", "name": "Contrôle"})
    cards = ET.SubElement(win, "cards")
    left = ET.SubElement(cards, "edge", {"name": "left"})
    strip = ET.SubElement(left, "strip", {"size": "160"})
    for t in ("pages", "filters", "marks"):
        ET.SubElement(strip, "card", {"type": t})
    top = ET.SubElement(cards, "edge", {"name": "top"})
    for t, size in (("columns", "2147483647"), ("rows", "2147483647"), ("title", "31")):
        ET.SubElement(ET.SubElement(top, "strip", {"size": size}), "card", {"type": t})

    log(f"{len(SOURCES)} sources, {len(PARAMS)} paramètres, {n_calcs} champs calculés")
    return ET.ElementTree(wb)


def main() -> None:
    EXTRACTS.mkdir(parents=True, exist_ok=True)
    tree = build()
    ET.indent(tree, space="  ")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tree.write(OUT, encoding="utf-8", xml_declaration=True)
    ET.parse(OUT)   # relecture : XML bien formé
    log(f"-> {OUT.relative_to(ROOT).as_posix()} ({OUT.stat().st_size // 1024} Ko, XML valide)")


if __name__ == "__main__":
    main()
