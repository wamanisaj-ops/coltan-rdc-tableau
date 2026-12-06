"""
03_render_backgrounds.py — Rendu des fonds UI (PNG @2x) et des coordonnées Tableau.

Pour chaque page de ui_templates/ :
  1. ouvre la page dans Chromium (viewport 1440 x 900, device_scale_factor = 2) ;
  2. exporte le fond en PNG 2880 x 1800 -> assets/backgrounds_png/pageN_xxx.png ;
  3. mesure chaque élément [data-zone] (zones vides de graphiques, boutons, conteneurs masqués) ;
  4. exporte une version de contrôle avec les zones encadrées -> backgrounds_png/_debug/.
Puis :
  5. écrit ui_templates/zones.js (lu par overlay_tutorial.html) ;
  6. exporte les 4 overlays d'aide transparents -> backgrounds_png/overlay_tutorial_pN.png ;
  7. écrit tableau/layout_coords.json et tableau/LAYOUT_COORDS.md.

Prérequis : pip install playwright && python -m playwright install chromium
Usage     : python scripts/03_render_backgrounds.py
"""

from __future__ import annotations

import json
import struct
import sys
from datetime import date
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "ui_templates"
OUT = ROOT / "assets" / "backgrounds_png"
DEBUG_OUT = OUT / "_debug"
TABLEAU = ROOT / "tableau"

VIEWPORT = {"width": 1440, "height": 900}
SCALE = 2

PAGES = {
    0: ("page0_intro", "00. Accueil — Vidéo plein écran & bouton « Explorer le dashboard »"),
    1: ("page1_overview", "01. Poids Mondial — Vue d'ensemble & Géographie"),
    2: ("page2_production", "02. Production — Dynamiques historiques"),
    3: ("page3_value_chain", "03. Chaîne de Valeur — Flux mondiaux"),
    4: ("page4_impact", "04. Enjeux & Mines — Traçabilité & Méthodologie"),
}
CTA_PNG = "intro_cta.png"   # bouton « Explorer le dashboard » de l'accueil (image du bouton Navigation)
SHARED_PREFIXES = ("nav_tab_", "nav_home", "btn_", "dzv_")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ZONES_JS = """() => [...document.querySelectorAll('[data-zone]')].map(el => {
  const r = el.getBoundingClientRect();
  return { id: el.dataset.zone, type: el.dataset.type || '', label: el.dataset.label || '',
           x: r.x, y: r.y, w: r.width, h: r.height };
})"""

FONTS_JS = """() => ({
  Cinzel: document.fonts.check('600 28px Cinzel'),
  Inter: document.fonts.check('600 15px Inter'),
  'Space Grotesk': document.fonts.check('600 12px "Space Grotesk"'),
})"""


def log(msg: str) -> None:
    print(f"[03] {msg}")


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def open_ready(page: Page, url: str) -> None:
    page.goto(url, wait_until="networkidle")
    page.wait_for_function("document.body.dataset.ready === '1'", timeout=20_000)
    page.wait_for_timeout(150)


def measure(page: Page, page_num: int) -> list[dict]:
    zones = []
    for z in page.evaluate(ZONES_JS):
        for k in ("x", "y", "w", "h"):
            if abs(z[k] - round(z[k])) > 0.01:
                log(f"  ATTENTION p{page_num} {z['id']}.{k} = {z[k]:.2f} n'est pas entier")
            z[k] = int(round(z[k]))
        zones.append(z)
    ids = [z["id"] for z in zones]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise ValueError(f"Page {page_num} : identifiants data-zone dupliqués {sorted(dupes)}")
    return zones


def render_pages(browser) -> dict[int, list[dict]]:
    ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
    page = ctx.new_page()
    all_zones: dict[int, list[dict]] = {}
    for num, (stem, _) in PAGES.items():
        url = (TEMPLATES / f"{stem}.html").as_uri()
        open_ready(page, url)
        fonts = page.evaluate(FONTS_JS)
        missing = [f for f, ok in fonts.items() if not ok]
        if missing:
            log(f"  ATTENTION polices non chargées {missing} (réseau ?) : rendu avec polices de repli")

        out = OUT / f"{stem}.png"
        all_zones[num] = measure(page, num)
        if num == 0:   # accueil : fond = image fixe de la vidéo sans le bouton, puis le bouton seul
            open_ready(page, url + "?no-cta")
            page.screenshot(path=str(out), full_page=False)
            open_ready(page, url + "?cta-only")
            cta = OUT / CTA_PNG
            page.locator("[data-zone=intro_cta]").screenshot(path=str(cta), omit_background=True)
            log(f"{cta.relative_to(ROOT).as_posix()} ({'x'.join(map(str, png_size(cta)))}, transparent)")
        else:
            page.screenshot(path=str(out), full_page=False)

        open_ready(page, url + "?debug")
        page.screenshot(path=str(DEBUG_OUT / f"{stem}_debug.png"), full_page=False)

        w, h = png_size(out)
        log(f"{out.relative_to(ROOT).as_posix()} ({w}x{h}, {len(all_zones[num])} zones)")
    ctx.close()
    return all_zones


def write_zones_js(all_zones: dict[int, list[dict]]) -> None:
    data = {n: {z["id"]: {k: z[k] for k in ("x", "y", "w", "h")} for z in zs}
            for n, zs in all_zones.items()}
    (TEMPLATES / "zones.js").write_text(
        "// Généré par scripts/03_render_backgrounds.py — ne pas modifier à la main.\n"
        f"window.ZONES = {json.dumps(data, ensure_ascii=False, indent=1)};\n",
        encoding="utf-8",
    )
    log("ui_templates/zones.js")


def render_overlays(browser) -> None:
    ctx = browser.new_context(viewport=VIEWPORT, device_scale_factor=SCALE)
    page = ctx.new_page()
    for num in [n for n in PAGES if n]:   # pas de guide d'aide sur l'accueil
        open_ready(page, (TEMPLATES / "overlay_tutorial.html").as_uri() + f"?page={num}")
        if page.locator("#error").count():
            raise RuntimeError(page.locator("#error").inner_text())
        out = OUT / f"overlay_tutorial_p{num}.png"
        page.screenshot(path=str(out), full_page=False, omit_background=True)
        w, h = png_size(out)
        log(f"{out.relative_to(ROOT).as_posix()} ({w}x{h}, transparent)")
    ctx.close()


# ---------------------------------------------------------------------------
# Documentation Tableau
# ---------------------------------------------------------------------------
def row(z: dict) -> str:
    return f"| `{z['id']}` | {z['type']} | {z['x']} | {z['y']} | {z['w']} | {z['h']} | {z['label']} |"


TABLE_HEAD = "| Zone | Type | x | y | w | h | Contenu |\n| :--- | :--- | ---: | ---: | ---: | ---: | :--- |"


def write_layout_md(all_zones: dict[int, list[dict]]) -> None:
    shared = [z for z in all_zones[1] if z["id"].startswith(SHARED_PREFIXES)]
    shared_ref = {z["id"]: z for z in shared}
    for n, zs in all_zones.items():
        for z in zs:
            ref = shared_ref.get(z["id"])
            if ref and any(ref[k] != z[k] for k in ("x", "y", "w", "h")):
                log(f"  ATTENTION {z['id']} diffère entre la page 1 et la page {n}")

    lines = [
        "# LAYOUT_COORDS — Coordonnées Tableau (px entiers)",
        "",
        f"> Généré automatiquement par `scripts/03_render_backgrounds.py` le {date.today():%d/%m/%Y}. "
        "Ne pas modifier à la main : relancer le script après toute modification de `ui_templates/`.",
        "",
        "## Réglages communs à chaque tableau de bord",
        "",
        "1. **Taille** : Fixe — `1440 x 900`.",
        "2. **Fond** : objet *Image* flottant en `x 0 · y 0 · w 1440 · h 900`, "
        "fichier `assets/backgrounds_png/pageN_xxx.png` (2880 x 1800, Tableau le met à l'échelle), "
        "option *Ajuster l'image* cochée.",
        "3. **Feuilles** : toutes en *flottant*, fond de feuille et de tableau de bord **transparent** (*Aucun*), "
        "marges intérieures et extérieures à **0**, titres masqués.",
        "4. Saisir `x, y, w, h` dans le panneau **Disposition** → *Position et taille* pour chaque zone ci-dessous.",
        "5. Ordre des calques (du bas vers le haut) : image de fond → feuilles → conteneur Filtres → "
        "image overlay d'aide → bouton *Aide* (il doit rester cliquable au-dessus de l'overlay).",
        "",
        "## Éléments partagés (identiques sur les pages 01 à 04 ; l'accueil n'a que `nav_tab_N`)",
        "",
        TABLE_HEAD,
        *[row(z) for z in shared],
        "",
        "- `nav_tab_N` : objet **Navigation** (bouton transparent, texte vide) vers le tableau de bord N.",
        "- `nav_home` : objet **Navigation** transparent sur le logo, vers l'accueil (pages 01 à 04).",
        "- `btn_filters` / `btn_help` : bouton **Afficher/Masquer** invisible (image "
        "`button_transparent.png`) qui bascule le panneau Filtres / le guide d'aide (voir `FORMULAS.md` §2).",
        "- `dzv_filters_panel` : conteneur vertical flottant, masqué au départ.",
        "- `dzv_help_overlay` : conteneur flottant contenant l'image "
        "`assets/backgrounds_png/overlay_tutorial_pN.png`, masqué au départ.",
        "",
    ]
    for n, (stem, title) in PAGES.items():
        own = [z for z in all_zones[n] if not z["id"].startswith(SHARED_PREFIXES)]
        overlay = (f" · Overlay d'aide : `assets/backgrounds_png/overlay_tutorial_p{n}.png`" if n else
                   " · `intro_video` : objet **Page Web** plein écran (URL `INTRO_VIDEO_URL`, voir"
                   " `GUIDE_TABLEAU_PUBLIC.md`) · `intro_cta` : objet **Navigation** avec l'image"
                   f" `assets/backgrounds_png/{CTA_PNG}`, au-dessus de la vidéo")
        lines += [
            f"## Page {n} — {title}",
            "",
            f"Fond : `assets/backgrounds_png/{stem}.png`{overlay}",
            "",
            TABLE_HEAD,
            *[row(z) for z in own],
            "",
        ]
    (TABLEAU / "LAYOUT_COORDS.md").write_text("\n".join(lines), encoding="utf-8")
    (TABLEAU / "layout_coords.json").write_text(
        json.dumps({f"page{n}": zs for n, zs in all_zones.items()}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    log("tableau/LAYOUT_COORDS.md + tableau/layout_coords.json")


def main() -> None:
    for d in (OUT, DEBUG_OUT, TABLEAU):
        d.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        all_zones = render_pages(browser)
        write_zones_js(all_zones)
        render_overlays(browser)
        browser.close()
    write_layout_md(all_zones)


if __name__ == "__main__":
    main()
