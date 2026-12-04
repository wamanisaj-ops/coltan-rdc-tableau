# data/raw — fichiers bruts

## Chaîne complète

```bash
.venv/Scripts/python.exe scripts/00_extract_usgs_mcs.py      # PDF USGS -> usgs_tantalum_production.csv
.venv/Scripts/python.exe scripts/01_fetch_and_clean.py       # -> data/processed/*.csv
.venv/Scripts/python.exe scripts/02_build_waffle_sankey.py   # -> waffle_grid.csv, trade_sankey*.csv
.venv/Scripts/python.exe scripts/03_render_backgrounds.py    # -> PNG + tableau/LAYOUT_COORDS.md
```

## État des sources

| Données | Statut | Fichiers | Source |
| :--- | :--- | :--- | :--- |
| Production mondiale de tantale 2005–2025 | ✅ **réelle** | `usgs_mcs/mcs2007.pdf` … `mcs2026.pdf` → `usgs_tantalum_production.csv` | USGS Mineral Commodity Summaries, fiche *Tantalum* (domaine public) |
| Exports de la RDC 2023–2024 | ✅ **réelle** | `comtrade/drc_exports_261590_YYYY.json`, `comtrade/mirror_imports_from_drc_261590_YYYY.json` | UN Comtrade, API publique (aperçu), code SH 261590 |
| Sites miniers artisanaux (2009–2026) | ✅ **réelle** | `ipis_mines.csv` (7 419 visites → 3 469 sites) | IPIS Open Data, `cod_mines_curated_all_opendata_p_ipis` (ODC-By 1.0) |
| Coltan par mode d'exploitation et par province 2025 | ✅ **réelle** | `ctcpm/ctcpm_statistiques_minieres_2025.pdf` (tableaux 29–31) | CTCPM, Ministère des Mines RDC — ctcpm.cd/download/2 |
| Usages finaux (Sankey étape 2) | 🔶 **estimation** | `usgs_myb/myb1-2020-tantalum.pdf` | USGS Minerals Yearbook 2020 (répartition **mondiale** appliquée à chaque destination) |
| Prix de la tantalite 2002–2025 | ✅ **réelle** | extrait des `usgs_mcs/*.pdf` → `usgs_tantalite_price.csv` | USGS MCS ($/lb convertis en $/kg de Ta₂O₅) |
| Prix du tantale brut ou en poudre 2024 | ✅ **indicateur** | `comtrade/usa_imports_810320_2024.json` | UN Comtrade, valeur unitaire des imports US (HS 810320) |
| Tantale dans un smartphone | 🔶 **ordre de grandeur** | — | ≈ 20 mg, un iPhone analysé (Univ. de Plymouth 2019, via NotebookCheck) |

Les PDF du CTCPM 2023 et 2024 (`ctcpm/`) sont archivés. Ils ne contiennent que des exports et ne sont
pas encore exploités.

## Notes de méthode

- **USGS** : chaque édition N publie N-2 (révisée) et N-1 (estimée). Pour chaque année, toutes les valeurs
  viennent de l'édition la plus récente qui la publie, ce qui intègre les révisions sans mélanger les éditions.
  La RDC n'est pas publiée séparément en 2006, 2007, 2009 et 2010 : elle est comptée dans « Other countries ».
  Les parts mondiales sont calculées sur la somme des pays publiés. Le total arrondi de l'USGS est conservé
  dans `USGS_World_Total_t`. Il diffère de la somme en 2015 (−48 t) et 2022 (+61 t), et ces écarts viennent des
  tableaux USGS eux-mêmes.
- **UN Comtrade** : les quantités sont en **tonnes de concentré** (poids brut), et le code SH 261590 regroupe
  niobium, tantale et vanadium. On ne peut donc pas les comparer aux tonnes de tantale contenu de l'USGS.
  Les déclarations de la RDC et celles des importateurs (données miroir) divergent fortement, surtout en 2023 :
  873 t déclarées par la RDC contre 1 612 t par les importateurs. Les flux informels, par exemple via le Rwanda,
  sont absents de ces statistiques.

## IPIS — règles de normalisation

L'export officiel est reconnu automatiquement (colonnes `pcode`, `ag1_type`, `visit_date`).
Pour le mettre à jour, retélécharger le CSV via le formulaire de <https://ipisresearch.be/home/maps-data/open-data/>
et remplacer `data/raw/ipis_mines.csv`.

- **1 site = sa dernière visite.** L'export contient une ligne par visite ; `N_Visits` et `First_Visit_Year`
  conservent l'historique.
- **Ingérence armée** (`Armed_Presence`) = au moins un acteur `ag_local`, `ag_foreign`, `fardc_misbehave` ou
  `police_misbehave`. C'est la définition de l'IPIS (dictionnaire du 28.11.2023) : « au moins un groupe armé
  non étatique présent sur le site, ou au moins un groupe armé étatique qui mène des activités illégales ».
  La présence sans ingérence (`*_behave`) est dans `Armed_Any_Presence`.
- **Traçabilité** : `traceability` = 1 → schéma (`ITSCI`, `BSP`, `Autre`) ; = 0 → `Aucun` ; vide → `Non renseigné`.
- **Minerais** : `Primary_Mineral` = `m1` traduit ; `Is_Coltan` = coltan dans `m1`, `m2` ou `m3` ; `Is_3T` = `is_3t_mine`.
- **Provinces** : 12 provinces dans l'export ; `Is_Focus_Province` marque Nord-Kivu, Sud-Kivu, Maniema et Tanganyika.
- **Mention obligatoire** (licence ODC-By 1.0) : « Source : IPIS – International Peace Information Service vzw ».
  Elle figure dans le pied de page des fonds.

## Schémas attendus

| Fichier | Colonnes requises | Optionnelles |
| :--- | :--- | :--- |
| `usgs_tantalum_production.csv` | `Year`, `Country`, `Production_t` | `Edition`, `Is_Estimate` |
| `ipis_mines.csv` | `Site_ID`, `Site_Name`, `Province`, `Latitude`, `Longitude`, `Primary_Mineral`, `Workers` | `Territory`, `Armed_Presence`, `Armed_Actor_Type`, `Traceability_Scheme`, `Qualification`, `Visit_Year` |
| `trade_flows.csv` (remplace Comtrade si présent) | `Stage`, `Source`, `Target`, `Value_t` | `Data_Status` |
| `key_events.csv` | `Date`, `Label`, `Description`, `Category` | `Show_On_Chart` |
