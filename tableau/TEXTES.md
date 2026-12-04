# TEXTES — Textes prêts à coller dans Tableau Public

Textes des zones vides des fonds, avec la longueur maximale conseillée pour chaque zone
(Tableau Book 11 px ≈ 6 px par caractère, interligne 16 px).

- **Insertion des champs** : les `<[Champ]>` sont des **champs dynamiques**. Dans l'éditeur de texte
  d'une feuille, *Insérer →* le champ, après l'avoir glissé sur *Détail* (formules dans `FORMULAS.md`).
- **Format des nombres** : dans les textes **statiques**, ils sont écrits à la française (virgule décimale) ;
  dans les textes dynamiques, ils suivent les paramètres régionaux du classeur.
- **Chiffres de référence** : 2024 (dernière année révisée par l'USGS) et 2025 pour le CTCPM.

---

## Page 1 — Poids Mondial

### `p1_waffle_legend` (365 × 191 px) — feuille Texte, source `Production`

```
<[Part RDC]>
de la production minière mondiale de tantale
vient de RD Congo en <[Année]>.
Carrés dorés : RD Congo · carrés bruns : reste du monde
```

Mise en forme : ligne 1 *Tableau Bold* 34 px `#E8B85A`. Lignes 2-3 *Tableau Book* 11 px `#F4F2EE`.
Ligne 4 *Tableau Book* 10 px `#A39E93`.
Rendu 2024 : « 50,8 % de la production minière mondiale de tantale vient de RD Congo en 2024. »

### Infobulles des KPI (source et unité, une ligne chacune)

| KPI | Infobulle |
| :--- | :--- |
| `p1_kpi_1` Part mondiale | Part de la RDC dans la production minière mondiale de tantale (t de tantale contenu). Source : USGS, Mineral Commodity Summaries. |
| `p1_kpi_2` Production RDC | Tonnes de tantale contenu, production minière. 2025 = estimation USGS. Pas de valeur RDC publiée séparément en 2006, 2007, 2009 et 2010. |
| `p1_kpi_3` Exports déclarés | Valeur des exports déclarés par la RDC, minerais de niobium, tantale et vanadium (SH 261590). Source : UN Comtrade. Disponible pour 2023–2024. |
| `p1_kpi_4` Sites recensés | Sites miniers artisanaux visités par l'IPIS ou ses partenaires (2009–2026), tous minerais. Source : IPIS – International Peace Information Service vzw. |

---

## Page 2 — Production

### `p2_narrative` « À retenir » (441 × 70 px, 260 caractères max.) — feuille Texte, source `Production`

Version dynamique :

```
En <[Année]>, la RD Congo a produit <[Prod RDC]> de tantale, soit <[Part RDC]> de l'offre
mondiale (<[Var Prod RDC]> sur un an). Elle est le 1er producteur mondial depuis 2016.
```

Rendu 2024 : « En 2024, la RD Congo a produit 1 270 t de tantale, soit 50,8 % de l'offre mondiale
(▲ +38,0 % sur un an). Elle est le 1er producteur mondial depuis 2016. »

> La mention « 1er producteur mondial depuis 2016 » est vraie pour toutes les années de 2016 à 2025
> (rang 1 dans `world_production.csv`). Avant 2016, la masquer avec un champ conditionnel
> `IF MIN([Year]) >= 2016 …`, ou choisir la version statique ci-dessous.

Version statique (si `[Année]` est fixée à 2024) :

```
Production multipliée par près de 13 entre 2012 et 2024 : la RDC fournit désormais
la moitié du tantale extrait dans le monde (1 270 t en 2024, USGS).
```

### Annotation de la courbe (trous de série)

```
RDC non publiée séparément par l'USGS (incluse dans « Autres pays »)
```

À placer en annotation de zone sur 2006–2007 et 2009–2010.

### Annotation du donut « Répartition par province »

```
Nord-Kivu : 0,4 t déclarée en 2025. La zone de Rubaya, sous contrôle du M23
depuis avril 2024, échappe aux statistiques officielles.
```

### Annotation du donut « Artisanal ou industriel ? »

```
88 % artisanal. Production industrielle : MMR, United Cominière, Crown Mining
(Haut-Lomami). Source : CTCPM, statistiques minières 2025.
```

---

## Page 3 — Chaîne de valeur

### Légende sous le Sankey (sur une ligne, 9–10 px, `#A39E93`)

```
Étape 1 : exports déclarés par la RDC en 2024 (UN Comtrade, SH 261590, t de concentré).
Étape 2 : répartition mondiale des usages du tantale en 2020 (USGS), appliquée à chaque destination.
Les flux informels (ex. via le Rwanda) n'apparaissent pas dans ces statistiques.
```

### Cartes `p3_value_*` (287 × 131 px) — valeur + 2 lignes

| Zone | Valeur (34 px) | Ligne 2 (11 px, `#F4F2EE`) | Ligne 3 (10 px, `#A39E93`) |
| :--- | :--- | :--- | :--- |
| `p3_value_mine` | `24,48 $/kg` | de concentré exporté par la RDC | UN Comtrade 2024 · SH 261590 |
| `p3_value_refined` | `390 $/kg` | de tantale brut ou en poudre | Valeur des imports US 2024 · SH 810320 |
| `p3_value_phone` | `≈ 20 mg` | de tantale, soit moins d'un centime | Un iPhone analysé (Univ. de Plymouth, 2019) |
| `p3_value_ratio` | `× 16` | entre le kilo exporté et le kilo de métal | Ordre de grandeur, produits différents |

Phrase de lecture sous `p3_value_ratio` (facultative, 10 px) :

```
La valeur se crée hors de la RDC : raffiné, un kilo de tantale vaut
environ 16 fois le prix d'un kilo de concentré déclaré à l'export.
```

### Infobulle de `p3_value_mine` (contexte de prix)

```
Prix de marché du minerai (tantalite) : 167 $/kg de Ta₂O₅ en 2024 (USGS).
Le concentré exporté contient une part variable d'oxyde : les deux prix ne se comparent pas directement.
```

---

## Page 4 — Enjeux & Mines

### `p4_summary` « Synthèse factuelle » (508 × 258 px) — feuille Texte, source `Mines IPIS`, filtre `[Is_Coltan]`

Version dynamique (4 blocs, chiffre en *Tableau Bold* 22 px `#E8B85A`, texte en 11 px) :

```
<COUNTD([Site_ID])>
sites de coltan recensés par l'IPIS dans l'est de la RDC.

<[% Sites Présence Armée]>
présentent une ingérence armée : groupe armé non étatique, ou militaires et policiers
aux pratiques illégales, lors de la dernière visite.

<[Creuseurs Zones Armées]>
des creuseurs de ces sites travaillent sur un site sous ingérence armée.

<[% Sites Coltan Tracés]>
seulement sont couverts par un système de traçabilité (ITSCI, BSP).
```

Rendu (sans filtre) : 370 sites · 21,6 % · 49,7 % · 27,6 %.

> Ne pas filtrer `[Is_Coltan]` sur la carte de la page 1 : ce filtre ne concerne que cette synthèse.

### `p4_method` « Méthodologie & limites » (508 × 220 px, environ 850 caractères) — objet *Texte*, statique

```
Production : USGS, Mineral Commodity Summaries 2007–2026 (t de tantale contenu, 2025 estimé).
Exports : UN Comtrade, SH 261590 (t de concentré, déclarations de la RDC et des importateurs).
Production par mode et par province : CTCPM, Ministère des Mines de la RDC, 2025.
Sites miniers : IPIS, état à la dernière visite (2009–2026). « Ingérence armée » au sens de l'IPIS.

Limites : une large part du coltan circule hors des circuits officiels et n'apparaît dans aucune
de ces sources. Les unités diffèrent selon les sources (tantale, concentré, Ta₂O₅) et ne doivent
pas être additionnées. Les déclarations de la RDC et de ses partenaires divergent. Les visites
IPIS les plus anciennes décrivent une situation qui a pu changer.

Source : IPIS – International Peace Information Service vzw (licence ODC-By 1.0).
```

Mise en forme : *Tableau Book* 10 px `#A39E93`. Mots-clés en début de ligne (« Production », « Exports »,
« Limites »…) en *Tableau Semibold* `#F4F2EE`.

---

## Mentions obligatoires (à conserver)

| Source | Mention | Où |
| :--- | :--- | :--- |
| IPIS (ODC-By 1.0) | « Source : IPIS – International Peace Information Service vzw » | Pied de page des fonds ✅, infobulles carte et bulles, `p4_method` |
| USGS | Domaine public, citation recommandée : « USGS, Mineral Commodity Summaries » | Infobulles KPI, `p4_method` |
| UN Comtrade | « Source : UN Comtrade » | Infobulles exports, légende Sankey |
| CTCPM | « CTCPM, Ministère des Mines de la RDC — Statistiques minières 2025 » | Annotations des donuts |
