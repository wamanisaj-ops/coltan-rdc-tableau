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

Le classeur `tableau/coltan_rdc.twb` contient déjà les **8 sources de données**, le paramètre `[Année]`,
les **52 champs calculés** de `FORMULAS.md`, les **22 feuilles** et les **4 tableaux de bord**.
Les formules et les types sont déjà réglés.
Pour le régénérer après une modification des données ou des formules :
`python scripts/04_build_twb.py`.

- [ ] **1.1** Dans Tableau Public, *Fichier → Ouvrir* → `tableau/coltan_rdc.twb`.
      Le classeur s'ouvre sans message.
- [ ] **1.2 Extraits** : rien à faire. Tableau Public exige des extraits, et le script les génère
      déjà dans `tableau/extraits/*.hyper` (un par source). Le classeur pointe vers ce dossier
      par un chemin absolu : si tu déplaces le projet, Tableau te demandera où se trouvent les fichiers.

| Source | Fichier | Champs calculés inclus |
| :--- | :--- | :--- |
| `Production` | `world_production.csv` | KPI, Top 5, `[Groupe Pays]`, `[Repère Jalon]` |
| `Waffle` | `waffle_by_year.csv` | `[Filtre Année Waffle]`, `[Couleur Waffle]`, `[Part RDC Waffle]` |
| `Exports` | `drc_exports.csv` | Valeur et prix des exports, `[Écart Miroir]` |
| `Production coltan` | `coltan_production_mode.csv` | — |
| `Chaîne de valeur` | `value_chain.csv` | `[Valeur Étape 1]` à `[Valeur Étape 6]` |
| `Prix` | `tantalum_prices.csv` | — |
| `Mines IPIS` | `ipis_mines_rdc.csv` | `[Statut Traçabilité]`, `[Visite Récente]`, `[Jitter]`, pourcentages |
| `Sankey` | `trade_sankey.csv` | `[Couleur Sankey]`, `[Statut Lien]`, `[Y Libellé]` |

**Contrôle** : dans la feuille `Contrôle`, source `Production`, glisser `Year` en *Filtres* (garder 2024)
et double-cliquer sur `Production_t` : on doit lire **2 500**. Glisser ensuite `Prod RDC` : on doit lire **1 270**.

---

## Étape 2 — Formats des nombres (≈ 10 min)

Les paramètres et les champs calculés sont déjà dans le classeur. Il reste seulement les formats.

- [ ] **2.1 Formats des nombres** (`FORMULAS.md` §4) : clic droit sur la mesure → *Propriétés par défaut →
      Format des nombres → Personnalisé*. Par exemple `▲ +0.0%;▼ -0.0%;● 0.0%` pour `[Var Prod RDC]`.
- [ ] **2.2 Paramètre Année** : clic droit → *Afficher le paramètre*, pour vérifier que la liste va de 2005 à 2025.

---

## Étape 3 — Les feuilles (générées, finitions comprises) (≈ 10 min de contrôle)

Les **22 feuilles** ci-dessous sont **déjà dans le classeur**, finitions comprises. Elles sont générées par
`scripts/04_build_twb.py` (finitions : module `scripts/twb_finish.py`) et contrôlées dans
Tableau Public 2026.3 sur les 4 tableaux de bord.

| Finition | Feuilles | État |
| :--- | :--- | :--- |
| Ombrage de la feuille : *Aucun* (fond transparent) | Toutes | ✅ généré |
| Couleurs (palettes de `FORMULAS.md` §5 à §10) | Toutes | ✅ généré |
| Formats des nombres (`▲ +0.0%`, `#,##0 t`, `$/kg`…) | Toutes | ✅ généré |
| Fond de carte Mapbox *Foncé*, voile 0 % | `P1 Carte` | ✅ généré |
| Polices *Tableau Book* 9 pt `#A39E93` (axes, en-têtes, légendes) | Toutes | ✅ généré (`FORMULAS.md` §12) |
| Quadrillage, lignes de zéro, séparateurs, règles et graduations d'axe : *Aucun* | Toutes | ✅ généré |
| Libellés de champs (« Rank », « Col »…) masqués | Toutes | ✅ généré |
| Indicateur « N valeurs null » masqué | Toutes (`P2 Courbe`, `P3 Sankey`, `P4 Bulles`…) | ✅ généré |
| Textes mis en forme (tailles, couleurs, variation colorée selon le signe) | KPI, Waffle Légende, À retenir, cartes de la page 3, Synthèse | ✅ généré (`TEXTES.md`) |
| Axes fixes et masqués (X de −0,02 à 2,45 ; Y de 0 à 1) | `P3 Sankey` (axe double) | ✅ généré |
| Libellés à droite des nœuds, sur une ligne (`Nœud · tonnage`) | `P3 Sankey` (2ᵉ axe) | ✅ généré |
| Axe Y fixe de −0,6 à 0,6 et masqué ; axe X logarithmique « Nombre de creuseurs » | `P4 Bulles` | ✅ généré |
| En-têtes masqués | `P1 Waffle` (lignes et colonnes), `P1 Top 5` (`Rank`) | ✅ généré |
| Axe masqué, valeurs en étiquette | `P1 Top 5` | ✅ généré |
| Cases du Waffle à ≈ 85 % de la cellule | `P1 Waffle` | ✅ généré |
| Infobulles (texte, source, sans boutons de commande) | Toutes (aucune sur les feuilles de texte) | ✅ généré (`TEXTES.md`) |
| Jalons superposés à la courbe (mêmes axes fixes : 2004–2025, 0–2 800 t) | `P2 Courbe` (axe double) | ✅ généré (`FORMULAS.md` §8) |
| Taille des secteurs et noms des provinces / modes en étiquette | Donuts | ✅ généré |
| Trou des donuts | Donuts | Optionnel, à la main : axe double avec un cercle `#181A1E` (`FORMULAS.md` §8) |
| Barres arrondies | `P1 Top 5` | Optionnel, à la main : astuce des lignes épaisses (§6) ; la feuille utilise des barres simples |

> **Écran réglé à 150 %** (Paramètres Windows → Affichage → Échelle) : Tableau Desktop y dessine les
> polices 1,5 fois plus grandes par rapport à la mise en page, ce qui peut afficher `####` dans les
> textes. Ce n'est pas le rendu en ligne. Pour en juger, ouvre `tableau/apercu_150.twb`
> (`python scripts/04_build_twb.py --apercu`) : polices et marques y sont réduites d'un tiers.

> Ne modifie pas les feuilles à la main : relancer le script régénère le classeur et écrase les
> modifications. Pour un changement durable (taille, couleur, texte), modifie `scripts/twb_finish.py`
> ou `scripts/04_build_twb.py`.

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
| `P3 Prix Export` | `p3_value_mine` | Chaîne de valeur | §9 (étape 1) |
| `P3 Prix Brut` | `p3_value_refined` | Chaîne de valeur | §9 (étape 3) |
| `P3 Smartphone` | `p3_value_phone` | Chaîne de valeur | §9 (étapes 4–5) |
| `P3 Multiplicateur` | `p3_value_ratio` | Chaîne de valeur | §9 (étape 6) |
| `P4 Bulles` | `p4_bubbles` | Mines IPIS | §10 |
| `P4 Synthèse` | `p4_summary` | Mines IPIS | `TEXTES.md` page 4 |

**Contrôle** : compare chaque chiffre aux tableaux « Valeurs attendues » de `FORMULAS.md`.

---

## Étape 4 — Les 4 tableaux de bord (générés) (≈ 15 min de contrôle)

Les 4 tableaux de bord sont **déjà dans le classeur**, générés par `scripts/04_build_twb.py`
(module `scripts/twb_dashboards.py`) et testés en mode Présentation dans Tableau Public 2026.3 :

| Élément | État |
| :--- | :--- |
| Taille fixe **1440 × 900**, tout en flottant | ✅ généré |
| Image de fond `pageN_*.png` (x 0 · y 0 · 1440 × 900) | ✅ généré |
| Feuilles aux positions de `LAYOUT_COORDS.md`, titre masqué, marges 0, fond transparent, *Vue entière* | ✅ généré |
| 4 boutons **Navigation** transparents sur les onglets du fond (`nav_tab_1` à `nav_tab_4`) | ✅ généré, testé |
| Bouton **Navigation** transparent sur le logo (`nav_home`), retour à l'accueil vidéo | ✅ généré, testé |
| **Accueil vidéo plein écran** `00 Accueil`, premier tableau de bord, ouvert au lancement, seul bouton « Explorer le dashboard » (voir *Étape 4 bis*) | ✅ généré, testé dans Tableau Public 2026.3 (bouton visible et cliquable au-dessus de la vidéo) |
| **Panneau Filtres** (`dzv_filters_panel`) : `[Année]` + 4 filtres IPIS (pages 1 et 4), appliqués à toute la source | ✅ généré, testé |
| **Guide d'aide** (`dzv_help_overlay`) : `overlay_tutorial_pN.png` | ✅ généré, testé |
| Boutons **Aide** et **Filtres** : boutons *Afficher/Masquer* natifs, invisibles (`FORMULAS.md` §2) | ✅ généré, testé (1 clic ouvre, 1 clic ferme) |
| Légende des bulles (`p4_bubbles_legend`) et texte méthodologique (`p4_method`) | ✅ généré |

> Les images (fonds, overlays, `button_transparent.png`) sont référencées par **chemin absolu**
> vers `assets/backgrounds_png/`. Tableau Public les intègre au classeur au moment de l'enregistrement
> en ligne ; si tu déplaces le projet avant, relance `python scripts/04_build_twb.py`.

Il reste à contrôler :

- [ ] **4.1** Ouvrir chaque page en mode Présentation (*F7*) et vérifier que chaque feuille tombe dans
      son cadre (si les finitions de l'étape 3 changent une taille, rien à recaler : les positions sont fixes).
- [x] **4.2** Cartes de filtre et commande `Année` : ✅ **générées** (titres `#E8B85A`, texte `#F4F2EE` sur
      `#0F1012`, `CONTROL_STYLE` dans `scripts/twb_dashboards.py`).
- [ ] **4.3 Texte méthodologique** (page 4) : il est en 10 pt. Si, une fois publié, il déborde de son
      cadre, le raccourcir dans `METHOD_TEXT` (`scripts/twb_dashboards.py`) plutôt que d'agrandir le cadre.

> Toute modification faite à la main dans les tableaux de bord est perdue si l'on relance le script :
> pour un changement durable (position, texte, filtre), modifie `scripts/twb_dashboards.py`.

---

## Étape 4 bis — Accueil vidéo `00 Accueil` (≈ 15 min, une seule fois)

Première vue du classeur, à la manière de *The World of Peaches* : la vidéo d'ouverture couvre tout
le tableau de bord (1440 × 900) et tourne en boucle, sans son ; seul le bouton doré « Explorer le
dashboard » est visible par-dessus et ouvre la page 01. Un clic sur la vidéo la met en pause.
Pendant le chargement, le fond affiche l'image fixe de la vidéo (`docs/intro/poster.jpg`).

Tableau Public **ne lit pas de fichier vidéo local** : la vidéo est affichée par un objet **Page Web**
(zone `intro_video`, plein écran) qui charge le lecteur `docs/intro/index.html?ui=none` (sans bouton). Ce lecteur doit donc
être publié en **https**. Le plus simple est GitHub Pages, gratuit, avec ce dépôt :

- [ ] **4b.1** Créer un dépôt **public** sur GitHub, par exemple `coltan-rdc-tableau`, puis y pousser ce dépôt.
- [ ] **4b.2** Sur GitHub : *Settings → Pages → Build and deployment* : *Deploy from a branch*,
      branche `main`, dossier **`/docs`** → *Save*. Attendre 1 à 2 min.
- [ ] **4b.3** Ouvrir `https://<compte>.github.io/coltan-rdc-tableau/intro/` : la vidéo doit démarrer seule.
- [ ] **4b.4** Reporter cette adresse dans `INTRO_VIDEO_URL` (`scripts/twb_dashboards.py`), puis
      relancer `scripts/04_build_twb.py`. Le message « ATTENTION accueil » disparaît.

Fichiers du lecteur : `coltan_intro.mp4` (H.264, copie de `assets/gemini_generated_video_*.mp4`)
pour les navigateurs, et `coltan_intro.webm` (VP9) pour Tableau Desktop, dont le navigateur intégré
ne lit pas le H.264. Après un changement de vidéo, recopier le MP4 puis relancer
`scripts/05_encode_intro_webm.py` (WebM et image fixe), puis `scripts/03_render_backgrounds.py`
(fond de l'accueil et image du bouton `intro_cta.png`) et `scripts/04_build_twb.py`.

Essai sans GitHub : `python -m http.server 8765 --directory docs`, puis construire le classeur avec
`COLTAN_INTRO_URL=http://localhost:8765/intro/` (la vidéo ne s'affichera alors que sur ce poste).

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

- [x] **Infobulles** : ✅ **générées par le script** (`TOOLTIP` dans `scripts/twb_finish.py`) : texte
      et source de chaque feuille (`TEXTES.md`), sans boutons de commande, aucune sur les feuilles de texte.
      Tableau ne permet pas de changer le fond de l'infobulle (clair) : le texte est donc sombre.
- [x] **Fond de carte** (page 1) : ✅ **généré par le script** (fond Mapbox *Foncé*, voile 0 %).
      Pour un style Mapbox personnalisé avec ton propre jeton :
      *Carte → Cartes d'arrière-plan → Ajouter une carte Mapbox…*.
      Si la carte s'affiche un jour comme un nuage de points avec des axes « Longitude moy. /
      Latitude moy. », c'est que la source de carte est désactivée : *Carte → Cartes d'arrière-plan → Foncé*.
- [x] **Nom d'auteur** : ✅ « Jean-Christopher Wamanisa » dans le pied de page des fonds. Pour le changer,
      modifier `ui_templates/shell.js`, puis relancer `scripts/03_render_backgrounds.py` et
      `scripts/04_build_twb.py`.

---

## Étape 7 — Publier (≈ 15 min)

- [ ] **7.1** Vérifier que `INTRO_VIDEO_URL` pointe vers l'adresse GitHub Pages (étape 4 bis), puis
      afficher le tableau de bord **`00 Accueil`** : Tableau Public ouvre le classeur sur la vue
      active au moment de l'enregistrement. *Fichier → Enregistrer sur Tableau Public*, avec le
      titre « Le coltan en RD Congo ».
- [ ] **7.2** Sur la page web du classeur, ouvrir les paramètres (icône roue dentée ou *Edit Details*) :
  - **Description** : 2-3 phrases et la liste des sources ;
  - **Afficher les feuilles sous forme d'onglets** : **décoché** (la navigation est dans le fond) ;
  - **Autoriser le téléchargement** : au choix (les données sont ouvertes) ;
  - **Vue par défaut / image de couverture** : `00 Accueil` (l'accueil vidéo est la première chose affichée).
- [ ] **7.3 Rendre visible** : désactiver le masquage du profil.
- [ ] **7.4 Vérifier en navigation privée** que le lien public s'affiche correctement, à la bonne taille.
- [ ] **7.5 Partager** le lien.

---

## En cas de problème

| Symptôme | Cause probable | Solution |
| :--- | :--- | :--- |
| Les feuilles ont un fond blanc | Ombrage de la feuille ou de l'objet | *Format → Ombrage* = Aucun, et dans *Disposition* : Arrière-plan = Aucun |
| Décalage de quelques pixels | Marges intérieures par défaut | *Disposition* : marges intérieure et extérieure à 0 |
| Le bouton Aide ne referme pas l'overlay | Bouton sous l'overlay | Le bouton *Afficher/Masquer* doit être au-dessus du conteneur (`FORMULAS.md` §2, ordre des calques) |
| Un clic sur Aide ou Filtres ne fait rien | Image du bouton entièrement transparente (alpha 0) | Utiliser `button_transparent.png` (alpha 1/255), qui capte le clic |
| La zone vidéo de l'accueil est vide ou affiche une erreur 404 | `INTRO_VIDEO_URL` non renseignée, ou GitHub Pages pas encore activé | Étape 4 bis ; ouvrir l'adresse dans un navigateur pour vérifier |
| La vidéo ne démarre pas seule | Lecture automatique bloquée (avec son) ou « réduire les animations » activé | Le lecteur démarre sans son ; sinon un bouton « Lire la vidéo » s'affiche (comportement voulu) |
| Le classeur publié s'ouvre sur la page 01 | Vue active à l'enregistrement | Afficher `00 Accueil` avant d'enregistrer, ou la choisir comme vue par défaut sur Tableau Public |
| Le Waffle n'a pas 51 cases en 2024 | Filtre d'année absent | Filtre `[Filtre Année Waffle]` = Vrai (`FORMULAS.md` §5) |
| « Les classeurs … doivent utiliser des extraits » | Extraits absents ou classeur ancien | Relancer `python scripts/04_build_twb.py`, puis rouvrir le classeur |
| Textes en `####` ou trop grands dans Tableau Desktop | Écran réglé à 150 % : polices agrandies, pas la mise en page | Juger sur `tableau/apercu_150.twb` (étape 3) ; le rendu en ligne n'est pas concerné |
| Formule en erreur « champ inconnu » | Champ renommé par Tableau | Adapter le nom entre crochets (étape 1.3) |
