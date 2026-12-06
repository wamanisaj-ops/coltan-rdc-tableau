# LAYOUT_COORDS — Coordonnées Tableau (px entiers)

> Généré automatiquement par `scripts/03_render_backgrounds.py` le 04/12/2026. Ne pas modifier à la main : relancer le script après toute modification de `ui_templates/`.

## Réglages communs à chaque tableau de bord

1. **Taille** : Fixe — `1440 x 900`.
2. **Fond** : objet *Image* flottant en `x 0 · y 0 · w 1440 · h 900`, fichier `assets/backgrounds_png/pageN_xxx.png` (2880 x 1800, Tableau le met à l'échelle), option *Ajuster l'image* cochée.
3. **Feuilles** : toutes en *flottant*, fond de feuille et de tableau de bord **transparent** (*Aucun*), marges intérieures et extérieures à **0**, titres masqués.
4. Saisir `x, y, w, h` dans le panneau **Disposition** → *Position et taille* pour chaque zone ci-dessous.
5. Ordre des calques (du bas vers le haut) : image de fond → feuilles → conteneur Filtres → image overlay d'aide → bouton *Aide* (il doit rester cliquable au-dessus de l'overlay).

## Éléments partagés (identiques sur les pages 01 à 04 ; l'accueil n'a que `nav_tab_N`)

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `nav_home` | Navigation | 32 | 14 | 216 | 40 | Bouton de navigation vers l'accueil (vidéo) |
| `nav_tab_1` | Navigation | 276 | 16 | 152 | 36 | Bouton de navigation vers la page 1 (Poids Mondial) |
| `nav_tab_2` | Navigation | 434 | 16 | 136 | 36 | Bouton de navigation vers la page 2 (Production) |
| `nav_tab_3` | Navigation | 576 | 16 | 172 | 36 | Bouton de navigation vers la page 3 (Chaîne de Valeur) |
| `nav_tab_4` | Navigation | 754 | 16 | 160 | 36 | Bouton de navigation vers la page 4 (Enjeux & Mines) |
| `btn_filters` | Bouton Afficher/Masquer | 1214 | 16 | 96 | 36 | Ouvre / ferme le panneau Filtres |
| `btn_help` | Bouton Afficher/Masquer | 1320 | 16 | 88 | 36 | Ouvre / ferme le guide d'aide (au-dessus de l'overlay) |
| `dzv_filters_panel` | Conteneur masqué | 1088 | 76 | 320 | 440 | Panneau Filtres flottant (basculé par btn_filters) |
| `dzv_help_overlay` | Conteneur masqué | 0 | 0 | 1440 | 900 | Image overlay_tutorial_pN.png dans un conteneur (basculé par btn_help) |

- `nav_tab_N` : objet **Navigation** (bouton transparent, texte vide) vers le tableau de bord N.
- `nav_home` : objet **Navigation** transparent sur le logo, vers l'accueil (pages 01 à 04).
- `btn_filters` / `btn_help` : bouton **Afficher/Masquer** invisible (image `button_transparent.png`) qui bascule le panneau Filtres / le guide d'aide (voir `FORMULAS.md` §2).
- `dzv_filters_panel` : conteneur vertical flottant, masqué au départ.
- `dzv_help_overlay` : conteneur flottant contenant l'image `assets/backgrounds_png/overlay_tutorial_pN.png`, masqué au départ.

## Page 0 — 00. Accueil — Vidéo d'introduction & parcours

Fond : `assets/backgrounds_png/page0_intro.png` · `intro_video` : objet **Page Web** (URL `INTRO_VIDEO_URL`, voir `GUIDE_TABLEAU_PUBLIC.md`) ; `intro_ch_N` et `intro_cta` : objets **Navigation** transparents

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `intro_video` | Page Web | 49 | 223 | 960 | 540 | Objet Page Web : lecteur vidéo docs/intro/index.html hébergé en https (INTRO_VIDEO_URL) |
| `intro_ch_1` | Navigation | 1061 | 223 | 330 | 126 | Bouton de navigation vers la page 1 |
| `intro_ch_2` | Navigation | 1061 | 361 | 330 | 126 | Bouton de navigation vers la page 2 |
| `intro_ch_3` | Navigation | 1061 | 499 | 330 | 126 | Bouton de navigation vers la page 3 |
| `intro_ch_4` | Navigation | 1061 | 637 | 330 | 126 | Bouton de navigation vers la page 4 |
| `intro_cta` | Navigation | 1061 | 777 | 330 | 56 | Bouton « Explorer le dashboard » vers la page 1 |

## Page 1 — 01. Poids Mondial — Vue d'ensemble & Géographie

Fond : `assets/backgrounds_png/page1_overview.png` · Overlay d'aide : `assets/backgrounds_png/overlay_tutorial_p1.png`

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `p1_kpi_1` | KPI | 53 | 215 | 287 | 47 | Part RDC dans la production mondiale (%) + variation |
| `p1_kpi_2` | KPI | 402 | 215 | 287 | 47 | Production RDC (t de tantale) + variation |
| `p1_kpi_3` | KPI | 751 | 215 | 287 | 47 | Valeur des exports déclarés par la RDC, HS 261590 (M USD, drc_exports.csv) + variation |
| `p1_kpi_4` | KPI | 1100 | 215 | 287 | 47 | Nombre de sites miniers IPIS |
| `p1_map` | Carte | 49 | 358 | 712 | 475 | Carte Mapbox sombre des sites (ipis_mines_rdc.csv) |
| `p1_waffle` | Graphique | 815 | 358 | 191 | 191 | Waffle 10x10 (waffle_grid.csv) |
| `p1_waffle_legend` | Texte | 1026 | 358 | 365 | 191 | Part RDC en grand + légende RDC / Reste du monde |
| `p1_top5` | Graphique | 815 | 643 | 576 | 190 | Barres horizontales arrondies (world_production.csv) |

## Page 2 — 02. Production — Dynamiques historiques

Fond : `assets/backgrounds_png/page2_production.png` · Overlay d'aide : `assets/backgrounds_png/overlay_tutorial_p2.png`

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `p2_timeline` | Graphique | 49 | 223 | 847 | 610 | Aire lissée 20 ans + lignes de référence (world_production.csv, key_events.csv) |
| `p2_donut_province` | Graphique | 950 | 223 | 441 | 176 | Donut production de coltan par province (coltan_production_mode.csv) |
| `p2_donut_mode` | Graphique | 950 | 493 | 441 | 176 | Donut artisanal vs industriel (coltan_production_mode.csv) |
| `p2_narrative` | Texte | 950 | 763 | 441 | 70 | Encart narratif (texte dynamique) |

## Page 3 — 03. Chaîne de Valeur — Flux mondiaux

Fond : `assets/backgrounds_png/page3_value_chain.png` · Overlay d'aide : `assets/backgrounds_png/overlay_tutorial_p3.png`

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `p3_sankey` | Graphique | 49 | 223 | 1342 | 391 | Sankey polygones (trade_sankey.csv) |
| `p3_value_mine` | KPI | 53 | 700 | 287 | 131 | Valeur unitaire des exports déclarés par la RDC (USD/kg de concentré, drc_exports.csv) |
| `p3_value_refined` | KPI | 402 | 700 | 287 | 131 | Valeur unitaire des imports US de tantale brut / poudre, HS 810320 (value_chain.csv, étape 3) |
| `p3_value_phone` | KPI | 751 | 700 | 287 | 131 | Teneur en tantale d'un smartphone (~20 mg) et sa valeur (value_chain.csv, étapes 4-5) |
| `p3_value_ratio` | KPI | 1100 | 700 | 287 | 131 | Multiplicateur export déclaré → tantale brut (×N, value_chain.csv étape 6) + phrase de lecture |

## Page 4 — 04. Enjeux & Mines — Traçabilité & Méthodologie

Fond : `assets/backgrounds_png/page4_impact.png` · Overlay d'aide : `assets/backgrounds_png/overlay_tutorial_p4.png`

| Zone | Type | x | y | w | h | Contenu |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `p4_bubbles` | Graphique | 49 | 223 | 780 | 566 | Graphique à bulles (ipis_mines_rdc.csv) |
| `p4_bubbles_legend` | Légende | 49 | 801 | 780 | 32 | Légende couleur / taille |
| `p4_summary` | Texte | 883 | 223 | 508 | 258 | Synthèse (texte dynamique + mini-KPIs) |
| `p4_method` | Texte | 883 | 613 | 508 | 220 | Texte méthodologique et limites |
