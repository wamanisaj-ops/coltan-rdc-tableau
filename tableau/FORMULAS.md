# FORMULAS — Champs calculés, paramètres et actions Tableau Public

Tout est prêt à copier-coller (*Analyse → Créer un champ calculé*). Les noms entre crochets
correspondent aux colonnes des CSV de `data/processed/`.

> **Noms de champs** : si Tableau renomme automatiquement une colonne à l'import
> (ex. `Production_t` → `Production T`), adapter le nom entre crochets.
> **Coordonnées** des feuilles : voir `LAYOUT_COORDS.md`.

---

## 0. Sources de données

> **Raccourci** : `tableau/coltan_rdc.twb` (généré par `scripts/04_build_twb.py`) contient déjà ces
> 8 sources, le paramètre `[Année]`, tous les champs calculés de ce document, les 22 feuilles et
> les 4 tableaux de bord (fonds, navigation, panneau Filtres, guide d'aide). Chaque source est déjà
> branchée sur son **extrait** `tableau/extraits/*.hyper`, comme l'exige Tableau Public.

Chaque source correspond à **un seul fichier**, sans relation entre tables : le Waffle et les jalons sont
pré-joints par les scripts Python.

| Source Tableau | Fichier | Contenu |
| :--- | :--- | :--- |
| `Production` | `world_production.csv` | Production par pays et par année + jalons (`Event_Label`, `Show_Event`) |
| `Waffle` | `waffle_by_year.csv` | Grille 10 × 10 par année, part RDC pré-calculée |
| `Exports` | `drc_exports.csv` (UN Comtrade, HS 261590) | — |
| `Production coltan` | `coltan_production_mode.csv` (CTCPM, 2025) | — |
| `Chaîne de valeur` | `value_chain.csv` (USGS, UN Comtrade) | — |
| `Prix` | `tantalum_prices.csv` (USGS, prix de la tantalite 2002–2025) | — |
| `Mines IPIS` | `ipis_mines_rdc.csv` | — |
| `Sankey` | `trade_sankey.csv` | — |

> **Unités** : `world_production` = tonnes de **tantale contenu** (USGS). `drc_exports` et `trade_sankey`
> = tonnes de **concentré** (poids brut, code SH 261590 qui regroupe minerais de niobium, tantale et vanadium).
> Ne jamais additionner ou diviser l'une par l'autre.

---

## 1. Paramètres

| Paramètre | Type | Valeurs | Défaut | Rôle |
| :--- | :--- | :--- | :--- | :--- |
| `[Année]` | Entier | Liste : *Ajouter à partir du champ* `Year` (2005–2025) | `2024` | Année des KPI, du Waffle et du Top 5 |

> Défaut `2024` : dernière année **révisée** par l'USGS (2025 est une estimation) et dernière année
> disponible dans UN Comtrade. Les exports ne couvrent que 2023–2024 : pour les autres années, le KPI
> « valeur export » affiche « — ».

---

## 2. Boutons `? Aide` et `Filtres` — boutons *Afficher/Masquer*

Le guide d'aide et le panneau Filtres sont deux **conteneurs flottants masqués au départ**, chacun
basculé par un bouton natif *Afficher/Masquer* (Tableau 2019.2 et plus, disponible dans Tableau Public).
Aucun paramètre, aucune feuille-bouton, aucune action.

> **Pourquoi pas la visibilité dynamique (DZV) pilotée par paramètre ?** Testée le 2026-12-04 dans
> Tableau Public 2026.3 : la feuille-bouton + action de paramètre laissait la marque **sélectionnée**
> (rectangle bleu) et il fallait **deux clics** pour refermer. L'astuce de désélection (action de filtre
> `[Vrai]` → `[Faux]` sur la feuille elle-même) restait sans effet. Le bouton *Afficher/Masquer* bascule
> en un clic, sans sélection.

### 2.1 Zones basculées

| Zone (LAYOUT_COORDS) | Contenu | Bouton *Afficher/Masquer* |
| :--- | :--- | :--- |
| `dzv_help_overlay` (0, 0, 1440, 900) | Conteneur flottant contenant l'objet *Image* `overlay_tutorial_pN.png` | `btn_help` (1320, 16, 88, 36) |
| `dzv_filters_panel` (1088, 76, 320, 440) | Conteneur vertical flottant : titre « Filtres », contrôle `[Année]`, filtres `Province`, `Primary_Mineral`, `Statut Traçabilité`, `Visite Récente` (pages 1 et 4) | `btn_filters` (1214, 16, 96, 36) |

### 2.2 Réglage des boutons (menu du conteneur → *Ajouter un bouton Afficher/Masquer*)

Les boutons sont **dessinés dans le PNG de fond** ; l'objet Tableau n'est qu'une zone cliquable invisible.

1. *Modifier le bouton…* → Style **Image**, pour *Élément affiché* **et** *Élément masqué* :
   `assets/backgrounds_png/button_transparent.png` (4 × 4 px, alpha 1/255). Une image d'alpha 0
   ne capte pas le clic : le clic traverserait le bouton.
2. Bordure *Aucun*, arrière-plan *Aucun*.
3. Position et taille : `btn_help` / `btn_filters` ci-dessus, en flottant.
4. Masquer le conteneur au départ : *Alt + clic* sur le bouton (ou menu du bouton → *Masquer*).

**Ordre des calques** (onglet Disposition → *Éléments*, du haut vers le bas) :
bouton Aide → bouton Filtres → conteneur d'aide → conteneur Filtres → navigation → feuilles → image de fond.
Le bouton *Aide* reste ainsi cliquable au-dessus de l'overlay pour le refermer.

**Panneau Filtres** : fond du conteneur `#241E17` (`--bg-elevated`), bordure 1 px `#5F4519`.
Les filtres en *Appliquer à toutes les feuilles utilisant cette source de données*.

**Navigation** (`nav_tab_1` à `nav_tab_4`) : objet *Navigation*, bouton **texte vide**, fond *Aucun*,
bordure *Aucune*, cible = tableau de bord N.

---

## 3. KPI — calculs (source `Production`)

```
// [Prod RDC]  — tonnes de Ta, année sélectionnée
SUM(IF [Is_DRC] AND [Year] = [Année] THEN [Production_t] END)
```

```
// [Prod RDC N-1]
SUM(IF [Is_DRC] AND [Year] = [Année] - 1 THEN [Production_t] END)
```

```
// [Prod Monde]
SUM(IF [Year] = [Année] THEN [Production_t] END)
```

```
// [Prod Monde N-1]
SUM(IF [Year] = [Année] - 1 THEN [Production_t] END)
```

```
// [Part RDC]
[Prod RDC] / [Prod Monde]
```

```
// [Part RDC N-1]
[Prod RDC N-1] / [Prod Monde N-1]
```

```
// [Var Prod RDC]  — variation relative (0.124 = +12.4 %)
IF [Prod RDC N-1] > 0 THEN ([Prod RDC] - [Prod RDC N-1]) / [Prod RDC N-1] END
```

```
// [Var Part RDC]  — variation en points de pourcentage (+2.3 = +2.3 pts)
IF NOT ISNULL([Part RDC N-1]) THEN ([Part RDC] - [Part RDC N-1]) * 100 END
```

```
// [Est Estimation]  — à afficher « e » à côté du KPI quand l'USGS n'a publié qu'une estimation
MAX(IF [Is_DRC] AND [Year] = [Année] AND [Is_Estimate] THEN 1 ELSE 0 END) = 1
```

> **Trous de série** : l'USGS ne publie pas la RDC séparément en 2006, 2007, 2009 et 2010
> (elle est alors comptée dans « Autres pays »). `[Prod RDC]` est vide ces années-là, et
> `[Var Prod RDC]` aussi l'année suivante (2008, 2011).

Source `Exports` (UN Comtrade, exports déclarés par la RDC) :

```
// [Valeur Export M USD]
SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total]
    THEN [Value_USD] END) / 1000000
```

```
// [Valeur Export N-1 M USD]
SUM(IF [Year] = [Année] - 1 AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total]
    THEN [Value_USD] END) / 1000000
```

```
// [Var Valeur Export]
IF [Valeur Export N-1 M USD] > 0
THEN ([Valeur Export M USD] - [Valeur Export N-1 M USD]) / [Valeur Export N-1 M USD] END
```

```
// [Prix Export USD/kg]  — valeur unitaire déclarée (USD par kg de concentré)
SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Value_USD] END)
/ (SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Qty_t] END) * 1000)
```

```
// [Écart Miroir]  — quantités déclarées par les importateurs ÷ par la RDC (> 1 = sous-déclaration)
SUM(IF [Year] = [Année] AND CONTAINS([Flow_View], "miroir") AND [Is_Total] THEN [Qty_t] END)
/ SUM(IF [Year] = [Année] AND [Flow_View] = "Déclaré par la RDC" AND [Is_Total] THEN [Qty_t] END)
```

Source `Mines IPIS` :

```
// [Nb Sites]
COUNTD([Site_ID])
```

### Valeurs attendues (contrôle — USGS MCS 2026, UN Comtrade)

| `[Année]` | `[Prod RDC]` | `[Part RDC]` | `[Var Prod RDC]` | `[Var Part RDC]` | `[Valeur Export M USD]` | `[Var Valeur Export]` | `[Prix Export USD/kg]` | `[Écart Miroir]` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025 (e) | 1 300 | 52.3 % | ▲ +2.4 % | ▲ +1.5 pts | — | — | — | — |
| 2024 | 1 270 | 50.8 % | ▲ +38.0 % | ▲ +5.6 pts | 26.9 | ▲ +2.5 % | 24.48 | 1.06 |
| 2023 | 920 | 45.2 % | ▲ +3.4 % | ▲ +1.8 pts | 26.2 | — | 30.00 | 1.85 |

`[Nb Sites]` : **3 469** sites (IPIS, tous minerais, 12 provinces) · 2 406 dans les 4 provinces du récit
· 1 577 avec une dernière visite depuis 2020.

---

## 4. KPI — formatage `▲ +12.4%` / `▼ -3.1%`

### Option A (recommandée) : format numérique personnalisé

Clic droit sur la mesure → *Format* → Nombres → **Personnalisé**. Les trois sections sont
`positif ; négatif ; zéro`. La section négative affiche la valeur absolue, d'où le `-` écrit en clair.

| Mesure | Format personnalisé | Rendu |
| :--- | :--- | :--- |
| `[Var Prod RDC]` | `▲ +0.0%;▼ -0.0%;● 0.0%` | `▲ +12.4%` / `▼ -3.1%` |
| `[Var Part RDC]` | `▲ +0.0" pts";▼ -0.0" pts";● 0.0" pts"` | `▲ +1.3 pts` |
| `[Part RDC]` | `0.0%` | `47.2%` |
| `[Prod RDC]` | `#,##0" t"` | `900 t` |
| `[Valeur Export M USD]` | `#,##0.0" M$"` | `26.9 M$` |
| `[Prix Export USD/kg]` | `#,##0.00" $/kg"` | `24.48 $/kg` |

> Avec un classeur en **paramètres régionaux français**, Tableau affiche la virgule décimale
> (`▲ +12,4%`). Pour garder le point du cahier des charges, régler *Fichier → Paramètres régionaux
> du classeur* sur *Anglais (États-Unis)*.

### Option B : texte calculé (à concaténer dans une phrase)

```
// [KPI Var Texte]
IF ISNULL([Var Prod RDC]) THEN "—"
ELSEIF [Var Prod RDC] >= 0
  THEN "▲ +" + STR(ROUND([Var Prod RDC] * 100, 1)) + "%"
ELSE "▼ " + STR(ROUND([Var Prod RDC] * 100, 1)) + "%"
END
```

(`STR()` d'un nombre négatif inclut déjà le signe `-`.)

### Couleur de la variation

```
// [KPI Var Couleur]
IF [Var Prod RDC] >= 0 THEN "Hausse" ELSE "Baisse" END
```

Couleurs : `Hausse` = `#E8B85A` (`--accent-gold-light`) · `Baisse` = `#C85A32` (`--accent-earth`).

Pour colorer la variation selon son signe **dans un même texte**, chaque variation est scindée en deux
champs, dont un seul est non nul (générés pour `[Var Prod RDC]`, `[Var Part RDC]` et `[Var Valeur Export]`) :

```
// [Var Prod RDC Hausse]   (format : "  "▲ +0.0%;"  "▼ -0.0%;"  "● 0.0%)
IF [Var Prod RDC] >= 0 THEN [Var Prod RDC] END
```

```
// [Var Prod RDC Baisse]
IF [Var Prod RDC] < 0 THEN [Var Prod RDC] END
```

Les deux espaces insécables en tête du format écartent la variation du chiffre : dans un texte de
feuille, Tableau ignore un segment qui ne contient que des espaces.

### Construction d'une feuille KPI (zones `p1_kpi_1` à `p1_kpi_4`, 287 × 47 px) — ✅ générée

- Marque **Texte**, aucun champ sur Lignes et Colonnes, texte aligné à gauche et centré verticalement.
- Texte : `<[Prod RDC]><[Var Prod RDC Hausse]><[Var Prod RDC Baisse]>`, sur une seule ligne.
  - `[Prod RDC]` : *Tableau Bold* 24 pt, `#F4F2EE` (`#E8B85A` pour le KPI héros `p1_kpi_1`).
  - `[… Hausse]` en *Tableau Semibold* 11 pt `#E8B85A`, `[… Baisse]` en *Tableau Semibold* 11 pt `#C85A32`.
- Fond de feuille *Aucun*, infobulle utile : formule de calcul + source.

---

## 5. Waffle Chart 10 × 10 (zones `p1_waffle` et `p1_waffle_legend`)

Source `Waffle` (`waffle_by_year.csv` : la part RDC de chaque année est déjà calculée et arrondie
à la case, `DRC_Share_Rounded`).

```
// [Filtre Année Waffle]
[Year] = [Année]
```

```
// [Couleur Waffle]
IF MIN([Percentage]) <= MIN([DRC_Share_Rounded]) THEN "RD Congo" ELSE "Reste du monde" END
```

```
// [Part RDC Waffle]  — pour la légende
MIN([DRC_Share])
```

Construction :

0. Filtre : `[Filtre Année Waffle]` = Vrai.
1. Colonnes : `[Col]` (dimension **discrète**).
2. Lignes : `[Row]` (dimension discrète) **triée par ordre décroissant**. La case 1 % est alors en bas à
   gauche et le remplissage monte ligne par ligne.
3. Marque **Carré**, taille fixe 1,5 (≈ 85 % de la case, laisse une gouttière), bordure aucune.
4. Couleur `[Couleur Waffle]` : `RD Congo` = `#C98B20` · `Reste du monde` = `#5F4519` à 45 % d'opacité.
5. En-têtes masqués, quadrillage *Aucun*, feuille 191 × 191 px (carrée).
6. Contrôle : 2024 → **51 cases** dorées · 2025 → **52 cases** · 2023 → **45 cases**.

Feuille `p1_waffle_legend` (Texte, source `Waffle` avec le même filtre) : `<[Part RDC Waffle]>` en *Tableau Bold* 24 pt `#E8B85A`, puis
« de la production minière mondiale de tantale vient de RD Congo en <[Année Waffle]>. » en *Tableau Book* 10 pt `#F4F2EE`.

```
// [Année Waffle]   (format : 0, sans séparateur de milliers)
MIN([Year])
```

> Un paramètre inséré tel quel dans le texte d'une feuille (`<[Année]>`) reste **vide** dans
> Tableau Public 2026.3 : passer par un champ calculé (`[Année Waffle]` ici, `[Année Choisie]` en page 2).

---

## 6. Top 5 des producteurs — barres arrondies (zone `p1_top5`)

```
// [Top 5 Filtre]
[Year] = [Année] AND [Rank] <= 5
```

```
// [Zéro]
MIN(0)
```

Construction (astuce des lignes épaisses, qui ont des extrémités arrondies) :

1. Filtre : `[Top 5 Filtre]` = Vrai.
2. Lignes : `[Country_FR]`, triés par `SUM([Production_t])` décroissant.
3. Colonnes : *Valeurs de mesures*, réduites à `[Zéro]` et `SUM([Production_t])`.
4. Marque **Ligne**, Chemin : *Noms de mesures*, taille ≈ 60 %.
5. Couleur : `[Is_DRC]` → Vrai `#C98B20` · Faux `#A39E93` à 55 % d'opacité.
6. Étiquette : `SUM([Production_t])` au format `#,##0" t"`, uniquement à l'extrémité de la ligne.

---

## 7. Carte des sites (zone `p1_map`) — source `Mines IPIS`

> **Données IPIS réelles** : `ipis_mines_rdc.csv` contient 1 ligne par site, dans l'état observé lors de la
> **dernière visite** (de 2009 à 2026 selon les sites, voir `[Visit_Year]`). `[Armed_Presence]` = **ingérence
> armée** : groupe armé non étatique, ou FARDC / police aux pratiques illégales (`*_misbehave` chez IPIS).
> La simple présence de forces de sécurité sans ingérence est dans `[Armed_Any_Presence]`.
> La traçabilité ne concerne que les 3T (`[Is_3T]`) : pour l'or, elle vaut souvent « Non renseigné ».

```
// [Statut Traçabilité]
IF [Armed_Presence] AND NOT [Is_Traced] THEN "Ingérence armée · non tracé"
ELSEIF [Armed_Presence] THEN "Ingérence armée · tracé"
ELSEIF [Is_Traced] THEN "Sans ingérence · tracé"
ELSE "Sans ingérence · non tracé"
END
```

```
// [Visite Récente]  — pour filtrer l'état actuel (dernière visite depuis 2020)
[Visit_Year] >= 2020
```

| `[Statut Traçabilité]` | Couleur |
| :--- | :--- |
| Ingérence armée · non tracé | `#C85A32` |
| Ingérence armée · tracé | `#E8B85A` |
| Sans ingérence · tracé | `#C98B20` |
| Sans ingérence · non tracé | `#A39E93` |

Infobulle : `<[Site_Name]> (<[Territory]>, <[Province]>) · <[Primary_Mineral]> · <SUM([Workers])> creuseurs ·
<[Armed_Actor_Type]> <[Armed_Groups]> · traçabilité : <[Traceability_Scheme]> · qualification : <[Qualification]> ·
dernière visite <[Visit_Year]>`. Ajouter en pied d'infobulle la mention « Source : IPIS ».

- Longitude / Latitude (générées) · Détail `[Site_ID]` · Taille `SUM([Workers])` · Couleur `[Statut Traçabilité]`, opacité 75 %.
- Fond de carte : *Carte → Fonds de carte → Ajouter* un style Mapbox sombre (URL de style + jeton Mapbox).
  À défaut, utiliser le fond intégré *Sombre*.
- Cadrage : centré vers lat. −3.5 / long. 27.5, de façon à voir Nord-Kivu, Sud-Kivu, Maniema et Tanganyika.
  Puis *Carte → Options de la carte* : désactiver le zoom et le déplacement pour figer le cadrage.

---

## 8. Page 2 — Production historique

### Courbe / aire (zone `p2_timeline`)

```
// [Groupe Pays]
IF [Is_DRC] THEN "RD Congo" ELSE "Reste du monde" END
```

- Colonnes : `[Year]` en dimension **continue** · Lignes : `SUM([Production_t])` · Marque **Zone**, empilée.
- Couleur `[Groupe Pays]` : RD Congo `#C98B20` (opacité 85 %) · Reste du monde `#5F4519` (opacité 60 %).
- Tableau ne lisse pas les courbes nativement : l'aire est linéaire d'une année à l'autre.
- Années 2006, 2007, 2009, 2010 : pas de valeur RDC séparée dans l'USGS. Afficher les valeurs manquantes
  comme **trous** (*Format → Valeurs spéciales → Masquer*), avec une annotation
  « RDC non publiée séparément par l'USGS ». Ne pas interpoler.
- Marquer 2025 comme estimation (étiquette « 2025e » ou opacité réduite via `[Is_Estimate]`).

### Lignes de jalons (colonnes `Event_Label` / `Show_Event` de `world_production.csv`)

```
// [Repère Jalon]  — barre verticale pleine hauteur pour les jalons retenus (format : #,##0" t")
IF MAX(IIF([Show_Event], 1, 0)) = 1 THEN 2800 END
```

Construction générée : **axe double** dans la feuille `P2 Courbe`. Lignes : `[Repère Jalon]` puis
`SUM([Production_t])` (*Axe double*). Une feuille superposée capterait la souris et masquerait les
infobulles de la courbe.

1. Les deux axes Y sont **fixes** et identiques (`0` à `2800` t), X (`Year`) de `2004` à `2025`, titres
   d'axe vides. `[Repère Jalon]` vaut le haut de l'axe Y et porte le même format que `Production_t` ; l'axe
   de droite (production) est masqué.
2. Calque `[Repère Jalon]` : marque **Barre**, taille minimale, couleur `#E8B85A` à 40 % d'opacité.
   Calque `Production_t` : **Aire** opaque, dessinée devant : les barres n'apparaissent qu'au-dessus de l'aire.
3. Étiquette : `ATTR([Event_Label])` en haut de barre, *Tableau Semibold* 9 pt `#E8B85A`.
5. Jalons affichés : 2007 Smartphones · 2010 Dodd-Frank · 2018 Pic 2018 · 2024 Rubaya (`Show_Event` = Vrai).
   Pour changer les jalons, modifier `Show_On_Chart` dans `key_events.csv` (ou dans `scripts/01_fetch_and_clean.py`)
   et relancer les scripts 01, 02 et 04.

### Donut par province (zone `p2_donut_province`) — source `Production coltan`

Source : `coltan_production_mode.csv`, d'après les **Statistiques minières 2025 du CTCPM**
(Ministère des Mines, RDC), tableaux 29 à 31. Unité : t de coltan (concentré), à ne pas confondre avec
les t de tantale contenu de l'USGS.

1. Lignes : `MIN(0)` deux fois → axe double, axes fixes et masqués.
2. 1ʳᵉ marque **Secteurs** : Angle `SUM([Production_t])`, Couleur `[Province]`, taille grande.
3. 2ᵉ marque **Cercle** : couleur `#181A1E`, taille ≈ 60 % de la 1ʳᵉ, étiquette = `SUM([Production_t])` au centre.
4. Palette : Tanganyika `#C98B20` · Maniema `#E8B85A` · Haut-Lomami `#C85A32` · Sud-Kivu `#8A6A2E` · Nord-Kivu `#5F4519`.
5. Contrôle (total 1 434,17 t) : Tanganyika 600,75 · Maniema 446,42 · Haut-Lomami 348,74 (dont 171,02 industriel)
   · Sud-Kivu 37,84 · Nord-Kivu 0,42.

> **À annoter** : la production officielle du Nord-Kivu est quasi nulle en 2025. Ce n'est pas une absence
> de minerai : la zone de Rubaya est sous contrôle du M23 depuis 2024, et sa production échappe aux
> statistiques officielles de la RDC.

Variante (répartition des **sites** IPIS de coltan, et non de la production) :

```
// [Province Groupe]  — source Mines IPIS : 4 provinces du récit + regroupement des autres
IF [Is_Focus_Province] THEN [Province] ELSE "Autres provinces" END
```

(370 sites de coltan : Nord-Kivu 122 · Sud-Kivu 111 · Tanganyika 81 · Maniema 22 · Autres 34.)

### Donut artisanal vs industriel (zone `p2_donut_mode`) — source `Production coltan`

Même construction que le donut précédent, avec Angle `SUM([Production_t])` et Couleur `[Mode]`
(Artisanale `#C98B20` · Industrielle `#5F4519`).
Contrôle : **Artisanale 1 263,15 t (88,1 %)** · **Industrielle 171,02 t (11,9 %)**. La production industrielle
vient de MMR (165,20 t), United Cominière (4,82 t) et Crown Mining (1,00 t), toutes au Haut-Lomami.
Infobulle : `<[Operator]> · <SUM([Production_t])> t · <[Source]>`.

### Encart narratif (zone `p2_narrative`)

Feuille Texte (source `Production`) :
`En <[Année Choisie]>, la RD Congo a produit <[Prod RDC]> de tantale, soit <[Part RDC]> de l'offre mondiale (<[Var Prod RDC]> sur un an).`

```
// [Année Choisie]   (format : 0) — le paramètre [Année], utilisable dans un texte
MIN([Year]) * 0 + [Année]
```

---

## 9. Page 3 — Sankey (zone `p3_sankey`) — source `Sankey`

Les coordonnées `X` / `Y` des polygones sont **déjà calculées** par `scripts/02_build_waffle_sankey.py`.
Une seule feuille suffit.

```
// [Couleur Sankey]  — étape 1 (flux déclarés) : couleur de la destination ;
//                     étape 2 (estimation) : une seule teinte neutre, volontairement en retrait
IF [Element_Type] = "Node" THEN "Nœud"
ELSEIF [Data_Status] = "estimation" THEN "Usages finaux (répartition mondiale)"
ELSE [Target]
END
```

Construction :

1. Colonnes : `AVG([X])` · Lignes : `AVG([Y])`.
2. Marque **Polygone** · Détail : `[Path_ID]` · Chemin : `[Point_Order]` (en dimension).
3. Couleur : `[Couleur Sankey]`, opacité 70 %. `Nœud` = `#F4F2EE` à 100 % (générée par le script).
4. Axes fixes : X de `-0.02` à `2.45` (place pour les libellés à droite), Y de `0` à `1`. Axes et quadrillage masqués.
5. Infobulle : `<[Source]> → <[Target]> : <AVG([Value_t])> t de concentré (<AVG([Share_Of_Source])> du flux sortant) · <[Statut Lien]>`.

```
// [Statut Lien]
IF [Data_Status] = "estimation"
THEN "Estimation : répartition mondiale des usages en 2020 (USGS) appliquée à cette destination"
ELSE "Exports déclarés par la RDC — UN Comtrade"
END
```

> **À afficher sous le Sankey** : « Étape 1 : exports déclarés par la RDC, UN Comtrade 2024, HS 261590
> (t de concentré, poids brut). Étape 2 : répartition mondiale de la consommation de tantale en 2020
> (USGS Minerals Yearbook 2020, d'après Roskill), appliquée à chaque destination. »
> Les flux informels (ex. via le Rwanda) n'apparaissent pas dans les statistiques déclarées.

```
// [Y Libellé]  — centre vertical du nœud
IF [Element_Type] = "Node" AND [Point_Order] = 2 THEN {FIXED [Path_ID] : AVG([Y])} END
```

**Libellés des nœuds** : **axe double** dans la même feuille (une feuille superposée capterait la souris
et masquerait les infobulles des rubans). Lignes `AVG([Y])` puis `AVG([Y Libellé])` (*Axe double*, mêmes
bornes fixes 0–1, axes masqués).

- Calque `AVG([Y Libellé])` : Détail `[Path_ID]` et `[Point_Order]` ; seul le point 2 de chaque nœud (bord
  droit du rectangle) a un `[Y Libellé]` non nul.
- Marque **Cercle** invisible (opacité 0, taille minimale), étiquette `<[Node]> · <AVG([Value_t])>` alignée **à droite** (sur un cercle, le texte se place alors à droite du point), *Tableau Semibold* 9 pt `#F4F2EE` puis *Tableau Book* 9 pt `#A39E93`. Une marque Texte reste centrée sur son point, quel que soit l'alignement.

Couleurs des intermédiaires :

| Intermédiaire | Couleur |
| :--- | :--- |
| Chine (raffinage) | `#C98B20` |
| Émirats arabes unis (négoce) | `#C85A32` |
| Maurice (négoce) | `#E8B85A` |
| Mauritanie | `#A39E93` |
| Autres destinations | `#5F4519` |
| Usages finaux (répartition mondiale) | `#4A443C` |

Nœuds d'usages finaux (USGS 2020, part mondiale) : Condensateurs 41 % · Chimie 19 % ·
Cibles de pulvérisation 17 % · Superalliages 11 % · Produits laminés 8 % · Carbures cémentés 4 %.

« Raffinage » / « négoce » : classification **éditoriale** des destinations (pays abritant des raffineurs
de tantale vs plateformes de négoce), à mentionner dans la méthodologie.

### Captation de valeur (zones `p3_value_*`) — source `Chaîne de valeur`

Source : `value_chain.csv` (1 ligne par étape, champ `[Step]`). Les cartes comparent des **prix au kilo de
produits différents** : préciser l'unité sous chaque valeur (`[Unit]`).

```
// [Valeur Étape]  — à dupliquer par carte en changeant le numéro d'étape
MAX(IF [Step] = 1 THEN [Value] END)
```

| Zone | Étape | Valeur 2024 | Format | Sous-titre (`[Unit]` + source) |
| :--- | :--- | ---: | :--- | :--- |
| `p3_value_mine` | 1 — Export déclaré RDC | 24.48 | `#,##0.00" $/kg"` | USD/kg de concentré · UN Comtrade (HS 261590) |
| `p3_value_refined` | 3 — Tantale brut ou en poudre | 390.2 | `#,##0" $/kg"` | USD/kg de tantale · imports US (HS 810320), indicateur |
| `p3_value_phone` | 4 et 5 — Smartphone | 20 mg · 0.78 ¢ | `0" mg"` / `0.00" ¢"` | ≈ 20 mg de tantale, valeur < 1 centime · *un seul iPhone analysé* |
| `p3_value_ratio` | 6 — Multiplicateur | 15.9 | `"×"0.0` | prix au kg du tantale brut ÷ prix au kg du concentré exporté |

En infobulle de `p3_value_mine` : le prix de marché du minerai (étape 2 : tantalite,
**167 $/kg de Ta₂O₅** en 2024, USGS), avec `tantalum_prices.csv` en sparkline 2002–2025.

> **Smartphone** : 20 mg, c'est la teneur mesurée dans **un seul iPhone** broyé et analysé
> (Université de Plymouth, 2019, chiffre rapporté par NotebookCheck). Afficher « ≈ 20 mg » et cette
> mention en infobulle (`[Note]`).
> **Multiplicateur** : il compare un concentré (de 20 à 40 % d'oxyde environ) à un métal. C'est un ordre de grandeur
> de la valeur ajoutée hors de la RDC, pas un rendement matière.

---

## 10. Page 4 — Graphique à bulles (zone `p4_bubbles`) — source `Mines IPIS`

```
// [Jitter]  — dispersion verticale déterministe (évite la superposition des bulles)
([Longitude] * 1000 - FLOOR([Longitude] * 1000)) - 0.5
```

Construction (une ligne de bulles par statut) :

1. Lignes : `[Statut Traçabilité]` (discret) puis `AVG([Jitter])`. Axe fixe de `-0.6` à `0.6`, masqué.
2. Colonnes : `AVG([Workers])` sur un **axe logarithmique** (titre : « Nombre de creuseurs »).
3. Détail `[Site_ID]` · Taille `SUM([Workers])` · Couleur `[Statut Traçabilité]` (palette §7), opacité 70 %.
4. Légende couleur et taille dans la zone `p4_bubbles_legend` (782 × 32 px), en flottant et à l'horizontale.

### Synthèse factuelle (zone `p4_summary`)

```
// [% Sites Présence Armée]
SUM(IIF([Armed_Presence], 1, 0)) / COUNT([Site_ID])
```

```
// [% Sites Coltan Tracés]
SUM(IIF([Is_Coltan] AND [Is_Traced], 1, 0)) / SUM(IIF([Is_Coltan], 1, 0))
```

```
// [% Sites 3T Tracés]
SUM(IIF([Is_3T] AND [Is_Traced], 1, 0)) / SUM(IIF([Is_3T], 1, 0))
```

```
// [Creuseurs Total]
SUM([Workers])
```

```
// [Creuseurs Zones Armées]
SUM(IF [Armed_Presence] THEN [Workers] END) / SUM([Workers])
```

Valeurs attendues (IPIS, sans filtre) :

| Indicateur | Tous sites | Sites 3T | Sites de coltan |
| :--- | ---: | ---: | ---: |
| `COUNTD([Site_ID])` | 3 469 | 1 124 | 370 |
| `[% Sites Présence Armée]` (ingérence) | 31.9 % | 18.8 % | 21.6 % |
| `[% Sites … Tracés]` | 13.1 % | 39.7 % | 27.6 % |
| `[Creuseurs Total]` | 509 683 | — | 15 801 |
| `[Creuseurs Zones Armées]` | 37.6 % | — | 49.7 % |

> Les effectifs de creuseurs additionnent des visites d'années différentes (et 18 % des sites n'ont pas
> d'effectif renseigné) : présenter `[Creuseurs Total]` comme un **ordre de grandeur**, pas comme un recensement.

---

## 11. Palette personnalisée (`Preferences.tps`)

À placer dans `Documents/My Tableau Public Repository/Preferences.tps`, puis redémarrer Tableau Public.

```xml
<?xml version='1.0'?>
<workbook>
  <preferences>
    <color-palette name="Coltan RDC — catégoriel" type="regular">
      <color>#C98B20</color>
      <color>#C85A32</color>
      <color>#E8B85A</color>
      <color>#A39E93</color>
      <color>#8A6A2E</color>
      <color>#5F4519</color>
    </color-palette>
    <color-palette name="Coltan RDC — séquentiel or" type="ordered-sequential">
      <color>#241E17</color>
      <color>#5F4519</color>
      <color>#C98B20</color>
      <color>#E8B85A</color>
    </color-palette>
    <color-palette name="Coltan RDC — divergent" type="ordered-diverging">
      <color>#C85A32</color>
      <color>#241E17</color>
      <color>#E8B85A</color>
    </color-palette>
  </preferences>
</workbook>
```

---

## 12. Typographie Tableau (rappel du Design System) — ✅ générée

Tableau mesure les polices en **points** (1 pt = 1,33 px). Les tailles du Design System en px sont
converties et arrondies (34 px → 24 pt, 13 px → 10 pt…).

| Usage | Police | Taille | Couleur |
| :--- | :--- | :--- | :--- |
| KPI héros, valeurs des cartes de la page 3 | Tableau Bold | 24 pt | `#F4F2EE` / `#E8B85A` (KPI 1, multiplicateur, part du Waffle) |
| Chiffres de la synthèse (page 4) | Tableau Bold | 15 pt | `#E8B85A` |
| Variations | Tableau Semibold | 11 pt | `#E8B85A` hausse · `#C85A32` baisse |
| Texte courant des feuilles Texte | Tableau Book | 10 pt | `#F4F2EE` (valeurs citées en *Semibold* `#E8B85A`) |
| Notes, sources | Tableau Book | 9 pt | `#A39E93` |
| Libellés du Sankey, des barres, des jalons | Tableau Semibold | 9 pt | `#F4F2EE` (jalons `#E8B85A`) |
| Axes, en-têtes, légendes (police de chaque feuille) | Tableau Book | 9 pt | `#A39E93` |
| Infobulles | Tableau Book / Semibold | 9–12 pt | `#333333`, source en `#6B6B6B` : le fond de l'infobulle est fixé par Tableau (clair) ; générées par `scripts/twb_finish.py` (`TOOLTIP`) |

**Lignes** (générées pour chaque feuille) : quadrillage, lignes de zéro, séparateurs de lignes et de colonnes,
règles et graduations des axes à *Aucun* ; libellés de champs (« Rank », « Col »…) masqués ; indicateur
« N valeurs null » masqué. Fonds des feuilles et du tableau de bord à *Aucun* (le PNG de fond fait tout le décor).

> **Écran à 150 %** : Tableau Desktop y agrandit les polices et les marques (en points) mais pas la mise
> en page (en pixels). Les textes y paraissent 1,5 fois trop grands, jusqu'à afficher `####`. Pour juger
> du rendu en ligne, ouvrir l'aperçu `tableau/apercu_150.twb` (`python scripts/04_build_twb.py --apercu`),
> où polices et tailles de marques sont réduites d'un tiers. Ne pas publier cet aperçu.
