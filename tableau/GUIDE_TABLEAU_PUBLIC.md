# Guide pas à pas — Publier le dashboard « Coltan RDC » sur Tableau Public

Durée indicative : 1 à 2 jours de travail. Coche les cases au fur et à mesure.

Fichiers utiles, à garder ouverts à côté de Tableau :

- `tableau/FORMULAS.md` — formules, paramètres, construction de chaque graphique
- `tableau/LAYOUT_COORDS.md` — position exacte de chaque élément (x, y, w, h)
- `tableau/TEXTES.md` — textes à coller
- `assets/backgrounds_png/` — fonds des 4 pages et overlays d'aide

---

## Étape 0 — Préparer l'outil (≈ 20 min)

- [ ] **0.1 Créer un compte** sur <https://public.tableau.com> (*Sign Up*). C'est gratuit.
- [ ] **0.2 Installer Tableau Public Desktop** depuis la page d'accueil de Tableau Public
      (*Create → Download Tableau Public*). Utilise l'application **Desktop** plutôt que l'édition
      dans le navigateur. Elle gère les fonds image, les objets flottants, les palettes personnalisées
      et les fonds de carte.
- [ ] **0.3 Lancer Tableau Public une première fois.** Cela crée le dossier
      `Documents\My Tableau Public Repository`.
- [ ] **0.4 Installer la palette** : copier le bloc XML de `FORMULAS.md` §11 dans un fichier
      `Preferences.tps`, le placer dans `Documents\My Tableau Public Repository\`, puis **redémarrer** Tableau.
- [ ] **0.5 Enregistrement** : Tableau Public **enregistre en ligne**, sur ton profil
      (*Fichier → Enregistrer sur Tableau Public*). À la première sauvegarde, coche l'option qui masque
      le classeur de ton profil. Il restera invisible jusqu'à la publication finale (étape 7).

> ⚠️ Tout ce qui est enregistré sur Tableau Public est public, y compris les données. Les sources
> utilisées ici sont toutes ouvertes (USGS, UN Comtrade, CTCPM, IPIS sous licence ODC-By).

---

## Étape 1 — Ouvrir le classeur prêt à l'emploi (≈ 10 min)

Le classeur `tableau/coltan_rdc.twb` contient déjà les **8 sources de données**, les **3 paramètres**
et les **48 champs calculés** de `FORMULAS.md`. Les formules et les types sont déjà réglés.
Pour le régénérer après une modification des données ou des formules :
`python scripts/04_build_twb.py`.

- [ ] **1.1** Dans Tableau Public, *Fichier → Ouvrir* → `tableau/coltan_rdc.twb`.
      Le classeur s'ouvre sans message.
- [ ] **1.2 Extraits** : rien à faire. Tableau Public exige des extraits, et le script les génère
      déjà dans `tableau/extraits/*.hyper` (un par source). Le classeur pointe vers ce dossier
      par un chemin absolu : si tu déplaces le projet, Tableau te demandera où se trouvent les fichiers.

| Source | Fichier | Champs calculés inclus |
| :--- | :--- | :--- |
| `Production` | `world_production.csv` | KPI, boutons Aide et Filtres, Top 5, `[Groupe Pays]`, `[Repère Jalon]` |
| `Waffle` | `waffle_by_year.csv` | `[Filtre Année Waffle]`, `[Couleur Waffle]`, `[Part RDC Waffle]` |
| `Exports` | `drc_exports.csv` | Valeur et prix des exports, `[Écart Miroir]` |
| `Production coltan` | `coltan_production_mode.csv` | — |
| `Chaîne de valeur` | `value_chain.csv` | `[Valeur Étape 1]` à `[Valeur Étape 6]` |
| `Prix` | `tantalum_prices.csv` | — |
| `Mines IPIS` | `ipis_mines_rdc.csv` | `[Statut Traçabilité]`, `[Visite Récente]`, `[Jitter]`, pourcentages |
| `Sankey` | `trade_sankey.csv` | `[Couleur Sankey]`, `[Statut Lien]`, `[X Libellé]`, `[Y Libellé]` |

**Contrôle** : dans la feuille `Contrôle`, source `Production`, glisser `Year` en *Filtres* (garder 2024)
et double-cliquer sur `Production_t` : on doit lire **2 500**. Glisser ensuite `Prod RDC` : on doit lire **1 270**.

---

## Étape 2 — Formats des nombres (≈ 10 min)

Les paramètres et les champs calculés sont déjà dans le classeur. Il reste seulement les formats.

- [ ] **2.1 Formats des nombres** (`FORMULAS.md` §4) : clic droit sur la mesure → *Propriétés par défaut →
      Format des nombres → Personnalisé*. Par exemple `▲ +0.0%;▼ -0.0%;● 0.0%` pour `[Var Prod RDC]`.
- [ ] **2.2 Paramètre Année** : clic droit → *Afficher le paramètre*, pour vérifier que la liste va de 2005 à 2025.

---

## Étape 3 — Les feuilles (générées) et leurs finitions (≈ 1 h 30)

Les **23 feuilles** ci-dessous sont **déjà dans le classeur** : lignes, colonnes, type de marque,
couleur, taille, texte, détail, infobulle et filtres sont réglés. Elles sont générées par
`scripts/04_build_twb.py`, et chacune a été testée dans Tableau Public 2026.3 (rendu sans erreur).
Il reste la **mise en forme**, à faire à la main, feuille par feuille :

- *Format → Ombrage* : fond de la feuille et du volet **Aucun** ;
- *Format → Bordures* et *Lignes* : **Aucune** ;
- titre masqué (clic droit sur le titre → *Masquer le titre*) ;
- polices *Tableau Book* / *Semibold* / *Bold* selon `FORMULAS.md` §12.

| À faire à la main | Feuilles | Détail |
| :--- | :--- | :--- |
| ~~Couleurs~~ | — | ✅ **Générées par le script** (palettes de `FORMULAS.md` §5 à §10) |
| ~~Formats des nombres~~ | — | ✅ **Générés par le script** (`▲ +0.0%`, `#,##0 t`, `$/kg`…) |
| ~~Fond de carte~~ | `P1 Carte` | ✅ **Généré par le script** (Mapbox *Foncé*, voile 0 %) |
| Mise en page des textes | KPI, Légendes, Synthèse | Clic sur *Texte* → `…` : tailles et couleurs (`TEXTES.md`) |
| Axes fixes et masqués | Sankey et Libellés (X de −0,02 à 2,45 ; Y de 0 à 1), Bulles (axe Y de −0,6 à 0,6) | Clic droit sur l'axe → *Modifier l'axe* |
| Axe logarithmique | Bulles (axe X des creuseurs) | *Modifier l'axe* → *Logarithmique* |
| En-têtes masqués | Waffle (lignes et colonnes), Top 5 (`Rank`) | Clic droit sur l'en-tête → décocher *Afficher l'en-tête* |
| Trou des donuts | Donuts | Optionnel : axe double avec un cercle `#181A1E` (`FORMULAS.md` §8) |
| Jalons sur la courbe | `P2 Jalons` | Superposer à `P2 Courbe` (même position) avec le même axe X fixe, ou fusionner en axe double (§8) |
| Barres arrondies | Top 5 | Optionnel : astuce des lignes épaisses (§6) ; la feuille utilise des barres simples |
| Bouton invisible | `Btn Aide`, `Btn Filtres` | Opacité **0 %**, axe fixe de 0 à 1 et masqué, infobulle désactivée (§2.2) |

> Ne modifie pas la structure des feuilles (lignes, colonnes, filtres) : relancer le script
> régénérerait le classeur et écraserait tes finitions. Si une modification de structure est
> nécessaire, demande-la plutôt dans le script.

| Feuille | Zone | Source | Construction |
| :--- | :--- | :--- | :--- |
| `P1 KPI Part` | `p1_kpi_1` | Production | §3–4 (texte, KPI héros) |
| `P1 KPI Production` | `p1_kpi_2` | Production | §3–4 |
| `P1 KPI Exports` | `p1_kpi_3` | Exports | §3–4 |
| `P1 KPI Sites` | `p1_kpi_4` | Mines IPIS | `COUNTD([Site_ID])` |
| `P1 Carte` | `p1_map` | Mines IPIS | §7 |
| `P1 Waffle` | `p1_waffle` | Waffle | §5 (contrôle : 51 cases en 2024) |
| `P1 Waffle Légende` | `p1_waffle_legend` | Waffle | `TEXTES.md` page 1 |
| `P1 Top 5` | `p1_top5` | Production | §6 |
| `P2 Courbe` | `p2_timeline` | Production | §8 |
| `P2 Donut Provinces` | `p2_donut_province` | Production coltan | §8 |
| `P2 Donut Mode` | `p2_donut_mode` | Production coltan | §8 |
| `P2 À retenir` | `p2_narrative` | Production | `TEXTES.md` page 2 |
| `P3 Sankey` | `p3_sankey` | Sankey | §9 |
| `P3 Sankey Libellés` | `p3_sankey` (même position) | Sankey | §9, libellés |
| `P2 Jalons` | `p2_timeline` (même position) | Production | §8, barres de jalons |
| `P3 Prix Export` | `p3_value_mine` | Chaîne de valeur | §9 (étape 1) |
| `P3 Prix Brut` | `p3_value_refined` | Chaîne de valeur | §9 (étape 3) |
| `P3 Smartphone` | `p3_value_phone` | Chaîne de valeur | §9 (étapes 4–5) |
| `P3 Multiplicateur` | `p3_value_ratio` | Chaîne de valeur | §9 (étape 6) |
| `P4 Bulles` | `p4_bubbles` | Mines IPIS | §10 |
| `P4 Synthèse` | `p4_summary` | Mines IPIS | `TEXTES.md` page 4 |
| `Btn Aide` | `btn_help` | Production | §2.2 |
| `Btn Filtres` | `btn_filters` | Production | §2.2 |

**Contrôle** : compare chaque chiffre aux tableaux « Valeurs attendues » de `FORMULAS.md`.

---

## Étape 4 — Monter les 4 tableaux de bord (≈ 2 h)

Commence par **Page 1**. Les pages 2 à 4 se montent de la même façon : seul le contenu change.

- [ ] **4.1** *Tableau de bord → Nouveau tableau de bord*, puis le renommer `01 Poids Mondial`.
- [ ] **4.2 Taille** (volet de gauche) : *Fixe* → *Personnalisée* → **1440 × 900**.
- [ ] **4.3 Fond général** : *Tableau de bord → Mise en forme → Ombrage* = `#0F1012`.
- [ ] **4.4 Image de fond** : glisser un objet **Image** en mode *Flottant* et choisir
      `assets/backgrounds_png/page1_overview.png`, avec *Ajuster l'image* coché. Dans l'onglet
      **Disposition**, saisir **x 0 · y 0 · l 1440 · h 900**.
- [ ] **4.5 Feuilles** : pour chaque feuille de la page, l'ajouter en mode **Flottant**
      (maintenir *Maj* en glissant, ou bouton *Flottant* en bas du volet). Dans *Disposition*, saisir
      `x, y, w, h` depuis `LAYOUT_COORDS.md`, puis :
  - **Arrière-plan** : *Aucun* ;
  - **Marge intérieure** et **Marge extérieure** : **0** ;
  - **Titre** décoché ;
  - **légendes et filtres automatiques supprimés** : Tableau les ajoute tout seul, ils iront dans le panneau Filtres.
- [ ] **4.6 Onglets de navigation** : 4 objets **Navigation** flottants, aux positions `nav_tab_1` à `nav_tab_4`.
      Pour chacun : cible = le tableau de bord correspondant, texte du bouton **vide**,
      arrière-plan **Aucun**, bordure **Aucune**.
- [ ] **4.7 Boutons Aide et Filtres** : feuilles `Btn Aide` et `Btn Filtres`, flottantes,
      aux positions `btn_help` et `btn_filters`.
- [ ] **4.8 Panneau Filtres** :
  - un conteneur **vertical** flottant en `dzv_filters_panel` (1088, 76, 320, 440), fond `#241E17`,
    bordure `#5F4519` ;
  - dedans : un objet *Texte* « Filtres », la commande du paramètre `[Année]` (clic droit sur
    le paramètre → *Afficher le paramètre*), puis les filtres `Province`, `Primary_Mineral`,
    `Statut Traçabilité` et `Visite Récente` (menu d'une feuille → *Filtres*) ;
  - pour chaque filtre : *Appliquer aux feuilles → Toutes celles qui utilisent cette source de données*.
- [ ] **4.9 Overlay d'aide** :
  - un conteneur flottant en `dzv_help_overlay` (0, 0, 1440, 900) ;
  - dedans : un objet *Image* `assets/backgrounds_png/overlay_tutorial_p1.png`, avec *Ajuster l'image* coché.
- [ ] **4.10 Visibilité dynamique** : sélectionner le conteneur Filtres, puis dans *Disposition*
      cocher **Contrôler la visibilité à l'aide de la valeur** → `[Afficher Filtres]`.
      Faire de même pour le conteneur d'aide → `[Afficher Aide]`.
- [ ] **4.11 Actions** (*Tableau de bord → Actions*) : créer les 4 actions de `FORMULAS.md` §2.3
      (2 actions de paramètre et 2 actions de désélection).
- [ ] **4.12 Ordre des calques** : dans *Disposition → Éléments*, glisser de haut en bas
      `Btn Aide` → `Btn Filtres` → conteneur d'aide → conteneur Filtres → feuilles → image de fond.
- [ ] **4.13 Page 4 — Méthodologie** : objet **Texte** flottant en `p4_method`, avec le texte de
      `TEXTES.md`. Légende des bulles : en `p4_bubbles_legend`, à l'horizontale.

**Astuce** : une fois la page 1 terminée, *clic droit sur l'onglet → Dupliquer* pour créer les
pages 2 à 4. Il suffit ensuite de changer l'image de fond, l'overlay et les feuilles.
La navigation, les boutons, le panneau Filtres et les actions sont déjà en place.

---

## Étape 5 — Tester (≈ 30 min)

Passe en **mode Présentation** (*F7*) et vérifie :

- [ ] les 4 onglets du haut mènent à la bonne page ;
- [ ] **Aide** affiche l'overlay, un second clic le referme (sur les 4 pages) ;
- [ ] **Filtres** ouvre et ferme le panneau ; changer `[Année]` met à jour KPI, Waffle et Top 5 ;
- [ ] aucune feuille n'a de fond blanc, de bordure ou de barre de défilement ;
- [ ] les chiffres correspondent aux « Valeurs attendues » de `FORMULAS.md` (2024 : 50,8 %, 1 270 t, 26,9 M$, 3 469 sites) ;
- [ ] chaque élément tombe pile dans son cadre du fond. Sinon, revérifier `x, y, w, h` et les marges à 0.

---

## Étape 6 — Finitions (≈ 30 min)

- [ ] **Infobulles** : mise en forme (fond `#241E17`, texte `#F4F2EE`) et sources (`TEXTES.md`).
- [x] **Fond de carte** (page 1) : ✅ **généré par le script** (fond Mapbox *Foncé*, voile 0 %).
      Pour un style Mapbox personnalisé avec ton propre jeton :
      *Carte → Cartes d'arrière-plan → Ajouter une carte Mapbox…*.
      Si la carte s'affiche un jour comme un nuage de points avec des axes « Longitude moy. /
      Latitude moy. », c'est que la source de carte est désactivée : *Carte → Cartes d'arrière-plan → Foncé*.
- [ ] **Nom d'auteur** : il reste « Votre nom » dans le pied de page des fonds. Pour le changer,
      modifier `ui_templates/shell.js`, relancer `scripts/03_render_backgrounds.py`, puis remplacer
      les 4 images de fond dans Tableau.

---

## Étape 7 — Publier (≈ 15 min)

- [ ] **7.1** *Fichier → Enregistrer sur Tableau Public*, avec le titre « Le coltan en RD Congo ».
- [ ] **7.2** Sur la page web du classeur, ouvrir les paramètres (icône roue dentée ou *Edit Details*) :
  - **Description** : 2-3 phrases et la liste des sources ;
  - **Afficher les feuilles sous forme d'onglets** : **décoché** (la navigation est dans le fond) ;
  - **Autoriser le téléchargement** : au choix (les données sont ouvertes) ;
  - **Image de couverture** : la page 1.
- [ ] **7.3 Rendre visible** : désactiver le masquage du profil.
- [ ] **7.4 Vérifier en navigation privée** que le lien public s'affiche correctement, à la bonne taille.
- [ ] **7.5 Partager** le lien.

---

## En cas de problème

| Symptôme | Cause probable | Solution |
| :--- | :--- | :--- |
| Les feuilles ont un fond blanc | Ombrage de la feuille ou de l'objet | *Format → Ombrage* = Aucun, et dans *Disposition* : Arrière-plan = Aucun |
| Décalage de quelques pixels | Marges intérieures par défaut | *Disposition* : marges intérieure et extérieure à 0 |
| Le bouton Aide ne referme pas l'overlay | Bouton sous l'overlay, ou sélection non effacée | Ordre des calques (4.12) et actions de désélection (4.11) |
| Le Waffle n'a pas 51 cases en 2024 | Filtre d'année absent | Filtre `[Filtre Année Waffle]` = Vrai (`FORMULAS.md` §5) |
| « Les classeurs … doivent utiliser des extraits » | Extraits absents ou classeur ancien | Relancer `python scripts/04_build_twb.py`, puis rouvrir le classeur |
| Formule en erreur « champ inconnu » | Champ renommé par Tableau | Adapter le nom entre crochets (étape 1.3) |
| La visibilité dynamique ne s'applique pas à l'image | Objet image hors conteneur | Mettre l'image **dans** un conteneur et contrôler le conteneur (4.9) |
