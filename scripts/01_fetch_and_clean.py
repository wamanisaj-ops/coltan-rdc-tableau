"""
01_fetch_and_clean.py — Chargement, nettoyage et normalisation des données coltan RDC.

Pour chaque jeu de données :
  * si le fichier brut existe dans data/raw/, il est chargé, normalisé et écrit dans
    data/processed/ (Data_Status = "source") ;
  * sinon, un jeu SYNTHÉTIQUE réaliste est généré (Data_Status = "synthetique"),
    à remplacer avant publication.

Fichiers bruts (data/raw/) — voir aussi data/raw/README.md
----------------------------------------------------------
usgs_tantalum_production.csv   produit par scripts/00_extract_usgs_mcs.py
    Year, Country (nom USGS), Production_t (t de Ta contenu), Edition, Is_Estimate
    + lignes Country = "World total" (total arrondi publié)

comtrade/*.json                réponses de l'API UN Comtrade (HS 261590)
    drc_exports_261590_YYYY.json            exports déclarés par la RDC (reporter 180)
    mirror_imports_from_drc_261590_YYYY.json imports déclarés par les partenaires

ipis_mines.csv                 IPIS Open Data (formulaire sur ipisresearch.be)
    Site_ID, Site_Name, Province, Latitude, Longitude, Primary_Mineral, Workers
    (optionnels) Territory, Armed_Presence, Armed_Actor_Type, Traceability_Scheme,
    Qualification, Visit_Year — adapter IPIS_COLUMN_MAP à l'export téléchargé.

key_events.csv                 (optionnel) Date, Label, Description, Category

Sorties (data/processed/)
-------------------------
world_production.csv, drc_exports.csv, ipis_mines_rdc.csv, key_events.csv

Usage : python scripts/01_fetch_and_clean.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

SEED = 42
SYNTH_YEARS = list(range(2005, 2025))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------------------
# Référentiels
# ---------------------------------------------------------------------------
# Nom USGS -> (nom FR, ISO3)
COUNTRY_INFO = {
    "Congo (Kinshasa)": ("RD Congo", "COD"),
    "Rwanda": ("Rwanda", "RWA"),
    "Brazil": ("Brésil", "BRA"),
    "Australia": ("Australie", "AUS"),
    "Nigeria": ("Nigeria", "NGA"),
    "China": ("Chine", "CHN"),
    "Mozambique": ("Mozambique", "MOZ"),
    "Ethiopia": ("Éthiopie", "ETH"),
    "Burundi": ("Burundi", "BDI"),
    "Canada": ("Canada", "CAN"),
    "Russia": ("Russie", "RUS"),
    "Bolivia": ("Bolivie", "BOL"),
    "Namibia": ("Namibie", "NAM"),
    "Uganda": ("Ouganda", "UGA"),
    "Zimbabwe": ("Zimbabwe", "ZWE"),
    "United States": ("États-Unis", "USA"),
    "Other countries": ("Autres pays", "OTH"),
}
DRC_NAME = "Congo (Kinshasa)"
OTHERS_NAME = "Other countries"

# Points d'ancrage du jeu synthétique de secours (t Ta) — utilisé seulement sans données USGS
PRODUCTION_ANCHORS = {
    "Congo (Kinshasa)": {2005: 35, 2010: 110, 2015: 350, 2018: 740, 2021: 920, 2024: 900},
    "Rwanda": {2005: 30, 2013: 600, 2016: 270, 2024: 300},
    "Brazil": {2005: 180, 2016: 100, 2020: 380, 2024: 360},
    "Australia": {2005: 860, 2009: 80, 2011: 0, 2024: 30},
    "Nigeria": {2005: 5, 2015: 120, 2024: 95},
    "China": {2005: 60, 2024: 75},
    "Other countries": {2005: 150, 2024: 145},
}

# UN Comtrade : codes partenaires -> (nom FR, rôle éditorial)
# Rôle : classification éditoriale (pays abritant des raffineurs de tantale vs plateformes
# de négoce) — à citer comme telle dans la méthodologie.
PARTNERS = {
    0: ("Monde", "Total"),
    108: ("Burundi", "Autre"),
    156: ("Chine", "Raffinage"),
    344: ("Hong Kong", "Négoce / transit"),
    398: ("Kazakhstan", "Raffinage"),
    442: ("Luxembourg", "Négoce / transit"),
    458: ("Malaisie", "Autre"),
    478: ("Mauritanie", "Autre"),
    480: ("Maurice", "Négoce / transit"),
    702: ("Singapour", "Négoce / transit"),
    748: ("Eswatini", "Autre"),
    757: ("Suisse", "Négoce / transit"),
    764: ("Thaïlande", "Raffinage"),
    784: ("Émirats arabes unis", "Négoce / transit"),
}
DRC_M49 = 180

# Pôles miniers du jeu IPIS synthétique (province, territoire, lat, lon, poids)
MINING_HUBS = [
    ("Nord-Kivu", "Masisi", -1.42, 28.82, 1.6),
    ("Nord-Kivu", "Walikale", -1.42, 28.05, 1.4),
    ("Nord-Kivu", "Lubero", -0.15, 29.05, 0.6),
    ("Sud-Kivu", "Kalehe", -1.95, 28.85, 1.1),
    ("Sud-Kivu", "Shabunda", -2.70, 27.35, 1.0),
    ("Sud-Kivu", "Mwenga", -3.05, 28.40, 0.9),
    ("Sud-Kivu", "Fizi", -4.25, 28.85, 0.7),
    ("Maniema", "Punia", -1.47, 26.45, 0.9),
    ("Maniema", "Kailo", -2.60, 26.10, 0.6),
    ("Maniema", "Pangi", -3.20, 26.60, 0.8),
    ("Tanganyika", "Manono", -7.30, 27.40, 1.0),
    ("Tanganyika", "Nyunzu", -5.95, 28.00, 0.7),
    ("Tanganyika", "Kalemie", -5.90, 29.10, 0.5),
    ("Tanganyika", "Kongolo", -5.40, 27.00, 0.5),
]
PROVINCE_CODE = {"Nord-Kivu": "NK", "Sud-Kivu": "SK", "Maniema": "MN", "Tanganyika": "TG"}
ARMED_PROB = {"Nord-Kivu": 0.48, "Sud-Kivu": 0.42, "Maniema": 0.22, "Tanganyika": 0.28}
MINERAL_MIX = {"Coltan": 0.34, "Cassitérite": 0.24, "Or": 0.36, "Wolframite": 0.06}

# Export officiel IPIS (table cod_mines_curated_all_opendata_p_ipis) : 1 ligne = 1 visite.
FOCUS_PROVINCES = {"Nord-Kivu", "Sud-Kivu", "Maniema", "Tanganyika"}
MINERAL_FR = {"gold": "Or", "cassiterite": "Cassitérite", "coltan": "Coltan", "wolframite": "Wolframite",
              "copper": "Cuivre", "cobalt": "Cobalt", "diamond": "Diamant", "tourmaline": "Tourmaline",
              "manganese": "Manganèse", "other": "Autre"}
QUALIF_FR = {"green": "Vert", "yellow": "Jaune", "red": "Rouge", "blue": "Bleu"}
TRACE_FR = {"itsci": "ITSCI", "bsp": "BSP", "bsp other": "BSP", "other": "Autre"}
# Ingérence armée (définition retenue, d'après les catégories IPIS) : groupe armé non étatique,
# ou forces de sécurité aux pratiques illégales (« misbehave »). « behave » = présence sans ingérence.
INTERFERENCE_TYPES = {"ag_local", "ag_foreign", "fardc_misbehave", "police_misbehave"}

# Exports IPIS au format générique (autre version) : à adapter
IPIS_COLUMN_MAP = {
    "pcode": "Site_ID", "name": "Site_Name", "province": "Province",
    "territoire": "Territory", "latitude": "Latitude", "longitude": "Longitude",
    "m1": "Primary_Mineral", "n_workers": "Workers",
}

KEY_EVENTS = [
    # Date, Label, Description, Catégorie, Afficher sur la courbe page 2
    ("2000-12-01", "Boom du tantale", "Flambée des prix du tantale portée par la téléphonie mobile et les consoles.", "Marché", False),
    ("2001-04-12", "Rapport ONU", "Premier rapport du Panel d'experts ONU sur l'exploitation illégale des ressources de la RDC.", "Régulation", False),
    ("2007-06-29", "Smartphones", "Lancement de l'iPhone : accélération de la demande en condensateurs au tantale.", "Technologie", True),
    ("2010-07-21", "Dodd-Frank", "Section 1502 de la loi Dodd-Frank (États-Unis) sur les minerais de conflit.", "Régulation", True),
    ("2010-09-11", "Suspension minière", "Suspension par le président Kabila de l'exploitation et de l'exportation des minerais au Nord-Kivu, Sud-Kivu et Maniema (11 sept. 2010 – 10 mars 2011).", "Régulation", False),
    ("2011-05-25", "Guide OCDE", "Guide OCDE sur le devoir de diligence pour des chaînes d'approvisionnement responsables.", "Régulation", False),
    ("2012-11-20", "M23 à Goma", "Le M23 prend brièvement le contrôle de Goma.", "Conflit", False),
    ("2017-05-17", "Règlement UE", "Adoption du règlement (UE) 2017/821 sur les minerais de conflit.", "Régulation", False),
    ("2018-03-09", "Code minier", "Promulgation du nouveau Code minier de la RDC.", "Régulation", False),
    ("2018-06-30", "Pic 2018", "Production mondiale record pour l'époque (1 890 t) et rebond du prix de la tantalite à 214 $/kg de Ta2O5, plus haut depuis 2014 (USGS).", "Marché", True),
    ("2021-01-01", "UE en vigueur", "Entrée en application du règlement européen sur les minerais de conflit.", "Régulation", False),
    ("2021-11-07", "Retour du M23", "Résurgence du M23 dans le Nord-Kivu.", "Conflit", False),
    ("2024-04-30", "Rubaya", "Le M23 prend le contrôle de la zone minière de Rubaya (Masisi).", "Conflit", True),
    ("2025-01-27", "Chute de Goma", "Le M23 et ses soutiens prennent Goma.", "Conflit", False),
]


# ---------------------------------------------------------------------------
def log(msg: str) -> None:
    print(f"[01] {msg}")


def require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"{name} : colonnes manquantes {missing}. Colonnes présentes : {list(df.columns)}")


# ---------------------------------------------------------------------------
# 1. Production mondiale (USGS)
# ---------------------------------------------------------------------------
def build_world_production() -> pd.DataFrame:
    raw_path = RAW / "usgs_tantalum_production.csv"
    if raw_path.exists():
        log(f"Lecture {raw_path.name}")
        raw = pd.read_csv(raw_path)
        require_columns(raw, ["Year", "Country", "Production_t"], raw_path.name)
        if "Edition" not in raw.columns:
            raw["Edition"] = pd.NA
        if "Is_Estimate" not in raw.columns:
            raw["Is_Estimate"] = False
        usgs_total = raw[raw["Country"] == "World total"].set_index("Year")["Production_t"]
        df = raw[(raw["Country"] != "World total")].dropna(subset=["Production_t"])
        df = df[df["Production_t"] > 0].copy()
        unknown = sorted(set(df["Country"]) - set(COUNTRY_INFO))
        if unknown:
            log(f"  ATTENTION pays sans traduction (gardés tels quels) : {unknown}")
        df["Source"] = "USGS Mineral Commodity Summaries " + df["Edition"].astype("Int64").astype(str)
        status = "source"
    else:
        log(f"{raw_path.name} absent -> génération synthétique (ordres de grandeur USGS)")
        rows = []
        for country, anchors in PRODUCTION_ANCHORS.items():
            xs, ys = zip(*sorted(anchors.items()))
            for year, value in zip(SYNTH_YEARS, np.interp(SYNTH_YEARS, xs, ys)):
                rows.append({"Year": year, "Country": country, "Production_t": round(float(value)),
                             "Is_Estimate": False})
        df = pd.DataFrame(rows)
        df["Source"] = "Synthétique — ordres de grandeur USGS (à remplacer)"
        usgs_total = pd.Series(dtype=float)
        status = "synthetique"

    df["Country_FR"] = df["Country"].map(lambda c: COUNTRY_INFO.get(c, (c, ""))[0])
    df["ISO3"] = df["Country"].map(lambda c: COUNTRY_INFO.get(c, ("", ""))[1])
    df["Is_DRC"] = df["Country"].eq(DRC_NAME)

    # Parts calculées sur la somme des pays publiés (cohérence interne) ;
    # le total arrondi de l'USGS est conservé pour référence.
    df["World_Total_t"] = df.groupby("Year")["Production_t"].transform("sum")
    df["USGS_World_Total_t"] = df["Year"].map(usgs_total)
    df["Share_World"] = (df["Production_t"] / df["World_Total_t"]).round(4)
    named = df["Country"] != OTHERS_NAME
    df["Rank"] = (df[named].groupby("Year")["Production_t"]
                  .rank(method="min", ascending=False).astype("Int64"))

    # Variation annuelle uniquement si l'année précédente est publiée pour ce pays
    prev = df.set_index(["Country", "Year"])["Production_t"]
    prev_val = [prev.get((c, y - 1), np.nan) for c, y in zip(df["Country"], df["Year"])]
    df["YoY_Change"] = np.where(np.array(prev_val) > 0,
                                (df["Production_t"] - prev_val) / np.array(prev_val), np.nan).round(4)
    df["Data_Status"] = status

    cols = ["Year", "Country_FR", "ISO3", "Is_DRC", "Production_t", "Is_Estimate",
            "World_Total_t", "USGS_World_Total_t", "Share_World", "Rank", "YoY_Change",
            "Source", "Data_Status"]
    return df[cols].sort_values(["Year", "Production_t"], ascending=[True, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2. Exports déclarés (UN Comtrade, HS 261590)
# ---------------------------------------------------------------------------
def build_drc_exports() -> pd.DataFrame | None:
    folder = RAW / "comtrade"
    files = (sorted(folder.glob("drc_exports_*.json")) + sorted(folder.glob("mirror_imports_from_drc_*.json"))
             if folder.exists() else [])
    if not files:
        log("comtrade/*.json absent -> pas de drc_exports.csv (KPI valeur export indisponible)")
        return None

    rows = []
    for f in files:
        payload = json.loads(f.read_text(encoding="utf-8"))
        mirror = f.name.startswith("mirror")
        for r in payload.get("data") or []:
            # Vue « déclaré RDC » : la contrepartie est le partenaire.
            # Vue « miroir » : la contrepartie est le pays déclarant (importateur).
            code = int(r["reporterCode"] if mirror else r["partnerCode"])
            name, role = PARTNERS.get(code, (str(code), "Autre"))
            qty_kg = r.get("netWgt") or r.get("qty") or 0
            rows.append({
                "Year": int(r["period"]),
                "Flow_View": "Déclaré par les importateurs (miroir)" if mirror else "Déclaré par la RDC",
                "Partner_Code": code,
                "Partner_FR": name,
                "Partner_Role": role,
                "Is_Total": code == 0,
                "Qty_t": round(qty_kg / 1000, 3),
                "Value_USD": round(float(r.get("primaryValue") or 0), 2),
                "HS_Code": str(r.get("cmdCode")),
            })
    df = pd.DataFrame(rows)

    # Les réponses miroir n'ont pas de ligne « Monde » : on la reconstitue
    totals = (df[(df["Flow_View"].str.contains("miroir")) & ~df["Is_Total"]]
              .groupby(["Year", "Flow_View", "HS_Code"], as_index=False)[["Qty_t", "Value_USD"]].sum())
    totals = totals.assign(Partner_Code=0, Partner_FR="Monde", Partner_Role="Total", Is_Total=True)
    df = pd.concat([df, totals], ignore_index=True)

    df["Unit_Value_USD_kg"] = (df["Value_USD"] / (df["Qty_t"] * 1000)).round(2)
    df["Share_Of_Total"] = (df["Qty_t"] / df.groupby(["Year", "Flow_View"])["Qty_t"]
                            .transform(lambda s: s[df.loc[s.index, "Is_Total"]].sum())).round(4)
    df["Unit"] = "t de concentré (poids brut) — HS 261590 : minerais de niobium, tantale, vanadium"
    df["Source"] = "UN Comtrade (API publique, aperçu)"
    df["Data_Status"] = "source"
    return df.sort_values(["Year", "Flow_View", "Is_Total", "Qty_t"],
                          ascending=[True, True, False, False]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 2b. Production de coltan par mode d'exploitation et par province (CTCPM 2025)
# ---------------------------------------------------------------------------
CTCPM_2025 = RAW / "ctcpm" / "ctcpm_statistiques_minieres_2025.pdf"
# Ordre des colonnes du Tableau 29 (vérifié avec les étiquettes du graphique de la même page)
CTCPM_T29_PROVINCES = ["Haut-Lomami", "Tanganyika", "Sud-Kivu", "Nord-Kivu", "Maniema"]
CTCPM_T30_COMPANIES = ["MMR", "United Cominière", "Crown Mining"]   # toutes au Haut-Lomami


def _fr_number(tok: str) -> float:
    return float(tok.replace(" ", "").replace(" ", "").replace(",", "."))


def _cumul_values(page_text: str, n: int) -> list[float]:
    line = next(l for l in page_text.splitlines() if l.strip().startswith("Cumul"))
    nums = re.findall(r"\d{1,3}(?: \d{3})*,\d{2}", line)
    if len(nums) != n:
        raise ValueError(f"Ligne Cumul inattendue : « {line} »")
    return [_fr_number(x) for x in nums]


def build_coltan_mode() -> pd.DataFrame | None:
    if not CTCPM_2025.exists():
        log("ctcpm/ctcpm_statistiques_minieres_2025.pdf absent -> pas de coltan_production_mode.csv")
        return None
    import pdfplumber
    with pdfplumber.open(CTCPM_2025) as pdf:
        pages = {i: pdf.pages[i].extract_text() or "" for i in range(len(pdf.pages))}
    t29 = next(t for t in pages.values() if "Tableau 29" in t)
    t30 = next(t for t in pages.values() if "Tableau 30" in t)
    t31 = next(t for t in pages.values() if "Tableau 31" in t)
    art = _cumul_values(t29, len(CTCPM_T29_PROVINCES) + 1)
    ind = _cumul_values(t30, len(CTCPM_T30_COMPANIES) + 1)
    tot = _cumul_values(t31, 3)
    if "TANGANYIKA; 600,75" not in t29.replace("\n", " ") and abs(art[1] - 600.75) > 0.01:
        log("  ATTENTION ordre des colonnes du Tableau 29 à revérifier")
    if abs(sum(art[:-1]) - art[-1]) > 0.05 or abs(art[-1] - tot[1]) > 0.05 or abs(ind[-1] - tot[0]) > 0.05:
        raise ValueError(f"CTCPM : totaux incohérents (artisanal {art}, industriel {ind}, total {tot})")

    rows = [{"Mode": "Artisanale", "Province": p, "Operator": "Exploitation artisanale", "Production_t": v}
            for p, v in zip(CTCPM_T29_PROVINCES, art[:-1])]
    rows += [{"Mode": "Industrielle", "Province": "Haut-Lomami", "Operator": c, "Production_t": v}
             for c, v in zip(CTCPM_T30_COMPANIES, ind[:-1])]
    df = pd.DataFrame(rows).assign(Year=2025)
    df["Share_Total"] = (df["Production_t"] / tot[2]).round(4)
    df["Unit"] = "t de coltan (concentré de colombo-tantalite)"
    df["Source"] = "CTCPM — Statistiques minières, exercice 2025 (tableaux 29 à 31)"
    df["Data_Status"] = "source"
    log(f"  CTCPM 2025 : coltan {tot[2]:.2f} t = artisanal {tot[1]:.2f} t + industriel {tot[0]:.2f} t")
    return df[["Year", "Mode", "Province", "Operator", "Production_t", "Share_Total", "Unit",
               "Source", "Data_Status"]]


# ---------------------------------------------------------------------------
# 2c. Prix et chaîne de valeur
# ---------------------------------------------------------------------------
SMARTPHONE_TA_MG = 20   # un iPhone broyé et analysé (Univ. de Plymouth, 2019) — chiffre rapporté par NotebookCheck


def build_tantalum_prices() -> pd.DataFrame | None:
    path = RAW / "usgs_tantalite_price.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path)
    df["Source"] = "USGS Mineral Commodity Summaries " + df["Edition"].astype(str)
    df["Data_Status"] = "source"
    return df


def build_value_chain(exports: pd.DataFrame | None, prices: pd.DataFrame | None) -> pd.DataFrame | None:
    us_path = RAW / "comtrade" / "usa_imports_810320_2024.json"
    if exports is None or prices is None or not us_path.exists():
        log("value_chain.csv : sources incomplètes -> non généré")
        return None
    year = 2024
    ex = exports[(exports["Year"] == year) & (exports["Flow_View"] == "Déclaré par la RDC") & exports["Is_Total"]].iloc[0]
    us = next(r for r in json.loads(us_path.read_text(encoding="utf-8"))["data"] if int(r["partnerCode"]) == 0)
    refined = us["primaryValue"] / us["netWgt"]
    ore = float(prices.loc[prices["Year"] == year, "Price_USD_kg_Ta2O5"].iloc[0])
    export_kg = float(ex["Unit_Value_USD_kg"])
    rows = [
        {"Step": 1, "Stage": "Export déclaré RDC", "Value": export_kg, "Unit": "USD/kg de concentré",
         "Source": f"UN Comtrade {year}, HS 261590, exports déclarés par la RDC", "Note": ""},
        {"Step": 2, "Stage": "Minerai sur le marché (tantalite)", "Value": ore, "Unit": "USD/kg de Ta2O5 contenu",
         "Source": "USGS Mineral Commodity Summaries 2026", "Note": "Prix moyen annuel"},
        {"Step": 3, "Stage": "Tantale brut ou en poudre", "Value": round(refined, 1), "Unit": "USD/kg de tantale",
         "Source": f"UN Comtrade {year}, HS 810320, valeur unitaire des importations des États-Unis",
         "Note": "Indicateur du prix du tantale transformé (pas un cours officiel)"},
        {"Step": 4, "Stage": "Tantale dans un smartphone", "Value": SMARTPHONE_TA_MG, "Unit": "mg par appareil",
         "Source": "Université de Plymouth (2019), rapporté par NotebookCheck",
         "Note": "Un seul iPhone analysé : ordre de grandeur, non représentatif"},
        {"Step": 5, "Stage": "Valeur du tantale d'un smartphone", "Value": round(SMARTPHONE_TA_MG * 1e-6 * refined * 100, 2),
         "Unit": "centimes USD par appareil", "Source": "Calcul : teneur (étape 4) × prix du tantale brut (étape 3)",
         "Note": "Ordre de grandeur"},
        {"Step": 6, "Stage": "Multiplicateur export → tantale brut", "Value": round(refined / export_kg, 1),
         "Unit": "× (USD/kg de produit)", "Source": "Calcul : étape 3 ÷ étape 1",
         "Note": "Compare le prix au kg de deux produits différents (concentré vs métal)"},
    ]
    df = pd.DataFrame(rows).assign(Year=year, Data_Status="source")
    df.loc[df["Step"].isin([4, 5]), "Data_Status"] = "estimation"
    return df[["Year", "Step", "Stage", "Value", "Unit", "Source", "Note", "Data_Status"]]


# ---------------------------------------------------------------------------
# 3. Sites miniers IPIS
# ---------------------------------------------------------------------------
def workers_band(n) -> str:
    if pd.isna(n):
        return "Non renseigné"
    if n < 50:
        return "< 50"
    if n < 200:
        return "50–199"
    if n < 500:
        return "200–499"
    return "≥ 500"


def normalize_ipis_official(visits: pd.DataFrame) -> pd.DataFrame:
    """Export officiel IPIS (1 ligne = 1 visite) -> 1 ligne = 1 site, état à la dernière visite."""
    v = visits.copy()
    v["visit_date"] = pd.to_datetime(v["visit_date"], errors="coerce")
    n_visits = v.groupby("pcode").size()
    first_year = v.groupby("pcode")["visit_date"].min().dt.year
    last = v.sort_values(["visit_date", "id"]).groupby("pcode").tail(1).copy()

    ag_types = last[["ag1_type", "ag2_type", "ag3_type"]].fillna("none")
    ag_names = last[["ag1", "ag2", "ag3"]]
    interference = ag_types.isin(INTERFERENCE_TYPES).any(axis=1)
    any_presence = ag_types.ne("none").any(axis=1)
    non_state = ag_types.isin({"ag_local", "ag_foreign"}).any(axis=1)
    fardc_bad = ag_types.eq("fardc_misbehave").any(axis=1)
    police_bad = ag_types.eq("police_misbehave").any(axis=1)
    actor = np.select(
        [non_state, fardc_bad, police_bad, any_presence],
        ["Groupe armé non étatique", "FARDC (pratiques illégales)",
         "Police (pratiques illégales)", "Forces de sécurité sans ingérence"],
        default="Aucun")

    minerals = last[["m1", "m2", "m3"]]
    trace_raw = last["traceability"]
    scheme = last["traceability_specify"].map(TRACE_FR)
    scheme = np.where(trace_raw.eq(1), scheme.fillna("Autre"),
                      np.where(trace_raw.eq(0), "Aucun", "Non renseigné"))

    return pd.DataFrame({
        "Site_ID": last["pcode"],
        "Site_Name": last["name"],
        "Province": last["province"],
        "Territory": last["territoire"],
        "Latitude": last["latitude"].round(5),
        "Longitude": last["longitude"].round(5),
        "Primary_Mineral": last["m1"].map(MINERAL_FR).fillna("Non renseigné"),
        "Is_Coltan": minerals.eq("coltan").any(axis=1),
        "Is_3T": last["is_3t_mine"].eq(1),
        "Workers": last["n_workers"].round().astype("Int64"),
        "Armed_Presence": interference,
        "Armed_Any_Presence": any_presence,
        "Armed_Actor_Type": actor,
        "Armed_Groups": ag_names.apply(lambda r: ", ".join(x for x in r.dropna().astype(str)), axis=1),
        "Traceability_Scheme": scheme,
        "Qualification": last["qualification"].map(QUALIF_FR).fillna("Non qualifié"),
        "Visit_Year": last["visit_date"].dt.year.astype("Int64"),
        "First_Visit_Year": last["pcode"].map(first_year).astype("Int64"),
        "N_Visits": last["pcode"].map(n_visits),
        "Visit_Onsite": last["visit_onsite"].eq(1),
        "Data_Origin": last["source"].map({"ipis": "IPIS", "thirdparty": "Partenaire IPIS"}).fillna(last["source"]),
        "Location_Origin": last["location_origin"].map({"gps": "GPS", "approx": "Approximative"}),
        "Is_Focus_Province": last["province"].isin(FOCUS_PROVINCES),
    })


def build_ipis_mines(n_sites: int = 900) -> pd.DataFrame:
    raw_path = RAW / "ipis_mines.csv"
    if raw_path.exists():
        log(f"Lecture {raw_path.name}")
        raw = pd.read_csv(raw_path, encoding="utf-8-sig")
        if {"pcode", "ag1_type", "visit_date"} <= set(raw.columns):
            df = normalize_ipis_official(raw)
            log(f"  Export officiel IPIS : {len(raw)} visites -> {len(df)} sites (dernière visite)")
            status, source = "source", "IPIS – International Peace Information Service vzw (ODC-By 1.0)"
            return finalize_ipis(df, status, source)
        df = raw.rename(columns=IPIS_COLUMN_MAP)
        require_columns(df, ["Site_ID", "Site_Name", "Province", "Latitude", "Longitude",
                             "Primary_Mineral", "Workers"], raw_path.name)
        df = df.dropna(subset=["Latitude", "Longitude"])
        df["Workers"] = pd.to_numeric(df["Workers"], errors="coerce").fillna(0).astype(int)
        if "Visit_Year" in df.columns:
            df["Visit_Year"] = pd.to_datetime(df["Visit_Year"], errors="coerce").dt.year.fillna(
                pd.to_numeric(df["Visit_Year"], errors="coerce")).astype("Int64")
        if "Armed_Presence" not in df.columns:
            df["Armed_Presence"] = df.get("Armed_Actor_Type", pd.Series(dtype=str)).notna()
        df = df.drop_duplicates("Site_ID")
        status, source = "source", "IPIS – International Peace Information Service vzw"
    else:
        log(f"{raw_path.name} absent -> génération synthétique ({n_sites} sites, ordres de grandeur IPIS)")
        rng = np.random.default_rng(SEED)
        weights = np.array([h[4] for h in MINING_HUBS])
        hub_idx = rng.choice(len(MINING_HUBS), size=n_sites, p=weights / weights.sum())
        minerals = rng.choice(list(MINERAL_MIX), size=n_sites, p=list(MINERAL_MIX.values()))
        rows, counters = [], {}
        for i in range(n_sites):
            province, territory, lat, lon, _ = MINING_HUBS[hub_idx[i]]
            mineral = minerals[i]
            prefix = PROVINCE_CODE[province]
            counters[prefix] = counters.get(prefix, 0) + 1
            workers = int(np.clip(rng.lognormal(mean=4.4, sigma=1.0), 5, 6000))
            p_traced = 0.0 if mineral == "Or" else {"Nord-Kivu": 0.35, "Sud-Kivu": 0.45,
                                                     "Maniema": 0.55, "Tanganyika": 0.65}[province]
            traced = bool(rng.random() < p_traced)
            armed = bool(rng.random() < min(ARMED_PROB[province] * (0.4 if traced else 1.15), 0.95))
            actor = ("Aucun" if not armed else
                     rng.choice(["Groupe armé non étatique", "Éléments FARDC", "Les deux"], p=[0.55, 0.30, 0.15]))
            qualification = ("Vert" if traced and not armed else
                             "Rouge" if armed and actor != "Éléments FARDC" else
                             "Jaune" if traced else "Non qualifié")
            rows.append({
                "Site_ID": f"{prefix}-{counters[prefix]:04d}",
                "Site_Name": f"Site {territory} {counters[prefix]:03d}",
                "Province": province, "Territory": territory,
                "Latitude": round(lat + rng.normal(0, 0.22), 5),
                "Longitude": round(lon + rng.normal(0, 0.22), 5),
                "Primary_Mineral": mineral, "Workers": workers,
                "Armed_Presence": armed, "Armed_Actor_Type": actor,
                "Traceability_Scheme": "ITSCI" if traced else "Aucun",
                "Qualification": qualification,
                "Visit_Year": int(rng.integers(2013, 2024)),
            })
        df = pd.DataFrame(rows)
        status, source = "synthetique", "Synthétique — ordres de grandeur IPIS (à remplacer)"

    return finalize_ipis(df, status, source)


def finalize_ipis(df: pd.DataFrame, status: str, source: str) -> pd.DataFrame:
    if "Is_Coltan" not in df.columns:
        df["Is_Coltan"] = df["Primary_Mineral"].astype(str).str.lower().str.contains("coltan|tantal")
    if "Is_3T" not in df.columns:
        df["Is_3T"] = df["Primary_Mineral"].astype(str).str.lower().str.contains(
            "coltan|tantal|cassit|wolfram")
    if "Traceability_Scheme" not in df.columns:
        df["Traceability_Scheme"] = "Non renseigné"
    if "Is_Focus_Province" not in df.columns:
        df["Is_Focus_Province"] = df["Province"].isin(FOCUS_PROVINCES)
    df["Is_Traced"] = df["Traceability_Scheme"].isin({"ITSCI", "BSP", "Autre"})
    df["Workers_Band"] = df["Workers"].map(workers_band)
    df["Source"] = source
    df["Data_Status"] = status
    cols = ["Site_ID", "Site_Name", "Province", "Territory", "Is_Focus_Province", "Latitude", "Longitude",
            "Primary_Mineral", "Is_Coltan", "Is_3T", "Workers", "Workers_Band", "Armed_Presence",
            "Armed_Any_Presence", "Armed_Actor_Type", "Armed_Groups", "Traceability_Scheme", "Is_Traced",
            "Qualification", "Visit_Year", "First_Visit_Year", "N_Visits", "Visit_Onsite", "Data_Origin",
            "Location_Origin", "Source", "Data_Status"]
    for c in cols:
        if c not in df.columns:
            df[c] = pd.NA
    return df[cols].sort_values("Site_ID").reset_index(drop=True)


# ---------------------------------------------------------------------------
# 4. Jalons historiques
# ---------------------------------------------------------------------------
def build_key_events(year_min: int, year_max: int) -> pd.DataFrame:
    raw_path = RAW / "key_events.csv"
    if raw_path.exists():
        log(f"Lecture {raw_path.name}")
        df = pd.read_csv(raw_path)
        require_columns(df, ["Date", "Label", "Description", "Category"], raw_path.name)
        if "Show_On_Chart" not in df.columns:
            df["Show_On_Chart"] = False
    else:
        log("key_events.csv absent -> liste intégrée de jalons")
        df = pd.DataFrame(KEY_EVENTS, columns=["Date", "Label", "Description", "Category", "Show_On_Chart"])
    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    df["Year"] = pd.to_datetime(df["Date"]).dt.year
    df = df.sort_values("Date").reset_index(drop=True)
    df.insert(0, "Event_ID", [f"EV{i + 1:02d}" for i in range(len(df))])
    df["In_Series_Range"] = df["Year"].between(year_min, year_max)
    return df[["Event_ID", "Date", "Year", "Label", "Description", "Category",
               "Show_On_Chart", "In_Series_Range"]]


# ---------------------------------------------------------------------------
def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    wp = build_world_production()
    # Jalons pré-joints à la production (évite une relation dans Tableau) : 1 libellé par année affichée
    events = build_key_events(int(wp["Year"].min()), int(wp["Year"].max()))
    shown = events[events["Show_On_Chart"].astype(bool)].groupby("Year")["Label"].first()
    wp["Event_Label"] = wp["Year"].map(shown).fillna("")
    wp["Show_Event"] = wp["Year"].isin(shown.index)
    exports = build_drc_exports()
    prices = build_tantalum_prices()
    outputs = {
        "world_production.csv": wp,
        "drc_exports.csv": exports,
        "coltan_production_mode.csv": build_coltan_mode(),
        "tantalum_prices.csv": prices,
        "value_chain.csv": build_value_chain(exports, prices),
        "ipis_mines_rdc.csv": build_ipis_mines(),
        "key_events.csv": events,
    }
    for name, df in outputs.items():
        if df is None:
            continue
        df.to_csv(PROCESSED / name, index=False, encoding="utf-8")
        log(f"-> data/processed/{name} ({len(df)} lignes, {df.shape[1]} colonnes)")

    drc = wp[wp["Is_DRC"]].set_index("Year")
    missing = sorted(set(range(wp["Year"].min(), wp["Year"].max() + 1)) - set(drc.index))
    last = drc.index.max()
    log(f"Contrôle {last} : RDC = {drc.at[last, 'Production_t']:.0f} t Ta, "
        f"{drc.at[last, 'Share_World']:.1%} du total ({drc.at[last, 'World_Total_t']:.0f} t)"
        + (" [estimation]" if drc.at[last, "Is_Estimate"] else ""))
    if missing:
        log(f"Années sans valeur RDC publiée par l'USGS (incluse dans « Autres pays ») : {missing}")
    mines = outputs["ipis_mines_rdc.csv"]
    log(f"Contrôle IPIS ({mines['Data_Status'].iloc[0]}) : {len(mines)} sites, "
        f"{mines['Armed_Presence'].mean():.0%} avec présence armée")


if __name__ == "__main__":
    main()
