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

## Étape 1 — Connecter les données (≈ 30 min)

Dossier : `data/processed/`. Pour chaque source : *Fichier → Nouvelle source de données →
Fichier texte*, puis renommer la source (double-clic sur son nom en haut à gauche).

| # | Nom de la source | Fichier(s) | À faire dans l'onglet *Source de données* |
| :--- | :--- | :--- | :--- |
| 1 | `Production` | `world_production.csv` | Ajouter `waffle_grid.csv` : relation **calculée** `1` = `1` (voir 1.1). Ajouter `key_events.csv` : relation `Year` = `Year`. |
| 2 | `Exports` | `drc_exports.csv` | — |
| 3 | `Production coltan` | `coltan_production_mode.csv` | — |
| 4 | `Chaîne de valeur` | `value_chain.csv` | — |
| 5 | `Prix` | `tantalum_prices.csv` | — |
| 6 | `Mines IPIS` | `ipis_mines_rdc.csv` | — |
| 7 | `Sankey` | `trade_sankey.csv` | — |

- [ ] **1.1 Relation calculée 1 = 1** : glisser `waffle_grid.csv` à côté de `world_production.csv`.
      Dans la fenêtre de relation, ouvrir la liste des champs de chaque côté, choisir
      *Créer un calcul de relation…* et taper `1`. Faire la même chose de l'autre côté.
- [ ] **1.2 Vérifier les types** (icônes au-dessus des colonnes) :
  - `Year`, `Rank`, `Row`, `Col`, `Step`, `Point_Order` : **nombre entier** ;
  - `Is_DRC`, `Is_Estimate`, `Is_Total`, `Is_Coltan`, `Is_3T`, `Is_Traced`, `Armed_Presence`… : **booléen** ;
  - `Latitude` / `Longitude` : rôle géographique *Latitude* / *Longitude* ;
  - `Date` (`key_events`) : **date**.
- [ ] **1.3 Noms des champs** : si Tableau a renommé une colonne (ex. `Production_t` → `Production T`),
      note-le. Il faudra adapter les noms entre crochets dans les formules.

**Contrôle** : dans une feuille vide, `SUM(Production_t)` filtré sur `Year = 2024` doit valoir **2 500**.

---

## Étape 2 — Paramètres et champs calculés (≈ 45 min)

- [ ] **2.1 Créer les 3 paramètres** de `FORMULAS.md` §1 : `[Année]`, `[Afficher Aide]`, `[Afficher Filtres]`.
      Clic droit dans le volet Données → *Créer un paramètre*.
- [ ] **2.2 Créer les champs calculés**, source par source : *Analyse → Créer un champ calculé*, coller la formule.
      Le nom du champ est le commentaire `// [Nom]` en tête de chaque bloc.
  - `Production` : §2.1 (boutons), §3 (KPI), §5 (Waffle), §6 (Top 5), §8 (`[Groupe Pays]`, `[Repère Jalon]`)
  - `Exports` : §3 (`[Valeur Export M USD]`, `[Var Valeur Export]`, `[Prix Export USD/kg]`, `[Écart Miroir]`)
  - `Mines IPIS` : §7 (`[Statut Traçabilité]`, `[Visite Récente]`), §10 (`[Jitter]`, pourcentages)
  - `Sankey` : §9 (`[Couleur Sankey]`, `[Statut Lien]`, `[X Libellé]`, `[Y Libellé]`)
  - `Chaîne de valeur` : §9 (`[Valeur Étape]`, à dupliquer pour les étapes 1, 3, 4, 5 et 6)
- [ ] **2.3 Formats des nombres** (§4) : clic droit sur la mesure → *Propriétés par défaut → Format des nombres → Personnalisé*.

---

## Étape 3 — Construire les feuilles (≈ 3 à 4 h)

Une feuille par zone. Nomme chaque feuille comme ci-dessous (clic droit sur l'onglet → *Renommer*).
Pour **chaque** feuille :

- *Format → Ombrage* : fond de la feuille et du volet **Aucun** ;
- *Format → Bordures* et *Lignes* : **Aucune** ;
- titre masqué (clic droit sur le titre → *Masquer le titre*) ;
- polices *Tableau Book* / *Semibold* / *Bold* selon `FORMULAS.md` §12.

| Feuille | Zone | Source | Construction |
| :--- | :--- | :--- | :--- |
| `P1 KPI Part` | `p1_kpi_1` | Production | §3–4 (texte, KPI héros) |
| `P1 KPI Production` | `p1_kpi_2` | Production | §3–4 |
| `P1 KPI Exports` | `p1_kpi_3` | Exports | §3–4 |
| `P1 KPI Sites` | `p1_kpi_4` | Mines IPIS | `COUNTD([Site_ID])` |
| `P1 Carte` | `p1_map` | Mines IPIS | §7 |
| `P1 Waffle` | `p1_waffle` | Production | §5 (contrôle : 51 cases en 2024) |
| `P1 Waffle Légende` | `p1_waffle_legend` | Production | `TEXTES.md` page 1 |
| `P1 Top 5` | `p1_top5` | Production | §6 |
| `P2 Courbe` | `p2_timeline` | Production | §8 |
| `P2 Donut Provinces` | `p2_donut_province` | Production coltan | §8 |
| `P2 Donut Mode` | `p2_donut_mode` | Production coltan | §8 |
| `P2 À retenir` | `p2_narrative` | Production | `TEXTES.md` page 2 |
| `P3 Sankey` | `p3_sankey` | Sankey | §9 |
| `P3 Sankey Libellés` | `p3_sankey` (même position) | Sankey | §9, libellés |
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
- [ ] **Fond de carte** (page 1) : *Carte → Fonds de carte → Sombre*, ou un style Mapbox avec ton propre jeton
      (*Carte → Fonds de carte → Gérer → Ajouter → Mapbox*).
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
| Le Waffle n'a pas 51 cases en 2024 | Relation 1 = 1 absente | Étape 1.1 |
| Formule en erreur « champ inconnu » | Champ renommé par Tableau | Adapter le nom entre crochets (étape 1.3) |
| La visibilité dynamique ne s'applique pas à l'image | Objet image hors conteneur | Mettre l'image **dans** un conteneur et contrôler le conteneur (4.9) |
