"""
02_build_waffle_sankey.py — Tables techniques pour Tableau Public.

Sorties (data/processed/)
-------------------------
waffle_grid.csv
    Row (1–10), Col (1–10), Percentage (0.01–1.00).
    Dans Tableau : [Couleur Waffle] = IF [Percentage] <= [Part RDC] THEN "RDC" ELSE "Reste du monde" END.

trade_sankey.csv  — format densifié, prêt pour une marque Polygone
    Element_Type   "Link" (ruban) ou "Node" (rectangle de nœud)
    Path_ID        identifiant du polygone (-> Détail)
    Point_Order    ordre de tracé (-> Chemin)
    X, Y           coordonnées pré-calculées (-> Colonnes / Lignes, en AVG)
    T, Sigmoid     T de -6 à 6 (pas 0.25) et sigmoïde normalisée 0→1, pour
                   recalculer les courbes dans Tableau si besoin
    Stage, Source, Target, Node, Value_t, Share_Of_Source

trade_sankey_links.csv — format source/cible (1 ligne par flux), pour l'extension
    native Sankey de Tableau ou pour les infobulles.

Données de flux : data/raw/trade_flows.csv si présent (colonnes Stage, Source,
Target, Value_t), sinon répartition synthétique (ordres de grandeur UN Comtrade /
USGS) appliquée à la dernière production RDC de world_production.csv.

Usage : python scripts/02_build_waffle_sankey.py   (après 01_fetch_and_clean.py)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

T_VALUES = np.round(np.arange(-6, 6 + 1e-9, 0.25), 2)  # 49 points par bord
NODE_WIDTH = 0.04   # largeur des nœuds (unités X ; colonnes de nœuds à X = 0, 1, 2)
NODE_GAP = 0.025    # espace vertical entre nœuds (unités Y ; hauteur totale = 1)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

EXTRACTION = "RDC — Exports déclarés"
MIN_PARTNER_SHARE = 0.05          # en dessous : regroupé dans « Autres destinations »
ROLE_SUFFIX = {"Raffinage": " (raffinage)", "Négoce / transit": " (négoce)"}

# Étape 2 : destination -> usages finaux. Répartition MONDIALE de la consommation de tantale en 2020
# (USGS Minerals Yearbook 2020 — Tantalum, février 2025, d'après Roskill), appliquée à l'identique
# à chaque destination (Data_Status = "estimation") : aucune source ne ventile les usages par pays.
END_USE_MIX = {"Condensateurs": 0.41, "Chimie": 0.19, "Cibles de pulvérisation": 0.17,
               "Superalliages": 0.11, "Produits laminés": 0.08, "Carbures cémentés": 0.04}

# Repli si data/processed/drc_exports.csv est absent (anciennes parts synthétiques)
FALLBACK_STAGE1 = {"Chine (raffinage)": 0.52, "Rwanda (transit)": 0.18,
                   "Thaïlande (raffinage)": 0.10, "Europe & États-Unis (raffinage)": 0.08,
                   "Kazakhstan (raffinage)": 0.06, "Autres / non tracé": 0.06}


def log(msg: str) -> None:
    print(f"[02] {msg}")


# ---------------------------------------------------------------------------
# Waffle
# ---------------------------------------------------------------------------
def build_waffle_grid() -> pd.DataFrame:
    rows, cols = np.meshgrid(np.arange(1, 11), np.arange(1, 11), indexing="ij")
    df = pd.DataFrame({"Row": rows.ravel(), "Col": cols.ravel()})
    df["Percentage"] = (((df["Row"] - 1) * 10 + df["Col"]) / 100).round(2)
    return df


# ---------------------------------------------------------------------------
# Flux
# ---------------------------------------------------------------------------
def add_end_uses(stage1: pd.DataFrame) -> pd.DataFrame:
    rows = [{"Stage": 2, "Source": r.Target, "Target": use, "Value_t": r.Value_t * share,
             "Data_Status": "estimation"}
            for r in stage1.itertuples() for use, share in END_USE_MIX.items()]
    flows = pd.concat([stage1, pd.DataFrame(rows)], ignore_index=True)
    flows["Value_t"] = flows["Value_t"].round(1)
    return flows


def load_flows() -> tuple[pd.DataFrame, str]:
    """Flux Stage / Source / Target / Value_t / Data_Status + libellé d'unité."""
    raw_path = RAW / "trade_flows.csv"
    if raw_path.exists():
        log(f"Lecture {raw_path.name}")
        flows = pd.read_csv(raw_path)
        missing = {"Stage", "Source", "Target", "Value_t"} - set(flows.columns)
        if missing:
            raise ValueError(f"{raw_path.name} : colonnes manquantes {sorted(missing)}")
        flows["Data_Status"] = flows.get("Data_Status", "source")
        return flows[["Stage", "Source", "Target", "Value_t", "Data_Status"]], "t (trade_flows.csv)"

    ex_path = PROCESSED / "drc_exports.csv"
    if ex_path.exists():
        ex = pd.read_csv(ex_path)
        ex = ex[(ex["Flow_View"] == "Déclaré par la RDC") & ~ex["Is_Total"]]
        year = int(ex["Year"].max())
        ex = ex[ex["Year"] == year].copy()
        ex["Share"] = ex["Qty_t"] / ex["Qty_t"].sum()
        ex["Target"] = np.where(ex["Share"] >= MIN_PARTNER_SHARE,
                                ex["Partner_FR"] + ex["Partner_Role"].map(ROLE_SUFFIX).fillna(""),
                                "Autres destinations")
        stage1 = (ex.groupby("Target", sort=False, as_index=False)["Qty_t"].sum()
                  .rename(columns={"Qty_t": "Value_t"}))
        # « Autres destinations » toujours en dernier
        stage1 = pd.concat([stage1[stage1["Target"] != "Autres destinations"]
                            .sort_values("Value_t", ascending=False),
                            stage1[stage1["Target"] == "Autres destinations"]])
        stage1 = stage1.assign(Stage=1, Source=EXTRACTION, Data_Status="source")
        log(f"Flux réels : exports déclarés par la RDC {year} (UN Comtrade, "
            f"{stage1['Value_t'].sum():.0f} t de concentré) + usages finaux = répartition mondiale USGS 2020")
        return add_end_uses(stage1), f"t de concentré (UN Comtrade {year}, HS 261590)"

    wp = pd.read_csv(PROCESSED / "world_production.csv")
    last = wp["Year"].max()
    drc_total = float(wp.loc[(wp["Year"] == last) & wp["Is_DRC"], "Production_t"].iloc[0])
    log(f"drc_exports.csv absent -> flux synthétiques sur {drc_total:.0f} t Ta (RDC {last})")
    stage1 = pd.DataFrame([{"Stage": 1, "Source": EXTRACTION, "Target": mid,
                            "Value_t": drc_total * s, "Data_Status": "synthetique"}
                           for mid, s in FALLBACK_STAGE1.items()])
    flows = add_end_uses(stage1)
    flows.loc[flows["Stage"] == 2, "Data_Status"] = "synthetique"
    return flows, "t de Ta (synthétique)"


# ---------------------------------------------------------------------------
# Géométrie Sankey
# ---------------------------------------------------------------------------
def layout_nodes(flows: pd.DataFrame) -> pd.DataFrame:
    """Position verticale de chaque nœud : colonnes 0..N, empilés de haut en bas, centrés."""
    order: dict[str, tuple[int, int]] = {}
    for _, r in flows.sort_values("Stage", kind="stable").iterrows():
        for name, col in ((r.Source, r.Stage - 1), (r.Target, r.Stage)):
            if name not in order:
                order[name] = (col, sum(1 for c, _ in order.values() if c == col))

    nodes = pd.DataFrame(
        [{"Node": n, "Column": c, "Rank": k} for n, (c, k) in order.items()]
    )
    out_v = flows.groupby("Source")["Value_t"].sum()
    in_v = flows.groupby("Target")["Value_t"].sum()
    nodes["Value_t"] = nodes["Node"].map(lambda n: max(out_v.get(n, 0), in_v.get(n, 0)))

    per_col = nodes.groupby("Column").agg(total=("Value_t", "sum"), n=("Node", "count"))
    scale = ((1 - NODE_GAP * (per_col["n"] - 1)) / per_col["total"]).min()
    used = per_col["total"] * scale + NODE_GAP * (per_col["n"] - 1)

    nodes = nodes.sort_values(["Column", "Rank"]).reset_index(drop=True)
    nodes["Height"] = nodes["Value_t"] * scale
    tops = []
    for col, grp in nodes.groupby("Column", sort=True):
        y = 1 - (1 - used[col]) / 2
        for h in grp["Height"]:
            tops.append(y)
            y -= h + NODE_GAP
    nodes["Y_Top"] = tops
    nodes["Y_Bottom"] = nodes["Y_Top"] - nodes["Height"]
    nodes["X_Left"] = nodes["Column"].astype(float)
    nodes["X_Right"] = nodes["X_Left"] + NODE_WIDTH
    nodes.attrs["scale"] = scale
    return nodes


def build_sankey(flows: pd.DataFrame, unit: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    nodes = layout_nodes(flows)
    scale = nodes.attrs["scale"]
    node = nodes.set_index("Node")

    links = flows.copy()
    links["Src_Rank"] = links["Source"].map(node["Rank"])
    links["Tgt_Rank"] = links["Target"].map(node["Rank"])
    links["Thickness"] = links["Value_t"] * scale
    links["Share_Of_Source"] = (links["Value_t"] / links.groupby("Source")["Value_t"].transform("sum")).round(4)

    # Empilement des rubans : sortants triés par rang de cible, entrants par rang de source
    links = links.sort_values(["Source", "Tgt_Rank"])
    links["Src_Y_Top"] = links["Source"].map(node["Y_Top"]) - (
        links.groupby("Source")["Thickness"].cumsum() - links["Thickness"])
    links = links.sort_values(["Target", "Src_Rank"])
    links["Tgt_Y_Top"] = links["Target"].map(node["Y_Top"]) - (
        links.groupby("Target")["Thickness"].cumsum() - links["Thickness"])
    links = links.sort_values(["Stage", "Src_Rank", "Tgt_Rank"]).reset_index(drop=True)
    links["Path_ID"] = [f"L{i + 1:02d}" for i in range(len(links))]

    sig = 1 / (1 + np.exp(-T_VALUES))
    sig_norm = (sig - sig[0]) / (sig[-1] - sig[0])
    n = len(T_VALUES)

    records = []
    for lk in links.itertuples():
        x0 = node.at[lk.Source, "X_Right"]
        x1 = node.at[lk.Target, "X_Left"]
        xs = x0 + (x1 - x0) * (T_VALUES + 6) / 12
        y_top = lk.Src_Y_Top + (lk.Tgt_Y_Top - lk.Src_Y_Top) * sig_norm
        y_bot = y_top - lk.Thickness
        base = {"Element_Type": "Link", "Path_ID": lk.Path_ID, "Stage": lk.Stage,
                "Source": lk.Source, "Target": lk.Target, "Node": None,
                "Value_t": lk.Value_t, "Share_Of_Source": lk.Share_Of_Source,
                "Data_Status": lk.Data_Status}
        for i in range(n):  # bord haut, gauche -> droite
            records.append({**base, "Point_Order": i + 1, "Edge": "Top", "T": T_VALUES[i],
                            "Sigmoid": sig_norm[i], "X": xs[i], "Y": y_top[i]})
        for j, i in enumerate(range(n - 1, -1, -1)):  # bord bas, droite -> gauche
            records.append({**base, "Point_Order": n + j + 1, "Edge": "Bottom", "T": T_VALUES[i],
                            "Sigmoid": sig_norm[i], "X": xs[i], "Y": y_bot[i]})

    node_status = {**dict(zip(flows["Source"], flows["Data_Status"])),
                   **dict(zip(flows["Target"], flows["Data_Status"]))}
    for k, nd in enumerate(nodes.itertuples()):
        corners = [(nd.X_Left, nd.Y_Top), (nd.X_Right, nd.Y_Top),
                   (nd.X_Right, nd.Y_Bottom), (nd.X_Left, nd.Y_Bottom)]
        for p, (x, y) in enumerate(corners, start=1):
            records.append({"Element_Type": "Node", "Path_ID": f"N{k + 1:02d}",
                            "Stage": nd.Column + 1, "Source": None, "Target": None,
                            "Node": nd.Node, "Value_t": round(nd.Value_t, 1),
                            "Share_Of_Source": None, "Point_Order": p, "Edge": "Rect",
                            "T": None, "Sigmoid": None, "X": x, "Y": y,
                            "Data_Status": node_status.get(nd.Node, "source")})

    dense = pd.DataFrame(records)
    dense[["X", "Y", "Sigmoid"]] = dense[["X", "Y", "Sigmoid"]].astype(float).round(6)
    dense["Unit"] = unit

    links_out = links[["Path_ID", "Stage", "Source", "Target", "Value_t", "Share_Of_Source",
                       "Data_Status"]].copy()
    links_out["Unit"] = unit
    return dense, links_out


def check_conservation(flows: pd.DataFrame) -> None:
    in_v = flows.groupby("Target")["Value_t"].sum()
    out_v = flows.groupby("Source")["Value_t"].sum()
    for mid in set(in_v.index) & set(out_v.index):
        if abs(in_v[mid] - out_v[mid]) > 0.5:
            log(f"ATTENTION : flux non conservé pour « {mid} » "
                f"(entrée {in_v[mid]:.1f} t / sortie {out_v[mid]:.1f} t)")


def main() -> None:
    if not (PROCESSED / "world_production.csv").exists() and not (RAW / "trade_flows.csv").exists():
        sys.exit("[02] world_production.csv introuvable : lancer d'abord scripts/01_fetch_and_clean.py")

    waffle = build_waffle_grid()
    waffle.to_csv(PROCESSED / "waffle_grid.csv", index=False, encoding="utf-8")
    log(f"-> data/processed/waffle_grid.csv ({len(waffle)} lignes)")

    # Grille × années avec la part RDC pré-calculée : source autonome pour Tableau (pas de relation)
    wp = pd.read_csv(PROCESSED / "world_production.csv")
    shares = wp[wp["Is_DRC"]].set_index("Year")["Share_World"]
    by_year = pd.concat([waffle.assign(Year=int(y), DRC_Share=s) for y, s in shares.items()], ignore_index=True)
    by_year["DRC_Share_Rounded"] = by_year["DRC_Share"].round(2)
    by_year["Is_DRC_Cell"] = by_year["Percentage"] <= by_year["DRC_Share_Rounded"]
    by_year = by_year[["Year", "Row", "Col", "Percentage", "DRC_Share", "DRC_Share_Rounded", "Is_DRC_Cell"]]
    by_year.to_csv(PROCESSED / "waffle_by_year.csv", index=False, encoding="utf-8")
    log(f"-> data/processed/waffle_by_year.csv ({len(by_year)} lignes, {by_year['Year'].nunique()} années, "
        f"2024 : {int(by_year[by_year['Year'] == 2024]['Is_DRC_Cell'].sum())} cases RDC)")

    flows, unit = load_flows()
    check_conservation(flows)
    dense, links = build_sankey(flows, unit)
    dense.to_csv(PROCESSED / "trade_sankey.csv", index=False, encoding="utf-8")
    links.to_csv(PROCESSED / "trade_sankey_links.csv", index=False, encoding="utf-8")
    log(f"-> data/processed/trade_sankey.csv ({len(dense)} lignes, "
        f"{dense['Path_ID'].nunique()} polygones : {len(links)} flux + "
        f"{(dense['Element_Type'] == 'Node').sum() // 4} nœuds)")
    log(f"-> data/processed/trade_sankey_links.csv ({len(links)} flux)")


if __name__ == "__main__":
    main()
