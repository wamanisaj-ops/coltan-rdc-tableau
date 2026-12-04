"""
00_extract_usgs_mcs.py — Extraction de la production minière mondiale de tantale
depuis les fiches PDF « Mineral Commodity Summaries » (USGS), éditions 2007 à 2026.

Entrée  : data/raw/usgs_mcs/mcsYYYY.pdf
Sortie  : data/raw/usgs_tantalum_production.csv
          Year, Country, Production_t, Edition, Is_Estimate
          (une ligne par pays et par année, valeur de l'édition LA PLUS RÉCENTE
           qui publie cette année — les révisions de l'USGS sont donc prises en compte)
          + lignes Country = "World total" (total mondial arrondi publié par l'USGS)

Chaque édition N publie deux années : N-2 (révisée) et N-1 (estimée, suffixe « e »).
Les appels de note en exposant (ex. « Brazil ¹¹210 ») sont supprimés en filtrant les
caractères de petite taille de police.

Usage : python scripts/00_extract_usgs_mcs.py
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "usgs_mcs"
OUT = ROOT / "data" / "raw" / "usgs_tantalum_production.csv"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

VALUE = re.compile(r"^\*?(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)$")
DASH = {"—", "–", "-", "�", "�"}
HEADER = re.compile(r"\b(20\d{2})(e?)\s+(20\d{2})(e?)\b")


def log(msg: str) -> None:
    print(f"[00] {msg}")


def body_text(pdf_path: Path) -> str:
    """Texte des pages sans les caractères en exposant (taille < 80 % du corps)."""
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        sizes = Counter(round(c["size"], 1) for p in pdf.pages for c in p.chars)
        body = sizes.most_common(1)[0][0]
        for page in pdf.pages:
            kept = page.filter(lambda o: o.get("object_type") != "char" or o["size"] >= body * 0.8)
            pages.append(kept.extract_text() or "")
    return "\n".join(pages)


def parse_token(tok: str) -> float | None | str:
    tok = tok.strip()
    if tok in DASH:
        return 0.0
    if tok in {"NA", "W", "XX"}:
        return None
    if VALUE.match(tok):
        return float(tok.lstrip("*").replace(",", ""))
    return "TEXT"


def parse_edition(pdf_path: Path) -> list[dict]:
    edition = int(re.search(r"(\d{4})", pdf_path.stem).group(1))
    lines = body_text(pdf_path).splitlines()

    start = next(i for i, l in enumerate(lines) if "Mine production" in l)
    header_idx = next(i for i in range(start, start + 4) if HEADER.search(lines[i]))
    y1, e1, y2, e2 = HEADER.search(lines[header_idx]).groups()
    years = [(int(y1), bool(e1)), (int(y2), bool(e2))]

    rows = []
    for line in lines[header_idx + 1:]:
        if line.startswith("World Resources") or line.startswith("World total"):
            if line.startswith("World total"):
                vals = [parse_token(t) for t in line.split()[-4:]]
                nums = [v for v in vals if v != "TEXT"]
                for (year, est), v in zip(years, nums[:2]):
                    rows.append({"Year": year, "Country": "World total", "Production_t": v,
                                 "Edition": edition, "Is_Estimate": est})
            break
        tokens = line.split()
        parsed = [parse_token(t) for t in tokens]
        first = next((k for k, v in enumerate(parsed) if v != "TEXT"), None)
        if first is None or first == 0:
            continue
        country = " ".join(tokens[:first]).strip()
        values = parsed[first:first + 2]
        if len(values) < 2 or "TEXT" in values:
            log(f"  ATTENTION {pdf_path.name} : ligne ignorée « {line} »")
            continue
        for (year, est), v in zip(years, values):
            rows.append({"Year": year, "Country": country, "Production_t": v,
                         "Edition": edition, "Is_Estimate": est})
    # Le suffixe « e » (exposant) est retiré par le filtre : règle USGS = l'année N-1
    # d'une édition N est toujours une estimation.
    for r in rows:
        r["Is_Estimate"] = r["Year"] == edition - 1
    return rows


PRICE_OUT = ROOT / "data" / "raw" / "usgs_tantalite_price.csv"
LB_PER_KG = 2.20462


def parse_price(pdf_path: Path, text: str) -> list[dict]:
    """Ligne « Price, tantalite » des Salient Statistics (5 années), convertie en USD/kg de Ta2O5."""
    edition = int(re.search(r"(\d{4})", pdf_path.stem).group(1))
    header = re.search(r"Salient Statistics—United States:\s*((?:\d{4}e?\s*){5})", text)
    line = next((l for l in text.splitlines() if l.startswith("Price, tantalite")), None)
    if not header or not line:
        log(f"  ATTENTION {pdf_path.name} : prix de la tantalite introuvable")
        return []
    years = [int(y.rstrip("e")) for y in header.group(1).split()]
    per_lb = "pound" in line
    values = [parse_token(t) for t in line.split()[-5:]]
    rows = []
    for year, v in zip(years, values):
        if isinstance(v, float):
            rows.append({"Year": year, "Price_USD_kg_Ta2O5": round(v * LB_PER_KG if per_lb else v, 1),
                         "Reported_Unit": "USD/lb Ta2O5" if per_lb else "USD/kg Ta2O5",
                         "Edition": edition, "Is_Estimate": year == edition - 1})
    return rows


def main() -> None:
    pdfs = sorted(SRC.glob("mcs*.pdf"))
    if not pdfs:
        sys.exit(f"[00] Aucun PDF dans {SRC}")

    prices = []
    for pdf in pdfs:
        prices += parse_price(pdf, body_text(pdf))
    pr = pd.DataFrame(prices)
    pr = pr[pr["Edition"] == pr.groupby("Year")["Edition"].transform("max")].sort_values("Year")
    pr.to_csv(PRICE_OUT, index=False, encoding="utf-8")
    log(f"-> {PRICE_OUT.relative_to(ROOT).as_posix()} ({len(pr)} années, "
        f"{pr['Year'].min()}–{pr['Year'].max()})")

    records = []
    for pdf in pdfs:
        rows = parse_edition(pdf)
        n = len({r["Country"] for r in rows})
        log(f"{pdf.name} : {n} lignes pays/total, années {sorted({r['Year'] for r in rows})}")
        records += rows

    df = pd.DataFrame(records)
    df["Country"] = (df["Country"].str.replace(r"\s*\(rounded\)", "", regex=True)
                     .replace({"Other": "Other countries"}))
    # Pour chaque année : TOUTES les lignes de l'édition la plus récente qui la publie.
    # (Choisir pays par pays mélangerait des éditions et compterait deux fois les pays
    #  passés entre-temps dans « Other countries ».)
    best = df.groupby("Year")["Edition"].transform("max")
    latest = df[df["Edition"] == best].sort_values(["Year", "Country"]).reset_index(drop=True)
    latest.to_csv(OUT, index=False, encoding="utf-8")
    log(f"-> {OUT.relative_to(ROOT).as_posix()} ({len(latest)} lignes, "
        f"{latest['Year'].min()}–{latest['Year'].max()})")

    drc = latest[latest["Country"] == "Congo (Kinshasa)"].set_index("Year")["Production_t"]
    world = latest[latest["Country"] == "World total"].set_index("Year")["Production_t"]
    log("Contrôle RDC / monde (t Ta) : " + ", ".join(
        f"{y}: {drc.get(y, float('nan')):.0f}/{world.get(y, float('nan')):.0f}" for y in drc.index))


if __name__ == "__main__":
    main()
