# Projet : Dashboard Tableau Public — Le Coltan en RD Congo

## 1. Vision & Objectif
Créer un dashboard éditorial haut de gamme sur **Tableau Public** consacré au **coltan (tantale) en République Démocratique du Congo**, inspiré du niveau de finition de *The World of Peaches* (Gus Bavia, vainqueur Power BI Dataviz World Championship 2026).

**Principes directeurs :**
- **Design System strict** sur 4 pages cohérentes (format fixe `1440 x 900 px`).
- **Approche hybride** : génération automatisée des fonds d'écran UI haute définition (`2880 x 1800 px`, PNG @2x) via HTML/CSS + Playwright (en alternative ou complément à Figma), puis superposition de feuilles Tableau transparentes positionnées au pixel près.
- **Rigueur des données** : sources ouvertes vérifiables (USGS, IPIS, UN Comtrade, ITIE RDC).
- **Accessibilité (WCAG AA/AAA)** : contrastes validés, calques de tutoriel guidé via *Dynamic Zone Visibility* (DZV).

---

## 2. Structure du Dépôt (à initialiser)

```text
coltan-rdc-tableau/
├── CLAUDE.md                     # Ce fichier de spécifications
├── data/
│   ├── raw/                      # Fichiers bruts téléchargés (USGS, IPIS, Comtrade)
│   └── processed/                # CSV propres prêts pour Tableau Public
│       ├── world_production.csv  # Production mondiale historique (USGS)
│       ├── ipis_mines_rdc.csv    # Sites miniers géolocalisés (IPIS)
│       ├── trade_sankey.csv      # Flux d'exportation & chaîne de valeur (Sankey)
│       ├── waffle_grid.csv       # Grille 10x10 pour le Waffle Chart
│       └── key_events.csv        # Jalons historiques pour annotations
├── scripts/
│   ├── 01_fetch_and_clean.py     # Nettoyage et normalisation des données
│   ├── 02_build_waffle_sankey.py # Génération des tables techniques (Waffle, Sankey)
│   └── 03_render_backgrounds.py  # Rendu PNG 2x des 4 fonds UI + Overlays DZV (Playwright)
├── ui_templates/                 # Templates HTML/CSS des 4 pages + Overlays DZV
│   ├── styles.css                # Tokens du Design System
│   ├── page1_overview.html
│   ├── page2_production.html
│   ├── page3_value_chain.html
│   ├── page4_impact.html
│   └── overlay_tutorial.html
├── assets/
│   ├── ai_textures/              # Textures minérales sombres générées par IA
│   └── backgrounds_png/          # Exports PNG 2880x1800 prêts pour Tableau
└── tableau/
    ├── LAYOUT_COORDS.md          # Coordonnées exactes (x, y, w, h) pour Tableau
    └── FORMULAS.md               # Champs calculés Tableau (Waffle, DZV, KPIs)
```

---

## 3. Design System (Tokens & Règles UI)

### Dimensions & Grille
- **Canvas Tableau :** `1440 x 900 px` (fixe).
- **Export PNG :** `2880 x 1800 px` (scale `2x`).
- **Marge extérieure :** `32 px` | **Gouttière :** `20 px`.
- **Barre de navigation haute :** `1440 x 68 px` (identique sur les 4 pages).
- **Pied de page :** `1440 x 28 px` (sources, auteur, millésime).
- **Zone utile :** `1376 x 760 px`.
- **Rayons de bordure :** Cartes `16 px`, Boutons `8 px` / pilules `999 px`, Badges `6 px`.

### Palette de Couleurs (WCAG Validée)
| Token CSS | Hex | Usage |
| :--- | :--- | :--- |
| `--bg-canvas` | `#0F1012` | Fond global sombre minéral |
| `--bg-card` | `rgba(24, 26, 30, 0.88)` | Fond des cartes KPI et graphiques (`#181A1E`) |
| `--bg-elevated` | `#241E17` | Survol, tooltips, zone de focus |
| `--accent-gold` | `#C98B20` | Couleur signature (RDC, KPI héros, onglet actif) |
| `--accent-gold-light` | `#E8B85A` | Chiffres clés, étiquettes mises en avant |
| `--accent-earth` | `#C85A32` | Alertes, sites non tracés, variations négatives |
| `--accent-copper` | `#5F4519` | Dégradés d'ambiance, bordures actives |
| `--text-primary` | `#F4F2EE` | Titres et valeurs principales |
| `--text-secondary` | `#A39E93` | Sous-titres, axes, légendes |
| `--border-subtle` | `rgba(201, 139, 32, 0.18)` | Contours fins `1px` des cartes |

### Typographie (Hybride)
- **Statique (dans les fonds HTML/PNG) :** `Cinzel` ou `Space Grotesk` pour H1 (`28 px`), `Inter` pour sous-titres (`13 px`) et labels de navigation.
- **Dynamique (dans Tableau Public) :** Exclusivement la famille native `Tableau` (`Tableau Bold` `34 px` pour Hero KPI, `Tableau Semibold` `15 px` pour H2, `Tableau Book` `10–11 px` pour axes).

---

## 4. Architecture des 4 Pages & Coordonnées Cibles

Chaque page contient la même barre de navigation (`01. Poids Mondial` | `02. Production` | `03. Chaîne de Valeur` | `04. Enjeux & Mines`) et deux boutons d'action à droite (`Filtres` et `? Aide` pour la DZV).

### Page 1 — Vue d'ensemble & Géographie
- **Rangée haute (4 Cartes Hero KPI, hauteur `115 px`) :**
  1. Part de la RDC dans la production mondiale (%)
  2. Production annuelle RDC (tonnes de tantale)
  3. Valeur estimée à l'export (M USD)
  4. Sites miniers artisanaux recensés (IPIS)
- **Corps gauche (`55%` largeur) :** Carte Mapbox sombre centrée sur l'est de la RDC (Nord-Kivu, Sud-Kivu, Tanganyika, Maniema).
- **Corps droit (`45%` largeur) :**
  - Haut : **Waffle Chart 10x10** (Part RDC vs Reste du monde).
  - Bas : Top 5 des pays producteurs (barres horizontales arrondies).

### Page 2 — Production & Dynamiques Historiques
- **Zone principale (`65%` largeur) :** Courbe/aire lissée sur 20 ans (USGS) avec lignes de référence verticales annotées (Smartphones 2007, Dodd-Frank 2010, pic 2018, tensions régionales).
- **Colonne droite (`35%` largeur) :** 2 *Donut charts* empilés (Production par province + Part artisanale vs industrielle) + encart narratif.

### Page 3 — Chaîne de Valeur & Flux Mondiaux
- **Zone centrale (`70%` hauteur) :** Diagramme de **Sankey** (`RDC Extraction` → `Pays de transit / raffinage` → `Industries finales : Électronique, Aérospatial, Auto`).
- **Rangée basse (`30%` hauteur) :** Comparaison de la captation de valeur (prix au kilo à la mine vs tantale raffiné vs valeur dans un smartphone).

### Page 4 — Enjeux Humains, Traçabilité & Méthodologie
- **Zone gauche (`60%` largeur) :** Graphique à bulles (données IPIS) croisant taille des sites (nombre de creuseurs) et statut de traçabilité / présence de groupes armés.
- **Zone droite (`40%` largeur) :** Synthèse factuelle + transparence méthodologique (USGS, IPIS, UN Comtrade, ITIE RDC et limites liées au commerce informel).

---

## 5. Instructions d'Exécution pour Claude Code

Lorsque je te demande d'avancer sur ce projet, suis cet ordre logique :

### Étape 1 : Initialisation & Données
1. Crée l'arborescence complète du projet.
2. Écris `scripts/01_fetch_and_clean.py` pour charger/nettoyer les données réelles (ou générer un jeu de données réaliste basé sur les ordres de grandeur USGS/IPIS si les fichiers bruts ne sont pas encore dans `data/raw/`, en indiquant clairement les colonnes attendues).
3. Écris `scripts/02_build_waffle_sankey.py` pour produire :
   - `data/processed/waffle_grid.csv` (100 lignes : `Row` 1-10, `Col` 1-10, `Percentage` 0.01 à 1.00).
   - `data/processed/trade_sankey.csv` (format densifié avec `Path_ID`, `T` de -6 à 6 et fonction sigmoïde pour courbes de Bézier dans Tableau, ou format source/cible pour l'extension native Sankey).

### Étape 2 : Génération Automatisée des Fonds UI (Remplacement Figma)
1. Crée `ui_templates/styles.css` avec tous les tokens de la section 3.
2. Crée les 4 pages HTML (`1440 x 900 px`) + `overlay_tutorial.html` (fond transparent avec flèches `#E8B85A` et callouts explicatifs).
3. Écris `scripts/03_render_backgrounds.py` utilisant **Playwright** (`device_scale_factor=2`, viewport `1440x900`) pour exporter automatiquement chaque page HTML en PNG haute définition dans `assets/backgrounds_png/`.
4. Génère `tableau/LAYOUT_COORDS.md` listant automatiquement les coordonnées exactes (`x`, `y`, `w`, `h`) de chaque zone vide de carte, afin que je puisse les recopier dans le panneau Disposition de Tableau.

### Étape 3 : Documentation Tableau Public
1. Crée `tableau/FORMULAS.md` contenant tous les champs calculés prêts à copier-coller :
   - Logique du Waffle Chart (`[Couleur Waffle]`).
   - Paramètres booléens et actions pour la **Dynamic Zone Visibility (DZV)** (bouton `? Aide` et panneau `Filtres`).
   - Formatage personnalisé des KPIs (`▲ +12.4%` / `▼ -3.1%`).

---

## 6. Règles de Qualité & Contraintes
- **Python :** Utiliser `pandas`, `numpy` et `playwright` (environnement virtuel recommandé).
- **Lisibilité :** Les fonds générés doivent laisser les zones de graphiques totalement vides (pas de faux graphiques dessinés en dur dans le PNG), avec uniquement les conteneurs, titres H1/H2, icônes et bordures.
- **Précision :** Toujours documenter les coordonnées `x, y, w, h` en pixels entiers.