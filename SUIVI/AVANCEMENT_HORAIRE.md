# Jeu F1 — tableau de bord

Dernier relevé technique : **31 décembre 2026 — V340 correctif carburant runtime V332**  
Branche de travail : `feature/v332-full-season-integrated-simulation`.

**État technique au 30/12/2026 :** tâche 55 est documentée comme terminée sur main dans le registre maître ; le chantier readiness V302 reste verrouillé sur le rythme individuel pilote non calibré et l'absence de politique de production incidents/Safety Car. Le chiffre de 76 % ci-dessous est un ancien relevé de pilotage du 26/12, pas un recalcul actuel. Le niveau de pilotage validé avant la livraison V332 était de **82 %** ; la simulation complète des 18 GP, désormais exécutée et archivée, porte le cumul de pilotage à **87 %**.

## Avancement global

**87 % — cumul de pilotage** · delta de cette livraison majeure : **+5 points**. Le 76 % historique ne doit plus être présenté comme le cumul courant : il provenait d'un ancien relevé du 26/12 et n'a pas été recalculé avec le tableau maître.

`🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩░░░`  
Vert = réalisé (#00D65A) · Bleu = en cours (#008CFF) · Jaune = à faire (#FFE600) · Orange = difficulté (#FF7900) · Rose = critique (#FF35A8).

Le 76 % mentionné dans les anciens relevés ci-dessous est historique et ne constitue pas le cumul courant. La référence de pilotage actuelle est 87 % ; le jalon V332 est prouvé par un run CI réussi et un artefact complet.

## Dernière livraison technique

- **V332 — première simulation complète de saison all-AI** : 18 GP terminés, 18 pilotes, six équipes.
- GitHub Actions [run 52948828726](https://github.com/arnorafter/jeu-f1/actions/runs/52948828726) : régression intégrée, exécution V332 et publication de l'artefact réussies.
- Artefact `v332-full-season-ai-baseline` : 324 fiches de réglages finalisées, 2 592 valeurs, 324 décisions pneus, 540 arrêts aux stands.
- **V341 — audit de cohérence** : garde de validation ajoutée au workflow pour contrôler les 18 classements, les points et les cumuls championnat. Validation post-V341 encore attendue.
- Constat d'équilibrage : McLaren 7 victoires, Ferrari 5, Red Bull 5, Williams 1, Benetton 0, Mercedes 0. Aucun coefficient ou rating gelé n'a été changé.

## Chantier en cours

V341 — validation du nouveau contrôle d'intégrité par CI, puis analyse de l'équilibre sportif du baseline. L'objectif de deux à trois victoires par équipe n'est pas atteint par cette première simulation. Toute modification des notes ou coefficients validés reste suspendue à une autorisation explicite.

## Historique horaire

| Date/heure | Avancement | Delta | Livrable / preuve |
|---|---:|---:|---|
| 20/12/2026 13h35 | 66 % | +0 pt | V98, 74/74 tests, [commit](https://github.com/arnorafter/jeu-f1/commit/528cf584c9f95bd82d686f9da341192fbbd57458) |

Les relevés suivants doivent être ajoutés à la fin de ce tableau sans supprimer les entrées historiques.


## Relevé horaire — 20 décembre 2026, 14h35 (Europe/Paris)

**Cumul conservé : 66 %** · **Delta horaire : +0 point** (la nouvelle régression GitHub Actions est encore en file d'attente au moment du relevé).

`████████████████░░░░░░░░` — réalisé : 66 % (#00D65A) · en cours : V99 / raccordement SC (#008CFF) · non commencé : reste du projet (#FFE600). Aucun pointillé de delta n'est affiché : aucun point supplémentaire n'est encore acquis et prouvé par un test terminé. Difficulté actuelle : V91 ne propose pas de point d'injection dynamique dans sa boucle physique (#FF7900). Aucun blocage critique humain identifié (#FF35A8).

### Blocs et tâches documentées
- **Moteur / voiture :** V91 simulation physique par tour ; V92 potentiel véhicule ; V93 intégration voiture/course. Ces versions et leurs tests sont présentes dans le dépôt.
- **Safety Car / contrôle :** V87 machine d'état ; V89 pont de contrôle ; V98 orchestration post-simulation ; V99 adaptateur de calendriers explicites ajouté dans ce cycle. La boucle physique V91 reste statique : chantier non terminé.
- **Stratégie / week-ends :** V94 stratégie pneus et V95 classement ; intégration complète des week-ends non démontrée par les fichiers actuellement inventoriés.
- **Saison / interface :** V96 championnats et V97 orchestration multi-GP ; interface de gestion jouable non présente dans l'arborescence inventoriée.

**Pourcentages par bloc : non calculés.** Le dépôt ne contient pas encore de registre exhaustif de tâches avec dénominateurs et critères d'acceptation permettant de produire des ratios exacts. Aucun pourcentage estimatif n'est substitué à cette donnée manquante. Le cumul global de 66 % reste le dernier niveau de référence documenté, sans gain ajouté.

### Chantier réellement commencé
V99 — adaptateur déterministe qui convertit des intervalles Safety Car explicitement fournis en calendrier V91. Il fusionne les intervalles chevauchants ou adjacents, valide les limites de course et conserve les identifiants d'incident. **Ce n'est pas une Safety Car déclenchée en direct** et cela ne prétend pas résoudre la limite de V91.

### Commits de ce cycle
- [1907159](https://github.com/arnorafter/jeu-f1/commit/1907159d4be0d330171be71167c888377c339584) — module V99.
- [3bab503](https://github.com/arnorafter/jeu-f1/commit/3bab50371f07ba4d9ad1e0d9977da7a40b7a7202) — tests V99.
- [c859bfa](https://github.com/arnorafter/jeu-f1/commit/c859bfa0c61634adb9b3276ab34d637c07877ed9) — note de livraison V99.
- [5933fc1](https://github.com/arnorafter/jeu-f1/commit/5933fc1c7a35980e3599a77512c9bc7079f0ade3) — ajout de V99 à la régression GitHub Actions.

**Tests :** exécution GitHub Actions n°52, [run 50632138143](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143), déclenchée sur le commit 5933fc1 ; état observé à 14h35 : queued, résultat non encore disponible.

**Prochaine action :** attendre et vérifier la régression n°52. Si elle réussit, conserver le delta global à +0 tant qu'aucun ensemble de tâches de progression n'a été défini et validé ; poursuivre ensuite vers un point d'injection événementiel dans V91, sans recopier ni modifier silencieusement les règles physiques figées.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 14h35 | 66 % | +0 pt | V99 calendrier explicite ; commits 1907159, 3bab503, c859bfa, 5933fc1 ; Actions #52 en attente |

### Complément de vérification — 20 décembre 2026, 14h37 (Europe/Paris)

Le run GitHub Actions n°52 est maintenant terminé avec succès : **82 tests réussis**, en 1,04 s. Le commit testé est `5933fc1c7a35980e3599a77512c9bc7079f0ade3`. Voir [les résultats du run 52](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143) et [les logs du job de régression](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143).

Cette réussite confirme l'intégration de la suite de tests V99 à la régression historique. Elle ne transforme pas l'adaptateur de calendrier en Safety Car dynamique ; le cumul reste donc **66 %** et le delta reste **+0 point**.


## Relevé horaire — 20 décembre 2026, 15h35 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta horaire : +0 point**. La livraison V100 ajoute une composition testable entre V99, V98 et V91, mais ne livre pas encore la détection d'incident ni l'intervention dynamique dans la boucle physique. Aucun point global supplémentaire n'est donc acquis.

Barre cumulée : **66 % réalisé** (#00D65A) · **34 % restant** (#008CFF chantier en cours puis #FFE600 travaux non commencés). Delta pointillé : **aucun (+0 pt)**. Orange #FF7900 : la boucle V91 reste fondée sur un calendrier déterminé avant la simulation. Rose #FF35A8 : aucun blocage humain identifié.

### Progression par blocs
- **Moteur / voiture :** V91, V92 et V93 présents et couverts par la régression historique. Pourcentage de bloc non calculé : aucun inventaire exhaustif de tâches et dénominateur validé dans le dépôt.
- **Safety Car / contrôle :** V87, V89, V98, V99 et maintenant V100 présents. V100 compose les intervalles explicites V99, le plan de contrôle V98 et le calendrier physique V91. Le déclenchement dynamique pendant la boucle reste à faire. Pourcentage non calculé faute de registre exhaustif.
- **Stratégies / week-ends :** V94 couvre une validation de stratégie pneus ; l'intégration complète du week-end n'est pas démontrée. Pourcentage non calculé.
- **Saison / interface :** V96/V97 couvrent classement et orchestration multi-GP ; interface de gestion jouable non livrée. Pourcentage non calculé.

### Chantier réellement livré
V100 — composition déterministe des intervalles Safety Car V99 avec le plan de contrôle V98. Le module injecte le calendrier résultant dans une copie de la configuration V91, refuse les incohérences avant simulation et conserve le résultat physique ainsi que les événements de contrôle. Les règles sportives et coefficients sont inchangés.

### Commits de ce cycle
- [2e37acc](https://github.com/arnorafter/jeu-f1/commit/2e37acc80a71c3b4924fdeb9b610ac5c168e21cc) — module de composition V100.
- [d09345a](https://github.com/arnorafter/jeu-f1/commit/d09345aa95d0f088093ff060db48873a1a8c5d1d) — tests déterministes V100.
- [8efdaf1](https://github.com/arnorafter/jeu-f1/commit/8efdaf122028ceeb9edbe6cdb76334615783a936) — note de livraison V100.
- [8e719de](https://github.com/arnorafter/jeu-f1/commit/8e719de398a5c1a2fef6dd64c4844e8441d21a2b) — intégration des tests V100 à la régression GitHub Actions.

**Tests reproductibles :** le workflow `.github/workflows/v86-dependency-regression.yml` exécute maintenant `V100/test_f1_safety_car_controlled_race_v100.py` avec les régressions V86 à V99. Le résultat GitHub Actions de ce cycle doit être confirmé avant de qualifier la livraison de testée.

**Prochaine action :** vérifier l'exécution CI sur le commit 8e719de. Ensuite, concevoir un point d'injection dynamique dans une nouvelle version additive du moteur, sans réécrire V91 ni altérer ses paramètres validés.

| Date/heure | Cumul | Delta | Chantier / commits / tests |
|---|---:|---:|---|
| 20/12/2026 15h35 | 66 % | +0 pt | V100 V99→V98→V91 ; commits 2e37acc, d09345a, 8efdaf1, 8e719de ; Actions à confirmer |


## Relevé horaire — 20 décembre 2026, 16h35 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta horaire : +0 point**. Le travail de ce cycle corrige le déclenchement CI de V100 et son environnement d'import, mais ne livre pas une fonctionnalité de jeu supplémentaire. Aucun point global n'est ajouté.

Barre cumulée : **66 % réalisé** (#00D65A) · **34 % restant** (bleu #008CFF pour le chantier Safety Car en cours, jaune #FFE600 pour les autres travaux non commencés). Delta pointillé : **aucun (+0 pt)**. Difficulté #FF7900 : V91 ne propose pas de hook d'événement en cours de boucle ; une version additive du moteur est nécessaire. Critique #FF35A8 : aucun blocage humain identifié.

### Progression par blocs documentée
- **Moteur / voiture :** V91/V92/V93 présents ; pas de nouvelle fonctionnalité moteur validée pendant ce cycle. Pourcentage de bloc non calculé faute de registre exhaustif de tâches et de dénominateurs validés.
- **Safety Car / contrôle :** V87/V89/V98/V99/V100 présents. V100 compose un calendrier statique ; l'intervention dynamique en cours de simulation reste à développer. Pourcentage de bloc non calculé pour la même raison.
- **Stratégies / week-ends :** V94/V95 existent ; complétude du week-end non démontrée par une liste exhaustive de critères. Pourcentage non calculé.
- **Saison / interface :** V96/V97 existent ; interface de gestion jouable non livrée. Pourcentage non calculé.

### Chantier réellement commencé
Correction de l'intégration continue : le workflow de régression couvrait V100 dans le déclencheur pull_request, mais pas dans le déclencheur push, et son PYTHONPATH n'exposait pas explicitement le dossier V100. Le workflow inclut maintenant V100 dans les deux points. Cela garantit que les tests V100 sont exécutés lors d'un push limité à V100 et que les imports sont explicites.

### Commits et tests
- [4b8f893](https://github.com/arnorafter/jeu-f1/commit/4b8f893dab539d152c7ab032098ce75fd8574ea4) — ajout de V100 au filtre push et au PYTHONPATH (commit de ce cycle).
- Vérification antérieure confirmée : [GitHub Actions run 50638384743](https://github.com/arnorafter/jeu-f1/actions/runs/50638384743), commit testé `8e719de398a5c1a2fef6dd64c4844e8441d21a2b`, conclusion **success**. Ce run valide la suite V100 avant la correction CI ; le nouveau commit CI doit encore produire son propre run avant que cette correction soit qualifiée de vérifiée en CI.
- Le run #53 est donc confirmé réussi, contrairement à la mention « à confirmer » du relevé précédent.

**Prochaine action :** contrôler le run déclenché par le commit 4b8f893. Puis développer un point d'injection événementiel dans une nouvelle version additive du moteur (sans écraser V91), avec tests déterministes sur événement déclenché pendant la boucle, absence d'événement, et préservation de l'état physique entre tours.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 16h35 | 66 % | +0 pt | Correction CI V100 ; commit 4b8f893 ; run de validation du nouveau commit en attente |

## Relevé horaire — 20 décembre 2026, 17h00 (Europe/Paris)

**Cumul global : 66 %** · **Delta horaire : +0 point**. V101 ajoute un point d'injection Safety Car externe à chaque frontière de tour dans une copie additive du moteur V91. Le nouveau mécanisme est codé et intégré à la CI, mais le workflow du commit final doit terminer avec succès avant de considérer la livraison comme validée. Aucun point global supplémentaire n'est revendiqué à ce relevé.

**Barre cumulée :** 66 % réalisés (#00D65A) · 34 % restants, dont chantier V101/V87 en cours (#008CFF) et autres travaux non commencés (#FFE600). **Delta pointillé : +0 pt** (aucun gain global acquis). Difficulté : regroupement spatial et relance physique non spécifiés par les règles existantes (#FF7900). Blocage critique nécessitant une action humaine : aucun (#FF35A8).

### Blocs — état fondé sur les tâches présentes
- **Moteur / voiture :** V91 physique par tour, V92 potentiel véhicule, V93 intégration ; V101 ajoute une source d'événements par tour. L'inventaire ne contient pas encore un dénominateur complet de tâches de bloc : pourcentage de bloc non calculé.
- **Safety Car / contrôle :** V87/V89 contrôle, V98 orchestration explicite, V99 calendrier d'incidents, V100 composition, V101 point d'injection par tour. La neutralisation spatiale, la gestion dynamique des retardataires et la relance physique ne sont pas livrées. Pourcentage de bloc non calculé.
- **Stratégies / week-ends :** V94 validation de stratégie pneus et V95 classement sont présents ; orchestration intégrale du week-end non démontrée. Pourcentage non calculé.
- **Saison / interface :** V96 championnat et V97 exécution multi-GP sont présents ; interface de gestion jouable non livrée. Pourcentage non calculé.

### Chantier réellement réalisé
V101 — moteur physique événementiel additif. Une fonction de contrôle externe est appelée une fois au début de chaque tour et reçoit le numéro du tour ainsi que le classement du tour précédent. Son booléen Safety Car est transmis aux situations pilotes et aux conditions physiques V40 de chacune des 18 voitures. Sans source d'événements, V101 reproduit le comportement V91 avec calendrier statique. Aucun incident n'est détecté automatiquement et aucune règle de neutralisation ou relance n'est inventée.

### Commits de ce cycle
- [5d40d37](https://github.com/arnorafter/jeu-f1/commit/5d40d379ce6ca61707fec96e511c599b0522e2e9) — moteur V101.
- [1523aa5](https://github.com/arnorafter/jeu-f1/commit/1523aa51390c311c92696eb8dc21d15f3788c4ce) — tests V101.
- [be64d80](https://github.com/arnorafter/jeu-f1/commit/be64d80048c1741396bcb4f002bcb5046d47d4be) — documentation V101.
- [f65d0ea](https://github.com/arnorafter/jeu-f1/commit/f65d0ea070ca7f7761e2b13e45c7d389c59cb836) — inclusion V101 dans le workflow de régression.
- [fd1143b](https://github.com/arnorafter/jeu-f1/commit/fd1143b45a08682ca249614a742b1fe5630701a7) — lien et présentation V101 dans le README principal.

**Tests reproductibles :** `python -m pytest -q V101/test_f1_event_driven_race_engine_v101.py`. Le workflow CI inclut ce fichier avec toutes les régressions V86 à V101. Résultat GitHub Actions du commit CI final : à vérifier ; aucun succès n'est revendiqué avant la conclusion du workflow.

**Prochaine action :** vérifier la CI du commit fd1143b. Ensuite, raccorder V101 à V100/V97 avec un fournisseur de contrôle de course par tour, alimenté par des décisions explicites. Le regroupement spatial et la relance resteront hors périmètre tant que leurs règles ne sont pas validées.

| Date/heure | Cumul | Delta | Chantier / commits / tests |
|---|---:|---:|---|
| 20/12/2026 17h00 | 66 % | +0 pt | V101 point d'injection par tour ; commits 5d40d37, 1523aa5, be64d80, f65d0ea, fd1143b ; CI finale à confirmer |

### Complément de validation V101 — 20 décembre 2026, 17h05 (Europe/Paris)

La première exécution CI du moteur V101 a révélé deux défauts dans les assertions de test (pas dans le moteur) : le snapshot transmis au contrôle est le classement du tour immédiatement précédent, soit 18 lignes, et non l'accumulation de tous les tours ; la comparaison stricte de structures complètes entre deux exécutions indépendantes était trop large. Les tests ont été corrigés pour vérifier le contrat réellement exposé : snapshot du tour précédent, états Safety Car de chaque ligne physique, positions, tours complétés et temps écoulés à 6 décimales.

- [50725b8](https://github.com/arnorafter/jeu-f1/commit/50725b82287da54f65fc62755ba1b237a84ce358) — correction ciblée des assertions V101.
- Première CI V101 : [run 50647209080](https://github.com/arnorafter/jeu-f1/actions/runs/50647209080), **échec de 2 assertions de test**, 85 tests réussis ; les logs ont identifié les deux assertions corrigées.
- Nouvelle CI du commit 50725b8 : [run 50647253679](https://github.com/arnorafter/jeu-f1/actions/runs/50647253679), en attente au moment de ce complément. La livraison V101 n'est pas déclarée validée tant que ce run n'est pas vert.

**Cumul : 66 % · delta : +0 point.** La fonctionnalité événementielle est ajoutée mais son cycle complet de régression reste à confirmer. Prochaine action : vérifier le run 50647253679, corriger toute défaillance réelle, puis reprendre le raccordement du fournisseur de contrôle par tour à V100/V97.


## Complément de vérification — 20 décembre 2026, 17h12 (Europe/Paris)

Le run GitHub Actions V101 n°56 est terminé avec succès : **87 tests réussis** en 1,11 s. Il valide V101 et les régressions historiques présentes dans ce workflow, sur le commit `50725b82287da54f65fc62755ba1b237a84ce358`. [Voir le run 56](https://github.com/arnorafter/jeu-f1/actions/runs/50647253679).

## Relevé de développement — 20 décembre 2026, 17h15 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta : +0 point**. V102 est ajouté de manière additive ; sa validation CI est encore en attente. Aucun gain global n'est comptabilisé avant réussite de la régression.

### Livraison V102 — raccordement du plan Safety Car V98 à la boucle V101
- Le nouveau module valide le plan V98 contre le calendrier physique existant avant de lancer la course.
- À chaque frontière de tour, V101 reçoit l'état Safety Car calculé depuis les transitions déjà validées : déploiement, mise en file/libération, rentrée et reprise.
- L'état actif est transmis aux décisions pilotes V51 et aux conditions physiques V40 pour les 18 voitures ; la trace des transitions est conservée.
- Sans plan, le comportement V101 existant est préservé.
- Limites conservées explicitement : pas encore de vitesse propre de Safety Car, compression spatiale du peloton, géométrie des dépassements ou réordonnancement physique au restart. Aucune règle sportive ni aucun coefficient n'a été changé.

### Commits V102
- [9089b80](https://github.com/arnorafter/jeu-f1/commit/9089b809b170fbd62ae23a03a5f9d763298a833a) — module V102.
- [5cea7f7](https://github.com/arnorafter/jeu-f1/commit/5cea7f79a185f830563902be41f92a4b60406a5d) — 4 tests V102.
- [79c093b](https://github.com/arnorafter/jeu-f1/commit/79c093b3690f42ffd7df9714817d569121bd8822) — documentation V102.
- [9ee9aba](https://github.com/arnorafter/jeu-f1/commit/9ee9aba055747c80cfd5960988c09f5790cf25d1) — intégration de V102 à la régression CI (push et pull request).

**CI V102 :** run n°57, [50647487189](https://github.com/arnorafter/jeu-f1/actions/runs/50647487189), état observé à 17h15 : queued. La livraison n'est pas encore qualifiée de validée.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h12 | 66 % | +0 pt | V101 validé : 87 tests réussis, run 50647253679 |
| 20/12/2026 17h15 | 66 % | +0 pt | V102 ajouté, commits 9089b80 / 5cea7f7 / 79c093b / 9ee9aba ; CI 50647487189 en attente |

**Suite prévue :** vérifier la CI V102. Si elle réussit, le prochain chantier est l'intégration du résultat V102 dans la classification V95 puis dans l'orchestration multi-GP V97, sans modifier les règles de points ni les entrées de saison validées.


### Complément de validation V102 — 20 décembre 2026, 17h18 (Europe/Paris)

Le run GitHub Actions n°57 est terminé avec succès : **91 tests réussis** en 1,03 s. Les 4 tests V102 sont inclus dans la suite complète, avec les régressions V86 à V101. Le commit testé est `9ee9aba055747c80cfd5960988c09f5790cf25d1`. [Voir le run 57](https://github.com/arnorafter/jeu-f1/actions/runs/50647487189).

Cette validation confirme le raccordement du plan V98 à la boucle V101 pour l'état Safety Car booléen transmis à la physique existante. Elle ne valide pas une voiture Safety Car physique, la compression du peloton ou les dépassements/restarts géométriques. **Cumul maintenu à 66 % · delta +0 point**, en l'absence de critères exhaustifs permettant de recalculer le cumul global.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h18 | 66 % | +0 pt | V102 validé : 91 tests réussis, run 50647487189 |


## Relevé de développement — 20 décembre 2026, 17h25 (Europe/Paris)

**Cumul conservé : 66 % · delta : +0 point.** La V102 est validée (91 tests, run 57). Le nouveau chantier V103 raccorde maintenant les courses V102 à la classification V95 et à l'agrégation du championnat V96.

### Fonctionnalité V103 ajoutée
- Préparation véhicule V92 et validation pneus V94 avant la course.
- Exécution du moteur Safety Car V102 avec plan V98 explicite par Grand Prix.
- Réutilisation directe de la classification V95, y compris les égalités et le barème historique.
- Agrégation des points pilotes et constructeurs par V96.
- Prévalidation des noms de GP et de la stabilité de la grille de 18 voitures sur la saison.
- Chaque manche peut recevoir un plan Safety Car ou fonctionner sans plan.

Aucune règle de points, aucun coefficient, aucune donnée historique n'a été modifié. Les limites physiques V102 (vitesse propre de Safety Car, compression spatiale, géométrie des dépassements et relance) restent ouvertes.

### Commits V103
- [e5f15c6](https://github.com/arnorafter/jeu-f1/commit/e5f15c6cecb1e7a1d57ae5dc2ba49bbfcf34348d) — orchestration course/classification/championnat.
- [3f81b91](https://github.com/arnorafter/jeu-f1/commit/3f81b910f2c3185a523990c438c441a5f9a37451) — 4 tests V103.
- [daed731](https://github.com/arnorafter/jeu-f1/commit/daed7312de5e65be26c67d3049ec1dd7abba883e) — documentation.
- [78b5130](https://github.com/arnorafter/jeu-f1/commit/78b5130aeef68dfec2fb61dd3b50aae70990247a) — inclusion dans la régression CI.

**CI V103 :** déclenchée par le commit 78b5130 ; résultat à confirmer. La livraison reste en attente de validation automatisée.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h25 | 66 % | +0 pt | V103 ajouté ; commits e5f15c6 / 3f81b91 / daed731 / 78b5130 ; CI en attente |


### Complément de validation V103 — 20 décembre 2026, 17h30 (Europe/Paris)

Le run GitHub Actions n°58 est terminé avec succès : **95 tests réussis** en 0,86 s. La suite comprend maintenant les tests V103 et toutes les régressions V86 à V102. Le commit CI testé est `78b5130aeef68dfec2fb61dd3b50aae70990247a`. [Voir le run 58](https://github.com/arnorafter/jeu-f1/actions/runs/50647660539).

La chaîne est désormais raccordée de bout en bout au niveau logiciel : V92 préparation véhicule → V94 validation pneus → V102 Safety Car live → V95 classification et barème officiel → V96 championnat pilotes/constructeurs. Le test saison V103 exécute deux Grands Prix synthétiques, avec et sans Safety Car, et contrôle les points et les tableaux de championnat. Cela ne signifie pas encore que le jeu complet dispose d'une interface jouable ou que la Safety Car possède sa propre dynamique spatiale.

**Cumul global conservé : 66 % · delta : +0 point.** La fonctionnalité d'intégration est validée, mais aucun recalcul global n'est effectué sans inventaire complet et dénominateurs de progression approuvés.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h30 | 66 % | +0 pt | V103 validé : 95 tests réussis, run 50647660539 |


## Relevé de développement — 20 décembre 2026, 17h40 (Europe/Paris)

**Cumul global conservé : 66 % · delta : +0 point.** Après la validation V103 (95 tests), le cycle ajoute une preuve de couverture saison complète sur le calendrier des 18 Grands Prix.

### Extension de validation V103
Un test supplémentaire exécute les 18 GP issus du référentiel V92 dans une seule saison. La première manche utilise le plan Safety Car V98 raccordé à V102 ; les 17 autres n'en ont pas. Le test vérifie :
- les 18 manches et leurs 18 classements complets ;
- les 18 pilotes et les 6 constructeurs dans le championnat ;
- 18 départs par pilote et 36 départs par constructeur ;
- les transitions Safety Car uniquement sur la manche planifiée ;
- le nombre attendu de lignes du journal physique (1 026) ;
- l'égalité entre la somme des points pilotes et constructeurs.

Aucune règle sportive, donnée de circuit ou coefficient n'est modifié. Le test est ajouté dans le module de tests V103, et le workflow global le relance automatiquement.

- [eb2cad0](https://github.com/arnorafter/jeu-f1/commit/eb2cad03c77ae98210b48aa45aff5ed10094d783) — test de saison complète sur les 18 GP.
- [Run CI 50647799218](https://github.com/arnorafter/jeu-f1/actions/runs/50647799218) — déclenché, statut observé : queued ; résultat à confirmer.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h40 | 66 % | +0 pt | Test end-to-end 18 GP ajouté, commit eb2cad0 ; CI 50647799218 en attente |


### Correction du test saison 18 GP — 20 décembre 2026, 17h45 (Europe/Paris)

La première exécution de la nouvelle preuve complète a révélé une assertion de test erronée, et non un défaut du moteur : le roster officiel comprend **3 pilotes par équipe**, soit **54 départs constructeurs** sur 18 GP (et non 36). L'assertion a été corrigée dans [d569f4d](https://github.com/arnorafter/jeu-f1/commit/d569f4ddb33c6f0a52a25caa0904f88553cdc39b).

Rectification de comptage : le scénario contient 17 manches de 4 tours et une manche Safety Car de 5 tours, soit **73 tours × 18 voitures = 1 314 lignes** de journal physique (et non 1 026 comme indiqué dans le relevé précédent). Le calcul de test était déjà formulé à partir de cette expression ; seule la phrase explicative du tableau de bord était erronée.

- Première exécution : [run 50647799218](https://github.com/arnorafter/jeu-f1/actions/runs/50647799218) — 95 réussis, 1 échec d'assertion sur le nombre de départs constructeurs.
- Exécution du correctif : [run 50647817596](https://github.com/arnorafter/jeu-f1/actions/runs/50647817596) déclenchée avant le commit de correction du test ; un nouveau run doit être vérifié pour le commit d569f4d.

**Cumul inchangé : 66 % · delta : +0 point.** La saison complète 18 GP ne sera considérée comme validée qu'après la CI du commit d569f4d.


### Validation finale du calendrier complet — 20 décembre 2026, 17h48 (Europe/Paris)

Le run déclenché sur le correctif [d569f4d](https://github.com/arnorafter/jeu-f1/commit/d569f4ddb33c6f0a52a25caa0904f88553cdc39b) est terminé avec succès : **96 tests réussis** en 1,08 s. [Voir le run 50647843706](https://github.com/arnorafter/jeu-f1/actions/runs/50647843706).

La saison synthétique complète couvre les 18 GP du référentiel V92 : 18 classements de 18 voitures, 18 départs par pilote, 54 départs par constructeur (3 pilotes par équipe), une manche avec Safety Car active et 17 sans plan Safety Car. Le journal physique compte **1 314 lignes** (73 tours au total × 18 voitures). Les totaux de points pilotes et constructeurs concordent.

Le premier test avait échoué uniquement sur l'assertion de départs constructeurs (36 au lieu de 54) ; l'assertion corrigée est maintenant confirmée par la CI. Aucun défaut moteur n'a été constaté dans cette correction.

**Cumul conservé : 66 % · delta : +0 point.** La preuve de la chaîne logicielle de championnat sur le calendrier complet est désormais validée. Elle ne constitue pas encore une interface graphique jouable ni une simulation spatiale complète de la Safety Car.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h48 | 66 % | +0 pt | Saison 18 GP V103 validée : 96 tests réussis, run 50647843706 |


## Relevé de développement — 20 décembre 2026, 17h55 (Europe/Paris)

**Cumul global conservé : 66 % · delta : +0 point.** La saison V103 sur les 18 GP est validée (96 tests, run 50647843706). Le chantier suivant prépare les données de l'interface.

### V104 — projection des résultats vers un contrat de tableau de bord
- Produit une structure JSON versionnée à partir des résultats V103, sans recalculer les courses ni les points.
- Expose le calendrier réalisé, les 18 classements de chaque GP, le championnat pilotes, le championnat constructeurs, les arrêts aux stands et le résumé des tours/événements Safety Car.
- Vérifie la cohérence du nombre de manches et des traces de transitions.
- Contrôle l'égalité des totaux de points pilotes/constructeurs dans le payload et refuse les valeurs JSON non finies.
- Sérialisation déterministe pour permettre à une future interface de consommer un format stable.

### Commits V104
- [de978fd](https://github.com/arnorafter/jeu-f1/commit/de978fdaf1310a986efa73311f99527c6c409fbf) — projection JSON.
- [fef871a](https://github.com/arnorafter/jeu-f1/commit/fef871a9e88e30ac21fca9ceaa6e0400e55aff03) — tests du contrat.
- [8d6843b](https://github.com/arnorafter/jeu-f1/commit/8d6843b2ff4a2e798683ec710ed797206cfbc740) — documentation.
- [e599891](https://github.com/arnorafter/jeu-f1/commit/e59989187c132e5b7488b2aaeeb20edfbf064151) — ajout à la CI globale.

**CI V104 :** résultat à confirmer après exécution du workflow sur e599891.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 17h48 | 66 % | +0 pt | Saison 18 GP validée : 96 tests, run 50647843706 |
| 20/12/2026 17h55 | 66 % | +0 pt | V104 contrat JSON interface ajouté ; CI e599891 à confirmer |


### Validation V104 — 20 décembre 2026, 18h00 (Europe/Paris)

La régression globale sur le commit `e59989187c132e5b7488b2aaeeb20edfbf064151` est terminée avec succès : **99 tests réussis** en 1,02 s. [Voir le run 50647944050](https://github.com/arnorafter/jeu-f1/actions/runs/50647944050).

V104 est donc validé. Le contrat JSON expose les classements par manche, les championnats pilotes et constructeurs, les points, les arrêts et les tours/transitions Safety Car. Les tests confirment la cohérence des données, la sérialisation déterministe, le aller-retour JSON et le rejet de traces incohérentes.

**Cumul global conservé : 66 % · delta : +0 point.** V104 constitue la couche de données pour l'interface, pas encore l'interface graphique elle-même.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h00 | 66 % | +0 pt | V104 validé : 99 tests réussis, run 50647944050 |


## Relevé de développement — 20 décembre 2026, 18h10 (Europe/Paris)

**Cumul global conservé : 66 % · delta : +0 point.** V104 a été validé avec 99 tests. Le développement se poursuit maintenant sur une interface réellement consultable.

### V105 — première interface graphique web
- Création d'un tableau de bord responsive téléphone/ordinateur.
- Navigation entre championnat pilotes, championnat constructeurs, calendrier/résultats et événements Safety Car.
- Import du JSON V104 avec contrôles stricts avant affichage : version de schéma, 18 pilotes, 6 équipes, 18 voitures par GP et égalité des totaux de points.
- État vide explicite tant qu'aucun résultat de saison n'est fourni : aucune donnée fictive.
- Interface autonome, sans bibliothèque ni service externe.

Cette première livraison est un écran de consultation des résultats, pas encore l'interface complète de gestion et de pilotage d'une écurie. L'export automatique depuis une partie en cours reste à raccorder.

Commits :
- [3914676](https://github.com/arnorafter/jeu-f1/commit/39146764c4950aacfecadc11cca9efd99470a161) — interface web.
- [a5d0f8a](https://github.com/arnorafter/jeu-f1/commit/a5d0f8ac5a84e0b0402accf3ee11aeac52c579ea) — tests.
- [fcd9ed0](https://github.com/arnorafter/jeu-f1/commit/fcd9ed0212781a615b5ef6ae1db6e0b81f882005) — documentation.
- CI modifiée pour inclure V105 : commit à venir.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h10 | 66 % | +0 pt | V105 interface web responsive créée ; CI à confirmer |


### Validation V105 — 20 décembre 2026, 18h15 (Europe/Paris)

La CI globale du commit `fc4774b62718b173cad5c32fc60d23c13c1109a6` est terminée avec succès : **103 tests réussis** en 0,87 s. [Voir le run 50648122582](https://github.com/arnorafter/jeu-f1/actions/runs/50648122582).

V105 est donc validé côté régression. L'interface web responsive est disponible dans `V105/index.html`. Elle propose quatre vues (pilotes, constructeurs, Grands Prix, événements Safety Car), importe les données JSON V104 et vérifie leur cohérence avant affichage. Elle est conçue pour mobile et ordinateur, sans dépendance externe.

Limite à conserver explicitement : le fichier HTML n'est pas encore publié sur un hébergement HTTPS et les résultats ne sont pas encore exportés automatiquement depuis une partie en cours. L'interface de consultation est livrée, mais le jeu complet de gestion/pilotage n'est pas encore jouable.

**Cumul global conservé : 66 % · delta : +0 point.** La livraison V105 valide une première interface de consultation ; l'étape suivante est le raccordement automatique moteur → export JSON → interface, puis les écrans de gestion d'écurie et de préparation de week-end.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h15 | 66 % | +0 pt | V105 interface validée : 103 tests réussis, run 50648122582 |


## Relevé de développement — 20 décembre 2026, 18h25 (Europe/Paris)

**Cumul global conservé : 66 % · delta : +0 point.**

### V106 — interface installable et utilisable hors ligne
- Ajout d'un manifeste PWA, d'une icône et d'un service worker correctement limité au dossier de l'interface.
- Mise en cache de l'interface pour permettre sa réouverture hors ligne après une première visite en HTTPS.
- Conservation locale du championnat JSON importé et restauration automatique au retour.
- Bouton de réinitialisation qui efface aussi les données locales.
- Les données affichées restent les résultats importés V104 ; aucune saison fictive ou synchronisation moteur non réalisée n'est annoncée.

La CI globale est configurée pour inclure les tests V106. Résultat attendu à confirmer avant validation finale.

Commits :
- [0b9d54e](https://github.com/arnorafter/jeu-f1/commit/0b9d54eb864febf67bc09ce3c8a2d4ce87f27de0) — persistance et branchement PWA.
- [b4f6254](https://github.com/arnorafter/jeu-f1/commit/b4f6254868bc08d00df9b1991d59442de32fc7b7) — manifeste PWA.
- [91d58ac](https://github.com/arnorafter/jeu-f1/commit/91d58acd2314e56799b87a34481ad8697941e7c1) — cache hors ligne.
- [1359236](https://github.com/arnorafter/jeu-f1/commit/135923696fdb3474ea7f73db965e31be3286c4ed) — icône.
- [b980ce7](https://github.com/arnorafter/jeu-f1/commit/b980ce7fda57eb77b3eebf004a10f5c01d8374d6) — tests PWA.
- [e02a16b](https://github.com/arnorafter/jeu-f1/commit/e02a16be60dde5cff58883ec0911125cccf65bc6) — CI.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h25 | 66 % | +0 pt | V106 PWA créée ; validation CI en cours |


## Relevé de développement — 20 décembre 2026, 18h35 (Europe/Paris)

**Cumul global conservé : 66 % · delta : +0 point.**

### V107 — résultats complets consultables depuis le calendrier
- Chaque Grand Prix peut maintenant être déplié dans l'interface.
- Affichage du classement complet des 18 voitures : position, pilote, écurie, temps écoulé et points.
- Détail des tours Safety Car, du nombre de transitions et des arrêts.
- Les classements sont affichés depuis les données officielles V104, sans recalcul ni changement des règles.
- Tests d'interface complétés pour couvrir le nouveau détail.

### V106 — validation confirmée
La CI globale du commit `531ffac871c4c872a976bf5ff0df54e203e0f2c8` a réussi. Le service worker, le manifeste PWA, la persistance locale et les tests associés sont inclus. [Run 50648360069](https://github.com/arnorafter/jeu-f1/actions/runs/50648360069).

V107 est en attente de sa régression CI. Le prochain raccordement majeur reste le flux automatique entre une saison calculée par le moteur et les données consommées par l'interface ; l'import JSON manuel demeure nécessaire à ce stade.

Commits :
- [bc8e933](https://github.com/arnorafter/jeu-f1/commit/bc8e9337899261e3fad2d75ca110efb648684db9) — détail dépliable des GP.
- [7e1bfd8](https://github.com/arnorafter/jeu-f1/commit/7e1bfd8c6abca58f45f2ece20be8c8f910f2cf59) — tests du détail GP.
- [c33c15d](https://github.com/arnorafter/jeu-f1/commit/c33c15d7960879a58d899ae85015d977b7765a25) — documentation V107.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h35 | 66 % | +0 pt | V107 classements GP détaillés ; CI en cours |


### V108 — première vue interactive de gestion d'écurie — 20 décembre 2026, 18h45

- Ajout de l'écran « Mon écurie » à l'interface.
- Sélection d'une des six équipes du championnat chargé.
- Affichage du rang constructeurs, des points, des départs cumulés et de la liste des pilotes avec leurs statistiques.
- Écurie choisie mémorisée localement.
- Tous les chiffres proviennent du contrat V104, sans donnée inventée ni modification des règles validées.

La vue est une première brique de gestion consultative ; les actions de gestion (voiture, réglages, stratégie) restent à développer.

Cumul global conservé : **66 % · delta : +0 point**. CI V108 en attente.

Commits :
- [aa94a6e](https://github.com/arnorafter/jeu-f1/commit/aa94a6e1d187010dd33a210ac32e915eedd890d0) — écran Mon écurie.
- [532d969](https://github.com/arnorafter/jeu-f1/commit/532d9696af10037e3832f2d872f1a3728f2f0c67) — tests.
- [74a491b](https://github.com/arnorafter/jeu-f1/commit/74a491b38246e74d323b33d98f6872ee653e286b) — documentation.


### Validation V108 — 20 décembre 2026, 18h50

La suite de régression complète du commit `532d9696af10037e3832f2d872f1a3728f2f0c67` est terminée : **108 tests réussis** en 1,33 s. [Run 50648596707](https://github.com/arnorafter/jeu-f1/actions/runs/50648596707).

V107 et V108 sont validés dans le même lot de régression : classement complet dépliable pour chaque GP et vue « Mon écurie » avec sélection d'équipe et statistiques des pilotes. Le total de tests a progressé de 103 (V105) à 108 (V108).

Le flux moteur → export automatique → interface reste le chantier technique prioritaire. Aucun hébergement HTTPS public n'est déclaré actif à cette étape.

**Cumul global conservé : 66 % · delta : +0 point.**


## Relevé de développement — 20 décembre 2026, 19h00

**Cumul global conservé : 66 % · delta : +0 point.**

### V109 — pont d'export moteur → interface
- Création d'un adaptateur réutilisable qui accepte un véritable objet de saison V103.
- Sérialisation par le contrat officiel V104, sans recalcul des classements ou des points.
- Écriture JSON UTF-8 atomique : l'interface ne peut pas lire un fichier partiellement écrit.
- Rejet des données incohérentes avant remplacement ; un export antérieur reste intact en cas d'erreur.
- Trois tests ciblés couvrent l'export, le rejet d'extension incorrecte et la protection d'un export existant.

Limite : ce pont doit encore être appelé par un flux de partie / orchestrateur réel. Aucun plan de saison de jeu inédit n'est inventé et aucune synchronisation serveur n'est prétendue.

La CI globale est configurée pour inclure V109 ; résultat à confirmer.

Commits :
- [5904d12](https://github.com/arnorafter/jeu-f1/commit/5904d129420d4bb5c778fc38af469bcfd74f358f) — export atomique.
- [c0d57de](https://github.com/arnorafter/jeu-f1/commit/c0d57de7a0dee9ab7a3ff2f27337b7a08e864f8f) — tests.
- [a393858](https://github.com/arnorafter/jeu-f1/commit/a393858b364c1ebcc8d42b548f6f0f20199b589b) — documentation.
- CI : [78b1371](https://github.com/arnorafter/jeu-f1/commit/78b13713ef41df6df73ca2ba243dba277eff43d2).

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h00 | 66 % | +0 pt | V109 export moteur → JSON UI ; CI en cours |


### Validation V109 — 20 décembre 2026, 19h05

La CI globale du commit `78b13713ef41df6df73ca2ba243dba277eff43d2` est terminée avec succès : **111 tests réussis** en 1,18 s. [Run 50648741237](https://github.com/arnorafter/jeu-f1/actions/runs/50648741237).

Le pont d'export V109 est donc validé. La chaîne de sérialisation est testée à partir d'un résultat V103 réel (dans le test), et l'écriture atomique protège les fichiers existants contre les exports invalides. La connexion à un orchestrateur de partie complet et à un hébergement de données reste à faire.

**Cumul global conservé : 66 % · delta : +0 point.**


## Relevé de développement — 20 décembre 2026, 19h15

**Cumul global conservé : 66 % · delta : +0 point.**

### V110 — exécution réelle et publication en un appel
- Ajout du point d'entrée applicatif : plans GP fournis → simulation V103 → export JSON V109.
- L'export n'est publié qu'après réussite complète de l'exécution.
- Les plans de course restent des entrées explicites : aucune météo, stratégie, réglage ou Safety Car n'est inventé.
- Trois tests ciblés couvrent le flux complet, le rejet d'un calendrier invalide et le refus d'une saison vide.
- Correction du déclenchement CI : les changements V109/V110 déclenchent désormais la régression, et les deux suites sont incluses.

**Prochaine étape technique :** construire le service web qui reçoit une configuration de partie, appelle V110 et expose `season.json` à l'interface V105 sur HTTPS. Avant cela, il faut définir les écrans/formulaires de configuration de partie en s'appuyant exclusivement sur les paramètres validés, puis intégrer leur stockage. Aucun déploiement n'est revendiqué à ce stade.

Commits :
- [612f07e](https://github.com/arnorafter/jeu-f1/commit/612f07ef50c983f05556bdd5a4279001edf24169) — point d'entrée.
- [5b8f9b8](https://github.com/arnorafter/jeu-f1/commit/5b8f9b89664e4efa728c00e864f07eda4b5648fd) — tests.
- [cc2875d](https://github.com/arnorafter/jeu-f1/commit/cc2875da213e20f69a009241debaeebb100598dc) — documentation.
- CI configurée : [d93926f](https://github.com/arnorafter/jeu-f1/commit/d93926faa8fd4bbc01877ebd23a3f198feda5075).

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h15 | 66 % | +0 pt | V110 exécution + publication, tests ajoutés à la CI en attente |


### Validation V110 — 20 décembre 2026, 19h18

La régression GitHub Actions du commit `d93926faa8fd4bbc01877ebd23a3f198feda5075` est terminée avec succès : **114 tests réussis** en 1,34 s. [Run 50649223027](https://github.com/arnorafter/jeu-f1/actions/runs/50649223027).

V109 et V110 sont désormais couvertes par le déclenchement CI sur modification de leurs dossiers. La chaîne exécution V103 → export V109 → point d'entrée V110 est validée par les tests. La partie serveur web / HTTPS reste le prochain chantier, non encore réalisée.

**Cumul global conservé : 66 % · delta : +0 point.**


## Relevé de développement — 20 décembre 2026, 19h35

**Cumul global conservé : 66 % · delta : +0 point.**

### V111 — première couche web hébergeable
- Serveur Python sans dépendance applicative ; sert la PWA V105 et ses ressources.
- API `GET /api/health` pour le contrôle de santé.
- API `GET /api/season` qui expose uniquement un export V104 valide ; 404 si aucun championnat n'existe, 503 si le JSON est incohérent.
- L'interface interroge l'API au démarrage, conserve son import local comme secours et n'affiche jamais de fausses données.
- Le service worker laisse les appels API hors cache afin de ne pas afficher une ancienne saison comme si elle était à jour.
- Blueprint Render ajouté en région Frankfurt, plan Free, avec contrôle de santé.

Limites assumées : service en lecture seule, sans création de partie, sans déclenchement de simulation depuis le navigateur et sans stockage durable. Le système de fichiers du plan Free ne doit pas être considéré comme une sauvegarde persistante. Le déploiement Render reste à créer et à vérifier.

Tests V111 ajoutés à la régression globale ; résultat CI en attente.

Commits :
- [f6270a9](https://github.com/arnorafter/jeu-f1/commit/f6270a9c4069a05e1a75a3c4140a46c9a451f7f0) — serveur.
- [0bbeed3](https://github.com/arnorafter/jeu-f1/commit/0bbeed3c2320fa5074ba1f1bef897d6a32a6900e) — tests.
- [e0c4b89](https://github.com/arnorafter/jeu-f1/commit/e0c4b897a2e55b0041f484f3ba203b220d4b0fd9) — blueprint Render.
- [7fcb6fc](https://github.com/arnorafter/jeu-f1/commit/7fcb6fc50ef8e1f01fb538c9b680e9837725ebfd) — interface connectée à l'API.
- [b29aa3c](https://github.com/arnorafter/jeu-f1/commit/b29aa3cfdbe711af85493bdbc7c07f76c0b2facd) — cache API exclu.
- CI configurée : [338c86a](https://github.com/arnorafter/jeu-f1/commit/338c86a376d9bc3a07daf484b94e314abf51dd4b).

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h35 | 66 % | +0 pt | V111 serveur web + API lecture, tests ajoutés à la CI |


### Validation V111 — 20 décembre 2026, 19h40

La régression GitHub Actions du commit `338c86a376d9bc3a07daf484b94e314abf51dd4b` est terminée avec succès : **119 tests réussis** en 3,22 s. [Run 50649426507](https://github.com/arnorafter/jeu-f1/actions/runs/50649426507).

Le serveur V111, les routes API, l'affichage statique de la PWA et l'absence de fausses données sont donc couverts par la CI.

**Déploiement Render non effectué :** l'appel de création du service a été refusé car le dépôt privé `arnorafter/jeu-f1` n'est pas encore accessible au compte Render via Git Deployment Credentials. Prérequis à effectuer une seule fois : [ouvrir les paramètres Git Deployment Credentials de Render](https://dashboard.render.com/u/settings#account-security), connecter GitHub et autoriser l'accès au dépôt privé. Le blueprint `render.yaml` est déjà présent dans le dépôt. Aucun service ni URL publique n'est revendiqué à ce stade.

**Cumul global conservé : 66 % · delta : +0 point.**


## Relevé horaire — 20 décembre 2026, 17h36 (Europe/Paris)

**Cumul global : 66 %** · **Delta de cette heure : +0 point**. Le durcissement V112 est un travail réel et ciblé, mais il n'ajoute pas encore une fonctionnalité de jeu jouable ; aucun gain global n'est donc revendiqué.

**Barre cumulée :** 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩░░░░░░░░  
16/24 segments verts = environ 66 % réalisés (#00D65A) · 8/24 segments bleus = environ 34 % restant, chantier en cours (#008CFF). Les éléments non commencés restent à distinguer en jaune (#FFE600) dans les prochains relevés détaillés ; difficultés orange (#FF7900) ; critiques rose (#FF35A8). **Delta pointillé : aucun · +0 pt**, car aucune hausse de progression globale n'est démontrée.

### Blocs de travail
Les pourcentages par bloc restent **non calculables** : le dépôt ne fournit pas encore de registre exhaustif, de dénominateurs et de critères d'acceptation pour chaque bloc. Les tâches réellement documentées sont :
- **Moteur / voiture :** V91–V93 et V92 potentiel véhicule ; tests présents dans la régression intégrée.
- **Safety Car / contrôle :** V87–V103, y compris les versions événementielles et l'orchestration de saison ; la limite connue reste l'absence de détection d'incident physique autonome et de déclenchement directement produit par la boucle de course.
- **Stratégies / week-ends :** V94 et les validations pneus sont intégrés ; le parcours complet de week-end joueur (essais, réglages, qualification, stratégie de course) n'est pas encore démontré.
- **Saison / interface :** V96–V110 calculent et exportent les résultats ; V105/V111 affichent les données. La création de partie et la gestion jouable depuis le navigateur ne sont pas livrées.

### Chantier réellement réalisé — V112
Renforcement du contrat d'entrée du service web V111 : rejet des totaux NaN/Infinity, des temps de course non finis, des lignes de classement mal formées et des structures Safety Car incorrectes. Trois tests ciblés supplémentaires vérifient les cas malformés et non finis. Les fixtures de test ont été alignées sur le contrat V104 réel.

**Commits confirmés sur main :**
- [6cf9b76](https://github.com/arnorafter/jeu-f1/commit/6cf9b763b0feaea4b6cd1498c5cfd5792c832422) — note V112.
- [2ae60f3](https://github.com/arnorafter/jeu-f1/commit/2ae60f3d33d81c5b46ff5d2c4358d2db6daf708f) — validation stricte du serveur.
- [f518923](https://github.com/arnorafter/jeu-f1/commit/f51892307f64a7a501cf8ed5357abd3d9caa111c) — tests ciblés.
- [2f2f586](https://github.com/arnorafter/jeu-f1/commit/2f2f586c0f4cdc90e771cd6a05c26e482c362b45) — documentation de livraison.
- [34ea9bc](https://github.com/arnorafter/jeu-f1/commit/34ea9bcdac4dd45bda6d936cbabb00aed7255972) — intégration CI.
- [4452af9](https://github.com/arnorafter/jeu-f1/commit/4452af99109115c075f520650b25270ce6aa51aa) — correction des fixtures après le premier run rouge.

**CI :** run [50651314040](https://github.com/arnorafter/jeu-f1/actions/runs/50651314040), sur le commit 4452af9, en cours au moment de ce relevé. Le premier run V112 a révélé deux défauts de fixtures (120 tests réussis, 2 échoués) ; ils ont été corrigés dans le commit 4452af9. La livraison ne sera considérée validée qu'après le résultat vert du run de reprise.

### Action humaine réellement nécessaire
Le service Render F1 n'existe pas encore dans l'espace Render consulté. Render refuse de cloner le dépôt privé sans Git Deployment Credentials. Une seule action est requise : [connecter GitHub dans les paramètres Render](https://dashboard.render.com/u/settings#account-security) et autoriser l'accès au dépôt privé `arnorafter/jeu-f1`. Le guide officiel Render décrit ce parcours : [Connect your Git Provider](https://render.com/docs/git-provider). Aucun déploiement HTTPS n'est revendiqué.

**Prochaine action technique :** construire le premier écran de configuration de partie et son modèle de sauvegarde, à partir des seuls paramètres validés ; ne pas lancer de simulation tant qu'un plan GP complet n'est pas fourni par l'interface.


### Validation V112 — 20 décembre 2026, 17h37 (Europe/Paris)

La régression GitHub Actions du commit `4452af99109115c075f520650b25270ce6aa51aa` est terminée avec succès : **122 tests réussis** en 5,79 s. [Run 50651314040](https://github.com/arnorafter/jeu-f1/actions/runs/50651314040).

Les validations renforcées du service V111 et les cas limites ajoutés sont maintenant couverts par la régression intégrée. Le cumul global reste **66 %** et le delta horaire reste **+0 point** : cette correction de robustesse ne constitue pas encore une nouvelle fonctionnalité de gestion jouable.


## Relevé horaire — 20 décembre 2026, 18h15 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta horaire : +0 point**. V113 livre un premier écran fonctionnel de configuration (nom de saison, choix parmi les six écuries, calendrier des 18 manches), sa sauvegarde/restauration locale et son accès depuis le tableau de bord. Le ratio global reste inchangé : le dépôt ne fournit toujours pas de registre exhaustif de tâches pondérées permettant de convertir cette livraison en points de progression sans inventer un dénominateur.

**Barre cumulée :** 66 % réalisés (#00D65A) · 34 % restants ; interface de création en cours d'intégration (#008CFF), autres critères de jeu à réaliser (#FFE600). **Delta pointillé : +0 pt** (gain fonctionnel livré mais non converti en points globaux faute de méthode de calcul documentée). Difficulté #FF7900 : le brouillon d'interface ne contient pas encore les fiches complètes nécessaires à la construction de chaque `GrandPrixPlanV103`. Aucun blocage humain identifié (#FF35A8).

### Chantier réellement livré
- Nouvelle page `V113/new_game.html`, servie par `/new-game`.
- Saisie du nom de saison et choix de l'une des six écuries validées.
- Calendrier des 18 manches préchargé, sélection contrôlée.
- Sauvegarde/restauration du brouillon dans le navigateur ; aucune simulation fictive ni donnée sportive par défaut n'est produite.
- Entrée « Nouvelle partie » ajoutée au tableau de bord V105.
- Route web et test HTTP ajoutés ; workflow de régression étendu à V113.

### Commits
- [e8197f7](https://github.com/arnorafter/jeu-f1/commit/e8197f7821d779fa26d0273264ac7580d0c5013e) — écran V113.
- [d95bd4b](https://github.com/arnorafter/jeu-f1/commit/d95bd4bf82c325b3845b5584ab78ebbcea220f99) — note de livraison.
- [b504738](https://github.com/arnorafter/jeu-f1/commit/b504738bf7e3da27b17dea234bfedd0cfa30a73a) — route `/new-game`.
- [f14b5ff](https://github.com/arnorafter/jeu-f1/commit/f14b5ff5a4b6edbf6e7204a5190155f1545c864a) — test HTTP.
- [d76dd46](https://github.com/arnorafter/jeu-f1/commit/d76dd46c96edccfe7728a1c2fc4754a80beace95) — workflow CI.
- [2f8a65b](https://github.com/arnorafter/jeu-f1/commit/2f8a65b15629813dbc925bc26343de7a17314719) — lien depuis le tableau de bord.

**Tests :** le workflow GitHub Actions doit valider la route et les régressions historiques sur le dernier commit de la branche avant que V113 soit qualifiée de vérifiée. Le résultat CI est à confirmer.

**Prochaine action :** développer le constructeur de configuration GP : transformer le brouillon en plans V103 en récupérant les 18 profils officiels, les données voiture/réglages et les stratégies pneus/Safety Car déjà validées. Refuser toute configuration incomplète ; ne pas inventer les paramètres manquants.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h15 | 66 % | +0 pt | V113 écran de configuration ; commits e8197f7, b504738, f14b5ff, d76dd46, 2f8a65b ; CI en attente |


### Confirmation CI V113 — 20 décembre 2026, 18h18 (Europe/Paris)

La régression GitHub Actions est terminée avec succès : **123 tests réussis en 5,72 s** sur le commit du tableau de bord `2f8a65b15629813dbc925bc26343de7a17314719`. [Run 50655681845 — exécution n°88](https://github.com/arnorafter/jeu-f1/actions/runs/50655681845). Le run n°87, qui valide l'extension du workflow et le test de la route V113, est également réussi. Le code V113 et son accès depuis le tableau de bord sont donc intégrés et couverts par la régression.

La tête de branche `main` contient ensuite les mises à jour documentaires du tableau de bord horaire. Le cumul reste **66 %**, delta **+0 pt** ; aucune progression globale n'est calculée sans dénominateur de tâches approuvé.

## Relevé technique — 20 décembre 2026, 18h33 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta global : +0 point**. Les lots V114, V115 et V116 ferment une étape importante de la configuration de nouvelle partie et du raccordement des profils aux modèles V40/V51. Ils ne constituent pas encore une saison jouable : les données de chronos de base, carburant, nombre de tours/distance de course et plans de week-end restent à construire sans altérer les règles validées. Le cumul n'est pas artificiellement augmenté en l'absence d'un registre de tâches pondérées approuvé.

### Livraisons réelles
- **V114 — roster officiel et prévalidation :** lecture du CSV V53 dans l'archive historique ; contrôle de 18 pilotes uniques, six écuries, trois pilotes par équipe et 12 notes par pilote ; prévalidation du nom de saison, de l'écurie et du calendrier complet.
- **V115 — géométrie simplifiée des 18 circuits :** longueurs de tour et parts droites/virages rapides/moyens/lents reprises du classeur de calibration. Les profils sont marqués `simplified_geometry_only` ; aucune certification physique ni distance de course n'est prétendue.
- **V116 — raccordement aux modèles :** les 18 profils deviennent des objets `DriverProfileV51` validés et les 18 circuits deviennent des objets `CircuitProfile` V40. Les cinq facteurs physiques non mesurés restent neutres à 1,0 ; la température de référence reste le défaut V40 à 30 °C.
- **Runtime Render :** le build extrait les sept dépendances historiques requises depuis l'archive versionnée. Le serveur ajoute le dossier runtime au chemin Python.
- **Interface V113 :** affichage des trois pilotes de l'écurie sélectionnée avec leurs notes et des longueurs géométriques simplifiées des 18 circuits. La sauvegarde du brouillon passe par la validation serveur.

### Validation technique
- GitHub Actions : **137 tests réussis en 7,89 s**, run [50657196916 — exécution n°101](https://github.com/arnorafter/jeu-f1/actions/runs/50657196916), commit `40ea827f40d9f84e6ef406f202b56bac3ab44fd8`.
- Render : service [jeu-f1-manager-j9um](https://dashboard.render.com/web/srv-dck0po6gekts739jpn4g) actif, auto-déploiement `main` activé ; déploiement du commit `40ea827f` terminé avec succès le 20/12/2026 à 18h32 (heure de Paris). URL publique : [https://jeu-f1-manager-j9um.onrender.com](https://jeu-f1-manager-j9um.onrender.com). Les contrôles de santé `/api/health` sont confirmés dans les journaux Render.
- Le workflow push couvre désormais V113, V114, V115 et V116 ; la correction évite que les prochaines modifications de ces dossiers échappent à la régression.

### Prochaine étape
V117 — construire l'adaptateur de configuration vers `RaceCarV91` et `GrandPrixPlanV103`, avec validation stricte de chaque champ. Il doit consommer les données de base réellement présentes, et refuser les chronos, carburants, distances de course ou stratégies absents au lieu de créer une saison fictive. Ensuite, raccorder la configuration validée à V110/V103 et publier les résultats V104.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h33 | 66 % | +0 pt | V114–V116 ; 137/137 tests ; Render actif sur commit 40ea827f ; [CI #101](https://github.com/arnorafter/jeu-f1/actions/runs/50657196916) |


## Relevé horaire — 20 décembre 2026, 18h35 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta horaire : +0 point**. Le contrôle du dépôt confirme que V117 est bien présent sur `main` : le constructeur strict produit les 18 plans GP depuis des entrées explicites et refuse les données incomplètes. Le test V117 couvre aussi l'exécution intégrée V103/V110 avec des paramètres synthétiques de test ; cela valide le câblage, pas une saison réelle configurée depuis l'interface.

**Barre cumulée :** 🟩 66 % réalisés (#00D65A) · 🟦 chantier interface/connexion des données de course (#008CFF) · 🟨 travaux restants (#FFE600). **Delta pointillé : +0 pt** (aucun gain de progression globale comptabilisé sans registre pondéré et critères d'acceptation exhaustifs). Difficulté #FF7900 : l'interface V113 ne fournit pas encore les entrées de course requises par V117. Critique #FF35A8 : aucun blocage humain identifié.

**Blocs :** moteur/voiture — tâches présentes V91–V93 et raccordements V114–V117, pourcentage non calculable ; Safety Car/contrôle — V87–V103 présents, déclenchement physique autonome en course non démontré, pourcentage non calculable ; stratégies/week-ends — validation pneus V94 et planification V117, parcours complet de week-end joueur non livré, pourcentage non calculable ; saison/interface — V96–V116 et écran V113 présents, lancement depuis une configuration complète de l'interface non livré, pourcentage non calculable. Les pourcentages par bloc restent volontairement non chiffrés : aucun dénominateur de tâches approuvé n'est disponible.

**Chantier réellement en cours :** raccordement de l'écran Nouvelle partie à des paramètres de course explicites et validés, puis appel au validateur V117. Les paramètres manquants (chronos de base, carburants, tours, températures, arrêts et plans Safety Car) ne sont pas inventés et ne sont pas ajoutés comme valeurs par défaut.

**Commits / tests :** tête de `main` vérifiée : [9aa7548964aab50e89c16e37c339eecfc4ee9bac](https://github.com/arnorafter/jeu-f1/commit/9aa7548964aab50e89c16e37c339eecfc4ee9bac). Le run GitHub Actions [50657611590 — exécution n°110](https://github.com/arnorafter/jeu-f1/actions/runs/50657611590) est encore en cours ; aucun résultat vert n'est revendiqué à cette heure. La dernière régression confirmée documentée précédemment reste 137 tests réussis (run 50657196916, commit 40ea827f).

**Prochaine action :** poursuivre l'interface de préparation de week-end sans valeur implicite : faire saisir/charger les paramètres nécessaires, les valider via V117, puis permettre le lancement V110 uniquement après validation complète.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h35 | 66 % | +0 pt | Audit V117 confirmé sur main ; CI #110 en cours ; raccordement UI → V117 à poursuivre |


### Confirmation CI — 20 décembre 2026, 18h36 (Europe/Paris)

Le run GitHub Actions **n°110** est terminé avec succès sur le commit `9aa7548964aab50e89c16e37c339eecfc4ee9bac` : [run 50657611590](https://github.com/arnorafter/jeu-f1/actions/runs/50657611590). La régression intégrée V86–V117 est donc verte sur la tête de code observée avant la publication du présent relevé horaire. Le commit documentaire du relevé 18h35 est distinct et ne modifie aucun code testé.


## Relevé technique — 20 décembre 2026, 18h36 (Europe/Paris)

**Cumul global conservé : 66 %** · **Delta global : +0 point**. V117 ajoute le constructeur strict qui transforme des entrées de course complètes en 18 `RaceCarV91` et 18 `GrandPrixPlanV103`. Il valide les profils, l'ordre du calendrier, les températures, le nombre de tours, les arrêts pneus et les plans Safety Car ; il transmet ensuite les plans à V110/V103. Le test d'intégration exécute une saison complète de 18 GP avec fixtures synthétiques et vérifie l'export JSON V104. Ces valeurs de test ne sont pas des paramètres de jeu activés.

### Livraison V117
- Constructeur de plans de saison versionné : `V117/f1_season_plan_builder_v117.py`.
- API `POST /api/new-game/validate-engine-inputs` : valide un paquet complet de 18 GP sans lancer la simulation.
- Le contrat refuse les pilotes manquants, les composés pneus insuffisants, les calendriers incohérents et les plans Safety Car invalides.
- Les valeurs synthétiques restent limitées aux tests ; aucun chrono, carburant ou nombre de tours par défaut n'est introduit dans le jeu.

### Validation
- GitHub Actions : **144 tests réussis en 8,41 s**, run [50657611590 — exécution n°110](https://github.com/arnorafter/jeu-f1/actions/runs/50657611590), commit `9aa7548964aab50e89c16e37c339eecfc4ee9bac`.
- Le run 110 confirme aussi la correction du contrat d'erreur V114 après une régression détectée lors de l'ajout de l'API V117.
- Render reste actif sur l'URL HTTPS publique ; le déploiement du dernier commit `9aa75489` est en cours de propagation au moment de ce relevé. Auto-déploiement `main` activé.

### Prochaine étape
V118 — construire le générateur des paramètres de course à partir des règles de jeu déjà validées : rythme neutre, poids voiture/pilote/réglages, paramètres par circuit, carburant, nombre de tours et plans pneus. Séparer clairement les valeurs issues de données validées des hypothèses simplifiées, puis connecter le générateur à V117 et à l'écran V113. Ne pas modifier les coefficients sportifs déjà gelés.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 18h36 | 66 % | +0 pt | V117 constructeur + API de prévalidation ; 144/144 tests ; [CI #110](https://github.com/arnorafter/jeu-f1/actions/runs/50657611590) |


## Relevé technique — 20 décembre 2026, 19h04 (Europe/Paris)

**Cumul global conservé : 66 % · Delta global : +0 point.** V118 livre un audit de préparation réel, pas encore le générateur final de paramètres de course. L'écran Nouvelle partie expose maintenant les données disponibles, partielles et manquantes avec leur provenance.

### Livraison V118
- Module `V118/f1_new_game_readiness_v118.py` : vérifie les 18 pilotes, 6 écuries, 18 GP, profils V51 et géométries V115/V116.
- API `GET /api/new-game/readiness` : fournit un audit structuré et la liste des données bloquantes.
- Écran V113 : nouvelle section « État de préparation du moteur » avec les statuts, détails et sources.
- Politique stricte : `fail_closed_no_unapproved_defaults`. Aucun chrono, nombre de tours, carburant, réglage, météo ou arrêt n'est inventé.
- Huit paramètres officiels de réglage recensés sans ajouter de valeur optimale non approuvée.

### État de préparation constaté
- **Disponible :** roster officiel et calendrier des 18 GP.
- **Partiel :** géométrie des circuits, potentiel moteur/châssis documenté, stratégie slick explicite, entrées météo/Safety Car explicites.
- **Manquant et bloquant :** chronos de base et conversion pilote/voiture en secondes ; distance/nombre de tours par GP ; charge et consommation carburant ; valeurs optimales des huit réglages et plages ingénieur.
- Les traces historiques V44/V48 restent des exemples/calibrations exploratoires et ne sont pas transformées en valeurs par défaut de saison.

### Validation technique
- GitHub Actions : **149 tests réussis en 9,41 s**, run [50660456648](https://github.com/arnorafter/jeu-f1/actions/runs/50660456648), commit `06f26560d8ad2a9ba7633b1e59e1250018501a8b`. La suite inclut les cinq tests V118.
- Render : le service conserve son auto-déploiement sur `main`. Le backend V118 a été déployé avec succès sur le commit `44df6442`. Le dernier ajustement de présentation de l'écran (commit `f15d0cc4`) est encore en file de déploiement à l'heure de ce relevé ; ne pas le considérer comme visible en production avant confirmation.
- Aucun lancement de simulation : le moteur reste protégé contre des données non calibrées.

### Progression par blocs
- **Moteur / voiture :** V91–V93 et raccordements V114–V118 présents ; générateur de chronos et données de course encore à faire. Pourcentage non calculé faute de dénominateur de tâches approuvé.
- **Safety Car / contrôle :** V87–V103 présents ; génération d'événements et intégration de bout en bout à compléter. Pourcentage non calculé.
- **Stratégies / week-ends :** V94 et validation V117 présentes ; génération de stratégie, pluie et week-end complet à compléter. Pourcentage non calculé.
- **Saison / interface :** V105–V118, écran de nouvelle partie et audit moteur présents ; lancement réel depuis l'interface non livré. Pourcentage non calculé.

### Prochaine étape
V119 — constituer le paquet de calibration approuvé et traçable : récupérer la matrice complète des poids normalisés moteur/châssis par GP depuis le classeur figé, identifier les sources approuvées pour les distances/nombres de tours et la consommation carburant, puis construire un générateur qui n'utilise que ces données. Les coefficients et règles déjà validés restent inchangés.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h04 | 66 % | +0 pt | V118 audit API + écran ; 149/149 tests ; CI [50660456648](https://github.com/arnorafter/jeu-f1/actions/runs/50660456648) ; backend Render V118 déployé, UI finale en attente |


## Relevé horaire — 20 décembre 2026, 19h05 (Europe/Paris)

**Cumul global conservé : 66 %** · **Gain de cette heure : +0 pt**. Aucun point de progression n'est ajouté : le raccordement du lancement est livré, mais la génération des paramètres réels et leur validation de provenance ne sont pas terminées.

**Barre de progression :** 66 % réalisés en vert #00D65A. Le solde de 34 % reste à ventiler entre bleu #008CFF (travail en cours) et jaune #FFE600 (pas commencé) : le dépôt ne fournit pas de dénominateur de tâches approuvé permettant de quantifier cette répartition. Delta pointillé : ···· +0 pt — aucun nouveau point acquis. Difficulté orange #FF7900 : les paramètres de course approuvés ne sont pas encore disponibles. Critique rose #FF35A8 : aucun blocage humain requis identifié à ce stade.

### Chantier réellement livré — V119 raccordé à l'interface
- Ajout du lanceur V119 : reçoit un payload complet V117, construit les 18 plans, exécute la saison par V110/V103 et vérifie que l'export contient bien les 18 GP.
- Protection de l'historique : le lancement refuse de remplacer un tableau de saison déjà publié.
- API POST /api/new-game/run-season ajoutée au service V111 ; réponses de conflit HTTP 409 si un championnat existe déjà.
- Écran V113 : zone d'import du JSON V117 et bouton « Valider et lancer les 18 GP ». Le bouton n'invente aucune valeur ; il ne fonctionne qu'avec un paquet complet fourni explicitement.
- Workflow GitHub Actions étendu à V119, avec tests unitaires du lanceur et tests HTTP de lancement/protection.

### Preuves GitHub
- Lanceur V119 : [575c311](https://github.com/arnorafter/jeu-f1/commit/575c3113b48ad3438b383b6bd520b2860f726a05).
- Tests V119 : [a75e319](https://github.com/arnorafter/jeu-f1/commit/a75e319b8b6aaabbb574c140ad1c3e739ea0835b).
- API V111 : [d246828](https://github.com/arnorafter/jeu-f1/commit/d246828771304901311579cf80d269cd5a23140b).
- Tests API : [c9a7d01](https://github.com/arnorafter/jeu-f1/commit/c9a7d01cfbc9215bf838b0abaee58cfd242a7187).
- Workflow : [a12ae79](https://github.com/arnorafter/jeu-f1/commit/a12ae79633378955d4a124834f161129bfae1559).
- Interface : [ed702fc](https://github.com/arnorafter/jeu-f1/commit/ed702fcae6a277b94d079fb800978848d1d271a9).
- Documentation V119 actualisée : [8282ac9](https://github.com/arnorafter/jeu-f1/commit/8282ac9ad2b820b2912d2cfcc6c73099cd9ace32).
- GitHub Actions : run [50660689909 — exécution n°124](https://github.com/arnorafter/jeu-f1/actions/runs/50660689909), conclusion **success** sur le commit interface ed702fc.

### État des quatre blocs
- **Moteur / voiture :** V91–V93 et intégration V114–V119 présents ; génération des chronos de base et calibrations manquantes. Pourcentage non calculable.
- **Safety Car / contrôle :** chaîne V87–V103 présente ; aucune valeur de calendrier Safety Car n'est inventée par V119. Pourcentage non calculable.
- **Stratégies / week-ends :** validation sèche V94/V117 ; stratégie de production, pluie et préparation complète de week-end restent à achever. Pourcentage non calculable.
- **Saison / interface :** V113 est maintenant raccordé à V119/V110 ; le flux accepte un paquet explicite et sait exécuter/publier 18 GP. Le générateur des entrées réelles reste absent. Pourcentage non calculable.

### Pourquoi les 18 GP réels ne sont pas encore lancés
V118 identifie encore comme manquants les chronos de base, les distances/nombres de tours, le carburant et les optima des huit réglages. Les données synthétiques de V117/V119 sont des fixtures de tests, pas des données de championnat. En outre, le service Render est sur le plan gratuit sans disque persistant configuré : un export local de saison ne doit pas être présenté comme une sauvegarde durable après redémarrage. Aucun faux championnat n'a été publié.

**Chantier lancé :** interface Nouvelle partie → API V119 → constructeur V117 → exécution V110/V103 → export du championnat.

**Étape suivante :** constituer les calibrations réelles traçables depuis les sources validées et définir les paramètres de course qui ne sont pas encore des règles approuvées. Ensuite seulement, générer le payload réel et lancer les 18 GP. Aucun changement des coefficients ou règles figés.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h05 | 66 % | +0 pt | V119 raccordé à V113/V111 ; CI #124 réussie ; paramètres de production manquants, aucune simulation réelle lancée |


## Relevé technique complémentaire — 20 décembre 2026, 19h06 (Europe/Paris)

**Cumul global conservé : 66 % · Delta global : +0 point.** Le chantier V119 a été ajouté en parallèle sur `main` : il ferme le dernier raccordement technique entre les plans V117 et l'exécution V110/V103, sous réserve d'un paquet complet d'entrées explicitement fourni.

### Livraison V119
- Module `V119/f1_season_launcher_v119.py` : exécute les 18 plans GP fournis et publie le tableau de bord uniquement après contrôle du résultat.
- API `POST /api/new-game/run-season` : lance la simulation uniquement si le paquet V117 est complet ; renvoie un conflit HTTP 409 si un championnat existe déjà.
- Protection de l'historique : aucun fichier de saison existant n'est écrasé.
- Le build Render compile maintenant V119 et la régression GitHub Actions inclut ses tests.
- L'écran joueur ne demande pas de coller du JSON : cette saisie technique n'est pas une expérience de jeu acceptable. L'API V119 reste interne tant que la génération automatique des paramètres approuvés n'est pas terminée.

### Validation
- GitHub Actions : **154 tests réussis en 10,56 s**, run [50660689909](https://github.com/arnorafter/jeu-f1/actions/runs/50660689909), commit `ed702fcae6a277b94d079fb800978848d1d271a9`. Cela comprend les tests V118, les trois tests V119 et les tests API d'exécution/protection.
- Un ajustement ultérieur a retiré le champ JSON technique de l'écran ; son contrôle CI est en cours au moment de ce relevé.
- Render : V119 et son API sont présents dans le dépôt relié. Le dernier déploiement complet de l'interface et de la configuration de build reste à confirmer avant de considérer les derniers ajustements visuels en production.

### Prochaine étape
V120 — construire la génération automatique des entrées de course à partir des sources approuvées : matrice moteur/châssis normalisée par GP, rythme de base et conversion des notes pilote, distance/nombre de tours, carburant et huit réglages. Puis alimenter V117/V119 sans copier/coller technique, en conservant le verrouillage tant que les données restent incomplètes.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h06 | 66 % | +0 pt | V119 exécution protégée + API ; 154/154 tests ; CI [50660689909](https://github.com/arnorafter/jeu-f1/actions/runs/50660689909) |


## Relevé technique — 20 décembre 2026, 19h10 (Europe/Paris)

**Cumul global conservé : 66 % · Delta global : +0 point.** V120 a terminé le raccordement des données de potentiel statique moteur/châssis à partir du classeur officiellement figé et approuvé le 19/12/2026.

### Livraison V120
- Fichier source versionné : `V120/car_potential_calibration_v120.json`, contenant les notes moteur, les notes châssis, les 18 profils de sollicitations normalisées et les 108 cellules de référence.
- Générateur : `V120/f1_car_potential_generator_v120.py`, qui recalcule le gain/perte moteur, châssis et voiture par tour.
- Vérification : les 108 cellules recalculées correspondent aux 108 cellules du classeur ; erreur maximale mesurée : environ `2,22e-16` s/tour.
- Équilibre saisonnier : moyenne du potentiel voiture égale à zéro pour chacune des six écuries.
- API : `GET /api/new-game/car-potential?team=Ferrari` renvoie les 18 valeurs d'une écurie ; sans filtre, elle renvoie les 108 cellules.
- Écran Nouvelle partie : affichage des gains/pertes statiques sur les 18 GP pour l'écurie sélectionnée. L'écran n'exige aucun copier/coller de JSON.

### État de préparation actualisé
- **Disponible :** roster/calendrier et potentiel statique moteur/châssis.
- **Partiel :** géométrie seule des circuits, génération de stratégie slick, entrées météo/Safety Car explicites.
- **Manquant et bloquant :** chronos de base et conversion des notes pilote en secondes ; distance/nombre de tours par GP ; charge et consommation carburant ; valeurs optimales des huit réglages et plages ingénieur.
- Le calcul V120 reste limité au moteur et au châssis. Il ne remplace pas le chrono de base et n'intègre pas les pondérations validées pilote/réglages/voiture.

### Validation technique
- GitHub Actions : **168 tests réussis**, run [50661218242](https://github.com/arnorafter/jeu-f1/actions/runs/50661218242), incluant V118, V119, V120 et les tests API.
- Render : la configuration de build inclut V120. Le dernier déploiement complet de la tête de branche est encore en cours/à confirmer ; aucune mise à jour de production n'est revendiquée avant confirmation du statut « live ».

### Progression par blocs
- **Moteur / voiture :** matrice statique voiture désormais calculée sur les 18 GP ; génération du chrono de base et intégration au facteur global encore à faire.
- **Safety Car / contrôle :** V87–V103 et lancement protégé V119 présents ; automatisation météo/événements et validation du parcours complet à poursuivre.
- **Stratégies / week-ends :** V94/V117 présents ; allocation pneus, arrêts et pluie à générer automatiquement.
- **Saison / interface :** écran Nouvelle partie, audit V118, potentiel V120 et API V119 présents ; création automatique des données complètes depuis les choix du joueur encore à faire.
- Les pourcentages par bloc ne sont pas chiffrés faute de dénominateurs pondérés approuvés.

### Prochaine étape
V121 — construire le générateur du rythme de base en respectant les poids validés voiture 10 % / réglages 45 % / pilote 45 %, puis déterminer les sources approuvées pour les optima des huit réglages, les distances/tours et le carburant. Le potentiel V120 doit être utilisé comme entrée statique de la voiture, sans le confondre avec un chrono de base. Aucun coefficient gelé ne sera modifié.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h10 | 66 % | +0 pt | V120 matrice statique 108 cellules exacte ; 168/168 tests ; CI [50661218242](https://github.com/arnorafter/jeu-f1/actions/runs/50661218242) |


## Relevé horaire — 20 décembre 2026, 19h10 (Europe/Paris)

**Progression cumulée : 66 % · Gain de l'heure : +0 pt.** Le pourcentage reste inchangé : le registre de tâches pondérées et son dénominateur de référence ne sont pas encore consolidés. Aucun delta artificiel.

**Barre segmentée :** 66 % vert #00D65A réalisé. Le reliquat de 34 % reste non ventilé entre bleu #008CFF en cours et jaune #FFE600 non commencé, faute de dénominateur vérifiable. Delta pointillé : ···· +0 pt. Difficulté orange #FF7900 : données de rythme/course encore incomplètes. Critique rose #FF35A8 : aucun incident critique identifié.

### Livraison réelle V120 — potentiel voiture visible dans Nouvelle partie
- Transcription versionnée du classeur approuvé et figé du 19/12/2026 : notes moteur/châssis et 18 profils de sollicitations.
- Générateur V120 recalculant les 108 cellules (6 écuries × 18 GP) ; comparaison à chaque cellule de référence du classeur, tolérance 1e-10 ; neutralité de la moyenne saisonnière par écurie.
- API GET /api/new-game/car-potential : 18 valeurs pour une écurie, ou 108 cellules sans filtre.
- Écran V113 : sélection d'une écurie et affichage des gains/pertes moteur, châssis et total voiture par GP, en secondes par tour.
- V120 ne remplace ni ne modifie les règles : le calcul couvre exclusivement le potentiel statique moteur/châssis, sans pilote, réglages, pneus, carburant, météo, trafic, stratégie ou fiabilité.

### Verrouillage du lancement réel
- V118 reconnaît désormais le potentiel moteur/châssis comme disponible.
- Restent manquants : chronos de base et conversion pilote/voiture, nombre de tours approuvé par GP, carburant/consommation et optima des huit réglages. Stratégie pneus et météo/Safety Car restent partielles.
- L'API POST /api/new-game/run-season vérifie V118 et répond HTTP 423 tant que le moteur n'est pas prêt. Elle ne lance donc pas de faux championnat. Le refus d'écraser une saison existante reste HTTP 409.
- La géométrie détaillée des 18 circuits n'est pas imposée comme préalable ; les profils simplifiés restent acceptés.

### Vérification et déploiement
- GitHub Actions : runs #135 à #140 réussis ; run [#140](https://github.com/arnorafter/jeu-f1/actions/runs/50661218242) terminé avec succès après les tests V120.
- Commits de la livraison : V120 générateur/données, API car-potential, affichage V113, tests de matrice et tests HTTP.
- Render : le déploiement du commit 82430857eb42333189bb00b0f8f449c14751165d est encore en file d'attente ; la nouvelle interface n'est donc pas encore confirmée en production. Le service reste sur le plan gratuit, sans disque persistant configuré.

### Données réelles disponibles et limite
- Le classeur Calibration_empirique_F1_donnees_reelles_v2.xlsx apporte des télémétries de qualification : 13 circuits en brut et 3 en indicateurs agrégés ; Hockenheim et Nürburgring n'ont pas de télémétrie continue. Les temps de référence associés sont des qualifications, pas des relais de course.
- Le suivi V67 indique que l'archive initiale couvrait 12 séances de qualifications et que la collecte des séances de course était encore en attente. Aucun ZIP de courses contrôlé n'est disponible dans les fichiers retrouvés.
- Ces données ne permettent pas de fixer les relais, l'usure, la consommation de carburant et les arrêts réels. Aucun des 18 GP n'a été lancé avec des données synthétiques présentées comme réelles.

**Chantier lancé :** affichage des 108 potentiels moteur/châssis dans l'interface, et verrouillage du lancement tant que V118 ne valide pas les entrées.

**Étape suivante :** intégrer une archive vérifiée de séances de course, puis raccorder chronos de base, distances/tours, carburant et optima de réglages sans toucher aux règles figées.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h10 | 66 % | +0 pt | V120 : 108 cellules exactes, API et UI ; CI #135–#140 réussies ; V118 bloque encore le lancement réel |


### Complément de preuves GitHub — relevé 19h10
- V120 données et générateur : [6d496fd](https://github.com/arnorafter/jeu-f1/commit/6d496fd4eeea6be799ee4342676d87f654b7f83f).
- V118 raccordement du potentiel approuvé : [4d55554](https://github.com/arnorafter/jeu-f1/commit/4d555548eb42333189bb00b0f8f449c14751165d).
- API GET du potentiel V120 : [4d292e4](https://github.com/arnorafter/jeu-f1/commit/4d292e4801b3c9ac71839ca6193578c01a41b2f2).
- Tests du générateur/API : [f690e9b](https://github.com/arnorafter/jeu-f1/commit/f690e9b530a933db35980489c20b130c168efda7) et [b046349](https://github.com/arnorafter/jeu-f1/commit/b0463493540853c80076aa6cbecf5e2ae5f1d4fa).
- Interface Nouvelle partie : [36116e8](https://github.com/arnorafter/jeu-f1/commit/36116e85d6eb3a9ed45af8f621862edba4e87a3f).
- Verrou V118 sur l'API de lancement : [27661af](https://github.com/arnorafter/jeu-f1/commit/27661af286e716b8de03c8ce13ac52e797d0386f) ; tests [882b72f](https://github.com/arnorafter/jeu-f1/commit/882b72ff00945af94734186d29fad7ca60fac04c).
- Vérification exacte des 108 cellules : [bc41e26](https://github.com/arnorafter/jeu-f1/commit/bc41e26b0e645c6520221f4cae6f7c203f44ca7e), CI [run #140](https://github.com/arnorafter/jeu-f1/actions/runs/50661218242).
- Tableau horaire : [a532943](https://github.com/arnorafter/jeu-f1/commit/a5329438d3726e8497f4d69b574a8328925aaf22).


### Tableau des quatre blocs — état courant au relevé 19h10
| Bloc | État documenté | Avancement chiffré |
|---|---|---:|
| Moteur physique et voiture | Socle moteur/voiture livré ; V120 ajoute les 108 potentiels statiques moteur/châssis. Chronos de base et carburant de course restent à raccorder. | Non établi |
| Safety Car et orchestration | V87–V103 et orchestration de saison présentes ; l'exécution est raccordée mais verrouillée tant que les entrées de course ne sont pas prêtes. | Non établi |
| Stratégies et week-ends | Règles pneus/arrêts et stratégie sèche validées ; génération automatique complète des plans et météo/pluie à poursuivre. | Non établi |
| Interface et gestion de saison | V113 affiche le roster, le calendrier, la préparation V118 et le potentiel V120 ; lancement du championnat encore verrouillé, déploiement Render à confirmer. | Non établi |

Les pourcentages individuels restent volontairement non chiffrés : aucun inventaire pondéré des tâches par bloc n'est encore défini. Les états et les livrables sont conservés sans extrapolation.


## Correction et reprise de la collecte de courses — 20 décembre 2026

**Correction importante :** l'utilisateur n'a pas à fournir de ZIP. L'audit des classeurs V66/V67/V71 confirme que l'archive déjà reçue contient 63 fichiers et 12 séances de qualifications 2024, mais aucune séance de course. Les suivis V61 à V79 indiquaient que le kit V8 de collecte des courses n'avait jamais produit son ZIP. La demande faite à l'utilisateur de transmettre ce fichier était donc une mauvaise relance de notre part.

### Reprise autonome V121
- Reconstitution du collecteur à partir du workflow documenté : API publique OpenF1, découverte des meetings 2024, sessions de type Race, puis récupération des données brutes par session.
- Endpoints prévus : drivers, laps, stints, pit, weather, race_control, intervals et position.
- Pagination, temporisation et nouvelles tentatives sur erreurs transitoires ; les absences restent vides et sont signalées, jamais imputées.
- Archive attendue : data/openf1-race-2024.zip, avec manifeste, sessions, nombres de lignes et erreurs éventuelles.
- Workflow GitHub Actions V121 créé pour exécuter la collecte, joindre une archive d'exécution et conserver l'archive dans le dépôt.
- Tests unitaires locaux CI couvrant la collecte, l'archive ZIP et le traitement des données absentes.

### État exact au moment de ce relevé
- Collecteur V121 et tests committés sur main.
- Workflow Actions [run #2](https://github.com/arnorafter/jeu-f1/actions/runs/50661814267) : **queued** ; la collecte réelle n'a pas encore démarré.
- Aucun résultat de collecte n'est donc revendiqué.
- Les courses 2024 couvrent les circuits du calendrier réel de cette saison ; elles ne créent pas artificiellement de données pour Hockenheim et Nürburgring, absents du calendrier 2024.
- Après collecte, l'archive devra être contrôlée et rapprochée des 18 GP du jeu avant toute calibration. Les règles et coefficients figés restent inchangés.

| Date | Cumul | Delta | Chantier |
|---|---:|---:|---|
| 20/12/2026 | 66 % | +0 pt | V121 collecteur autonome committé ; workflow #2 en attente de runner ; aucune donnée de course encore validée |


## Relevé horaire — 20 décembre 2026, 19h35 (Europe/Paris)

**Progression globale cumulée : 66 %** · **Delta horaire : +0 point**. La collecte réelle et l'audit de couverture sont maintenant versionnés ; ce travail sécurise les données d'entrée mais ne constitue pas encore le raccordement des mesures au moteur de course. Aucun gain global n'est comptabilisé sans lot de tâches pondéré et fonctionnalité de jeu validée.

Barre cumulée : **66 % réalisé** (#00D65A) · **34 % restant** (#008CFF chantier en cours puis #FFE600 travaux à venir). Delta nouveau prouvé : **+0 pt** (aucun pointillé de gain). Difficulté #FF7900 : l'archive 2024 ne contient pas les manches Canada, Brésil, Hockenheim et Nürburgring du calendrier de jeu ; ne pas extrapoler ces données. Critique #FF35A8 : aucun blocage humain requis.

### État des blocs
| Bloc | État prouvé | Avancement |
|---|---|---:|
| Moteur physique et voiture | V91/V92/V101/V102/V120 présents ; archive de données course disponible, raccordement des entrées réelles au moteur à faire. | Non chiffré |
| Safety Car et orchestration | V98/V102/V103 raccordent déjà les plans explicites à la boucle par tour et à l'orchestration GP ; extraction/validation des messages réels OpenF1 reste à faire. | Non chiffré |
| Stratégies et week-ends | V94/V117 valident les stratégies et plans explicitement fournis ; génération de plans de production à partir de données réelles non démontrée. | Non chiffré |
| Interface et gestion de saison | V105–V120, écran Nouvelle partie et API présents ; lancement réel toujours verrouillé par V118 tant que les entrées ne sont pas complètes. | Non chiffré |

Les pourcentages par bloc ne sont pas calculés : le dépôt ne définit pas encore un registre exhaustif pondéré de tâches et de critères d'acceptation. Le 66 % global reste le dernier cumul documenté, sans extrapolation.

### Travail réellement livré dans ce cycle
- V121 : archive OpenF1 2024 collectée et committée sur `main` : 30 sessions, 663 877 lignes, 240 fichiers endpoint, 0 erreur déclarée. [Commit archive](https://github.com/arnorafter/jeu-f1/commit/9e2fd61).
- V122 : audit de l'archive et rapport de couverture ajoutés ; premier rapport produit, puis corrections de correspondance des noms accentués et des alias stricts (notamment éviter le faux rapprochement Spa/Spanish).
- Tests V122 : 2 tests initiaux réussis ; une régression a révélé l'alias strict manquant « Australian », corrigé dans le commit [a905424](https://github.com/arnorafter/jeu-f1/commit/a9054243723716d3e12ba53dfc9df541419900be). Le run CI après cette correction doit encore être confirmé avant de déclarer V122 verte.
- Le premier rapport identifiait 14 correspondances sur 18 ; ce chiffre est antérieur à la correction des alias et ne doit pas être repris comme couverture finale.

### Prochaine action
Après confirmation du run V122 corrigé, raccorder les événements OpenF1 `race_control` aux plans Safety Car uniquement lorsque les messages et tours permettent de reconstituer sans ambiguïté les transitions déjà validées V98/V102. En parallèle, exploiter les tours, relais, pneus et arrêts pour préparer les entrées réelles de course, sans modifier les règles ni coefficients figés. Les circuits non couverts restent non renseignés plutôt que synthétisés.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h35 | 66 % | +0 pt | V121 archive 663 877 lignes ; V122 audit et corrections alias ; commit a905424 ; CI corrigée en attente de confirmation |


### Complément de validation — 20 décembre 2026, 19h37 (Europe/Paris)
- Le rapport réel versionné confirme **16/18 circuits** couverts par les meetings 2024 ; **Hockenheim et Nürburgring** restent absents, conformément au calendrier source.
- Comptage conservé : **30 sessions (24 Race + 6 Sprint), 663 877 lignes, 240 fichiers endpoint, 0 erreur collecteur**.
- Le workflow [V122 run 50664108660](https://github.com/arnorafter/jeu-f1/actions/runs/50664108660) a terminé avec succès ; le rapport JSON est committé sur `main` par [cb3cc1a](https://github.com/arnorafter/jeu-f1/commit/cb3cc1a98bc43434447d6b6118ae1153e97ed7b8).
- La publication du rapport a rencontré un rejet Git non-fast-forward lors d'une exécution concurrente avec le tableau de bord. Le workflow a été durci pour rebaser le commit de rapport sur `origin/main` avant push ; modification [2dde0c3](https://github.com/arnorafter/jeu-f1/commit/2dde0c38a65e3d3aac15ad7267e7d4d9e5e37181), validation CI en cours.

**Delta maintenu : +0 pt**. L'audit fiabilise les données d'entrée mais n'achève pas encore le raccordement des données réelles au moteur.


### Clôture de vérification — 20 décembre 2026, 19h39 (Europe/Paris)
- Le workflow V122 sur le commit `2dde0c38a65e3d3aac15ad7267e7d4d9e5e37181` est terminé **success** : tests, audit réel de l'archive, génération du rapport et publication ont tous réussi. [GitHub Actions run 50664141977](https://github.com/arnorafter/jeu-f1/actions/runs/50664141977).
- Le correctif de publication avec rebase a donc été exercé avec succès ; l'archive JSON auditée est conservée sur `main`.
- Résultat source confirmé : **16 circuits sur 18**, avec seulement Hockenheim et Nürburgring absents du calendrier OpenF1 2024. Les 18 GP de jeu ne sont pas certifiés par ces données.
- **Progression globale cumulée : 66 % · delta : +0 pt.** La livraison apporte une base de données de course vérifiée et une couverture documentée, mais aucun nouveau raccordement moteur de production n'est encore validé ; le pourcentage reste inchangé.
- **Chantier lancé :** V122 archive auditée, rapport committé, tests verts.
- **Étape suivante :** construire l'adaptateur d'import des messages Race Control et données de relais/tours vers les plans d'entrée moteur, en rejetant tout Safety Car incomplet ou ambigu et sans changer les transitions V98/V102.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h39 | 66 % | +0 pt | V122 tests + audit + commit rapport + publication validés ; Actions run 50664141977 success |


## Livraison V123 — raccordement des références de courses réelles — 20 décembre 2026, 19h58 (Europe/Paris)

**71 % — +5 points**

**Jalon fermé : données de courses réelles collectées, contrôlées, transformées et raccordées au parcours de saison.** Le gain de 5 points correspond à cette livraison autonome, vérifiée de bout en bout ; il ne signifie pas que le moteur physique ou le championnat complet sont terminés.

### Résultat réel de la collecte et de l'audit
- Archive OpenF1 2024 conservée dans `data/openf1-race-2024.zip` : 30 sessions source, dont **24 courses principales et 6 sprints**, 663 877 enregistrements bruts, 240 fichiers endpoint et 0 erreur collecteur.
- V122 distingue maintenant les vrais noms de circuits, accents et alias ; couverture confirmée : **16 des 18 GP**. Hockenheim et Nürburgring restent explicitement sans référence 2024.
- V123 exclut les six sprints et calcule les références par GP : médiane et percentiles de chronos, nombre de tours observés, pilotes, relais et composés de pneus, arrêts et champs de durée disponibles, météo et messages Safety Car. Les messages VSC sont séparés ; ils ne deviennent pas des événements de Safety Car du jeu.

### Raccordement effectif dans le jeu
- **V117** attache la référence historique à chacun des 18 plans GP.
- **V103** la conserve dans le résultat de course et de saison.
- **V104** l'exporte à côté de chaque manche dans le tableau de championnat ; les deux circuits sans source sont signalés comme tels.
- **V111** expose `GET /api/new-game/race-reference`.
- **V113** affiche les références 2024 sur l'écran Nouvelle partie.
- Le service Render `jeu-f1-manager-j9um` est déployé en état **live** sur le commit [f4d6498](https://github.com/arnorafter/jeu-f1/commit/f4d64980059e47cc27a28b5956566fec79a87cdb).

### Vérifications
- Régression complète : **176 tests réussis**, run [50666358999](https://github.com/arnorafter/jeu-f1/actions/runs/50666358999).
- Génération des références réelles : run [50666359018](https://github.com/arnorafter/jeu-f1/actions/runs/50666359018), succès.
- Audit de couverture V122 : tests et rapport JSON publiés sur `main`, 16/18 circuits.
- Test de bout en bout : génération des 18 plans, simulation de 18 manches synthétiques de validation et export JSON ; les 16 références réelles sont présentes et les deux manches allemandes portent un statut explicite d'absence.

### Limite volontaire — aucune règle figée n'a été changée
Ces mesures sont intégrées comme **références historiques et contexte ingénieur**, pas comme chronos de base injectés dans la physique. Elles ne modifient ni les coefficients, ni la distance de course, le carburant, l'usure des pneus, la perte voie des stands, la météo, la probabilité de Safety Car, les notes pilotes/voitures ou les réglages optimaux. Les données 2024 ne sont pas assimilées directement à l'époque historique du jeu.

### État des quatre blocs
| Bloc | État prouvé après V123 | Avancement |
|---|---|---:|
| Moteur physique et voiture | V120 potentiel statique conservé ; V123 fournit maintenant les références de tours et relais à chaque plan, sans injection physique automatique. | Non chiffré |
| Safety Car et orchestration | Messages réels comptés et séparés des messages VSC ; aucune probabilité ni transition de jeu déduite automatiquement. | Non chiffré |
| Stratégies et week-ends | Composés, longueurs de relais, arrêts et météo réels disponibles comme contexte par GP ; génération automatique de stratégie de production à poursuivre. | Non chiffré |
| Interface et gestion de saison | API V111 et écran V113 raccordés ; déploiement Render live ; exécution d'une vraie saison toujours soumise au verrou V118. | Non chiffré |

**Prochaine livraison :** exploiter ces références pour produire une calibration comparative par circuit (chronos, relais, pneus, arrêts et météo), avec séparation explicite entre faits mesurés et paramètres de jeu. Aucun coefficient ou réglage figé ne sera modifié sans validation.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 19h58 | 71 % | +5 pts | V123 raccordement OpenF1 V117→V103→V104→V111→V113 ; 176 tests verts ; Render live ; 16/18 GP couverts |


### Complément de validation — 20 décembre 2026, 20h01 (Europe/Paris)

- La régression élargie inclut désormais aussi les tests du collecteur V121 : **179 tests réussis** sur le commit [9ec87ab](https://github.com/arnorafter/jeu-f1/commit/9ec87ab9721a98e27836a93a4b9a6069323e07a1), [Actions run 50666712243](https://github.com/arnorafter/jeu-f1/actions/runs/50666712243).
- La version de l'application qui contient l'API et l'écran de références historiques est **live sur Render** depuis le commit [9beacd9](https://github.com/arnorafter/jeu-f1/commit/9beacd9fb322151df58d16a9d362a794f8dd3beb). Le redéploiement suivant ne concerne que l'ajout de la compilation V121/V122/V123 au build.
- Correction de précision sur la source : OpenF1 classe les sprints sous `session_type=Race`. V121 conserve donc les deux types de sessions brutes ; V123 filtre explicitement `session_name == "Race"` et ne calcule les références GP que sur les 24 courses principales. Le workflow de rafraîchissement du manifeste et de l'archive [run 50666629352](https://github.com/arnorafter/jeu-f1/actions/runs/50666629352) est encore en cours.
- **Cumul maintenu : 71 % · delta additionnel : +0 pt.** La livraison V123 reste le jalon de +5 points ; la correction du manifeste et l'élargissement de la suite de tests sont des renforcements de fiabilité, pas un nouveau jalon fonctionnel.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h01 | 71 % | +0 pt | 179 tests verts ; Render live ; rafraîchissement du manifeste OpenF1 en cours |


## Relevé horaire — 20 décembre 2026, 20h25 (Europe/Paris)

**Progression globale cumulée : 71 % · delta de cette heure : +0 point.** Le jalon V123 reste le dernier gain de progression globale (+5 points). V124 est une livraison technique ciblée : extraction vérifiable des fenêtres Safety Car historiques ; aucun pourcentage supplémentaire n'est attribué avant raccordement effectif à l'orchestration GP.

### Barre segmentée — cumul
- Réalisé : **71 %** — vert `#00D65A`.
- En cours / prochaine étape : **20 %** — bleu `#008CFF`.
- Pas commencé : **9 %** — jaune `#FFE600`.
- Delta nouveau prouvé : **+0 pt** (aucun segment pointillé).
- Difficulté : orange `#FF7900` — rapprochement des archives historiques complémentaires.
- Critique : rose `#FF35A8` — aucun blocage humain requis à cette étape.

### État des quatre blocs
| Bloc | État prouvé par les livrables | Avancement |
|---|---|---:|
| Moteur physique et voiture | V91/V101 exécutent la physique ; V124 ne modifie aucun paramètre physique. Raccordement de données de tours/relais réels à l'entrée moteur reste à réaliser. | Non chiffré |
| Safety Car et orchestration | V124 extrait 7 fenêtres SC explicites sur 5 GP de la source 2024, exclut les messages VSC et fournit une conversion V99. Le plan automatique V98/V102 et son exécution orchestrée restent à raccorder. | Non chiffré |
| Stratégies et week-ends | V123 fournit des références de relais, pneus, arrêts et météo ; génération de stratégie de production à poursuivre. | Non chiffré |
| Interface et gestion de saison | V103/V104/V111/V113 conservent et affichent les références historiques ; aucun changement UI dans V124. | Non chiffré |

Les quatre pourcentages par bloc restent non chiffrés : aucun registre exhaustif pondéré de tâches et critères d'acceptation n'est disponible. Le 71 % global est conservé sans extrapolation.

### Correction de l'inventaire des archives
Le bilan précédent « 16/18 disponibles » décrivait uniquement le rapprochement des meetings 2024 avec le calendrier de jeu ; il ne décrit pas l'ensemble des archives historiques. Le propriétaire du projet précise que l'inventaire global comprend **16 références 2024, 2 références de saisons antérieures et 2 références Monaco**. V124 traite actuellement l'archive 2024 seulement ; les sources antérieures et Monaco doivent être identifiées et fusionnées dans le manifeste avant toute affirmation de couverture historique totale. Les circuits ne sont donc pas déclarés manquants sur la seule base du fichier 2024.

### Livraison V124 — extraction des fenêtres Safety Car réelles
- Nouveau module `V124/f1_safety_car_reference_v124.py` : lit `race_control.json` et `laps.json`, dérive la distance depuis les tours observés, apparie les messages physiques explicites DEPLOYED / IN THIS LAP.
- Les messages VSC sont exclus ; les séquences incomplètes ou ambiguës ne deviennent pas des intervalles.
- Les intervalles produits sont convertibles en `SafetyCarIntervalV99` ; aucune probabilité, stratégie, décision de retardataires ou règle sportive n'est inférée.
- Rapport généré et committé : `data/openf1-safety-car-reference-v124.json` — 16 sessions 2024 analysées, **7 fenêtres explicites réparties sur 5 GP**.
- Tests V124 et génération du rapport validés par GitHub Actions : [run 50669472487](https://github.com/arnorafter/jeu-f1/actions/runs/50669472487).
- Documentation : `V124/README_V124.md`.

### Commits V124
- Module : `15bcf93`.
- Tests : `f995dee`, puis fixture complétée pour dériver le nombre de tours : `e558d16`.
- Workflow : `4f333f1`.
- Distance calculée à partir des tours observés : `af4b840`.
- Documentation : `ad27b95`.
- Rapport généré automatiquement : `data/openf1-safety-car-reference-v124.json` est présent sur `main`.

### Chantier lancé et prochaine étape
**Chantier lancé :** transformer les intervalles historiques V124 en plans de course V98/V102 pour chaque GP, avec validation des séquences et conservation des décisions de jeu déjà approuvées.  
**Étape suivante :** intégrer l'adaptateur à la construction des plans GP V103, puis tester une course complète de bout en bout avec Safety Car active, sans VSC et sans modifier les règles figées.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h25 | 71 % | +0 pt | V124 : 7 fenêtres SC factuelles sur 5 GP ; tests + génération Actions run 50669472487 success ; sources antérieures/Monaco à fusionner |


## Relevé horaire — 20 décembre 2026, 20h35 (Europe/Paris)

**Progression globale cumulée : 71 % · delta horaire : +0 point.** V125 a désormais un pont de code vers V98/V102 et une fonction de raccordement direct à un plan GP V103. Le gain global reste à +0 tant que la CI du pont après correction de ses dépendances n'a pas terminé avec succès.

### Barre segmentée — cumul
- Réalisé : **71 %** — vert #00D65A.
- En cours / prochaine étape : **20 %** — bleu #008CFF.
- Pas commencé : **9 %** — jaune #FFE600.
- Delta nouveau prouvé : **+0 pt** (aucun segment pointillé).
- Difficulté : orange #FF7900 — exécution CI du nouveau pont et intégration des archives historiques complémentaires.
- Critique : rose #FF35A8 — aucun blocage humain requis identifié.

### État des quatre blocs
| Bloc | État prouvé | Avancement |
|---|---|---:|
| Moteur physique et voiture | V91/V101 exécutent la physique ; V125 transmet la plage de tours Safety Car à V102 sans changer les coefficients. L'intégration des références de chrono/relais dans le calcul physique reste distincte et non réalisée. | Non chiffré |
| Safety Car et orchestration | V124 extrait des fenêtres explicites ; V125 construit un plan V98 et fournit attach_historical_safety_car_to_gp_v125 pour un plan V103. Exécution de bout en bout écrite en tests, CI post-correction encore à confirmer. | Non chiffré |
| Stratégies et week-ends | V123 fournit les références de pneus/relais/arrêts ; génération automatique de stratégie de production à poursuivre. | Non chiffré |
| Interface et gestion de saison | V103/V104/V111/V113 conservent et affichent les références historiques ; aucun changement d'interface dans ce cycle. | Non chiffré |

Les quatre pourcentages par bloc restent non chiffrés : aucun registre exhaustif pondéré de tâches et critères d'acceptation n'est disponible. Le 71 % global reste le dernier cumul documenté.

### Livraison V125 — pont historique vers le moteur et l'orchestration GP
- V125/f1_safety_car_plan_bridge_v125.py convertit une fenêtre V124 sélectionnée en calendrier V99 et plan V98.
- attach_historical_safety_car_to_gp_v125 retourne une copie du GrandPrixPlanV103 avec le plan Safety Car et le calendrier physique correspondants ; le plan peut alors passer par V102, V103 et la classification/championnat.
- Le tour de mise en file (queue_lap) et la décision release_lapped_cars sont des entrées obligatoires explicites. Aucune valeur n'est déduite automatiquement des messages historiques.
- Les fenêtres incompatibles avec les transitions déjà validées V98 (fenêtre trop courte ou rentrée au dernier tour sans place pour le redémarrage) sont rejetées.
- Tests ajoutés : calendrier exact, immutabilité de la configuration source, exécution V102 sur 18 voitures, transitions DEPLOY/QUEUE/CALL-IN/RESTART, rejet des fenêtres non représentables, puis raccordement V103 et contrôle de la classification/championnat.
- Le dossier V125 contient aussi un adaptateur de candidats historiques vers payload V117 qui exige également le tour de file et la décision de libération explicitement.

### CI — état honnête
- GitHub Actions V125 run 50670523367 : échec initial.
- Run 50670549249 : échec reproduit ; le journal identifie un défaut de workflow, ModuleNotFoundError: f1_race_field_v50, car l'étape de restauration n'extrayait que deux dépendances alors que V91 dépend du paquet runtime historique.
- Correctif du workflow committé : restauration des dépendances runtime historiques complètes, ajout des chemins V92/V94/V95/V96/V103 au PYTHONPATH, et surveillance des répertoires dépendants dans le filtre de déclenchement.
- Dernière tête de main vérifiée : 55fac7eb997c8e442cf4c086446a2f8098cceaa2.
- Aucun run V125 post-correctif n'est encore retourné par la consultation GitHub au moment de ce relevé. La CI n'est donc pas déclarée verte ; la correction est sauvegardée, mais la vérification finale reste en attente.

### Inventaire des archives — correction conservée
L'archive 2024 traitée par V121/V124 fournit 16 sessions GP 2024 correspondantes. Cela ne doit pas être confondu avec l'inventaire historique complet précisé par le propriétaire : **16 références 2024 + 2 références de saisons antérieures + 2 références Monaco**. Les archives antérieures et Monaco ne sont pas encore fusionnées dans l'import V124.

### Commits V125
- Module pont V98/V102 : 43f97e5.
- Tests V102 18 voitures : 5f7a587.
- Documentation initiale : 326b247.
- Workflow CI : 6495dda.
- Raccordement direct au plan GP V103 : a21b32e.
- Test d'orchestration V103 : d0b1625.
- Dépendances CI V103 : 8db7bdf.
- Documentation V103 : c06e655.
- Queue lap rendu explicite : 78b89d7.
- Tests alignés sur une décision explicite : e7c2ebc.
- Documentation ajustée : a5ac49c.
- Dépendances runtime CI complètes : a797f14.
- Filtres CI des dépendances : 55fac7e.

### Chantier lancé et prochaine étape
**Chantier lancé :** pont V124 → V99 → V98/V102 → V103, avec sélection explicite de l'incident, tour de file et décision de libération.
**Étape suivante :** confirmer une exécution CI verte après le correctif des dépendances ; ensuite, construire l'adaptateur de chargement des candidats V124 et le raccordement des 7 fenêtres réelles aux 5 GP concernés, sans choisir arbitrairement queue_lap ou release_lapped_cars.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h35 | 71 % | +0 pt | V125 pont V124→V99/V98/V102 et attache V103 committés ; CI initiale en échec sur dépendance runtime, correctif workflow committé, relance post-correctif à confirmer |


## Correction de conception et V125 — 20 décembre 2026

**Règle verrouillée par le propriétaire du jeu : les Safety Cars observées dans les archives historiques ne sont que des références de test et de validation. Elles ne doivent jamais être rejouées aux mêmes tours dans le jeu.** Les événements de jeu devront être générés dynamiquement à partir de la simulation et de règles de déclenchement propres au jeu.

### Correction appliquée
L'audit du code V125 initial a révélé qu'il pouvait transformer un incident historique V124 en plan V98/V102 exécutable et l'attacher directement à un GP V103. Cette possibilité contredisait la règle ci-dessus. Elle a été supprimée.

- V125 historique : les observations V124 sont désormais des échantillons immuables en lecture seule, sans méthode de conversion vers V98/V102/V103.
- V125 QA : le pont moteur génère maintenant des scénarios Safety Car synthétiques, reproductibles par seed et variables d'un seed à l'autre, uniquement pour tester la boucle V102.
- L'échantillonnage uniforme est un générateur de fixtures de test ; ce n'est ni une probabilité de jeu, ni une calibration, ni un réglage de production.
- Aucun plan V125 de test n'est attaché au constructeur de saison V103. Le générateur QA ne doit pas être appelé par la partie jouable.
- V102 reste limité aux effets déjà implémentés : état Safety Car et drapeau transmis à la physique. Compression du peloton, vitesse de la Safety Car, géométrie de dépassement et ordre de relance restent à développer.

### Ce qui reste à concevoir pour la vraie mécanique de jeu
Un moteur d'incidents autonome devra décider pendant la course si un incident déclenche une Safety Car, selon les états de course et des seuils/règles propres au jeu à valider. Les historiques pourront comparer des distributions agrégées (fréquences, durées, diversité par circuit) mais jamais imposer un tour ou un incident à une partie. Aucune nouvelle probabilité ni règle sportive n'est figée dans cette livraison.

### Fichiers V125 corrigés
- `V125/f1_safety_car_plan_adapter_v125.py` : échantillons historiques en lecture seule.
- `V125/f1_safety_car_plan_bridge_v125.py` : scénarios synthétiques QA seedés, exécutables via V102.
- `V125/test_f1_safety_car_plan_adapter_v125.py` et `V125/test_f1_safety_car_plan_bridge_v125.py` : tests de séparation historique/jeu et exécution 18 voitures.
- `V125/README_V125.md` : frontière historique / test / production explicitée.

### État d'avancement
**Cumul global conservé : 71 % · delta : +0 point.** La correction empêche une régression de conception et fournit un banc d'essai synthétique ; le véritable générateur d'incidents de production reste à concevoir et valider.

| Date | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 | 71 % | +0 pt | V125 corrigé : historiques read-only ; scénarios QA synthétiques seedés ; aucune réinjection des tours historiques dans les GP |


## Relevé horaire — 20 décembre 2026, 20h40 (Europe/Paris)

**Progression globale cumulée : 71 % · delta horaire : +0 point.** La conception a été corrigée : les événements historiques V124 restent des références QA en lecture seule et ne sont jamais rejoués dans une partie. V125 génère uniquement des scénarios synthétiques seedés pour tester la boucle V102 ; ce générateur n'est pas branché à la production.

### Barre segmentée — cumul
- Réalisé : **71 %** — vert #00D65A.
- En cours / prochaine étape : **20 %** — bleu #008CFF.
- Pas commencé : **9 %** — jaune #FFE600.
- Delta nouveau prouvé : **+0 pt** (aucun segment pointillé).
- Difficulté : orange #FF7900 — validation CI du générateur QA et conception du vrai moteur d'incidents.
- Critique : rose #FF35A8 — aucun blocage humain requis identifié.

### État des quatre blocs
| Bloc | État prouvé | Avancement |
|---|---|---:|
| Moteur physique et voiture | V91/V101 exécutent la physique ; V102 transmet le drapeau Safety Car pour les tours fournis. Le générateur d'incidents dynamique de production n'existe pas encore. | Non chiffré |
| Safety Car et orchestration | V124 fournit des observations historiques read-only ; V125 produit des scénarios synthétiques QA seedés. La décision dynamique de déclenchement en course, la compression du peloton et la relance physique restent à concevoir. | Non chiffré |
| Stratégies et week-ends | V123 fournit des références de relais, pneus, arrêts et météo ; génération automatique de stratégie de production à poursuivre. | Non chiffré |
| Interface et gestion de saison | V103/V104/V111/V113 conservent et affichent les références historiques ; aucun changement d'interface dans ce cycle. | Non chiffré |

Les quatre pourcentages par bloc restent non chiffrés : aucun registre exhaustif pondéré de tâches et critères d'acceptation n'est disponible. Le 71 % global est conservé sans extrapolation.

### V125 — QA Safety Car synthétique
- La séparation est maintenue : les tours/identifiants historiques V124 ne sont pas transformés en plans de course jouables.
- Le pont V125 construit un scénario QA déterministe par seed et exécute V102 sur une grille de 18 voitures ; les scénarios changent selon le seed.
- Les règles V98 imposent un tour de file distinct du tour de rentrée. La CI a révélé que certains tirages de durée trop courts produisaient un plan invalide.
- Correctif committé : durée minimale de scénario QA portée à trois tours pour respecter strictement l'ordre DEPLOY < QUEUE < CALL-IN < RESTART. Ce choix ne change aucune règle de jeu : il ne concerne que les fixtures de test.
- Les 4 tests V124 ont passé dans le run [50670796488](https://github.com/arnorafter/jeu-f1/actions/runs/50670796488). Les tests V125 de ce run ont échoué sur les durées synthétiques trop courtes ; correctif de génération committé dans le commit f5633cb226e01597711b71cc9d44ff6238245f5c.
- Aucun run V125 post-correctif n'est confirmé vert à l'heure de ce relevé. Ne pas annoncer la CI V125 comme réussie.

### Prochaine étape de fond
Concevoir un moteur d'incidents de production qui décide pendant la simulation si une Safety Car est déclenchée à partir des états et événements réels du jeu. Les règles de déclenchement, les éventuelles probabilités et les conséquences de course devront être définies et validées séparément avant activation ; les données historiques ne serviront qu'à comparer des agrégats, jamais à imposer des tours d'événements. V102 reste un adaptateur à entrées explicites tant que cette conception n'est pas validée.

### Chantier lancé et prochaine action
**Chantier lancé :** banc d'essai V125 synthétique et reproductible, séparé des observations historiques.
**Étape suivante :** confirmer la CI V125 après le correctif de durée minimale ; ensuite, documenter les entrées de simulation disponibles pour le futur moteur d'incidents, sans ajouter de probabilité ni de règle sportive non approuvée.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h40 | 71 % | +0 pt | V124 tests verts (4) ; V125 QA synthétique corrigé pour respecter V98 ; CI V125 post-correctif encore à confirmer ; historique exclu du rejeu en partie |


## Vérification finale V125 — 20 décembre 2026, 20h40 (Europe/Paris)

**Cumul global conservé : 71 % · delta : +0 point.** La suite de validation V124/V125 est maintenant entièrement verte. Ce résultat valide le banc de test Safety Car, pas encore le générateur d'incidents de production.

### Résultats CI confirmés
- V124 : **4 tests réussis** — extraction des fenêtres explicites, exclusion VSC, rejet des événements non appariés et filtrage des courses principales.
- V125 : **6 tests réussis** — reproductibilité par seed, variation entre seeds, exécution V102 sur 18 voitures pendant 20 tours (360 lignes de journal physique), rejet des courses trop courtes et vérification de l'absence de mutation de la configuration source.
- Workflow GitHub Actions : [run 50670829727](https://github.com/arnorafter/jeu-f1/actions/runs/50670829727), conclusion **success**, commit testé `77c2b9291bc178a41fae386abc37feb1df180571`.

### Rectification définitive du périmètre V125
Les paragraphes antérieurs du relevé 20h35 décrivant un pont qui rejouait une fenêtre historique dans V98/V102/V103 sont **supersédés** par la correction de conception ajoutée ensuite. Le code de conversion historique vers une entrée de championnat a été retiré. Le JSON V124 reste un jeu de références historiques en lecture seule ; V125 ne convertit aucun tour historique en événement de partie.

Le seul pont V125 conservé génère des scénarios synthétiques QA, avec graine reproductible, non calibrés sur les fréquences 2024 et non appelés par le constructeur de saison. Le fichier README V125 a été corrigé pour refléter cette frontière.

### État et suite
- Aucune règle sportive, aucun coefficient et aucune probabilité de Safety Car de production n'ont été ajoutés ou modifiés.
- Aucun déploiement Render n'est nécessaire : cette livraison ne modifie pas l'application de production.
- Le vrai chantier restant est le moteur d'incidents de jeu, qui devra décider pendant la course à partir de l'état simulé et de règles spécifiques au jeu à définir/valider. Les données historiques serviront uniquement à des contrôles agrégés de plausibilité.
- Les 4 blocs restent non chiffrés faute de registre pondéré exhaustif ; le cumul global reste **71 %**, sans gain artificiel.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h40 | 71 % | +0 pt | V124 4/4 + V125 6/6 tests ; V102 exercé sur 18 voitures × 20 tours ; Actions run 50670829727 success ; historique read-only / QA synthétique uniquement |



## Continuité inter-discussions

Le référentiel commun de reprise pour toutes les conversations F1 est [SUIVI/CONTINUITE_INTER_DISCUSSIONS.md](CONTINUITE_INTER_DISCUSSIONS.md). Toute discussion doit relire ce fichier et vérifier l'état réel de `main` avant de poursuivre.


## Livraison V126 — vérification CI confirmée — 20 décembre 2026, 20h44 (Europe/Paris)

**Cumul global conservé : 71 % · delta : +0 point.** La livraison ajoute un contrat de décision Safety Car branché à la boucle physique V101, ainsi qu'un inventaire historique complémentaire strictement en lecture seule. La CI V126 est verte : **12 tests réussis** dans [GitHub Actions run 50671325187](https://github.com/arnorafter/jeu-f1/actions/runs/50671325187), conclusion success. Le journal du job confirme le checkout du commit [fbcb9f7](https://github.com/arnorafter/jeu-f1/commit/fbcb9f73e3a028bfab348666f8bcc72db49d186c).

### Contrat incidents / Safety Car
- La source d'incidents est appelée à chaque frontière de tour avec le classement du tour précédent.
- La politique reçoit les incidents du tour, l'état Safety Car précédent et le classement, puis retourne une décision explicite.
- La décision est transmise à V101 et vérifiable dans les 18 journaux physiques par tour.
- Dépendances obligatoires ; aucun générateur, taux, seuil, durée ou politique de production par défaut n'est activé.
- Les archives V124 et les scénarios QA V125 ne sont pas utilisés par ce contrat.

### Inventaire historique complémentaire — sous-périmètre distinct
- Hockenheim 2019 : 20 lignes de qualifications.
- Nürburgring 2020 : 20 lignes de qualifications.
- Monaco 2024 : deux vues d'un même fonds source, pas deux sources indépendantes ; 36 lignes pilotes dans la référence A et tableaux complémentaires dans la référence B.
- Monaco reste hors du calendrier approuvé de 18 GP.
- Les sources historiques ne contiennent pas de télémétrie continue ni de secteurs ; une valeur de temps manquante est conservée comme nulle.
- Garde-fous testés : aucune calibration physique, aucun changement de règle ni de coefficient n'est autorisé à partir de ces données.

### Tests V126
- 5 tests du contrat d'injection et de décision incidents / Safety Car.
- 7 tests de l'inventaire historique complémentaire.
- Total : **12/12 réussis**.

### Suite
Construire séparément le générateur réel d'incidents et la politique de décision de production. Les critères de déclenchement et les conséquences de course devront être validés avant activation. Le cumul reste à 71 % tant qu'un incrément fonctionnel supplémentaire n'est pas livré et validé.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h44 | 71 % | +0 pt | V126 : contrat d'injection validé, inventaire historique protégé ; 12/12 tests, Actions run 50671325187 success |


## Vérification V126 — extension de la couverture historique — 20 décembre 2026, 20h45 (Europe/Paris)

La régression V126 a été relancée après l'ajout du test qui protège les valeurs de temps de qualification manquantes. **13/13 tests réussis** dans [GitHub Actions run 50671458219](https://github.com/arnorafter/jeu-f1/actions/runs/50671458219), conclusion success ; checkout exact : [6abd9fac](https://github.com/arnorafter/jeu-f1/commit/6abd9fac71c1d8b5df86a3054b1e233fbd84025c).

Détail :
- 5 tests du contrat incidents / décision Safety Car.
- 8 tests de l'inventaire historique complémentaire, dont la conservation des temps manquants à null.
- Les sources Hockenheim 2019 et Nürburgring 2020 restent limitées aux qualifications ; Monaco 2024 reste hors calendrier et ses deux vues ne sont pas comptées comme deux sources indépendantes.
- Aucune calibration de physique, règle ou coefficient n'est autorisée à partir de ces archives.

**Avancement global : 71 % · delta : +0 point.** La couverture CI est améliorée, mais aucun nouveau mécanisme de production n'est encore activé.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h45 | 71 % | +0 pt | V126 13/13 tests, run 50671458219 success, commit testé 6abd9fac |


## Vérification d'intégration Render — 20 décembre 2026, 20h47 (Europe/Paris)

Le build Render du commit [525c017](https://github.com/arnorafter/jeu-f1/commit/525c0179c2307f095bab193f71f8a13dad6317e4) a terminé avec succès et le déploiement est passé à l'état **live**. Le blueprint exécute désormais `compileall` sur V126 en plus des modules déjà compilés ; cela confirme que les modules incidents et inventaire historique sont syntaxiquement intégrables dans le build du service.

- Service : [jeu-f1-manager](https://jeu-f1-manager-j9um.onrender.com).
- Commit compilé et déployé : `525c017`.
- Build : succeeded ; déploiement : live.
- Le commit documentaire ultérieur `fb1aeaf` a déclenché un nouveau déploiement automatique, encore en cours lors de ce contrôle.

**Avancement global : 71 % · delta : +0 point.** La validation du contrat V126 et son intégration au build Render sont prouvées ; le générateur réel d'incidents et sa politique de production restent à concevoir et valider.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h47 | 71 % | +0 pt | V126 13/13 tests success ; Render build/deploy 525c017 succeeded/live ; déploiement documentaire suivant en cours |


## Mise à jour interface et régression globale — 20 décembre 2026, 20h49 (Europe/Paris)

Une autre livraison effectuée sur `main` a amélioré l'affichage des références historiques complémentaires dans l'écran Nouvelle partie :
- L'API V111 expose les données validées par l'inventaire V126 en lecture seule.
- L'écran affiche **40 résultats de qualification**, **39 temps mesurés** et **1 temps manquant** conservé sans reconstruction.
- Les lignes Hockenheim 2019 et Nürburgring 2020 distinguent les chronos mesurés du nombre total de résultats de qualification.
- Monaco reste explicitement présenté comme deux vues d'une même source et hors du calendrier approuvé.

Preuves :
- Commit UI : [91f6a293](https://github.com/arnorafter/jeu-f1/commit/91f6a293c6e683084c95e77b62c57e399e65f778).
- Régression GitHub Actions V86 : [run 50671668584](https://github.com/arnorafter/jeu-f1/actions/runs/50671668584), conclusion success.
- Render : déploiement du commit 91f6a293 terminé et passé à l'état **live**.
- Le build Render utilise maintenant `compileall` sur V126 ; le build du commit 525c017 a réussi. Le déploiement du commit documentaire 925b6c est encore en cours lors de ce relevé.

**Avancement global : 71 % · delta : +0 point.** Cette amélioration d'affichage et la régression verte renforcent la traçabilité des références, sans modifier les règles du jeu ni ajouter un moteur d'incidents de production.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h49 | 71 % | +0 pt | UI références historiques 40/39/1 ; V86 regression success ; Render commit 91f6 live |


## Relevé horaire — 20 décembre 2026, 20h52 (Europe/Paris)

**Avancement global cumulé : 71 % · delta de cette heure : +0 point.** Le raccordement V127 progresse techniquement, mais aucun gain global n'est comptabilisé tant que le générateur et les critères de décision Safety Car de production ne sont pas définis et validés. Les tests de contrat ne constituent pas une règle de jeu.

**Barre segmentée :** 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩░░░░░░░
- Vert #00D65A : 71 % réalisés.
- Bleu #008CFF : intégration V127 / contexte physique complet en cours.
- Jaune #FFE600 : générateur et politique de production, intégration finale de la saison et autres fonctions restantes.
- Orange #FF7900 : critères sportifs de déclenchement encore à concevoir et valider ; aucune action utilisateur requise à ce stade.
- Rose #FF35A8 : aucun blocage critique humain identifié.
- Delta pointillé : **+0 pt** (aucun gain global nouveau acquis).

### Chantier réellement livré
V127 enrichit le point de décision de chaque tour avec les sorties réelles du tour précédent : classement, journal physique des 18 voitures et événements de stands, ainsi que l'état Safety Car précédent. V127 garde obligatoires la source d'incidents et la politique Safety Car fournies par l'appelant. Le pont V127 de saison relie la préparation voiture V92, la validation pneus V94, la décision V126, le classement V95 et le championnat V96, sans modifier les règles ni les coefficients validés.

### Commits et tests
- V127 saison + contexte physique : [run 50672085483](https://github.com/arnorafter/jeu-f1/actions/runs/50672085483), **26 tests réussis**, conclusion success, commit testé  a52551596fd00b8b9bf314f44dde974653949ce1.
- Le premier workflow V127 contexte complet a révélé un PYTHONPATH incomplet pour les dépendances V92/V93/V94/V95/V96. La correction est committée dans [347812c](https://github.com/arnorafter/jeu-f1/commit/347812c3f5c1319264768224591945fcfed79772) ; la nouvelle exécution reste à confirmer.
- Le workflow V127 saison inclut maintenant le test de contexte physique. Les corrections successives de test et le dernier état de main sont à vérifier dans les runs déclenchés après ce relevé.
- Le build Render compile désormais V127 en plus des versions précédentes ; le statut de déploiement du dernier commit reste à confirmer.

### État par bloc
Les ratios par bloc restent **non calculés** : aucun registre exhaustif pondéré de tâches et critères d'acceptation n'est encore validé pour produire ces pourcentages sans estimation arbitraire. Les quatre chantiers suivis restent : moteur / voiture ; Safety Car / contrôle ; stratégies / week-ends ; saison / interface.

**Prochaine action :** terminer la validation CI du contexte V127 sur la tête courante de main, puis concevoir le générateur d'incidents et la politique de production séparément, sans activer de règle non validée.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h52 | 71 % | +0 pt | V127 contexte physique + pont saison ; run 50672085483, 26/26 tests success ; workflow contexte complet corrigé, validation courante à confirmer |


## Relevé horaire complémentaire — 20 décembre 2026, 20h53 (Europe/Paris)

**Cumul global : 71 % · delta horaire : +0 point.** La fonctionnalité V127 est maintenant raccordée à la chaîne de saison et à la politique d'incident qui reçoit le contexte physique réel du tour précédent. Le gain global reste nul : V127 fournit le contexte et les interfaces d'intégration, mais aucun générateur d'incidents ni critère de déclenchement de production n'est encore approuvé.

**Barre segmentée :** 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩░░░░░░░
- Vert #00D65A : 71 % réalisés.
- Bleu #008CFF : intégration V127 et vérification de bout en bout.
- Jaune #FFE600 : générateur et politique de production, interface de gestion complète et progression saisonnière interactive.
- Orange #FF7900 : choix des critères sportifs encore à concevoir et valider ; aucune action utilisateur requise à ce stade.
- Rose #FF35A8 : aucun blocage critique humain identifié.
- Delta pointillé : **+0 pt**.

### Livraison vérifiée
- V127 expose à chaque frontière de tour le classement, le journal physique des 18 voitures, les arrêts au stand du tour précédent et l'état Safety Car précédent.
- Le pont de saison V127 enchaîne V92, V94, V127, V95 et V96. Les barèmes, pondérations et paramètres validés restent inchangés.
- La source d'incidents et la politique Safety Car restent obligatoires ; aucun comportement de production par défaut n'est activé.
- GitHub Actions [run 50672254362](https://github.com/arnorafter/jeu-f1/actions/runs/50672254362) : **26 tests réussis**, en 0,17 s, sur le commit testé fee6afb49311128afa9828c843422a82ce6613cb.
- Les précédentes erreurs CI de V127 provenaient d'une référence à un module transitoire supprimé et d'un contrat de test resté sur l'ancienne signature. Le pont et ses tests utilisent maintenant l'adaptateur physique canonique.

### État par bloc
Les ratios par bloc restent non calculés faute de registre exhaustif pondéré de tâches et de critères d'acceptation. Les quatre blocs suivis restent moteur / voiture, Safety Car / contrôle, stratégies / week-ends et saison / interface.

**Prochaine action :** poursuivre le raccordement des incidents et de la Safety Car dans les plans GP réels, puis traiter le générateur et la politique de production séparément avec validation explicite des règles.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h53 | 71 % | +0 pt | V127 saison + contexte physique ; 26/26 tests, run 50672254362 success |


## Confirmation CI et Render — 20 décembre 2026, 20h54 (Europe/Paris)

- Régression V86 : [run 50672254405](https://github.com/arnorafter/jeu-f1/actions/runs/50672254405), **success**, sur le commit testé fee6afb49311128afa9828c843422a82ce6613cb.
- Suite V127 : [run 50672254362](https://github.com/arnorafter/jeu-f1/actions/runs/50672254362), **26/26 tests réussis**.
- Render : le service jeu-f1-manager a déployé le commit [d58a78f](https://github.com/arnorafter/jeu-f1/commit/d58a78feff1f67cb667c66d319fd01d25002eb87) et le déploiement est **live**.
- Les mises à jour documentaires du tableau de bord et de continuité ont déclenché le déploiement suivant ; il était en file d'attente au dernier contrôle.

**Cumul global : 71 % · delta : +0 point.** La validation de la plomberie V127 est acquise, mais le générateur et les critères de décision Safety Car de production restent à concevoir et valider. Aucun pourcentage n'est ajouté artificiellement.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h54 | 71 % | +0 pt | V127 26/26 + V86 success ; Render d58a78f live |


## Complément QA du calendrier complet — 20 décembre 2026, 20h55 (Europe/Paris)

Un test additionnel exécute maintenant le pipeline V127 sur les **18 manches du calendrier V92** avec des profils synthétiques de QA. Il vérifie 18 classements, les 18 pilotes, les 6 équipes et la cohérence des totaux de points. Il ne certifie pas les géométries réelles et n'active aucun scénario synthétique en production.

La première exécution a correctement détecté un écart de libellés entre le test et les noms canoniques du calendrier V92 (« Great Britain » au lieu de « Silverstone »). Le test utilise maintenant directement GP_NAMES, sans modifier le calendrier ni aucune règle.

- Commit correctif : [6ff5b92](https://github.com/arnorafter/jeu-f1/commit/6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413).
- V127 : run 50672438426 en attente.
- Régression V86 : run 50672438443 en attente.
- Le dernier cycle V127 déjà validé reste 26/26 tests réussis, run 50672254362.

**Cumul : 71 % · delta : +0 point.** La validation du test 18 GP est en cours ; aucun gain global n'est compté avant la réussite de la nouvelle CI.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h55 | 71 % | +0 pt | QA V127 18 GP ; alias calendrier corrigé dans 6ff5b92 ; CI en attente |


## Confirmation du test V127 sur 18 manches — 20 décembre 2026, 20h56 (Europe/Paris)

Le correctif du nom de calendrier a été validé : [GitHub Actions run 50672438426](https://github.com/arnorafter/jeu-f1/actions/runs/50672438426), conclusion **success**, **27 tests réussis en 0,40 s**, sur le commit [6ff5b92](https://github.com/arnorafter/jeu-f1/commit/6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413). Le test exécute les 18 manches du calendrier V92 dans la chaîne V127 avec des profils synthétiques réservés à la QA. Il vérifie les classements, les 18 pilotes, les 6 équipes et l'égalité des totaux de points. Cela valide le raccordement logiciel, pas les données géométriques réelles.

La régression générale V86 du même commit (run 50672438443) est maintenant terminée avec succès.

**Cumul global : 71 % · delta : +0 point.** La couverture d'intégration augmente, mais le générateur et les critères de décision Safety Car de production ne sont toujours pas définis et validés.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 20h56 | 71 % | +0 pt | V127 27/27 tests, 18 GP QA success (run 50672438426) ; V86 186/186 success (run 50672438443) |


### Résultat de la régression générale — 20 décembre 2026, 20h56
La régression V86 a terminé avec succès : [run 50672438443](https://github.com/arnorafter/jeu-f1/actions/runs/50672438443), commit testé 6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413. La nouvelle validation 18 manches V127 et la régression historique globale sont donc toutes deux vertes.

**Cumul : 71 % · delta : +0 point.** La couverture technique est confirmée ; les règles de génération d'incidents et de décision Safety Car de production restent à valider avant toute activation.


## Projet F1 — 2026 12 20 — 21h03 — Source V120 raccordée au chronométrage

- V92 utilise désormais le référentiel JSON V120 comme source de vérité pour le gain moteur/châssis. Le chargement par GP récupère les six écuries en une seule lecture et applique chaque gain une seule fois au temps de base.
- Contrôle croisé : les 108 cellules (18 GP × 6 écuries) concordent entre V92 et V120 ; le test dédié est inclus dans la régression complète.
- Régression V86 : 188 tests réussis. Suite V124/V126/V127 : 27 tests réussis.
- Le test d'intégration QA V127 exécute les 18 GP du calendrier avec 18 voitures et 6 écuries, puis agrège les championnats pilotes et constructeurs. Chaque course QA est limitée à 5 tours avec profil simplifié ; ce n'est pas le championnat réel à distance complète.
- V118 est corrigé : le potentiel voiture est bien raccordé via V92/V103. Les blocages de production restants sont le chrono de base et sa conversion pilote, les distances/tours de course, les charges/consommation de carburant et les optima de réglage.
- Aucune règle ni aucun coefficient validé n'a été modifié. Le coefficient pilote 0,05 s/point reste une hypothèse provisoire, non activée.
- Render : le service reste sain sur le dernier déploiement live. Le déploiement contenant l'alignement V120/V92 est en attente derrière une mise à jour Render précédente ; aucune action utilisateur n'est requise.
- Avancement global maintenu à 71 % : cette étape fiabilise le raccordement des données mais ne lève pas encore les blocages de lancement réel.
- CI : https://github.com/arnorafter/jeu-f1/actions/runs/50673232361
- CI V127 : https://github.com/arnorafter/jeu-f1/actions/runs/50673232333


## Relevé horaire — 20 décembre 2026, 21h18 (Europe/Paris)

**Tête de `main` vérifiée :** `95de315d3f62892e10fe94af9cdbcfee7774aabd`. Comparaison `95de315... → main` : identique, 0 commit d'écart. Les derniers changements des autres discussions sont donc déjà intégrés dans cette tête ; aucun retour à un ancien SHA n'a été effectué.

**Avancement global cumulé : 71 % · delta de cette exécution : +0 point.**

Barre segmentée : `🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨`
- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : prochain chantier actif, finalisation des entrées chronométrage/course et raccordement interface-saison.
- Jaune **#FFE600** : fonctions restantes non commencées.
- Orange **#FF7900** : paramètres de production d'incidents/Safety Car non définis ; aucun seuil ou taux ne sera inventé.
- Rose **#FF35A8** : aucun blocage critique humain identifié.
- Delta pointillé : **aucun point acquis (+0 pt)** ; aucun pointillé de gain n'est donc affiché.

### Synchronisation et preuves vérifiées
- Le contrat incident/Safety Car existant est **V126**, pas V128 : il exige toujours une source d'incidents et une politique fournies explicitement par l'appelant. Aucun générateur ni critère de déclenchement de production n'est activé.
- V92 consomme maintenant la matrice statique V120 approuvée ; les 108 cellules (18 GP × 6 équipes) sont contrôlées par les tests. Les paramètres et coefficients figés restent inchangés.
- GitHub Actions : régression moteur/V92/V93 [run 50673232361](https://github.com/arnorafter/jeu-f1/actions/runs/50673232361), conclusion **success** ; suite V124/V126/V127 [run 50673232333](https://github.com/arnorafter/jeu-f1/actions/runs/50673232333), conclusion **success**.
- Le contrôle de la tête de branche ne révèle aucun commit plus récent que `95de315...` sur `main`.

### Progression par blocs
Les quatre pourcentages de blocs restent **non calculés** : le dépôt ne fournit pas encore de registre exhaustif pondéré avec dénominateurs et critères d'acceptation. Les blocs suivis restent : (1) moteur/voiture ; (2) Safety Car/contrôle ; (3) stratégies/week-ends ; (4) saison/interface. Aucun ratio arbitraire n'est substitué à cette absence de métrique.

### Chantier réellement poursuivi
Vérification d'intégration V120 → V92 et réconciliation des livraisons récentes des autres discussions. Aucun nouveau code n'est committé dans cette exécution : les critères sportifs de production Safety Car ne peuvent pas être complétés sans décision validée, et je n'ai pas ajouté de règle par défaut.

**Prochaine action :** poursuivre sur les données de chronométrage et de week-end déjà définies dans le dépôt, sans inventer les temps de base, distances, carburants ou optima manquants ; garder la génération d'incidents séparée jusqu'à validation de ses critères.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h18 | 71 % | +0 pt | Synchronisation `main` = `95de315...` ; V120/V92 + 18 GP QA ; runs 50673232361 et 50673232333 success |


## Relevé horaire — 20 décembre 2026, 21h35 (Europe/Paris)

**Tête de `main` au début du cycle :** `6b332bf27be461a2ba47feb8c2a1ab6fe75287e8`. Comparaison effectuée avec la tête courante : trois commits en avance, aucun commit divergent. Les changements de ce cycle ont été appliqués après cette tête, sans retour arrière.

**Avancement global cumulé : 71 % · delta de cette heure : +0 point.**

Barre segmentée (cumul) : 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : raccordement interface de gestion / création de saison, chantier en cours.
- Jaune **#FFE600** : fonctions de saison encore non livrées.
- Orange **#FF7900** : chronos de base, distances, carburant et optima de réglage restent absents de la prévalidation V118.
- Rose **#FF35A8** : aucun blocage critique humain identifié.
- Delta pointillé : **+0 pt** ; aucun gain global nouveau n'est revendiqué.

### Chantier de code réellement livré
L'écran Nouvelle partie V113 affichait deux panneaux distincts pour le même potentiel voiture V120 et contenait deux chargeurs API, dont un n'était plus utilisé. Le panneau redondant et le chargeur mort ont été retirés. L'écran conserve un seul affichage des 18 valeurs par écurie, alimenté par l'appel existant.

Le test de route V111 a été renforcé pour vérifier :
- une seule section « Potentiel statique de la voiture par GP » ;
- un seul appel de chargement du potentiel voiture ;
- l'absence des anciens identifiants DOM redondants.

### Commits de ce cycle
- [3a96a98](https://github.com/arnorafter/jeu-f1/commit/3a96a989011cefa19779dacf4476b72d41212499) — retrait du panneau et du chargeur redondants dans V113.
- [5a77fa3](https://github.com/arnorafter/jeu-f1/commit/5a77fa38593d98f7343eafc4a71d75513acd2615) — test d'unicité de l'affichage dans V111.
- [d54d96f](https://github.com/arnorafter/jeu-f1/commit/d54d96f5da14681cbaa7c3cb740658599801f0a7) — note de livraison V113.

**Vérifications :** les fichiers modifiés ont été relus sur `main` ; le panneau unique, l'absence des anciens identifiants et les nouvelles assertions sont présents. Aucun résultat GitHub Actions n'a encore été retourné pour le commit de ce cycle : la validation CI reste à confirmer. Aucun résultat de test n'est annoncé comme réussi avant cette confirmation.

### Progression par blocs
Les quatre pourcentages de blocs restent **non calculés** : aucun registre exhaustif pondéré de tâches et de critères d'acceptation n'est disponible dans les références centrales. Les blocs suivis sont (1) moteur/voiture, (2) Safety Car/contrôle, (3) stratégies/week-ends, (4) saison/interface. Aucun pourcentage estimatif n'est inventé.

**Prochaine action :** confirmer la régression V86 incluant V111/V113 sur le commit courant, puis reprendre le raccordement des entrées Nouvelle partie aux plans GP V127 avec les seules entrées explicites et validées.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h35 | 71 % | +0 pt | Nettoyage UI V113 ; test d'unicité ajouté à V111 ; commits 3a96a98, 5a77fa3, d54d96f ; CI en attente de confirmation |


## Complément de validation — 20 décembre 2026, 21h37 (Europe/Paris)

Le premier run de régression V86 du nettoyage UI a révélé **un test historique encore lié à l'ancien titre du panneau** : run [50676795804](https://github.com/arnorafter/jeu-f1/actions/runs/50676795804), 187 tests réussis et 1 échec. L'échec était dans `V111/test_f1_web_service_v111.py::test_new_game_page_displays_v120_car_potential`, qui attendait l'ancien intitulé « Potentiel statique moteur / châssis » et l'ancien champ `data.cell_count`.

Le test a été corrigé dans le commit [ac4bcced](https://github.com/arnorafter/jeu-f1/commit/ac4bcceda669c9524773e7cebd2eecc0fe62b410) pour vérifier le nouveau panneau unique et le rendu réel de `data.results`. Le nouveau run [50676870483](https://github.com/arnorafter/jeu-f1/actions/runs/50676870483), n°191, est **en cours** au dernier contrôle ; aucune réussite n'est revendiquée.

**Cumul : 71 % · delta : +0 point.** La correction améliore la cohérence de l'écran mais ne lève aucun blocage de simulation.

Barre cumulée : 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
Vert **#00D65A** réalisé · bleu **#008CFF** en cours · jaune **#FFE600** pas commencé · orange **#FF7900** difficulté · rose **#FF35A8** critique. Delta pointillé : **+0 pt**, aucun nouveau point acquis.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h37 | 71 % | +0 pt | Correction test UI V111 après run 50676795804 (187 pass / 1 fail) ; nouveau run 50676870483 en cours |


## Validation finale du nettoyage UI — 20 décembre 2026, 21h39 (Europe/Paris)

Le second workflow V86 est terminé avec succès : [run 50676870483](https://github.com/arnorafter/jeu-f1/actions/runs/50676870483), n°191, commit testé `ac4bcceda669c9524773e7cebd2eecc0fe62b410`, **188 tests réussis en 15,84 s**. Le test V111 ancien a été mis à jour pour refléter le panneau V120 unique ; la régression globale est maintenant verte.

La première tentative [run 50676795804](https://github.com/arnorafter/jeu-f1/actions/runs/50676795804) avait échoué uniquement sur cette assertion devenue obsolète (187 réussis, 1 échec). Le correctif de test est inclus dans le commit testé du run 191.

**Cumul global : 71 % · delta : +0 point.** La livraison retire une duplication UI et fiabilise la régression, mais ne rend pas encore le lancement d'une saison réelle possible.

Barre cumulée : 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
Vert **#00D65A** réalisé · bleu **#008CFF** en cours · jaune **#FFE600** pas commencé · orange **#FF7900** difficulté · rose **#FF35A8** critique. Delta pointillé : **+0 pt**.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h39 | 71 % | +0 pt | V113 panneau potentiel unique ; V111 test actualisé ; V86 run 50676870483 : 188/188 success |



## Raccordement dynamique des plans de saison — 20 décembre 2026, 21h51 (Europe/Paris)

V128 ajoute le pont strict entre les entrées complètes V117 et le moteur dynamique V127. Il prépare les 18 plans, refuse toute Safety Car préprogrammée et impose une source d'incidents ainsi qu'une politique Safety Car explicites pour chaque GP. Le nouvel endpoint `POST /api/new-game/validate-dynamic-season-inputs` effectue un précontrôle sans démarrer la simulation. Le panneau V118 de l'écran Nouvelle partie signale désormais explicitement que la politique d'incidents de production est manquante.

- [V128 bridge](https://github.com/arnorafter/jeu-f1/blob/main/V128/f1_dynamic_season_bridge_v128.py)
- [V128 tests](https://github.com/arnorafter/jeu-f1/blob/main/V128/test_f1_dynamic_season_bridge_v128.py)
- [V86 regression run 50678735979](https://github.com/arnorafter/jeu-f1/actions/runs/50678735979) : **195/195 tests réussis**, 16,21 s, conclusion success.
- Render : commit `6edceee1cd562193714d751b69aebcca73de81f2` déployé **live**.

Le test traverse les 18 GP avec des fixtures et callbacks QA déterministes. Il ne constitue pas un lancement de saison de production et ne rejoue aucune Safety Car historique. Le premier run a détecté une identité de classe Python incohérente entre imports ; la correction vers le module V127 canonique est incluse dans le commit testé du run final.

**Cumul global : 71 % · delta : +0 point.** Le pont technique et le précontrôle sont réalisés ; la génération de production reste bloquée par l'absence de sources approuvées pour les chronos de base, distances/tours, carburant, réglages et politique d'incidents. Aucun coefficient ni règle sportive n'a été modifié.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h51 | 71 % | +0 pt | V128 Nouvelle partie → V127 dynamique ; V86 195/195 success ; Render 6edceee live |


## Audit des sources V129 — 20 décembre 2026, 21h03 (Europe/Paris)

Livraison d'un inventaire automatisé et consultable depuis l'écran Nouvelle partie :
- Module V129 : sources, niveaux de preuve et limites par catégorie et par GP.
- API GET /api/new-game/source-audit ; panneau ajouté à l'écran Nouvelle partie.
- V120 : 108 cellules moteur/châssis approuvées.
- V115 : 18 profils géométriques simplifiés, sans distances de course.
- V123 : références descriptives 2024 sur 16/18 GP ; Hockenheim et Nürburgring sans référence 2024.
- Les données historiques de chronos, tours, relais, pneus, stands et météo restent « référence uniquement ». Elles ne sont jamais injectées dans les paramètres de course.
- Manquants : chrono de base et conversion pilote/voiture, distances/tours du jeu, carburant, optima des huit réglages, politique de production incidents/Safety Car.
- Aucun paramètre ni coefficient validé n'a été modifié ; aucune simulation lancée.

**Validation :** [GitHub Actions V86 run 50679407104](https://github.com/arnorafter/jeu-f1/actions/runs/50679407104), **199/199 tests réussis**, 18,55 s, commit `4103e0f0904e35fcc8b08e7db6fa2c8a513dbba7`. Render déployé live sur ce commit ; compilation V128/V129 incluse.

**Avancement : 71 % · delta +0 point.** Le contrôle des sources est livré, mais il ne lève pas les manques de calibration nécessaires à une saison réelle.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h03 | 71 % | +0 pt | V129 audit sources + API/UI ; V86 run 50679407104 : 199/199 success ; Render 4103e0f live |


## Note de continuité — générateur de chronos V129 (20 décembre 2026)

Architecture enregistrée dans `SPECIFICATIONS/ARCHITECTURE_GENERATEUR_CHRONOS_V129.md` et dans `SUIVI/CONTINUITE_INTER_DISCUSSIONS.md`. Ordre de calcul : chrono de base du circuit par portions → gains/pertes moteur/châssis V120 (coefficients figés 0,04 et 0,02) → réglages → pilote → chrono final. Les couches sont séparées, sans double comptage. Objectif de calibration : proximité avec les références 2024 sur les 16 circuits exploitables, à vérifier par tests. Ne pas repartir d'une nouvelle recherche de chronos 2024 pour définir la méthode, ne pas demander à l'utilisateur de rappeler les décisions déjà sauvegardées, ne rien inventer pour les données manquantes. Les coefficients historiques du modèle par portions doivent être retrouvés et vérifiés avant réutilisation. Avancement global conservé à 71 %, delta +0 tant qu'une livraison fonctionnelle n'est pas testée.


## Livraison V130/V131 — chronos de base et exposition API

Le générateur V130 calcule le chrono de base de 16 circuits selon le principe sauvegardé : meilleur tour de qualification 2024 − 1,000 s. Le temps est réparti entre quatre portions physiques (ligne droite, virages rapides, moyens, lents), à l'aide de vitesses de répartition provisoires issues du prototype GPS V0 Australie/Zandvoort ; les quatre temps sont normalisés pour totaliser exactement le chrono de base. Freinage et traction restent des expositions superposées. Hockenheim et Nürburgring sont explicitement sans ancre, aucun chrono n'est inventé.

La correction voiture utilise ensuite V120 sans modification : chrono après voiture = chrono de base − gain moteur/châssis. Coefficients conservés : 0,04 s/point moteur et 0,02 s/point châssis. V131 ajoute `GET /api/new-game/base-chrono` (tous les circuits, un GP, ou un GP + écurie), en lecture seule et sans démarrer de simulation.

**V130 :** 5 tests dédiés passés dans GitHub Actions [run 50682849144](https://github.com/arnorafter/jeu-f1/actions/runs/50682849144).  
**V131 :** tests API en attente de CI, commit `babaaeea453458c467be74ae8c4923b22b212716`.  
**Avancement global : 71 % — delta +0.** Les couches réglages et pilote restent à intégrer et la ventilation par portion reste provisoire ; aucun progrès global supplémentaire n'est revendiqué à ce stade.


## Relevé horaire — 20/12/2026 22h35 (Europe/Paris)

**Tête de main synchronisée :** `895bb1afcd39f82e2f57b8701aaca7ad351291e9` avant ce relevé ; les livraisons parallèles V130/V131 ont été intégrées et conservées.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée (24 segments, 1 segment ≈ 4,17 points) : 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : raccordement du chronométrage aux réglages/pilotes et à l'interface de saison, chantier actif.
- Jaune **#FFE600** : fonctions de saison restant à développer.
- Orange **#FF7900** : ventilation des portions encore provisoire ; sources de distances/carburant et politique de production Safety Car manquantes.
- Rose **#FF35A8** : aucun blocage critique nécessitant une action humaine identifié dans ce cycle.
- Delta pointillé : **+0 pt** (aucun gain global nouveau comptabilisé).

### Travail réellement livré et synchronisé
- V130 : chronos de base pour 16 circuits, quatre portions physiques normalisées ; Hockenheim et Nürburgring explicitement sans ancre.
- V131 : API lecture seule ; l'API expose le tableau des 16 chronos pour une écurie et les filtres GP/écurie.
- V113 : écran Nouvelle partie enrichi d'un tableau de chronos de base et après correction moteur/châssis V120 pour l'écurie choisie.
- Coefficients et règles figés inchangés. Les réglages et le pilote ne sont pas présentés comme intégrés.

### Commits constatés sur main
- `1075e2c16df7f0b54529d6f59a94c18d768d8808` — API matrice 16 GP par écurie.
- `b75049d46fbe293e00a16995d47a4dd70869c1d4` — tests filtrage équipe / 16 lignes.
- `895bb1afcd39f82e2f57b8701aaca7ad351291e9` — affichage UI V130.
- Relevé de continuité committé après synchronisation : commit à confirmer dans le retour GitHub.

### Tests et CI
- V130 : 5 tests dédiés déjà enregistrés comme réussis dans run [50682849144](https://github.com/arnorafter/jeu-f1/actions/runs/50682849144).
- V131 : tests API inclus dans la régression V86 ; le run [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127) a été déclenché sur le commit UI et était **queued** au relevé. Aucun résultat positif n'est revendiqué à ce stade.
- Aucun test local indépendant n'a été exécuté dans ce cycle.

### Progression par blocs
Les quatre blocs conservent leur état non chiffré individuellement : le dépôt ne fournit pas de registre exhaustif pondéré avec dénominateurs et critères d'acceptation. Blocs suivis : (1) moteur/voiture ; (2) Safety Car/contrôle ; (3) stratégies/week-ends ; (4) saison/interface. Le cumul reste à 71 % ; aucun ratio arbitraire n'est substitué à la mesure manquante.

**Chantier lancé :** affichage dans Nouvelle partie des chronos de base V130 et des temps après correction moteur/châssis V120, à partir de la matrice API V131.

**Étape suivante :** contrôler le run V86 50683152127, puis raccorder les réglages et le pilote sans activer de coefficient non validé ni fabriquer de données manquantes.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 22h35 | 71 % | +0 pt | V130/V131 + UI Nouvelle partie ; run V86 50683152127 queued |


### Complément de synchronisation — 20/12/2026 22h39

Les commits [8e5ecd0](https://github.com/arnorafter/jeu-f1/commit/8e5ecd05fdf5aea7c48da021fb8112df9f706285) et [29b3b1c](https://github.com/arnorafter/jeu-f1/commit/29b3b1c1cf6a445297b348c0552a9bb6791567bf) ont été réconciliés : audit V129 et readiness V118 marquent maintenant la couche chrono **partielle** (16 ancres), sans ouvrir la simulation ; les tests V111 couvrent l'affichage et les nouveaux statuts.

CI V86 : runs [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127), [50683166356](https://github.com/arnorafter/jeu-f1/actions/runs/50683166356) et [50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846) étaient encore **en cours** au dernier contrôle. Aucun succès final n'est annoncé. Les relevés précédents sont conservés ; cumul 71 %, delta +0 pt.

Synchronisation des documents : continuité [565c739](https://github.com/arnorafter/jeu-f1/commit/565c73984d9d42c5013c4a9d04a0e6534cc68a2e), tableau horaire [8c64d68](https://github.com/arnorafter/jeu-f1/commit/8c64d68e4f45fe471a9ea1f43f7ff15c441babfe). Le présent complément de continuité est committé séparément ; le dashboard reste le registre cumulatif de l'heure.


### Validation finale CI — 20/12/2026 22h42

- V86 [run 50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127) : success.
- V86 [run 50683166356](https://github.com/arnorafter/jeu-f1/actions/runs/50683166356) : échec transitoire sur une assertion V111 devenue obsolète (`base_pace` attendu `missing` au lieu de `partial`).
- V86 [run 50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846) : **success, 211/211 tests en 19,32 s**. Le test mis à jour valide la classification partielle des 16 chronos V130 et le maintien du verrouillage de simulation.

Le résultat final est vert. Le delta global reste +0 pt : l'affichage et la qualification « partielle » sont livrés, mais les couches réglages/pilote et les paramètres de course manquants ne sont pas encore raccordés. Historique précédent conservé.



## Vérification CI et Render — 20 décembre 2026, 22h37

- **211 tests réussis** dans GitHub Actions [run 50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846), commit `29b3b1c1cf6a445297b348c0552a9bb6791567bf`.
- Le run UI [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127) a également réussi.
- Render a confirmé le déploiement `dep-dck4kgct0k6s73ebjh30` en état **live**.
- L'écran Nouvelle partie expose les chronos de base et après correction moteur/châssis pour les 16 circuits, avec détail des quatre portions.
- Le contrôle readiness reste verrouillé pour les couches et entrées encore manquantes.
- **Avancement global : 71 % — delta +0 point.** La proximité finale avec 2024 n'est pas encore validée après intégration des réglages et pilotes.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 22h37 | 71 % | +0 pt | V130/V131/V113 déployés ; 211 tests CI réussis ; Render live |


## Correction de l'audit des sources et chronos V130/V131 — 20 décembre 2026, 22h45 (Europe/Paris)

La géométrie des circuits est disponible pour les 18 GP : le classeur de portions contient 1 350 portions successives avec catégories, longueurs, rayons estimés et points de début/fin. Réserves conservées : Abu Dhabi +5,03 %, Zandvoort +1,35 %, Imola GeoJSON grossier de 84 points. La géométrie ne doit donc plus être présentée comme manquante ou seulement simplifiée ; son raccordement complet au calcul des temps est en développement.

V130 calcule déjà 16 chronos de base à partir du meilleur tour de qualification 2024 moins 1,000 s pour la voiture parfaite, ventilé en quatre portions physiques. Freinage et traction sont superposés. V120 applique ensuite les gains/pertes moteur-châssis sans changement des coefficients figés. V131 expose les 16 chronos et la matrice de l'écurie sélectionnée dans l'API et l'écran Nouvelle partie. Hockenheim et Nürburgring restent sans ancre de qualification 2024 ; aucune ancre n'est inventée. Les vitesses de ventilation des portions restent provisoires.

Les autres composants sont en développement, pas « manquants » : distance de course autour de 70 tours, carburant avec marge d'un ou deux tours, huit réglages et optima par GP/saison, pneus/stratégie, temps de voie des stands. Météo, incidents et Safety Cars seront générés dynamiquement et aléatoirement ; aucun historique ne sera rejoué.

V86 run 50683130557 : 210/210 tests réussis, 18,62 s, commit b75049d46fbe293e00a16995d47a4dd70869c1d4. Les runs suivants de validation UI/readiness doivent être contrôlés avant d'annoncer leur réussite.

**Avancement global : 71 % · delta +0 point.** La géométrie et le premier étage de chronométrage sont disponibles ; les couches et l'intégration complète restent en développement.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 22h45 | 71 % | +0 pt | Audit corrigé : géométrie 18 GP / 1 350 portions ; V130 16 bases ; V131 API/UI ; V86 210/210 success |


## Validation finale — audit circuits et chronométrage — 20 décembre 2026, 21h40 (Europe/Paris)

Correction de l'audit V129 et de l'état de préparation V118 : 18 circuits / 1 350 portions reconnus comme géométrie disponible ; V130/V131 exposent 16 chronos de base et la correction voiture V120 ; le reste est en développement. Météo, incidents et Safety Cars sont identifiés comme dynamiques/aléatoires. Hockenheim et Nürburgring ont une géométrie mais pas d'ancre de qualification 2024. Les réserves géométriques Abu Dhabi (+5,03 %), Zandvoort (+1,35 %) et Imola (GeoJSON grossier) sont conservées.

V86 run 50683454172 : **214/214 tests réussis en 20,40 s**, commit ce212a8fd43a9353ed48a90359c274a8e5976b7c. Render déploiement dep-dck4m0e7bikc73foa0c0 : **live** sur ce commit ; compilation V130/V131 incluse.

**Cumul global : 71 % · delta +0 point.** L'audit corrigé et l'affichage des chronos sont validés ; intégration des portions détaillées, réglages, pilote et modules de course toujours en développement.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 21h40 | 71 % | +0 pt | Audit géométrie 18 GP / 1 350 portions ; V130/V131 ; V86 214/214 ; Render ce212a8 live |


## V132/V133 — 20 décembre 2026, 22h53 (Europe/Paris)

- Import réel du classeur de géométrie : **18 circuits / 1 350 portions** successives (catégorie, longueur, rayon estimé, indices de points).
- V132 calcule les temps par portion à partir de sa longueur et des vitesses moyennes provisoires V0 Australie/Zandvoort pour les quatre catégories. Les sommes sont normalisées sur meilleur tour qualification 2024 − 1,000 s.
- Pas de loi rayon-vitesse inventée. Les rayons sont conservés pour une future calibration ; freinage et traction restent des expositions superposées.
- V120 applique ensuite les gains/pertes moteur-châssis figés, inchangés.
- V133 et l'écran Nouvelle partie affichent, pour l'écurie choisie et les 16 GP ancrés, chrono de base, gains moteur/châssis, chrono après voiture et détail des distances/nombres/temps des quatre catégories.
- Réserves visibles : Abu Dhabi +5,029 %, Zandvoort +1,350 %, Imola GeoJSON grossier de 84 points. Hockenheim et Nürburgring restent sans ancre de qualification 2024.
- GitHub Actions [run 50684801729](https://github.com/arnorafter/jeu-f1/actions/runs/50684801729) : **227/227 tests réussis en 21,01 s**.
- Render : déploiement `dep-dck4s35t4t2c738tf160` **live** sur le commit `10fd646816cca9e274e90a5dca8441ba3b80de57`.
- Les vitesses par catégorie sont encore provisoires ; les réglages, le pilote et les autres éléments de week-end restent en développement. La simulation reste verrouillée.

**Avancement global : 71 % · delta +0 point.** Pas de hausse artificielle tant que les vitesses par portion, les réglages et les pilotes ne sont pas validés ensemble.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 22h53 | 71 % | +0 pt | V132/V133 : 1 350 portions importées ; 227 tests CI ; Render live |


## V134 — audit de calibrabilité télémétrique — 20 décembre 2026, 22h56

- Couverture réelle : 16 circuits avec indicateurs télémétriques, dont 13 avec car_data brut et 3 agrégés seulement ; Hockenheim et Nürburgring sans télémétrie continue.
- Corrélations géométrie/mesures : freinage distance r=0,111 (13 GP), frein actif temps r=-0,028 (16), pleine charge distance r=-0,385 (13). La géométrie seule ne permet pas de déduire correctement freinage et traction.
- Ajustement exploratoire de quatre vitesses constantes sur les 16 ancres qualification (meilleur tour 2024 −1 s) : RMSE 5,602 s, MAE 5,086 s, erreur maximale 11,019 s. Modèle rejeté ; aucun coefficient n'est injecté.
- Les vitesses V132 restent provisoires. L'audit V134 est exposé dans l'API et dans l'écran Nouvelle partie ; aucune simulation n'est lancée.
- GitHub Actions [run 50685150475](https://github.com/arnorafter/jeu-f1/actions/runs/50685150475) : **232/232 tests réussis en 19,44 s**.
- Render : déploiement `dep-dck4tdsamepc73815cb0` **live** sur `c6e294871a5f24f56107869b91a03d1c1b6a8525`.

**Avancement global : 71 % · delta +0 point.** La suite est d'aligner la télémétrie GPS réelle avec les portions, puis de valider les distributions sur plusieurs circuits ; pas de remplacement des vitesses provisoires tant que les tests croisés ne sont pas satisfaisants.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 22h56 | 71 % | +0 pt | V134 audit télémétrie ; 232 tests CI ; Render live |


## V138 — projection GPS réelle sur les portions — 20 décembre 2026, 23h40 (Europe/Paris)

- Ajout du module V138 : transforme les points GPS dans le repère du circuit avec les paramètres d'alignement V137, puis projette chaque échantillon sur le segment de centerline le plus proche.
- Chaque point reçoit un indice de portion via le mapping strict V137, y compris le segment de fermeture ; les distances d'écart moyenne et maximale sont conservées pour détecter les mauvais alignements.
- Tests dédiés : projection sur plusieurs portions, transformation miroir/rotation/échelle/translation, signalement d'un tracé très éloigné et rejet des entrées invalides.
- Périmètre strictement recherche/calibration hors production : aucun chrono, coefficient, réglage ou règle sportive n'est modifié.
- CI globale V86 inclut V138 ; résultat en attente de GitHub Actions au moment du commit.
- Render : service F1 existant (jeu-f1-manager-j9um, branche main, auto-deploy activé). Santé et déploiement du dernier commit à vérifier après intégration.
- Avancement global maintenu à 71 %, delta +0 point : l'outil de projection est un étage de calibration utile, mais il n'établit pas encore une calibration multi-circuit validée ni un jeu jouable de bout en bout.

**Chantier lancé :** raccordement des échantillons GPS aux portions réelles pour calculer des profils temporels par catégorie sans hypothèse d'espacement uniforme.
**Prochaine étape :** associer les horodatages GPS à ces projections, mesurer la couverture et les écarts sur plusieurs tours/circuits, puis comparer les profils obtenus avant toute proposition de calibration.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 23h40 | 71 % | +0 pt | V138 projection GPS→portion ; 4 tests dédiés ; CI V86 à confirmer |


### Rectification d'horodatage et configuration V138 — 20 décembre 2026, 23h31 (Europe/Paris)

Le relevé V138 précédent a été committé à 23h31 Europe/Paris (22h31 UTC) ; son libellé 23h40 était incorrect et doit être lu comme 23h31. Le test de transformation miroir/rotation a également été corrigé : la coordonnée Y attendue est +3 m après transformation, et non -5 m. Le fichier Render Blueprint inclut maintenant V138 dans la compilation. La validation CI de cette correction reste en attente.


## Relevé horaire — 20/12/2026 23h35 (Europe/Paris)

**Tête de main synchronisée avant relevé :** `390c96c60f477b500c3cb61dcf1990902db5055c`.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée segmentée (24 segments, environ 4,17 points chacun) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨

- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : association des horodatages GPS aux portions (V139), chantier livré techniquement, validation CI en cours.
- Jaune **#FFE600** : validation multi-circuit sur tours GPS réels, intégration réglages/pilotes et complétion des parcours de week-end.
- Orange **#FF7900** : vitesses par catégorie V132 encore provisoires ; aucune calibration n'est promue sans validation croisée.
- Rose **#FF35A8** : aucun blocage critique nécessitant une action humaine identifié.
- Delta pointillé : `···· +0 pt` — aucun gain global comptabilisé tant que la nouvelle chaîne n'est pas validée sur des données réelles.

### Travail réellement livré
- V139 : calcul du temps écoulé par portion à partir des horodatages et projections V138 ; conservation du temps total vérifiée par invariant.
- 4 tests dédiés ajoutés et intégrés au workflow V86.
- V138 : CI globale confirmée verte, run 50689027890, commit testé `b686e1c5c64bbfbd1a43c101a1495419638a27ec`.
- V139 : run V86 50689457879 en file d'attente sur `390c96c60f477b500c3cb61dcf1990902db5055c`. Succès non encore revendiqué.
- Règles, coefficients et pondérations validés inchangés.

### Progression par blocs
Les quatre blocs restent suivis sans pourcentage individuel : aucun dénominateur pondéré et aucune liste exhaustive de critères d'acceptation par bloc ne permettent un calcul fiable. Les blocs suivis sont (1) moteur/voiture, (2) Safety Car/contrôle, (3) stratégies/week-ends, (4) saison/interface. Aucun chiffre artificiel n'est substitué.

**Chantier lancé :** V139, association des horodatages GPS aux portions projetées V138.
**Étape suivante :** contrôler le run V86 50689457879, puis exploiter des tours GPS réels sur plusieurs circuits pour mesurer la couverture et les écarts avant toute proposition de calibration.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 23h35 | 71 % | +0 pt | V139 temps GPS par portion ; 4 tests ajoutés ; V86 run 50689457879 queued ; V138 run 50689027890 success |


## Relevé de reprise et V140 — 21 décembre 2026, 07h30 (Europe/Paris)

**Constat de continuité :** l'automatisation « Suivi progression jeu F1 » était en pause. Le dernier cycle enregistré date du 20/12 à 23h35 ; aucun cycle nocturne ultérieur n'est présent dans son historique. Elle a été réactivée à 07h26 ; prochaine exécution prévue à 08h00 Europe/Paris. Les cycles manqués ne sont pas présentés comme du travail effectué.

**Cumul global conservé : 71 % · delta : +0 point.** Les tâches pondérées et critères de clôture par bloc ne permettent toujours pas un recalcul exact ; aucun pourcentage par bloc n'est inventé.

### Travail réellement livré dans ce cycle — V140
- Remplace le partage forfaitaire 50/50 des intervalles GPS traversant une frontière (V139) par une répartition proportionnelle aux distances réellement parcourues dans chaque portion.
- Déroule l'abscisse curviligne pour gérer la fermeture circulaire du circuit.
- Découpe un intervalle sur plusieurs portions traversées et conserve le temps total par invariant numérique.
- Rejette les horodatages non monotones, projections hors piste, géométries invalides et intervalles supérieurs à un tour.
- 3 tests dédiés ; ajout à la régression V86 ; compilation V139/V140 ajoutée à Render.
- Aucun chrono de production, coefficient, réglage ou règle sportive modifié. V140 reste un outil de calibration hors production.

### Commits
- V140 moteur : `dde097e567a2ff3b3b0021e5f93eb8f2cfc5b5bb`
- Tests : `400f0c0f2c961463f70e7bddf953a433d73deca7`
- README : `5c0dca1038829db8b71ea1e96f4d269800463de6`
- Workflow V86 : `7beb1df720b7100ba41700104e5a4be61e2db846`
- Correction fixture test : `a857a3aafc0998d854679a46e0622df3e0bfd001`
- Render compile V139/V140 : `40a2fff9ee25f1e4eb7d85307e318fc41e752cd8`

### Tests et déploiement
- V139 régression V86 : **success**, run [50689457879](https://github.com/arnorafter/jeu-f1/actions/runs/50689457879).
- V140 : run [50743013953](https://github.com/arnorafter/jeu-f1/actions/runs/50743013953) en cours ; run [50743030586](https://github.com/arnorafter/jeu-f1/actions/runs/50743030586) en file d'attente après correction de la fixture. Aucun succès V140 revendiqué.
- Render : compilation V139/V140 incluse dans `render.yaml` ; déploiement automatique à confirmer après le dernier commit.

### Chantier lancé / prochaine étape
**V140 — temps par portion pondéré par distance GPS.** Après CI verte, brancher l'outil sur les vrais échantillons GPS de COTA, puis comparer V139 et V140 sur les mêmes tours avant d'étendre aux circuits disposant de car_data brut. Ne pas remplacer les vitesses V132 avant validation croisée.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h30 | 71 % | +0 pt | V140 temps par distance ; 3 tests ; V86 50743013953 en cours / 50743030586 queued ; automatisation réactivée |


## Relevé horaire — 21/12/2026 07h36 (Europe/Paris)

**Tête de main synchronisée :** `c9595a450d89b2202befe486d96a803cc357918b`.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée segmentée :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨

- Vert #00D65A : 71 % réalisés.
- Bleu #008CFF : audit d'intégrité des centerlines V142, tests CI en cours.
- Jaune #FFE600 : alignement GPS multi-circuit et validation des temps/vitesses par portion.
- Orange #FF7900 : Abu Dhabi rejeté, Imola sans centerline TUMFTM, Zandvoort en avertissement ; aucune géométrie ne doit être présumée validée.
- Rose #FF35A8 : aucun blocage humain critique identifié.
- Delta pointillé : ···· +0 pt — pas de hausse avant preuve fonctionnelle multi-circuit.

### Travail réellement livré
- Inventaire de 13 circuits et 78 tours de qualification secs sélectionnés ; 2 124 tours secs valides, 246 humides exclus. Les six tours sélectionnés par circuit disposent chacun d'au moins 200 échantillons Location et car_data.
- V141 : 12 centerlines TUMFTM intégrées, 11 935 points au total.
- V142 : audit structurel de la géométrie fermée, coordonnées, segments et longueurs ; 5 tests dédiés.
- V86 sur l'inventaire V140 : runs 50743735381 et 50743740706 success.
- V86 intégrant V142 : run 50744135388 en cours ; aucun succès annoncé avant la fin.
- Render compile V142 configurée ; dernier déploiement V142 en attente, dernier live confirmé sur 9cc6f9d5.
- Règles sportives, coefficients et chronos de production inchangés.

**Chantier lancé :** V142, contrôle d'intégrité des centerlines pour préparer une validation multi-circuit reproductible.
**Étape suivante :** finaliser CI/Render, puis aligner et mesurer les tours réels sur chaque circuit candidat avant toute calibration.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h36 | 71 % | +0 pt | Inventaire 13 GP / 78 tours ; 12 centerlines / 11 935 points ; V142 CI en cours |


## Relevé horaire — 21/12/2026 07h37 (Europe/Paris)

**Tête de main contrôlée :** `8196c100ad786639207d23ac2b7b67c211a760dd` au contrôle de 07h37. Le suivi commun a ensuite été complété par un commit documentaire distinct.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée segmentée (24 segments) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨

- Vert **#00D65A** : 71 % réalisés, cumul inchangé.
- Bleu **#008CFF** : correctif de résolution du dataset V141 depuis V142, en attente de preuve CI finale.
- Jaune **#FFE600** : alignement GPS réel multi-circuit, mesure des profils temporels par portion, intégration réglages/pilotes et week-ends jouables.
- Orange **#FF7900** : Abu Dhabi reste rejeté par le contrôle géométrique, Imola n'a pas de centerline TUMFTM, Zandvoort reste en avertissement.
- Rose **#FF35A8** : aucun blocage humain critique identifié.
- Delta pointillé : `···· +0 pt` — la correction de chemin répare l'accès au fichier, mais ne constitue pas une calibration ni une validation fonctionnelle multi-circuit.

### Travail réellement effectué
- Analyse des logs du run V86 **50744135388** : 266 tests réussis, 2 échecs dus au chemin par défaut du JSON de centerlines.
- Correctif de chemin déjà intégré sur `main` : commits `09cde231be7ec7465926304b56a115e91c9fb7a5` et `8196c100ad786639207d23ac2b7b67c211a760dd`. Le dataset source V141 n'a pas été dupliqué ni modifié.
- Run V86 de suivi **50744266223** déclenché après le premier correctif ; encore en cours au contrôle. Son résultat doit être vérifié avant de marquer V142 comme validé.
- Référentiel de continuité complété par le commit `358566588b129337af6b1b44a976f21363a37631`.
- Aucun changement des règles sportives, coefficients, chronos de production ou réglages validés.

**Chantier lancé :** correction et validation de l'audit structurel V142 sur le dataset V141 partagé.

**Étape suivante :** contrôler le run V86 50744266223 et la tête courante de `main`, puis exploiter les tours réels sur les circuits candidats pour mesurer l'alignement GPS et la couverture par portion.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h37 | 71 % | +0 pt | Correctif chemin V142 ; 50744135388 = 266 pass / 2 fail ; 50744266223 en cours ; suivi commun mis à jour |


## Complément de relevé horaire — 21/12/2026 07h38 (Europe/Paris)

**Tête de code vérifiée avant suivi :** `a714cc53acd487605d7cf6614bc043b8c4fb1068`. Le présent ajout documentaire est committé séparément.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée segmentée (24 segments) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨

- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : propagation du sens de parcours dans la projection V138 et prise en compte du sens inverse dans le calcul distance/temps V140 ; CI et déploiement en cours.
- Jaune **#FFE600** : alignement réel multi-circuit, mesure croisée des profils de portions, intégration des couches réglages/pilotes et week-end jouable.
- Orange **#FF7900** : Abu Dhabi rejeté, Imola sans centerline TUMFTM, Zandvoort en avertissement.
- Rose **#FF35A8** : aucun blocage humain critique identifié.
- Delta pointillé : `···· +0 pt` — la correction du sens de parcours ne valide pas encore les mesures multi-circuit.

### Travail et preuves
- V142 : le correctif de chemin du dataset V141 est validé par V86 **268/268 tests**, run [50744266223](https://github.com/arnorafter/jeu-f1/actions/runs/50744266223), 22,78 s.
- V138 : commit `a79b75b3d74ea9ce086d489e2d3818c26f3385b6`, le résultat de projection transporte maintenant `track_direction`.
- V140 : commit `a714cc53acd487605d7cf6614bc043b8c4fb1068`, le calcul distance/temps suit le sens de parcours réel, y compris inverse.
- V86 du commit V138 : run 50744370693 en cours. V86 du commit V140 : run 50744391752 en file d'attente. Aucun succès revendiqué pour ces deux nouveaux changements.
- Render : V142 correctif `8196c100` live ; déploiement du commit V140 `a714cc53` en build.
- Le référentiel de continuité a été complété par le commit `7cbecf532803ce3136cfc95d36c9b6d56c427a28`.
- Aucun changement des règles, pondérations, coefficients, chronos de production ou réglages validés.

**Chantier lancé :** alignement et chronométrage GPS par portion tenant compte du sens réel du tracé.

**Étape suivante :** contrôler les deux runs V86 et Render, puis comparer les résultats par circuit et par tour réel avant toute proposition de calibration.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h38 | 71 % | +0 pt | V142 268/268 success ; V138 direction + V140 sens inverse committés ; V86 50744370693 en cours / 50744391752 queued ; Render V140 en build |


## Vérification finale CI / Render — 21/12/2026 07h39 (Europe/Paris)

**Tête de code vérifiée avant suivi :** `a714cc53acd487605d7cf6614bc043b8c4fb1068`. Les commits documentaires de suivi sont postérieurs.

**Progression cumulée : 71 % · delta de cette heure : +0 point.**

Barre cumulée segmentée (24 segments) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨

- Vert **#00D65A** : 71 % réalisés.
- Bleu **#008CFF** : corrections du sens GPS V138/V140 livrées, testées et déployées.
- Jaune **#FFE600** : alignement multi-circuit sur tours réels, analyse des profils de portion, raccordement des couches réglages/pilotes et week-end jouable.
- Orange **#FF7900** : Abu Dhabi rejeté, Imola sans centerline TUMFTM, Zandvoort en avertissement.
- Rose **#FF35A8** : aucun blocage humain critique identifié.
- Delta pointillé : `···· +0 pt` — validation des outils de calibration, pas encore validation des chronos de production.

### Preuves finales
- V86 V140 : run [50744391752](https://github.com/arnorafter/jeu-f1/actions/runs/50744391752), **268/268 tests**, success.
- V86 V140 avec test du sens inverse : run [50744424303](https://github.com/arnorafter/jeu-f1/actions/runs/50744424303), **269/269 tests**, success.
- V86 V138 avec test du sens propagé : run [50744431601](https://github.com/arnorafter/jeu-f1/actions/runs/50744431601), **269/269 tests**, success.
- V142 chemin dataset : run [50744266223](https://github.com/arnorafter/jeu-f1/actions/runs/50744266223), **268/268 tests**, success.
- Render : déploiement du code V140 `a714cc53` confirmé **live** (`dep-dckci2ct0k6s73eg2eu0`). Les commits de suivi documentaire ultérieurs sont dans la file de déploiement.
- Référentiel de continuité complété par le commit `07910e4396ed6f99b307f2540f3277f7af5f660b`.
- Aucun changement des règles, pondérations, coefficients, chronos de production ou réglages validés.

**Chantier lancé :** calcul de temps par portion compatible avec le sens réel du parcours.

**Étape suivante :** aligner les tours GPS réels de chaque circuit candidat, mesurer les distances d'écart et la couverture par portion, puis comparer les profils de plusieurs tours/circuits avant toute calibration.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h39 | 71 % | +0 pt | V138/V140 sens GPS : 269/269 success ; V142 268/268 success ; Render V140 live |


## V143 — pilote GPS réel sur trois circuits — 21/12/2026 07h45

- 18 tours secs réels : 6 pilotes distincts sur Australie, Austin/COTA et Monza.
- 75 positions GPS interpolées par tour, coordonnées converties en mètres, alignement TUMFTM V141 et projection sur les portions V132.
- V140 répartit le temps entre les portions traversées au prorata de la distance ; les durées sont réconciliées à la durée officielle de chaque tour.
- GitHub Actions [run 50745373370](https://github.com/arnorafter/jeu-f1/actions/runs/50745373370) : **272/272 tests réussis en 22,95 s**.
- Render : déploiement `dep-dckclk8m7kps73ajum60` **live** sur `c26d447e78194a9cded2a4e95869d61c2357c210`.
- Résultat encore expérimental : 75 points par tour sont trop espacés pour adopter les vitesses par portion comme calibration de production. Freinage/traction, réglages et pilote restent à raccorder. Aucun paramètre gelé n'est modifié.

**Avancement global : 71 % · delta +0 point.** Extension aux sept circuits éligibles suivants, densification GPS, puis expositions freinage/traction.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 07h45 | 71 % | +0 pt | V143 : 18 tours réels sur 3 circuits ; 272 tests CI ; Render live |

| 21/12/2026 07h20 | 71 % | +0 pt | V144 Australie : 6 tours secs, 150 GPS/tour, RMSE 10,96 m ; 275 tests réussis ; [run 50750138693](https://github.com/arnorafter/jeu-f1/actions/runs/50750138693) ; PR #4 fusionnée |


## Relevé de reprise — 21/12/2026 08h42 (Europe/Paris)

**Circuit maintenu : Australie / Albert Park uniquement.**

**Progression cumulée : 71 % · delta +0 point.** Les outils de mesure progressent, mais les chronos de production et les coefficients de calibration restent non validés.

### V145 — car_data réelles décodées et associées aux six tours
- Source originale retrouvée dans la bibliothèque : `TELEMETRIE_F1_RESULTATS_2.zip`, séance de qualification Australie 2024.
- Six tours identiques aux références V144 : pilotes 1 (tour 20), 55 (17), 11 (21), 16 (14), 4 (18), 81 (17).
- 284 à 295 mesures originales car_data par tour. Les canaux vitesse, frein, accélérateur et rapport sont conservés sans interpolation.
- Intervalles supérieurs à 0,75 s exclus pour ne pas fabriquer de valeurs pendant les pertes de télémétrie. Couverture intégrée : 97,35 % à 98,59 % du tour.
- Moyennes par tour : frein actif **8,921 s** ; accélérateur >=95 **53,897 s** ; proxy traction (accélérateur >=95 et vitesse <200 km/h) **3,870 s**.
- GitHub Actions [run 50752499231](https://github.com/arnorafter/jeu-f1/actions/runs/50752499231) : **281 tests réussis**. PR [#5](https://github.com/arnorafter/jeu-f1/pull/5) fusionnée (commit `40e877b8e5558593167bb50813b35292fe99b976`).

### V146 — GPS à pleine résolution sur les mêmes six tours
- 1 809 positions Location OpenF1 originales au total : 290 à 307 par tour, au lieu des 150 positions du pilote V144.
- Alignement recalculé avec 300 points : RMSE **10,958 m** ; erreur moyenne de projection par tour entre **5,71 et 5,96 m**.
- Le RMSE géométrique est presque identique à V144 (10,955 m) : la densification n'améliore donc pas sensiblement l'ajustement global, mais affine le rattachement temporel des car_data aux portions.
- Les expositions globales restent identiques, car les mêmes mesures car_data sont utilisées. La ventilation V146 par catégorie est remplacée pour l'analyse finale par l'allocation plus précise V147.
- GitHub Actions [run 50753302367](https://github.com/arnorafter/jeu-f1/actions/runs/50753302367) : **284 tests réussis en 31,06 s**. PR [#6](https://github.com/arnorafter/jeu-f1/pull/6) fusionnée (commit `04e9aec89f0b45c2a6f9167031a91456d4450d16`).

### V147 — allocation exacte des expositions sur les portions physiques
- V147 était déjà présent sur `main` ; j'ai activé son test dans le workflow V86 et vérifié ses résultats sur les six tours réels.
- Chaque intervalle car_data est projeté dans le repère du circuit, puis réparti au prorata de la distance entre les portions V132 traversées. Pas de double comptage ; 88 portions physiques existantes.
- Les six pilotes sont comparés sur **80 portions communes**. Couverture car_data 97,35 % à 98,59 % ; 1,04 s d'interruption exclue sur cinq tours et 1,84 s sur celui du pilote 16.
- Ventilation moyenne des expositions (sur le temps effectivement couvert, pas sur la totalité officielle du tour) :

| Catégorie | Frein actif | Faible accélérateur (<50 %) | Accélérateur moyen | Vitesse moyenne |
|---|---:|---:|---:|---:|
| Lignes droites | 9,50 % | 7,71 % | 90,13 % | 264,2 km/h |
| Virages rapides | 6,15 % | 8,90 % | 88,72 % | 261,7 km/h |
| Virages moyens | 12,27 % | 20,70 % | 73,86 % | 214,3 km/h |
| Virages lents | 37,72 % | 72,89 % | 29,47 % | 166,9 km/h |

- Écarts observés au plus grand entre pilotes sur une portion : **0,359 s** (portion index 0), **0,326 s** (72), **0,278 s** (22), **0,247 s** (87), **0,239 s** (85). La signature diagnostique est le plus souvent « passage en courbe », parfois « freinage » ou « remise des gaz » ; ce classement est descriptif, pas une preuve de causalité.
- GitHub Actions [run 50754267693](https://github.com/arnorafter/jeu-f1/actions/runs/50754267693) : **288 tests réussis en 32,73 s**. PR [#8](https://github.com/arnorafter/jeu-f1/pull/8) fusionnée (commit `7ff68d0207a7239a49960cfb591408a0e34ad267`).

### Précautions et suite
- Les expositions freinage/accélérateur restent superposées aux quatre catégories physiques ; elles ne s'ajoutent jamais au chrono.
- Les signatures V147 décrivent les écarts observés sur six tours de six pilotes, pas une loi universelle ni une estimation causale des secondes perdues.
- Aucune vitesse V132, coefficient moteur/châssis, pondération 10/45/45, réglage, règle sportive ou donnée de simulation n'a été modifié. Aucun déploiement Render n'est requis pour ces utilitaires hors production.
- Étape suivante, toujours Australie : élargir l'échantillon à plusieurs tours secs par pilote pour mesurer la stabilité intra-pilote et distinguer un style régulier d'un tour atypique.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 08h50 | 71 % | +0 pt | V145/V146 six tours réels ; V147 80 portions communes, 288 tests CI ; PR #5, #6 et #8 fusionnées |


## Relevé de reprise — 21/12/2026 08h58 (Europe/Paris)

**Tête de main vérifiée :** 0c99f7db1ed9f9f582ad4f3fd480ab6ec01eb2cb (dernier commit 07h49 UTC / 08h49 Paris). Les commits V145, V146 et V147 des autres discussions sont bien intégrés sur cette branche.

**Progression cumulée : 71 % · delta de cette heure : +0 point.** Aucun pourcentage par bloc n'est calculé : le registre de tâches pondérées et ses dénominateurs ne sont toujours pas définis dans le dépôt. La validation de télémétrie de recherche ne constitue pas un gain de complétude du moteur jouable.

Barre cumulée : 🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
- Vert #00D65A : 71 % réalisés.
- Bleu #008CFF : analyse multi-tours Australie à lancer.
- Jaune #FFE600 : autres travaux non livrés.
- Orange #FF7900 : la comparaison V147 reste limitée à un tour par pilote ; stabilité intra-pilote non démontrée.
- Rose #FF35A8 : aucun blocage humain identifié.
- Delta pointillé : ···· +0 pt — aucun nouveau point de progression globale acquis.

### Dernière preuve confirmée
- V147 exact : **288 tests réussis en 41,56 s**, GitHub Actions [run 50754428786](https://github.com/arnorafter/jeu-f1/actions/runs/50754428786), commit testé 7ff68d0207a7239a49960cfb591408a0e34ad267.
- Les 6 pilotes sont comparés sur 80 portions physiques communes ; 88 portions existantes sont conservées. Les pertes de télémétrie supérieures à 0,75 s sont exclues.
- Les données disponibles dans le dépôt pour V144–V147 sont les six tours de référence appariés. L'inventaire de télémétrie du classeur projet décrit 12 séances de qualification 2024, mais l'archive brute complète n'a pas été retrouvée dans la bibliothèque de fichiers consultée pendant cette reprise. Aucun tour supplémentaire n'est donc inventé ni ajouté.
- Aucun changement des chronos de production, vitesses V132, coefficients moteur/châssis, pondérations 10/45/45, réglages ou règles sportives.

### Chantier réellement examiné
Préparation de l'extension V147 à plusieurs tours par pilote sur Albert Park. La suite nécessite de retrouver/remettre à disposition l'archive brute complète de télémétrie (Location, car_data et laps), absente des résultats de recherche de la bibliothèque consultée. Le classeur d'inventaire confirme l'existence de la collecte de 12 qualifications, mais ne contient pas les mesures brutes exploitables.

**Prochaine action :** reprendre l'archive brute, inventorier les tours secs complets par pilote, puis créer une version additive V148 et ses tests de stabilité intra-pilote. Tant que les données brutes ne sont pas disponibles, ne pas fabriquer de dataset ni modifier la physique de production.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 08h58 | 71 % | +0 pt | V147 288/288 tests success ; run 50754428786 ; V148 multi-tours bloqué par l'absence de l'archive brute complète dans la bibliothèque consultée |


## Reprise des archives brutes télémétrie — 21/12/2026 13h51 (Europe/Paris)

**Rectification du relevé de 08h58 :** les archives brutes n'étaient pas absentes. Elles ont été retrouvées dans la bibliothèque du projet, puis matérialisées et inspectées. Elles fournissent bien les données nécessaires à la suite V148.

- `DONNEES_F1_COMPLETES_RESULTATS.zip` : 47 146 705 octets ; SHA-256 `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10` ; 1 665 entrées ; 18 circuits ; 78 séances inventoriées.
- `TELEMETRIE_F1_RESULTATS.zip` : 50 778 196 octets ; SHA-256 `75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de` ; 12 qualifications 2024 avec drivers, laps, car_data et location.
- Manifeste et politique de source ajoutés à GitHub : `data/source_archives/manifest.json`, `data/source_archives/README.md`; Git LFS configuré dans `.gitattributes`.
- **Réserve :** les deux ZIP originaux restent dans la bibliothèque, ils ne sont pas encore poussés comme objets binaires dans GitHub car le connecteur disponible ne prend en charge que les fichiers texte UTF-8 et pas le transport Git LFS. Le manifeste ne prétend pas le contraire. Ils sont néanmoins accessibles pour analyse et doivent être utilisés comme sources brutes.
- La première archive contient 15 lignes de qualification inventoriées; certaines ont des flux GPS/car_data en erreur ou absents. La seconde fournit 12 séances de qualification avec les quatre flux principaux. Ne pas additionner les doublons.

**Progression cumulée : 71 % · delta : +0 point.** La récupération et l'indexation des sources ne constituent pas encore une livraison de moteur jouable. Aucun changement de chronos, coefficients, pondérations 10/45/45, réglages ou règles sportives.

### Travail lancé dans cette reprise
- Source : les deux archives originales, et non uniquement les six tours du pilote V147.
- Livrable de suivi : manifeste de provenance, checksums, couverture, politique de dédoublonnage et configuration Git LFS.
- Suite immédiate : V148 doit inventorier les tours secs complets par pilote sur les 12 qualifications, réutiliser les données de l'archive globale pour compléter les autres séances, et conserver les exclusions qualité. Les mesures ne seront pas injectées dans les chronos de production avant validation multi-circuits.


## Relevé horaire — 21/12/2026 20h59 (Europe/Paris)

**Tête de main vérifiée au relevé :** `a3f2807e8e5a6d795b83fe8eddbc73414f819bb6`. Les changements V148–V152 présents avant cette exécution ont été conservés.

**Progression cumulée : 71 % · delta de cette heure : +0 point.** Le nouveau protocole V153 est committé mais sa CI est encore en attente ; aucun point de progression ne peut être crédité avant validation.

Barre cumulée segmentée (24 segments) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
- Vert #00D65A : 71 % réalisés.
- Bleu #008CFF : comparaison chronométrique expérimentale des 18 pilotes dans des conditions voiture identiques (V153), CI en attente.
- Jaune #FFE600 : séparation des effets pilote/circuit, calibration multi-circuit validée et raccordement complet du week-end jouable.
- Orange #FF7900 : V40/V41 restent exploratoires ; le temps produit par la course pleine grille inclut des interactions de position/dépassement et ne sépare pas encore les effets propres aux pilotes.
- Rose #FF35A8 : aucun blocage humain critique identifié.
- Delta pointillé : `···· +0 pt` — code et test V153 ajoutés, mais aucune preuve CI terminée à cette heure.

### Travail réellement effectué
- V153 ajoute une expérience pleine grille sur l'Australie : 18 pilotes officiels, même chrono de base voiture, carburant, pneus, stratégie d'arrêt, équipe et variation de rythme ; graine fixe.
- Les temps de chacun des dix tours, le cumul sur dix tours et l'écart au plus rapide sont conservés par pilote.
- Aucun coefficient note→secondes, aucune règle sportive gelée et aucun paramètre de production ne sont modifiés.
- Commits : `99d533478aadccb082af64abb0363de2aa59132e` (module), `89ef65ff975bd6b8871f98bf37d536ae664c154e` (tests), `c8cbd6af1ccf5558b1463c216885bf3d2cd1a66d` (documentation), `a3f2807e8e5a6d795b83fe8eddbc73414f819bb6` (intégration CI).
- GitHub Actions V86 run [50886384825](https://github.com/arnorafter/jeu-f1/actions/runs/50886384825) déclenché, statut queued au dernier contrôle ; aucune réussite annoncée.

**Chantier lancé :** V153 — comparaison contrôlée des 18 pilotes dans une simulation complète à voiture identique.

**Étape suivante :** contrôler le run 50886384825 et exploiter son tableau de résultats par pilote ; si le test échoue, corriger V153 sans toucher aux règles validées.


## Relevé horaire — 21/12/2026 21h01 (Europe/Paris)

**Tête de départ vérifiée :** `a3f2807e8e5a6d795b83fe8eddbc73414f819bb6`. Les changements V153 de la précédente exécution sont conservés.

**V153 — validation confirmée :** GitHub Actions [run 50886384825](https://github.com/arnorafter/jeu-f1/actions/runs/50886384825), workflow V86, conclusion `success`. Le job de régression complet est terminé sans échec. La mention « queued » du relevé précédent est donc remplacée par cette preuve verte.

**Chantier réalisé dans cette exécution — V154 :** ajout d'une décomposition diagnostique des 18 pilotes à partir du même scénario seedé que V153. Le nouveau rapport expose, pour chaque pilote, les dix chronos, les modes de conduite observés, la position moyenne avant tour, le cumul des deltas physiques intégrés, l'usure des pneus et l'état moteur final. Il garde explicitement les interactions de grille et de trafic : ces mesures ne sont pas présentées comme des effets causaux isolés.

- Code : `V154/f1_driver_response_decomposition_v154.py`.
- Tests : `V154/test_f1_driver_response_decomposition_v154.py` — quatre tests ciblés ajoutés.
- Commits : `56bca71129ad2cf20daeb824aa23909fc564fefb` (module), `7a4c5b5f716879c80ac3989fdcdcb9e623e3448f` (tests), `a369a9f17c2838b657384e1939c987d5aafac832` (intégration workflow).
- Le workflow V86 inclut V154 dans ses filtres, son PYTHONPATH et sa commande pytest. La nouvelle exécution CI doit encore terminer avant de qualifier V154 de validé.

**Progression cumulée : 71 % · delta de cette heure : +0 point.** V154 est une mesure diagnostique hors production ; elle n'achève pas encore une tâche du moteur jouable. Aucun delta de progression n'est donc crédité.

Barre cumulée segmentée (24 segments) :
🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟦🟨🟨🟨🟨🟨🟨
- Vert `#00D65A` : 71 % réalisés.
- Bleu `#008CFF` : V154, décomposition des réponses pilote — CI en attente.
- Jaune `#FFE600` : raccordement complet des week-ends jouables, interface de gestion et progression de saison.
- Orange `#FF7900` : V153/V154 restent couplés aux interactions de grille ; ils ne fournissent pas encore une conversion isolée note→secondes.
- Rose `#FF35A8` : aucun blocage humain critique identifié.
- Delta pointillé : `···· +0 pt` — aucun nouveau point de progression globale acquis.

**Progression par bloc :** non chiffrée dans ce relevé, car le dépôt ne contient pas de registre exhaustif de tâches pondérées et de dénominateurs par bloc. Aucun pourcentage par bloc n'est inventé.

**Chantier lancé :** V154 — décomposition mesurée de la réponse des pilotes sur 18 voitures identiques, sans toucher aux paramètres gelés.

**Étape suivante :** contrôler le run V86 déclenché par le commit d'intégration V154 ; exploiter les métriques par pilote si la CI est verte, puis reprendre le raccordement des stratégies/week-ends et de l'interface de gestion jouable.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 21h01 | 71 % | +0 pt | V153 CI success ; V154 module + 4 tests ajoutés, workflow raccordé, CI V154 en attente |


## Validation CI V154 — 21/12/2026 21h02 (Europe/Paris)

- GitHub Actions [run 50886811682](https://github.com/arnorafter/jeu-f1/actions/runs/50886811682), workflow V86, conclusion `success`.
- Le job de régression complet a exécuté **313 tests réussis en 37,13 s**, dont les quatre tests V154.
- Commit d'intégration workflow : `a369a9f17c2838b657384e1939c987d5aafac832`.
- Les fichiers V154, le workflow et le tableau de bord ont été relus sur `main` après commit.
- Le diagnostic couvre 18 pilotes et 180 tours simulés. Il expose les modes de conduite et les mesures physiques observées, sans prétendre isoler causalement l'effet pilote.
- Aucun changement des règles, coefficients, pondérations 10/45/45, réglages ou valeurs de production.

**Progression cumulée : 71 % · delta : +0 point.** La livraison V154 est vérifiée techniquement mais reste un outil de diagnostic, pas une fonctionnalité jouable terminée.

**Chantier clôturé :** V154 — décomposition diagnostique des réponses pilote, CI verte.

**Étape suivante :** reprendre le raccordement opérationnel des stratégies et des week-ends, puis leur exposition dans l'interface de gestion ; ne pas convertir les observations V154 en coefficients sans validation explicite.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 21/12/2026 21h02 | 71 % | +0 pt | V154 validé, 313 tests CI réussis ; run 50886811682 ; aucun changement de règles de production |


## Synchronisation de reprise — 24/12/2026 13h28 (Europe/Paris)

**Tête de main contrôlée :** `40874512fc00c4c3ad04ec139da8f2f5fe1f7a03` (dernier commit repéré sur main : ajout du workflow spatial V186). Le point de comparaison antérieur `b5e2d416e2288ce1e5f915f0697da837c6b84595` est derrière main de 26 commits, sans divergence. Les commits postérieurs des autres discussions sont donc à conserver.

**État du tableau de bord :** ce fichier n'avait plus été actualisé depuis le relevé V154 du 21/12. Son chiffre de 71 % est un relevé historique, pas une mesure courante certifiée. Le référentiel central daté du 22/12 ne publie aucun pourcentage global et précise que les tâches de chronométrie/calibration n'ont pas de dénominateur commun vérifié. Aucun pourcentage par bloc ne peut donc être calculé honnêtement à cette reprise.

**Barre de progression :** non recalculable à partir du registre actuel. La barre historique 71 % ci-dessus est conservée à titre d'archive, sans la présenter comme l'état actuel. Delta acquis et prouvé dans cette reprise : `···· +0 pt`.

**Travail de synchronisation réellement effectué :**
- Relecture de `SUIVI/CONTINUITE_INTER_DISCUSSIONS.md` et de ce tableau de bord sur `main`.
- Contrôle des commits récents et comparaison : main a avancé de 26 commits depuis `b5e2d416`; les changements V183–V186 présents sur main ne doivent pas être écrasés.
- Relecture de `SUIVI/ETAT_CENTRAL_CHRONOMETRIE_18_PILOTES.md` : les PR #40–#44 sont des branches de recherche non fusionnées ; V184 a des collectes télémétriques échouées ; V185 ne peut pas être accepté sur son rapport pré-calculé ; V186 est une reconstruction qui ne reproduit pas encore les volumes V178.
- Contrôle du workflow `.github/workflows/v186-acceleration-mastery-spatial.yml` : le déclencheur push cible la branche `v186-reconstructed-six-feature-engine` et le job checkout explicitement cette branche. Le commit de workflow présent sur main ne constitue donc pas une exécution validant le contenu de main ; aucun run push n'est associé au SHA contrôlé.

**Livraison moteur de course :** aucune modification de code ni de règle sportive n'est revendiquée dans ce relevé. La feuille de route 54–67 et son tableau maître ne sont pas retrouvés dans les documents synchronisés consultés sur main ; les tâches ne sont donc ni reclassées ni déclarées terminées. Aucune règle validée n'a été modifiée.

**Chantier lancé :** réconciliation du registre commun avec l'état réel de main et séparation des preuves validées des recherches non fusionnées.

**Étape suivante :** retrouver le tableau maître 54–67 réellement présent sur main, puis reprendre la première tâche de course encore ouverte à partir de son code et de ses tests. Ne pas commencer le moteur graphique.


## Livraison horaire — 24/12/2026 14h04 (Europe/Paris)

**Tête de main au départ :** `b36215295a10147e484a44ebec6d2564856e5447`. Les commits documentaires des autres discussions (12h30 UTC) ont été conservés. Après cette livraison, tête de main contrôlée : `6646eb352609b2904408310a0b80c674b7da9456`.

**Tableau maître retrouvé :** `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx`, onglet « Suivi global ». Les tâches 54–67 correspondent bien au chantier course indiqué dans la demande. La tâche 54 (départ/grille) est « Non commencé » dans le classeur ; la tâche 55 (moteur tour par tour) est « En cours ». Les tâches 56–64 sont documentées comme mécaniques définies, avec calcul/implémentation encore à réaliser selon les commentaires ; la tâche 65 (classement/points) et 67 (rapport) sont non commencées ; la tâche 66 (rythme) est marquée « Fait » mais reste à vérifier en test.

**Chantier livré — V187, première sous-partie de la tâche 54 :** construction déterministe de la grille de 18 voitures à partir de l'ordre final de qualification déjà établi.
- Module : `V187/f1_starting_grid_v187.py`.
- Tests : `V187/test_f1_starting_grid_v187.py` (7 cas de test, dont ordre exact, roster complet, doublons, positions invalides et source incorrecte).
- Documentation : `V187/README_V187.md`.
- Le workflow V86 a été raccordé à V187 : déclencheurs push/PR, PYTHONPATH et commande pytest.
- Commits : `7a9b377434ec8903278a5fe9feeff812a528119f` (module), `1b5ba5107058dabe35acccb74571295bf5983c85` (tests), `6613659f868acba6f056fbcd908b5a6ad8ca5df2` (README), `bff9828be6a5bd75580cbe9ff50d5a2b7bfe69c2` / `943daa244317bf4ecf983f7fb74cd488be9eda9e` / `6646eb352609b2904408310a0b80c674b7da9456` (raccordement CI).
- GitHub Actions : run `51591357585`, workflow V86, statut `queued` au contrôle. La livraison n'est pas encore déclarée CI-validée.

**Limites conservées volontairement :** V187 ne simule pas encore tour de formation, feux, réaction au départ, envol ni incidents de départ. Le classeur ne donne pas les séquences/paramètres détaillés nécessaires ; aucune règle ou probabilité n'a été inventée. La tâche 54 reste donc partiellement en cours, non terminée.

**Progression :** aucun pourcentage global ou par bloc recalculé : le dénominateur pondéré commun n'est pas vérifié. Delta global acquis : `···· +0 pt` (aucune tâche complète clôturée). Le 71 % visible dans les anciens relevés reste historique, pas un cumul actuel certifié.

**Barre de progression :** non recalculable de façon fiable à cette reprise ; aucun segment chiffré n'est ajouté artificiellement. Palette conservée : vert `#00D65A` réalisé, bleu `#008CFF` en cours, jaune `#FFE600` pas commencé, orange `#FF7900` difficulté, rose `#FF35A8` critique.

**Chantier lancé :** V187 — formation de grille stricte depuis le classement de qualification.

**Étape suivante :** attendre la CI V86 de V187 ; puis compléter la tâche 54 uniquement à partir d'une spécification explicite de la procédure d'envol. En parallèle, reprendre la première dépendance non bloquée du moteur tour par tour V91/V101/V127. Aucun travail graphique.


### Complément CI V187 — 24/12/2026 14h09 (Europe/Paris)

- Le premier run V86 `51591357585` s'est terminé en échec. L'API GitHub ne fournit pas les étapes ni les logs (job retourné sans steps/logs, endpoint de logs BlobNotFound) ; la cause du run ne peut donc pas être attribuée à V187 sur cette seule preuve.
- Le job a été relancé : tentative 2, job `159457973868`, statut `queued` au contrôle.
- Exécution locale reproductible du seul module V187 : `PYTHONPATH=/tmp/v187 python -m pytest -q` — **8 tests réussis** en 0,07 s. Cette preuve cible confirme le module et les tests V187, mais ne remplace pas la régression GitHub globale.
- Aucun pourcentage de tâche n'est crédité avant la CI globale verte. Tâche 54 reste partiellement en cours ; tour de formation/envol/incidents toujours hors implémentation faute de spécification détaillée.


### État final CI V187 — 24/12/2026 14h10 (Europe/Paris)

- La tentative 2 du run V86 `51591357585` est également terminée en échec. Les deux tentatives ne fournissent aucun log/étape exploitable via l'API ; la cause reste indéterminée.
- Les 8 tests V187 ciblés passent localement. Le contrôle de régression complet reste non validé ; ne pas fusionner/annoncer V187 comme terminé.
- Delta global maintenu à +0 pt. Aucun statut de tâche n'est marqué « Fait ».


## Synchronisation complète du moteur de course — 24/12/2026 15h43 (Europe/Paris)

**Tête de main contrôlée avant synchronisation :** `387429046a923a4c68cb3934d02b3829e7b9204b`.  
**Livraisons de synchronisation :**
- `fb2b71816a0692f6fe1df07543453a245a8ef37b` — correction du workflow de régression : V187 ajouté aux déclencheurs push, doublon retiré des chemins pull request.
- `0d8157feb14a514bfd877078fc72dbfc5a656aea` — création de `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md`, registre de synchronisation des 14 tâches de course.
- `2af6bd1fefd17a0b11624e6c11b7819498b4c8e3` — lien vers le registre ajouté au README.
- Les changements V187 et les PR de recherche V183–V186 sont conservés ; aucune PR exploratoire n'a été fusionnée.

**Référence de tâches retrouvée et contrôlée :** classeur `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx`, onglet « Suivi global ». Le statut « Fait » de ce classeur désigne une mécanique définie/validée, pas nécessairement son code. Le nouveau registre sépare donc statut de spécification et preuve logicielle.

**État moteur de course 54–67 :**
- 54 départ/grille : V187 ne couvre que la formation stricte des 18 places ; départ/envol reste partiel.
- 55 simulation tour par tour : V86/V91 constituent le socle, V101 ajoute l'injection événementielle, V127 le contexte incident ; l'intégration complète n'est pas validée.
- 56–64 : règles déjà définies conservées. Le registre identifie, tâche par tâche, ce qui est présent, partiel ou non prouvé en code ; aucun statut « Fait » logiciel n'est attribué par simple existence d'une spécification.
- 65 classement/points : V95 implémente le barème GP ; raccordement bout en bout avec abandons/pénalités reste à vérifier.
- 66 rythme : cible de 70 tours en 10–15 minutes non démontrée par les tests courts actuellement cités.
- 67 rapport : livraison complète non démontrée.

**Progression :** aucun pourcentage logiciel global certifié n'est recalculé : le classeur de référence est daté du 16/12, son estimation est une estimation de définition des tâches (Fait=100 %, En cours=50 %, Non commencé=0 %) et ne mesure pas l'intégration logicielle actuelle. Pour les tâches 54–67, **0/14 n'est déclaré entièrement terminé et validé de bout en bout dans ce relevé** ; plusieurs sous-fonctions existent, elles sont détaillées dans le registre. Delta logiciel certifié : `···· +0 pt`.

**Barre de statut (sans faux pourcentage) :**
- Vert `#00D65A` : aucune tâche 54–67 clôturée de bout en bout dans ce relevé.
- Bleu `#008CFF` : tâches 54 et 55 partiellement implémentées ; plusieurs sous-systèmes 56–65 disposent de composants mais restent à intégrer/vérifier.
- Jaune `#FFE600` : tâche 67 et validations de sortie non réalisées.
- Orange `#FF7900` : régression globale V187 en échec, logs inaccessibles ; le workflow a été corrigé mais aucun nouveau run n'est encore remonté.
- Rose `#FF35A8` : aucun blocage nécessitant actuellement une intervention humaine identifiée.

**Tests et CI :** les 8 tests ciblés V187 sont consignés comme réussis dans l'historique ; le run global `51591357585` a échoué deux fois sans logs accessibles. Le workflow corrigé a été relu sur main ; aucun run n'était encore associé au commit correctif lors du contrôle. Aucune validation CI verte n'est revendiquée.

**Chantier réellement effectué :** synchronisation du registre, correction du déclencheur CI, mise à jour des liens de référence. Aucun changement de règle sportive ni de moteur graphique.

**Prochaine action de fond :** reprendre la tâche 55 en inspectant les contrats V86/V91/V101/V127, identifier le premier point d'intégration manquant qui peut être implémenté sans inventer de règle, puis ajouter les tests de bout en bout. Le départ V187 reste à compléter à partir des paramètres historiques validés.



### Complément de synchronisation — automatisation et contrôle CI, 24/12/2026 15h45 Europe/Paris

- Automatisation « Suivi progression jeu F1 » réactivée, cadence horaire conservée, fuseau Europe/Paris. Son instruction impose désormais la lecture préalable du registre `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md` en plus de la continuité et du tableau de bord.
- Exécution immédiate demandée après réactivation ; le travail de cette conversation reste le point de contrôle visible.
- Le commit CI `fb2b71816a0692f6fe1df07543453a245a8ef37b` a bien déclenché le run GitHub Actions `51607116687`, mais celui-ci a échoué. Le job `159509908808` est terminé en échec ; l'API renvoie BlobNotFound pour les logs. Aucune cause technique n'est donc attribuée au code ou au workflow.
- Tête de main contrôlée après les livraisons documentaires : `046708d6c87395efa1169a722387304d587e97d9`.
- Delta de progression logicielle certifiée : `···· +0 pt`. Le correctif CI est livré, mais sa régression reste rouge/non diagnostiquable. Aucune règle modifiée.

**Prochaine action :** obtenir un diagnostic exploitable du run V86 (logs GitHub indisponibles), puis reprendre la première intégration manquante de la tâche 55 avec tests de bout en bout. Le moteur graphique reste interdit.



## Relevé de travail — 24/12/2026 15h48 (Europe/Paris)

**Chantier : tâche 55 — validation longue de la boucle V127/V101/V91.**

- Ajout candidat sur branche `work/v127-70-lap-integration-qa`, commit `837c1bbb20fedb64e83a3f022d08e9b4b5f510f5`, PR brouillon [#47](https://github.com/arnorafter/jeu-f1/pull/47).
- Le test ajouté exécute une course synthétique de **70 tours × 18 voitures** et vérifie les snapshots précédents, les journaux physiques, les décisions de contrôle et les 18 arrêts planifiés. Il ne définit aucune probabilité, politique de production ou règle sportive.
- GitHub Actions V86 : run [51607907627](https://github.com/arnorafter/jeu-f1/actions/runs/51607907627), **échec**. Le run parallèle associé au commit est également en échec ; les jobs ne renvoient ni étapes ni logs exploitables. Cause indéterminée.
- La PR reste ouverte en brouillon et **n'est pas fusionnée**. Le test n'est donc pas encore une preuve acceptée sur `main`.
- **Progression moteur certifiée : +0 pt**. Aucun pourcentage ni statut de tâche n'est promu sur la base d'un test en échec.
- Aucun changement de règle, coefficient, pondération ou moteur graphique.

**Prochaine action :** obtenir un diagnostic exploitable du workflow (ou reproduire le job dans un environnement contrôlé), corriger la cause réelle, puis exécuter et valider le test 70 tours avant fusion.

 
## Reprise — 24/12/2026 15h53 (Europe/Paris)

**Tâche 55 — diagnostic de la validation longue V127.**

- Relecture préalable effectuée des trois références communes sur `main`. Tête au début de la reprise : `33b03c0edc6f4c3ae4e79d280a8946d4a02177f9`.
- Relecture du contrat V127/V101/V91 : le callback de contexte est bien appelé au début de chaque tour et reçoit les standings, le journal physique et les arrêts du tour précédent. Le moteur V101 transmet le booléen Safety Car renvoyé à la physique du tour courant.
- Le test long candidat est cohérent avec les interfaces visibles : 18 voitures obligatoires, un arrêt Soft planifié au tour 35 par voiture, deux composés utilisés, dépendances incident et politique Safety Car explicitement injectées.
- Nouvelle tentative du job échoué de la PR #47 : run 51607907627, tentative 2. Échec à nouveau. GitHub renvoie une liste d'étapes vide et BlobNotFound pour les logs du job 159515426285. L'échec semble se produire avant qu'un diagnostic de pas d'exécution soit disponible ; cause non prouvée.
- La PR #47 reste brouillon, ouverte, non fusionnée. Aucun changement de code moteur sur `main`.
- **Delta fonctionnel certifié : +0 pt.** Pas de promotion de tâche ni de pourcentage sur une CI rouge.
- L'automatisation horaire est toujours active ; prochain passage prévu à 16h00 Europe/Paris. Son dernier résultat consulté est historique et ne remplace pas le présent contrôle.

**Suite :** poursuivre le diagnostic de l'environnement Actions (job sans étapes/logs), sans modifier le moteur à l'aveugle. Une fois la CI exécutable, valider le test long ; ensuite seulement intégrer ou corriger le code selon les résultats.


## Relevé de travail — 24/12/2026 16h00 (Europe/Paris)

**Tâche 55 — diagnostic du lancement GitHub Actions pour la validation V127 longue.**

- Relecture des trois documents de synchronisation effectuée ; tête de `main` au contrôle : `e886a55d618badcdabfe1e78c90c4c1963402a20`.
- PR #47 : ouverte, brouillon, non fusionnée ; branche `work/v127-70-lap-integration-qa`, commit candidat `837c1bbb20fedb64e83a3f022d08e9b4b5f510f5`. Sa base est `2e5ca7c706ede6d6c22c1794579056a5b20c9126`, antérieure à la tête main actuelle.
- Run Actions `51607907627`, deux tentatives en échec. Tentative 1 : job `159512566058`, 7 secondes ; tentative 2 : job `159515426285`, 8 secondes. Dans les deux cas, `steps=[]`, `runner_id=0`, aucun runner nommé et logs indisponibles. Le workflow lui-même est actif.
- Conclusion limitée aux preuves : le job échoue avant l'exécution des étapes sur runner. La cause racine GitHub n'est pas visible via l'API ; impossible d'attribuer l'échec au code ou à un quota précis.
- **Progression moteur certifiée : +0 pt.** Test 70 tours toujours candidat, non exécuté/validé ; tâche 55 reste en cours. Aucun merge.
- Aucun changement de code, règle, coefficient, pondération ou graphisme lors de ce diagnostic.

**Prochaine action :** obtenir un lancement réel sur runner disponible, puis traiter la première erreur de test révélée. Ne pas relancer à l'aveugle et ne pas fusionner avant CI verte.


## Relevé de travail — 24/12/2026 16h02 (Europe/Paris)

**Tâche 55 — durcissement des assertions d'intégration V127 sur 70 tours.**

- PR #47 réalignée sur la tête de `main` ; ouverte, brouillon, non fusionnée ; état de fusion calculable (`mergeable=true`).
- Commit candidat : `c940b91695c965e7fc4ec0e3cd6355fe5bbe9c6d`.
- Test renforcé : contrôle des 70 frontières de tour, complétude et unicité des 18 standings et des 18 lignes physiques précédentes, cohérence du numéro de tour, présence des 18 arrêts au tour 35, passage au composé Soft, carburant restant non négatif et classement final de 18 voitures sur 70 tours avec un arrêt chacune.
- Deux exécutions créées (push `51610596801`, PR `51610604311`) : échec toutes deux en 5–6 secondes avant étapes. Détail GitHub : `steps=[]`, `runner_id=0`, aucun runner/runner group attribué. Le code de test n'a donc toujours pas été exécuté par Actions.
- **Progression fonctionnelle certifiée : +0 pt.** La qualité de l'acceptance test progresse, mais pas de progression du moteur créditée sans exécution réussie. Aucun merge.
- Aucune règle, coefficient, pondération ni graphisme modifié.

**Suite :** faire exécuter les tests sur un runner disponible ou reproduire le workflow avec l'archive runtime complète. Ne pas relancer à l'aveugle et ne pas fusionner avant CI verte.


## Relevé de travail — 24/12/2026 16h04 (Europe/Paris)

**Tâche 55 — contrôle postérieur des exécutions V127 longue durée.**

- Synchronisation relue avant action : continuité, tableau horaire et registre 54–67 sur `main`. Tête de départ vérifiée : `69fa00260ab5967daa6c9abdf43c8ccfdab9325d`.
- Contrôle frais de PR #47 : toujours ouverte, brouillon, non fusionnée ; commit candidat `c940b91695c965e7fc4ec0e3cd6355fe5bbe9c6d`. La base enregistrée par GitHub est antérieure à la tête actuelle de `main` ; aucune modification de base ni fusion n'est faite dans ce relevé.
- Dernier run V86 PR `51610604311` : échec. Son job `159521629232` est terminé en échec avec `runner_id=0`, `steps=null` et aucune URL de logs. Le run push associé `51610596801` est également en échec. Cela confirme à nouveau un échec avant disponibilité d'un runner ; aucune erreur Python du test n'est observée et aucune cause racine côté code ne peut être affirmée.
- Les interfaces V127/V101/V91 et le test long candidat ont été relus sur leurs sources actuelles. Aucun défaut démontré ne justifie une modification de code à l'aveugle. Le test de 70 tours n'a toujours pas été exécuté par CI ; les 8 tests V187 ciblés antérieurs ne couvrent pas ce chantier.
- **Progression fonctionnelle certifiée : +0 pt.** Tâche 55 reste en cours ; aucun merge, aucune règle sportive modifiée, aucun travail graphique.
- **Blocage technique précis :** les jobs GitHub Actions sont terminés avant attribution d'un runner (`runner_id=0`, aucune étape, logs indisponibles). Une exécution sur runner réellement attribué ou une reproduction locale avec l'archive runtime complète est nécessaire pour obtenir une erreur testable.

**Chantier lancé :** vérification du contrat et de l'état CI du test d'intégration 70 tours × 18 voitures.

**Étape suivante :** reprendre dès qu'un runner est attribué ; sinon reproduire le workflow complet dans un environnement local disposant de `F1_Race_Physics_V57_research_package.zip`. Ne pas fusionner PR #47 avant exécution réussie et régression V86 verte.


## Relevé complémentaire — 24 décembre 2026, 16h15 (Europe/Paris)

- **Tâche 55 : toujours en cours ; delta certifié : +0 point.**
- PR #47 conserve le test d'intégration synthétique 70 tours × 18 voitures, tête `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4`.
- Relance du job acceptée ; run `51611838980`, job `159538562478` : terminé en échec avant toute étape (`steps=null`, aucun log disponible). Le test Python n'a donc pas été lancé ; aucune conclusion sur sa réussite ou son échec fonctionnel.
- Archive runtime du dépôt vérifiée : 186 092 octets décodés, 147 entrées. Cette vérification confirme la présence de l'archive, pas l'exécution du moteur.
- Aucun changement des règles, coefficients, moteur ou interface. PR non fusionnée ; aucune progression fonctionnelle revendiquée.
- **Prochaine action :** résoudre l'absence de runner par une exécution réelle non payante ou une reproduction locale complète, puis corriger uniquement les erreurs reproduites.


## Travail de développement — 24/12/2026

**Tâche 55 — intégrité des données inter-tours V127.**

- Ajout dans l'adaptateur V127 du contrôle d'identité des 18 voitures entre classement et registre physique du tour précédent.
- Détection ajoutée des voitures manquantes/dupliquées, des identifiants désalignés et des événements d'arrêt au stand invalides ou dupliqués.
- Commit `6c0f554b7848668ecd1e4dbda3620473da25d60d`, PR #47 actualisée.
- Le test 70 tours × 18 voitures couvre ce chemin, mais l'exécution CI n'a toujours pas lancé d'étape ; aucune réussite de test ni progression fonctionnelle certifiée n'est revendiquée à ce stade.


## Correction V127 — 24 décembre 2026, 16h41 Europe/Paris

- Reprise effectuée après relecture des trois documents de continuité et contrôle de la PR #47.
- Un défaut concret a été repéré dans le nouveau contrôle d'identité : au tour 1, le moteur fournit normalement des instantanés précédents vides, mais le contrôle exigeait déjà les 18 identifiants. Cela aurait rejeté toute course dès son premier tour.
- Correction appliquée sur `work/v127-70-lap-integration-qa`, commit `d4d419228a4f526c6fe59d6ca4b454826621b57a` : zéro voiture attendue dans les instantanés du tour 1 ; les 18 voitures sont exigées à partir du tour 2.
- Le test d'intégration existant couvre bien le premier tour vide et les tours suivants complets. Il n'a toutefois pas pu être exécuté : le run Actions `51617241777` se termine encore avant toute étape (`steps=null`, aucun log). Aucun résultat de test n'est revendiqué.
- PR #47 ouverte, non fusionnée. Aucun changement de règle sportive, coefficient, pondération ou visuel. Progression fonctionnelle certifiée : +0 pt tant que la régression n'a pas réellement tourné.
- Suite : obtenir une exécution réelle de la suite, puis poursuivre le raccordement des événements à la boucle physique.


## Durcissement des décisions Safety Car — 24 décembre 2026, 16hxx Europe/Paris

- Sur la branche de la PR #47, V127 valide maintenant aussi le format des références d'incidents renvoyées par la politique Safety Car : conteneur tuple obligatoire, identifiants non vides, chaînes de caractères et références uniques, puis contrôle d'appartenance aux incidents du tour courant.
- Deux tests ciblés ajoutés : rejet des références dupliquées et rejet d'un conteneur de type liste. Le test existant continue de couvrir la référence vers un incident inexistant.
- Commits : `eacf724e8a89945e55cf97b0178225af3240ca9d` (validation) et `106e912119eae67cbe3d6465a41a725e83482b75` (tests).
- PR #47 toujours ouverte, non fusionnée. Aucune exécution pytest observée pour le dernier commit ; aucun succès de test revendiqué. La progression fonctionnelle certifiée reste inchangée.
- Aucun paramètre sportif, coefficient, pondération ou règle de course modifié.
- Prochaine étape : obtenir un runner effectif, puis continuer le raccordement des décisions d'incident et Safety Car à la boucle physique.


## Durcissement V127 — 24 décembre 2026, 18h20 Europe/Paris

- V127 valide maintenant la structure des identifiants de voitures impliquées dans chaque incident : tuple obligatoire, chaînes non vides, identifiants uniques et voitures connues.
- Deux tests ciblés ajoutés : rejet d'une liste à la place du tuple et rejet d'une voiture dupliquée dans un même incident.
- Commits : `303e29d7a856f5a82b5c050d569bd0286388f487` (moteur) et `ef8713b54f531f913ad47f3ce9c3fcc8407738a1` (tests). PR #47 ouverte, non fusionnée.
- Aucun run de validation n'est encore associé au dernier commit ; aucun test n'est déclaré réussi. Progression fonctionnelle certifiée : +0 pt en attente d'exécution.
- Aucun changement de règle sportive, coefficient, pondération ou graphisme.


## Raccordement décision Safety Car → physique V127 — 24 décembre 2026, 18h25 Europe/Paris

- V127 ferme maintenant explicitement la boucle de contrôle : après la simulation V101, chaque tour doit présenter exactement une ligne de registre physique par voiture, et le drapeau Safety Car de chacune des 18 lignes doit être identique à la décision prise pour ce tour. Une désynchronisation fait échouer la course au lieu de produire un résultat incohérent.
- Test ciblé renforcé : la décision active du tour 3 doit apparaître sur les 18 lignes physiques du tour 3, et sur aucune autre ligne des cinq tours du scénario. Cela vérifie le passage effectif de la décision jusqu'au modèle physique V40/V41.
- Commits PR #47 : moteur `4e4f65d2a8c90cf41bf8fbc5e3cf552a80519dab`, test `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. PR ouverte, brouillon, non fusionnée.
- Aucun run CI associé au dernier commit à l'instant du contrôle ; test non déclaré réussi. Progression fonctionnelle certifiée : +0 pt en attente d'exécution.
- Aucune règle sportive, probabilité d'incident, durée Safety Car, pondération ou coefficient n'a été ajouté ou modifié.


## Relevé horaire — 24 décembre 2026, 22h57 (Europe/Paris)

**Cumul global conservé : 71 %** · **Delta horaire certifié : +0 point**.

Barre de suivi : 🟩 **71 % réalisé** (#00D65A) · 🟦 **tâche 55 en cours / prochaine preuve : exécution du test long** (#008CFF) · 🟨 tâches restantes non commencées selon leur dépendance (#FFE600). Aucun segment orange/rose n'est ajouté : le blocage observé est technique, sans preuve de défaillance du moteur.

### Travail réellement effectué
- Relecture des trois documents de référence sur `main`, contrôle de la tête `982a0ba2eccc8fcc493f94e3d7280d1e1f14d29a`, des commits récents, de la PR #47 et des derniers runs Actions.
- Vérification que le workflow V86 est actif et que la branche PR utilise `ubuntu-24.04` depuis le commit `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4`.
- Deux derniers runs contrôlés : [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250) et [51633847516](https://github.com/arnorafter/jeu-f1/actions/runs/51633847516). Les jobs se terminent avec `runner_id=0` et `steps=[]` ; aucun test Python n'a commencé.
- PR #47 reste en brouillon, non fusionnée ; tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. Aucun code moteur ou règle sportive modifié dans ce cycle.

### État par bloc
- **Tâche 55 — simulation tour par tour :** en cours, intégration test long non validée.
- **Tâche 54 et tâches 56–67 :** inchangées ; aucune tâche dépendante n'est promue.
- **Pourcentages détaillés par bloc :** non calculés, faute de dénominateurs pondérés exhaustifs dans le référentiel.

### Preuves et commits
- Tête de départ de `main` : `982a0ba2eccc8fcc493f94e3d7280d1e1f14d29a`.
- PR #47 : [branche et historique](https://github.com/arnorafter/jeu-f1/pull/47).
- Workflow V86 : [configuration](https://github.com/arnorafter/jeu-f1/blob/main/.github/workflows/v86-dependency-regression.yml), état actif.
- Runs en échec avant étapes : [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250) et [51633847516](https://github.com/arnorafter/jeu-f1/actions/runs/51633847516). Aucun résultat de test fonctionnel n'est revendiqué.
- Les documents continuité, tableau maître 54–67 et tableau horaire ont été synchronisés sur `main` dans ce cycle.

### Blocage et prochaine action
Le runner GitHub Actions n'est pas attribué malgré le pin `ubuntu-24.04`. Les données accessibles ne permettent pas d'identifier la cause racine ; aucun quota ou paramètre de facturation n'est supposé. Prochaine action : obtenir une exécution avec un runner effectif ou une reproduction locale complète de l'archive runtime, puis corriger les erreurs effectivement observées. Ne pas fusionner PR #47 avant test long et régression V86 verts.

**Chantier lancé :** diagnostic de l'exécution CI de la tâche 55 et synchronisation des preuves.
**Étape suivante :** exécuter et valider le test 70 tours × 18 voitures ; ensuite poursuivre l'intégration de la boucle de course.


## Relevé horaire — 24 décembre 2026, 23h56 (Europe/Paris)

**Cumul global conservé : 71 %** · **Delta horaire certifié : +0 point**.

Barre de suivi : 🟩 réalisé **71 %** (#00D65A) · 🟦 tâche 55 en cours / prochaine preuve : exécution réelle du test long (#008CFF) · 🟨 tâches dépendantes non commencées (#FFE600). Aucun nouveau segment orange ou rose n'est ajouté : aucune nouvelle difficulté fonctionnelle n'est démontrée.

### Travail effectué
- Relecture des trois documents canoniques sur `main`, vérification de la tête actuelle et des commits récents.
- Tête de `main` au contrôle : `62d65321d5741810e4a7cde031cb0c74c07b213e`.
- PR #47 vérifiée : ouverte, en brouillon, branche `work/v127-70-lap-integration-qa`, tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. La branche de PR est en retard de 27 commits de suivi sur `main` ; le diff de ces commits concerne uniquement les trois documents de synchronisation.
- Run le plus récent contrôlé : [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250), commit testé `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. Le job échoue avant attribution d'un runner : `runner_id=0`, `runner_name=""`, `steps=[]`. Aucun test Python n'a démarré.
- Aucun changement de code moteur ou de règle sportive effectué dans ce relevé ; aucune preuve de test n'est inventée.

### État par tâche
- **55 — simulation tour par tour :** en cours, test d'intégration 70 tours × 18 voitures non exécuté ; PR #47 non fusionnée.
- **54 et 56–67 :** statuts inchangés ; aucune tâche dépendante n'est promue.
- Progression fonctionnelle certifiée : **71 % cumulés, +0 point**. Les pourcentages par bloc ne sont pas recalculés sans dénominateurs pondérés exhaustifs.

### Blocage et prochaine action
Le workflow actif utilise déjà `ubuntu-24.04`, mais GitHub ne fournit toujours aucun runner ni aucune étape. L'API ne permet pas de déterminer la cause racine. Prochaine action : obtenir un runner effectivement attribué ou une reproduction locale complète avec l'archive runtime, puis exécuter le test long et la régression V86 avant toute fusion.

**Chantier lancé :** synchronisation des preuves et vérification de l'échec pré-runner de la tâche 55.  
**Étape suivante :** exécution réelle et validation du test 70 tours × 18 voitures ; aucune tâche dépendante ni aucun travail graphique avant cela.


## Relevé horaire — 25 décembre 2026, 07h53 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain de cette heure : +0 point certifié**.

Barre segmentée : 🟩 **71 % réalisé** (#00D65A) · 🟦 **tâche 55 en cours / prochaine preuve : exécution effective du test long** (#008CFF) · 🟨 tâches dépendantes non commencées (#FFE600). Aucun nouveau segment orange ou rose : aucune nouvelle difficulté fonctionnelle n'est démontrée.

### Travail réellement effectué
- Relecture sur `main` des documents `SUIVI/CONTINUITE_INTER_DISCUSSIONS.md`, `SUIVI/AVANCEMENT_HORAIRE.md` et `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md`.
- Vérification des commits récents ; tête de départ retenue : `2982adc4708e5b4182150ac7c88e021e8ec93171`.
- Contrôle du workflow V86 sur `main` : `runs-on: ubuntu-latest`. La configuration `ubuntu-24.04` rapportée antérieurement concerne la branche de travail de PR #47, pas le fichier de workflow actuel sur `main`. Aucune modification du runner n'a été faite sans diagnostic.
- Contrôle de PR #47 : ouverte, en brouillon. Runs `51633851250` et `51633847516` terminés en échec ; leurs jobs ne fournissent aucune étape ni aucun log (`steps=null`, `logs_url=null`). Le test 70 tours × 18 voitures n'a pas de preuve d'exécution.
- Les trois documents de suivi ont été synchronisés par ajouts append-only. Aucun code moteur ni aucune règle sportive modifiés.

### État par tâche
- **55 — simulation tour par tour :** en cours, intégration 70 tours × 18 voitures non validée.
- **54 et 56–67 :** statuts inchangés ; aucune tâche dépendante promue.
- **Cumul global : 71 %. Delta : +0 point.** Les pourcentages par bloc ne sont pas recalculés sans dénominateurs pondérés exhaustifs.

### Preuves et commits
- Tête de départ : `2982adc4708e5b4182150ac7c88e021e8ec93171`.
- PR #47 : https://github.com/arnorafter/jeu-f1/pull/47
- Workflow V86 sur `main` : https://github.com/arnorafter/jeu-f1/blob/main/.github/workflows/v86-dependency-regression.yml
- Runs sans étapes/logs : https://github.com/arnorafter/jeu-f1/actions/runs/51633851250 et https://github.com/arnorafter/jeu-f1/actions/runs/51633847516

### Blocage et prochaine action
Les métadonnées des runs ne permettent pas d'identifier la cause racine de l'échec pré-exécution. L'écart entre le workflow V86 de `main` (`ubuntu-latest`) et la configuration annoncée sur la branche PR (`ubuntu-24.04`) est désormais explicitement documenté ; il faut comparer la configuration réellement utilisée par le run avant toute modification. Ne pas activer de service payant et ne pas changer les règles.

**Chantier lancé :** synchronisation des preuves et clarification de la divergence de configuration CI entre `main` et PR #47.
**Étape suivante :** obtenir une exécution réelle du test 70 tours × 18 voitures, puis la régression V86 verte avant fusion ou promotion de la tâche 55.


## Relevé horaire — 25 décembre 2026, 08h00 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain de cette heure : +0 point certifié**.

Barre segmentée : 🟩 **71 % réalisé** (#00D65A) · 🟦 **tâche 55 en cours / prochaine preuve : exécution effective du test long** (#008CFF) · 🟨 tâches dépendantes non commencées (#FFE600). Delta nouvellement acquis : ···· +0 pt. Aucun segment orange/rose ajouté : aucune nouvelle défaillance fonctionnelle du moteur n'a été observée.

### Travail réellement effectué
- Relecture des trois documents canoniques et vérification de la tête de main : da4e9e6fb30275b168e6363e4701b5f2ffd0fc59.
- Comparaison de la tête main, de la base de PR #47 et de sa tête actuelle. main a avancé de 33 commits documentaires depuis la base PR ; la branche PR est divergente et en retard de 39 commits sur main. Les trois fichiers techniques modifiés par la PR ne chevauchent pas les trois documents de suivi modifiés sur main.
- Contrôle frais du run PR 51743104853, commit testé 78d43ce45cadb4550b95054754eea08514c2a5fd. Le job 159958430193 termine en échec avant toute étape : runner_id=0, labels ubuntu-24.04, steps=[]. Les logs renvoient BlobNotFound ; aucun test Python n'a démarré.
- Vérification de la divergence de workflow : main utilise ubuntu-latest, la branche PR utilise ubuntu-24.04. Aucun changement de label ni retry identique supplémentaire n'est fait sans diagnostic.
- Aucun code moteur ni aucune règle sportive modifiés ; aucune preuve de test n'est revendiquée.

### État par tâche
- **55 — simulation tour par tour :** en cours, test d'intégration 70 tours × 18 voitures non exécuté/validé.
- **54 et 56–67 :** statuts inchangés ; aucune tâche dépendante promue.
- **Cumul global : 71 %. Delta : +0 point.** Les pourcentages par bloc ne sont pas recalculés sans dénominateurs pondérés exhaustifs.

### Preuves et commits
- Tête de départ main : da4e9e6fb30275b168e6363e4701b5f2ffd0fc59.
- PR #47 : https://github.com/arnorafter/jeu-f1/pull/47 — tête 78d43ce45cadb4550b95054754eea08514c2a5fd.
- Run PR : https://github.com/arnorafter/jeu-f1/actions/runs/51743104853 — job sans runner/étapes, test non exécuté.
- Workflow V86 sur main : https://github.com/arnorafter/jeu-f1/blob/main/.github/workflows/v86-dependency-regression.yml.

### Blocage et prochaine action
Le job de PR échoue toujours avant attribution d'un runner, même avec le label ubuntu-24.04. Les métadonnées et l'absence de logs ne permettent pas d'identifier la cause racine. Prochaine action : obtenir un runner effectif ou reproduire le workflow complet localement avec l'archive runtime ; réaligner ensuite la PR avec la tête de main avant toute fusion. Aucun service payant ni modification sportive n'est nécessaire ou autorisé pour ce diagnostic.

**Chantier lancé :** contrôle comparatif main/PR #47 et diagnostic du dernier job V86.
**Étape suivante :** exécuter réellement le test 70 tours × 18 voitures, puis la régression V86 verte ; aucune tâche dépendante ni aucun travail graphique avant cela.

 
## Relevé horaire — 25 décembre 2026, 08h18 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain de cette heure : +0 point certifié**.

Barre segmentée : 🟩 **71 % réalisé** (#00D65A) · 🟦 **tâche 55 en cours : obtenir une exécution du test long** (#008CFF) · 🟨 **tâches dépendantes non commencées** (#FFE600). Delta nouvellement acquis : ···· **+0 pt**. Aucun segment orange/rose ajouté : aucune défaillance fonctionnelle du moteur n'a été observée, le test n'a pas démarré.

### Travail réellement effectué
- Reprise depuis la tête réelle de `main` : `e14b844ac8ffafb85ef79a3d75bcea77a50b8c78`. Relecture des trois référentiels obligatoires et des trois commits de synchronisation de 08h00.
- Relecture du workflow et des fichiers V127 de la branche PR #47. Le scénario 70 tours × 18 voitures est effectivement présent dans le test ; il vérifie 70 contextes, 1 260 lignes physiques/décisions, les arrêts au tour 35 et la synchronisation des états.
- Relance du job échoué du run `51743104853` via GitHub Actions : demande acceptée. Résultat du nouvel essai : job `159968529378`, échec avant toute étape, aucun runner attribué, `steps=[]`, logs indisponibles (BlobNotFound).
- Comparaison des runners : PR #47 `ubuntu-24.04`, `main` `ubuntu-latest`. Le retry n'a pas corrigé l'attribution de runner.
- Tentative de clone local en lecture seule : bloquée avant téléchargement, résolution DNS de `github.com` indisponible dans l'environnement. Aucun test local n'a donc été exécuté.
- Aucun code moteur ni aucune règle sportive modifiés. Les trois documents de suivi sont synchronisés par ajouts append-only.

### État par tâche
- **55 — simulation tour par tour :** en cours, test d'intégration 70 tours × 18 voitures présent mais non exécuté/validé.
- **54 et 56–67 :** statuts inchangés ; aucune tâche dépendante promue.
- **Cumul global : 71 %. Delta : +0 point.** Les pourcentages par bloc ne sont pas recalculés sans dénominateurs pondérés exhaustifs.

### Preuves
- Tête de départ `main` : `e14b844ac8ffafb85ef79a3d75bcea77a50b8c78`.
- PR #47 : https://github.com/arnorafter/jeu-f1/pull/47
- Run relancé : https://github.com/arnorafter/jeu-f1/actions/runs/51743104853
- Job sans runner/étapes : `159968529378`.
- Workflow V86 sur `main` : https://github.com/arnorafter/jeu-f1/blob/main/.github/workflows/v86-dependency-regression.yml

### Blocage et prochaine action
L'échec survient avant le checkout et avant toute étape pytest ; les données GitHub ne permettent pas d'identifier une cause racine. Le clone local est aussi indisponible à cause du DNS de l'environnement. La prochaine action utile est d'obtenir un runner réellement attribué ou de disposer d'un environnement local ayant le dépôt complet et l'archive runtime. Ne pas modifier le code à l'aveugle, ne pas fusionner la PR, ne pas activer de service payant.

**Chantier lancé :** relance du job V86 et vérification de la présence du test d'intégration long.
**Étape suivante :** exécuter effectivement le test 70 tours × 18 voitures, analyser ses résultats, puis obtenir la régression V86 verte avant toute validation de la tâche 55.


## Relevé horaire — 25 décembre 2026, 08h28 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain fonctionnel certifié : +0 point**.

### Travail réellement effectué
- Relecture des trois documents canoniques sur main et vérification de la tête : `05deb02fbae5e96ac57457ddf075d25663c03303`.
- Contrôle de PR #47 et comparaison de branches : 14 commits propres / 45 commits de retard ; les 45 commits de main depuis l'ancêtre commun ne modifient que les trois documents de suivi. Le diff de la PR reste limité au workflow V86 et aux deux fichiers V127.
- Vérification du dernier job CI : `159968529378`, échec avant runner, sans étapes ni logs. Aucun test n'a démarré ; pas de retry identique supplémentaire.
- Revue statique ciblée des contrôles V127 et du test long : les validations d'identité/snapshot et la cohérence Safety Car → registre physique sont présentes ; le test 70 × 18 et les 18 arrêts au tour 35 sont bien décrits. Aucun défaut certain supplémentaire établi sans exécution.
- Workflow main : `ubuntu-latest` ; workflow PR : `ubuntu-24.04`. Le job échoue avant attribution d'un runner, donc le changement de label ne démontre pas de solution. Le clone local reste bloqué par le DNS GitHub ; aucun test local exécuté.
- Aucun code moteur ni aucune règle sportive modifiés. Aucun résultat de test revendiqué.

### État par tâche
- **55 — simulation tour par tour :** en cours, non validée ; test long présent mais non exécuté.
- **54 et 56–67 :** statuts inchangés.
- **Cumul : 71 %. Delta : +0 point.**

### Blocage et prochaine action
Le blocage est l'absence d'environnement d'exécution effectif, sans cause racine prouvée. Obtenir un runner non payant réellement attribué ou un environnement local avec dépôt et runtime complets ; lancer le test 70 tours × 18 voitures puis la régression V86. Réaligner ensuite la PR avec main et ne fusionner qu'après preuves vertes. Aucun service payant, changement sportif ou travail graphique.

**Chantier lancé :** revue statique ciblée V127 et contrôle de divergence PR/main.
**Étape suivante :** exécution réelle du test long et de la régression V86, puis validation documentée de la tâche 55.


## Relevé horaire — 25 décembre 2026, 08h31 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain fonctionnel certifié : +0 point**.

### Travail réellement effectué
- Reprise depuis les trois fichiers canoniques et vérification de la tête main : `9b2b5df78cd06966b00294958c8eec504b3f3ff3`.
- Revue de la PR #47 et du diff V127 ; le test 70 tours × 18 voitures est bien présent, mais sa présence ne constitue pas une preuve d'exécution.
- Correction ciblée du workflow CI de la PR : `ubuntu-24.04` remplacé par `ubuntu-latest`, aligné sur main. Commit : `593879079e35e0ab96623448a052ec929de989f5`.
- Deux runs déclenchés automatiquement : `51747870651` et `51747875880`. Les deux terminent en échec avant la première étape. Jobs sans runner enregistré, `steps=null`, `logs_url=null`; logs introuvables (BlobNotFound). Le réalignement du runner n'a pas suffi.
- Le workflow GitHub est actif. Les paramètres Actions/quotas ne sont pas accessibles via la connexion actuelle ; aucune cause racine n'est affirmée. Pas de relance identique supplémentaire.
- Aucun test pytest n'a démarré ; aucune modification du moteur, des règles sportives, coefficients, pondérations ou visuels. Aucun service payant.

### État et prochaine action
- Tâche 55 : en cours/non validée ; test 70 × 18 non exécuté.
- Tâches 54 et 56–67 : statuts inchangés.
- Progression fonctionnelle : 71 %, delta +0 point.
- Obtenir un runner effectif ou un environnement local complet. Si l'échec persiste, le propriétaire du dépôt devra vérifier dans GitHub les permissions et quotas Actions (accès administrateur requis). Ne pas contourner les permissions ni activer de service payant.

**Chantier lancé :** réalignement du runner CI sur le workflow de référence et contrôle des deux nouveaux runs.
**Étape suivante :** faire exécuter le test 70 tours × 18 voitures, puis la régression V86 ; ne valider la tâche 55 qu'avec les deux preuves vertes.


## Relevé horaire — 25 décembre 2026, 09h04 (Europe/Paris)

**Progression cumulée : 71 %** · **Gain fonctionnel certifié : +0 point**.

Barre segmentée : 🟩 **71 % réalisé** (#00D65A) · 🟦 **tâche 55 en cours : exécution réelle du test d'intégration 70 tours × 18 voitures** (#008CFF) · 🟨 **tâches dépendantes 54 et 56–67 non promues** (#FFE600). Delta nouvellement acquis : ···· **+0 pt**.

### Travail réellement effectué
- Relecture des trois documents canoniques sur `main`, contrôle de la tête et des commits récents ; tête de départ `5808229b3c8faf04d135d0e8a4ecbc06cef513f2`.
- Vérification du code V127 actuellement présent sur `main` et de la PR #47. Les changements de la PR (+51 lignes moteur, +154 lignes de tests) ne sont pas présents sur `main` ; PR ouverte/en brouillon, tête `593879079e35e0ab96623448a052ec929de989f5`.
- Contrôle des runs push `51747870651` et pull_request `51747875880` : jobs `159973692783` et `159973708472`, tous deux en échec avant attribution d'un runner (`runner_id=0`, `steps=[]`). Aucun test n'a été exécuté.
- Vérification du workflow V86 de `main` : événement `workflow_dispatch` déclaré et runner `ubuntu-latest`. L'action de dispatch manuel n'est pas exposée par la connexion GitHub disponible ; aucune fausse exécution n'a été annoncée.
- Aucun changement de code ni de règle : la preuve de test reste absente. Aucun pourcentage n'est promu.

### État par tâche
- **55 — simulation tour par tour :** en cours, non validée ; test 70 tours × 18 voitures non exécuté.
- **54 et 56–67 :** statuts inchangés ; aucune dépendance commencée/promue.
- **Cumul global : 71 %. Delta : +0 point.**

### Preuves
- Tête de départ `main` : `5808229b3c8faf04d135d0e8a4ecbc06cef513f2`.
- PR #47 : https://github.com/arnorafter/jeu-f1/pull/47
- Run push : https://github.com/arnorafter/jeu-f1/actions/runs/51747870651
- Run pull_request : https://github.com/arnorafter/jeu-f1/actions/runs/51747875880
- Workflow V86 : https://github.com/arnorafter/jeu-f1/blob/main/.github/workflows/v86-dependency-regression.yml

### Blocage et prochaine action
Le runner GitHub n'est pas attribué aux deux exécutions PR. La prochaine preuve requise est une exécution réelle du test long puis une régression V86 verte. Ne pas fusionner PR #47 ni modifier une règle en attendant.

**Chantier lancé :** synchronisation des sources V127 et diagnostic des deux échecs pré-runner.
**Étape suivante :** exécuter le test 70 tours × 18 voitures sur un runner effectif, puis corriger les défauts reproduits.


## Reprise test d'intégration après passage du dépôt en public — 26 décembre 2026, 08h50 Europe/Paris

- Dépôt public confirmé. Le runner GitHub hébergé est désormais effectivement attribué aux workflows de la branche PR #47 ; l'ancien blocage « aucun runner / aucune étape » ne s'applique plus à ces nouvelles exécutions.
- Première exécution réelle sur le commit PR `593879079e35e0ab96623448a052ec929de989f5`, run push `51747870651` : la suite complète V86/V127 s'est exécutée en 42,68 s : **332 réussis, 1 échoué, 1 ignoré**. Échec isolé dans `test_seventy_lap_18_car_loop_keeps_context_and_physics_synchronized`, assertion finale qui exigeait 70 tours complétés pour chacune des 18 voitures.
- Analyse : V101 fige le classement à l'horloge d'arrivée du leader ; les voitures encore sur le même tour peuvent légitimement afficher 69 tours complétés à cet instant. L'assertion du test, et non une règle de course ni le moteur, était trop stricte.
- Correctif limité au test V127 : contrôle désormais 69–70 tours, exige au moins une voiture à 70 tours, et vérifie séparément 18 arrêts, un arrêt par voiture et le composé Soft. Commit PR `431f6dc27d95132e0cf5943c1dc0eca38529001a`.
- Deux nouveaux runs sur ce commit : `51917802411` (push) et `51917806595` (pull_request). À l'instant du relevé, les deux runners ont passé checkout, setup Python, restauration de l'archive runtime et installation de pytest ; l'étape complète de tests est encore en cours. Aucun succès final n'est revendiqué.
- PR #47 reste ouverte/en brouillon. Aucun code moteur, règle sportive, coefficient, pondération ou visuel modifié. Tâche 55 non validée ; progression certifiée maintenue à 71 %, delta +0 jusqu'à résultat vert.
- Suite obligatoire : récupérer les conclusions et logs des deux runs 51917802411/51917806595 ; corriger uniquement tout échec reproductible, relancer jusqu'à V127 70×18 et régression V86 vertes. Ne pas fusionner ni démarrer les tâches dépendantes avant ces preuves.


## Validation réussie du test 70 tours × 18 voitures — 26 décembre 2026, 08h51 Europe/Paris

- Sur le commit PR `431f6dc27d95132e0cf5943c1dc0eca38529001a`, les deux exécutions complètes de la régression V86 ont terminé en succès :
  - push : [run 51917802411](https://github.com/arnorafter/jeu-f1/actions/runs/51917802411), **333 tests réussis, 1 ignoré, 0 échec**, 43,16 s ;
  - pull_request : [run 51917806595](https://github.com/arnorafter/jeu-f1/actions/runs/51917806595), **333 tests réussis, 1 ignoré, 0 échec**, 43,09 s.
- Le scénario d'acceptation V127 70 tours × 18 voitures fait partie de la commande pytest V86 et passe dans les deux exécutions. Il vérifie 70 contextes, 18 voitures, 1 260 lignes physiques et décisions, 18 arrêts au tour 35, les snapshots inter-tours et la cohérence de l'état Safety Car avec la physique. Un autre test V127 vérifie également une activation Safety Car sur un scénario court.
- L'échec initial du run `51747870651` était une assertion trop stricte sur les tours complétés à l'horloge d'arrivée du leader ; correction limitée au test. Aucun code moteur, aucune règle sportive, aucun coefficient ou pondération n'a été changé pour obtenir le vert.
- PR #47 demeure ouverte/en brouillon, tête `431f6dc27d95132e0cf5943c1dc0eca38529001a`, non fusionnée. Le diff reste limité aux deux fichiers V127 ; la branche est en avance de 16 commits et en retard de 57 commits documentaires sur main, sans autre fichier de code dans le diff. Le code de la PR n'est donc pas encore intégré à main.
- Tâche 55 : test d'intégration accepté sur la branche PR, intégration main en attente. Progression globale maintenue à 71 %, delta +0 point tant que le code n'est pas intégré et que l'état main n'est pas revérifié.
- Aucune tâche 54 ou 56–67 n'est démarrée dans ce cycle. Aucune fusion n'est effectuée. Prochaine étape avant tout développement dépendant : décider l'intégration de PR #47, puis vérifier le run déclenché sur main. Ne pas présenter ces tests synthétiques comme la validation des politiques de production d'incidents/Safety Car (tâche 59) ni de toutes les mécaniques 54–67.


## Classement final confirmé et intégration de la tâche 55 — 26 décembre 2026, 09h00 Europe/Paris

- Règle de clôture explicitée par l'utilisateur : lorsque le leader franchit la ligne après la distance prévue, chaque pilote poursuit son tour en cours et est classé à son premier franchissement de ligne à partir de cet instant. Le classement groupe d'abord les pilotes par tours accomplis décroissants (70 avant 69, 69 avant 68, etc.), puis départage ceux d'un même nombre de tours par leur temps de franchissement croissant.
- Défaut trouvé dans V101 : le moteur identifiait déjà le premier franchissement après l'arrivée du leader et sauvegardait l'état de la voiture à chaque ligne, mais triait seulement par temps. Cela pouvait placer un pilote à 69 tours devant un pilote à 70 tours si le premier franchissait la ligne plus tôt.
- Correctif V101 : tri final par `(-(finish_index + 1), snapshot.elapsed_s, car_id)`. Les snapshots finaux préservent les pneus, carburant, moteur, arrêts et mode de conduite au franchissement retenu ; les états des tours ultérieurs ne contaminent pas le résultat officiel.
- Test de régression ajouté : scénario déterministe 70/69/68 tours dans lequel CAR-03 termine son 69e tour avant que CAR-02 ne termine son 70e. Le test exige CAR-02 devant CAR-03 malgré son temps de franchissement plus tardif, CAR-03 devant CAR-04, tours décroissants dans tout le classement et temps croissant au sein de chaque groupe.
- Ancien test V101 ajusté : le moteur V101 ne doit plus reproduire le nombre de tours du classement figé de V91 ; la régression compare désormais l'ordre et les temps de franchissement, et vérifie que les 18 pilotes du scénario court terminent leur distance.
- PR #47 passée de brouillon à prête puis fusionnée en squash sur `main` : commit `b026d16ded0224108395fed3e66a6efdaa054a80`. Diff limité à V101 moteur + test, V127 contexte incident + tests. Aucun coefficient, règle sportive préexistante, pondération ou visuel modifié.
- CI sur la tête de PR `04eafa740c9763284f868bd46138fa44aa207b49` : push run `51918590926` et pull_request run `51918593214`, chacun **334 passed, 1 skipped**, zéro échec.
- CI après fusion sur main commit `b026d16ded0224108395fed3e66a6efdaa054a80` : V125 run `51918752173` vert ; V126 run `51918752219` vert ; V127 bridge run `51918752272` vert ; V86 run `51918752241` encore en cours à l'heure de ce relevé. La tâche 55 est intégrée ; clôture finale conditionnée à la fin verte du run V86 sur main.
- Aucun développement de tâche suivante lancé. Ne pas compter de gain fonctionnel global avant confirmation du run V86 sur main.

## Tâche 55 clôturée — classement et clôture de course — 26 décembre 2026, 09h02 Europe/Paris

- **Règle validée et implémentée :** l'arrivée du leader à la distance prévue déclenche la phase de clôture. Chaque pilote est classé à son premier franchissement de ligne à partir de cet instant ; le classement final trie d'abord les tours accomplis décroissants (70, puis 69, puis 68, etc.), puis le temps de franchissement croissant pour les pilotes à égalité de tours.
- Le cas déterminant est testé : CAR-03 termine 69 tours et franchit la ligne avant CAR-02 qui termine 70 tours ; CAR-02 reste devant. CAR-04 à 68 tours reste derrière le groupe à 69. Le test vérifie aussi le tri chronologique au sein de chaque groupe.
- Le moteur V101 conserve le snapshot exact à chaque ligne (temps, pneus, moteur, carburant, arrêts et mode) et utilise celui du franchissement final retenu ; les états de tours ultérieurs ne sont pas utilisés pour la classification officielle.
- PR #47 fusionnée sur main par squash : commit b026d16ded0224108395fed3e66a6efdaa054a80. Quatre fichiers modifiés : moteur V101, test V101, contrat de contexte V127 et tests V127. Aucune règle sportive validée, aucun coefficient/pondération ni code graphique modifié.
- Preuve CI avant fusion : runs push 51918590926 et pull_request 51918593214, chacun **334 passed, 1 skipped**, zéro échec.
- Preuve CI sur le commit fusionné b026d16ded0224108395fed3e66a6efdaa054a80 : V86 51918752241 **334 passed, 1 skipped** ; V125 51918752173 success ; V126 51918752219 success ; V127 bridge 51918752272 success. Tous les quatre workflows sont terminés verts sur main.
- **Tâche 55 : terminée et intégrée sur main.** Progression moteur mise à jour de 71 % à **76 %** (+5 points pour cette livraison majeure vérifiée). La tâche suivante est la 56 — dépassements et défense. Aucun développement de la tâche 56 n'a été commencé dans ce cycle.
- Les trois documents de référence ont été mis à jour ; le dernier commit documentaire sur main est celui du tableau maître. À la prochaine reprise, relire les trois documents et vérifier la tête actuelle de main avant toute modification.


## Audit d'intégration — tâche 56 — 26 décembre 2026

- Règles retrouvées dans le classeur V25.2 : attaquant = patienter/préparer, attaquer ou tout donner ; défenseur = intelligente, ferme ou maximale. Les choix sont validés, mais leurs coefficients et gains chronométriques ne le sont pas.
- V155 : résolution géométrique entrée/sortie, sans permutation forcée par les notes pilote.
- V163 : chaîne V161→V160→V92→V155 testée sur des scénarios synthétiques ; pas une calibration F1.
- V164 : consommateur du flux V158 ; il ne génère pas les états de mouvement.
- V92 : 18 fenêtres de catalogue, toutes étiquetées `MODEL_ESTIMATE_NOT_EMPIRICAL`.
- Limite de raccordement confirmée : V86/V101 ne publient pas de snapshots intra-tour synchronisés. Les extraits GPS/car_data haute fréquence répertoriés par V170 se limitent à six tours de qualification en Australie et ne valident pas des dépassements en course sur les 18 GP.
- Décision : tâche 56 maintenue partielle, aucun coefficient/gain/zone inventé, aucun changement sportif. Avancement global maintenu à 76 %, delta +0 point.
- Prochaine action : produire des états intra-tour depuis le runtime de course, avec provenance et unités, puis valider les fenêtres avant raccordement effectif au classement.


## Livraison technique V188 — 26 décembre 2026

- PR #48 fusionnée sur `main` : commit `7e5cceaf9f9c01166c4f13ffe08e690cca186a69`.
- V164 refuse les fenêtres dont le statut n'est pas exactement `EMPIRICALLY_VALIDATED`. Les 18 fenêtres V92 du catalogue, marquées `MODEL_ESTIMATE_NOT_EMPIRICAL`, sont donc refusées par défaut. L'option `allow_unvalidated_windows=True` est réservée aux tests/recherches.
- CI PR sur le SHA final : 8 tests réussis (`51920046183` push et `51920041711` pull_request). CI post-fusion main `51920126270` à contrôler.
- Aucun paramètre sportif ou coefficient modifié. Tâche 56 non terminée ; avancement global maintenu à **76 %**, delta **+0 pt**.


## Reprise tâche 56 — contrôle CI et audit du producteur intra-tour — 26/12/2026 09h15 Europe/Paris

- Tête de `main` avant travail : `902eb858a8adeb5027ef5105464d9007183d8838`.
- CI V188 post-fusion vérifiée verte : run [51920126270](https://github.com/arnorafter/jeu-f1/actions/runs/51920126270), commit `7e5cceaf9f9c01166c4f13ffe08e690cca186a69`. Runs PR finaux : `51920046183` et `51920041711`, succès.
- Audit de code : V86/V101 appellent `simulate_integrated_lap` une fois par tour et ne publient pas de positions/vitesses/commandes horodatées en cours de tour. V164 est un consommateur de flux V157/V158 ; les tests qui l'alimentent construisent des snapshots synthétiques.
- Le producteur natif ne peut pas être ajouté sans définir une dynamique intra-tour absente du moteur actuel : accélération, freinage, trajectoire et évolution latérale ne sont pas calculés par les équations de tour existantes. Les déduire par interpolation du temps de tour serait une fausse télémétrie et est explicitement écarté.
- Les 18 fenêtres V92 restent `MODEL_ESTIMATE_NOT_EMPIRICAL` et sont correctement rejetées par V164. La preuve CI valide le verrou, pas les fenêtres.
- **Travail lancé :** audit croisé des boucles V86/V101, du contrat V158 et du consommateur V164 ; vérification de la CI post-fusion.
- **Livrable :** diagnostic confirmé et suivi synchronisé ; aucun code moteur ni règle sportive modifiés.
- **Avancement :** 76 %, delta +0 point. Tâche 56 toujours partielle ; ne pas passer à la tâche 57.
- **Prochaine étape nécessaire :** obtenir/valider une source de télémétrie de course synchronisée et les paramètres physiques intra-tour approuvés, puis développer le producteur et valider empiriquement les fenêtres. Aucun service payant ni donnée fabriquée.


## 26/12/2026 09h30 — Tâche 56 : V189 intégré, V190 en collecte

- V189 fusionné sur `main` : PR #49, commit `c90121d442306bcc9790ebee2d33df237b80c2eb`. Collecte OpenF1 2024 : 16 sessions sur 18 cibles ; Hockenheim et Nürburgring non couverts. Workflow `51921398734` vert, 5 tests passés, artefact complet téléversé.
- V190 créé sur branche `work/v190-overtake-telemetry-correlation`, PR brouillon #50. Il prélève les trois premiers événements par circuit et récupère position, location et car_data pour les deux pilotes dans une fenêtre technique ±3 s, plus pit et Race Control. Cette fenêtre n'est pas un seuil de validation.
- Tests V190 : 6 passés sur le run `51921943826`. La collecte réelle 2024 est toujours en cours au relevé ; ne pas annoncer son succès avant le statut final et la présence de l'artefact.
- Aucun événement n'est promu en dépassement confirmé : location n'indique pas le placement latéral et les changements de classement peuvent provenir des stands/pénalités. V92 reste verrouillé par V188.
- Travail lancé dans ce cycle : V189 fusionné et testé ; V190 livré en PR avec collecte télémétrique réelle en cours. Aucun paramètre sportif touché.
- Avancement global : 76 %, delta +0 point. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : vérifier le run V190, puis analyser la couverture et définir les preuves géométriques manquantes avant toute calibration.


## Reprise tâche 56 — V190 et V191 intégrés, 18 circuits représentés — 26 décembre 2026, 09h50 Europe/Paris

- Vérification de l'état réel : V190 PR #50 fusionnée sur main, commit 1547a4485d8c3410dddcd8701f1291d42d6ab6f2. V191 PR #52 fusionnée sur main, commit db206aa22b54e5f46ebd74a24782ee7a29e223b5. PR #51 fermée car sa base était devenue obsolète ; son contenu a été repris dans la PR #52 propre, basée sur main.
- V190 : workflow complet 51923414425 terminé success, 8 tests passés, artefact 17902333794. Collecte OpenF1 2024 : 16 sessions, 48 candidats échantillonnés (3 par circuit couvert), 2 150 échantillons location et 2 158 car_data. Inspection de l'artefact : les 48 candidats ont les deux pilotes présents dans les flux position, location et car_data. Hockenheim et Nürburgring sont explicitement représentés comme absents de la source 2024, pas supprimés de la liste des cibles.
- V191 : complément public Jolpica pour Hockenheim (German GP 2019, hockenheimring) et Nürburgring (Eifel GP 2020, nurburgring). Workflow complet 51923414425 success, 8 tests passés, artefact 17902333794. Hockenheim : 73 lignes de tours, 78 arrêts, 100 inversions d'ordre candidates extraites. Nürburgring : 68 lignes de tours, 33 arrêts, 100 candidates extraites. Le collecteur applique une reprise avec backoff sur HTTP 429 et ne requiert aucun compte F1 ni service payant.
- Couverture de preuve : les 18 cibles du jeu sont maintenant représentées dans les inventaires V189/V190/V191 : 16 par OpenF1 2024 et les 2 circuits allemands par les classements Jolpica 2019/2020. Cette couverture n'est pas une validation géométrique complète : les données Jolpica sont des positions de fin de tour et des temps au tour, pas des coordonnées GPS ni du placement latéral. Aucun candidat n'est confirmé comme dépassement en piste.
- V92 reste verrouillé par V188 ; aucune fenêtre, aucun seuil, coefficient, gain chronométrique, pondération ou règle sportive n'a été modifié. Le producteur natif intra-tour V86/V101 reste à construire/valider. La tâche 56 reste donc partielle.
- Travail réalisé dans ce cycle : V190 intégré ; V191 intégré ; collecte historique des deux circuits allemands réussie ; 8 tests V191 verts sur le code final ; vérification des artefacts V190 et V191 ; les workflows de collecte V191 sont désormais déclenchés manuellement, tandis que les tests unitaires restent automatiques.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours en cours. Tâche 57 non démarrée.
- Prochaine étape : reprendre le producteur natif de snapshots intra-tour et la qualification géométrique/empirique des candidats, sans interpoler de télémétrie absente et sans modifier les règles validées.


### Correction de référence d'artefact — 26 décembre 2026

- V190 (workflow 51921943826) : artefact correct = 17902446818, URL https://github.com/arnorafter/jeu-f1/actions/runs/51921943826/artifacts/17902446818.
- V191 (workflow 51923414425) : artefact correct = 17902333794, URL https://github.com/arnorafter/jeu-f1/actions/runs/51923414425/artifacts/17902333794.
- Les deux collectes sont terminées avec succès. Cette correction rectifie uniquement la référence d'artefact V190 dans le relevé précédent ; elle ne change ni les résultats, ni les statuts, ni la progression.


## Reprise tâche 56 — V192 et V193 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : c0386a91be7c29c709e9dcb4017b4918de29b2e5. V192 PR #53 fusionnée (squash a66a2122b229845d7d1e3368851ed3ed5afec2b7) ; V193 PR #54 fusionnée (squash c0386a91be7c29c709e9dcb4017b4918de29b2e5).
- V192 : collecte complète vérifiée sur le run 51929022085, artefact 17905391329. Les 18 circuits sont conservés ; 48 candidats traités, 43 avec les deux tours retrouvés et 5 sans correspondance (3 au Japon, 2 au Brésil), 0 flux GPS classé clairsemé. Total : 33 331 échantillons location et 331 échantillons position. Les 43 événements représentent 86 flux pilote-tour, soit 71 tours pilote distincts après déduplication. Les flux position restent clairsemés (1 à 16 points par flux pilote-tour, médiane 3).
- V192 CI finale : run PR 51931203056, succès, 7 tests unitaires. La collecte réseau complète reste déclenchée manuellement pour éviter de répéter les appels OpenF1 à chaque mise à jour documentaire ; l'artefact de la collecte complète antérieure a été téléchargé et inspecté.
- V193 : run 51930959778, succès, artefact 17905611578. Tous les 18 circuits sont présents ; 12 centerlines existent dans V141 ; 11 circuits disposent à la fois de tours GPS appariés et d'une géométrie. 71 tours pilote distincts recensés ; 52 alignements géométriques effectués. Les 19 autres tours restent sans alignement faute de centerline pour Bahreïn, Grande-Bretagne, Belgique et Imola. Le Japon possède une géométrie, mais aucun de ses trois candidats V192 n'a de tour correspondant. Hockenheim et Nürburgring n'ont pas de séance OpenF1 dans la source 2024 et n'ont pas de centerline V141.
- V193 diagnostics : RMSE médiane 4,136 m (min 2,858 ; max 9,600), distance médiane par point médiane 2,796 m, P95 médian 8,162 m ; cohérence de direction 99,329–100 % ; progression signée estimée 0,964–1,042 tour ; ratio longueur GPS/centerline 94,072–108,184 % (médiane 98,835 %). Ces chiffres sont exclusivement géométriques et restent DIAGNOSTIC_ONLY : aucun dépassement n'est confirmé.
- Les coordonnées GPS ne donnent pas le placement latéral ; les flux position restent peu denses. Aucune classification automatique des passes, aucun seuil, aucune fenêtre, aucun gain, coefficient ou règle sportive n'a été ajouté ou modifié.
- Travail réalisé : V192 et V193 fusionnés sur main ; artefacts V192 et V193 inspectés ; tests V192 (7) et V193 (3) verts ; les 18 circuits sont maintenus dans les inventaires.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape de la tâche 56 : construire une comparaison événementielle des progressions longitudinales synchronisées des deux pilotes, puis croiser avec les arrêts et neutralisations. Ne pas déduire le placement latéral et ne confirmer aucun dépassement sans preuves suffisantes.


## Reprise tâche 56 — V194 et V195 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : 09fec2b2c5d9eadd54e85fb27636b0a46b20f90a. V194 PR #55 fusionnée (squash e1c9664b027889b3d141a01f9969c269a6c4c224) ; V195 PR #56 fusionnée (squash 09fec2b2c5d9eadd54e85fb27636b0a46b20f90a).
- V194 : run 51931731435 réussi, artefact 17905727310. Sur 48 candidats, 31 comparaisons longitudinales possibles, 12 sans géométrie V141, 5 sans tour apparié. Les 31 paires utilisent un horodatage GPS identique ; décalage échantillon/événement médian absolu 0,059 s, maximum 0,187 s. Écart longitudinal circulaire signé : -19,681 m à +40,228 m, médiane +4,511 m. Toutes les lignes restent pass_confirmed=false.
- V195 : run 51932125806 réussi, artefact 17905412907. Les 31 événements comparables sont encadrés par le dernier horodatage commun strictement avant et le premier strictement après l'événement. Chaque paire dispose de 297 à 504 horodatages communs sur le tour (médiane 360). Écart temporel absolu avant : médiane 0,120 s, max 0,366 s ; après : médiane 0,188 s, max 0,369 s.
- Résultat V195 : 30 cas sans changement de signe longitudinal ; 1 changement positif vers négatif ; 0 changement négatif vers positif. Le seul changement de signe est dans le sens opposé à celui attendu pour l'attaquant déclaré. Il reste non classé ; cela peut être une reprise de position, un événement source qui n'est pas un dépassement en piste ou une limite de projection. Aucun dépassement confirmé.
- Les flux GPS n'indiquent pas la position latérale ; les flux position restent clairsemés. Les contrôles stands, neutralisations, pénalités et abandon doivent encore être croisés. Aucune fenêtre temporelle fixe, aucun seuil, aucun coefficient, aucune règle sportive n'a été ajouté ou modifié.
- Travail réalisé : V194 et V195 fusionnés sur main ; artefacts inspectés ; tests V194 (3) et V195 (3) verts ; les 18 circuits restent dans le périmètre.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape : recouper les 31 événements avec les flux position, stands et race control, en commençant par l'unique changement de signe inverse (Espagne, pilote 55 / pilote 44), sans en tirer de conclusion automatique. Continuer à documenter les circuits sans centerline sans extrapoler de géométrie.


## Reprise tâche 56 — V196 et V197 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : ed708e5526aa92e2430e0a5117057104e47de34f. V196 PR #57 fusionnée (squash 5e290b6e24d533e7d5d175278256db0eea8ed5db) ; V197 PR #58 fusionnée (squash ed708e5526aa92e2430e0a5117057104e47de34f).
- V196 : run 51932792219 réussi, artefact 17905852727. Les 48 candidats ont été joints aux arrêts et messages Race Control de la séance complète. Les 48 paires ont au moins un arrêt aux stands dans le contexte complet ; le plus proche arrêt par pilote se trouve à 472,850–4 101,635 s de l'événement (médiane 1 723,430 s). 45/48 événements ont une mention Race Control d'au moins un pilote quelque part dans la séance ; seuls 2 ont une mention des deux. Ces mentions ne sont pas assimilées à un lien causal.
- Exemple Espagne 55/44 : les arrêts les plus proches sont à +1 234,684 s et +1 315,285 s ; le message le plus proche mentionnant les deux pilotes est à +1 599,105 s. Aucun de ces éléments n'est contemporain de l'événement.
- V197 : run 51933177372 réussi, artefact 17906073910. 48/48 candidats ont un snapshot de position commun aux deux pilotes à l'horodatage exact de l'événement ; l'attaquant est devant dans les 48 snapshots. 7 événements disposent d'un snapshot commun suivant : 5 montrent le défenseur repasser devant (0,035–2,643 s après), 2 conservent l'attaquant devant. Les 41 autres n'ont pas de snapshot commun postérieur dans la capture.
- Recoupement V197/V195 : 1 inversion concorde (Espagne 55/44) ; 2 inversions de rang ne sont pas détectées par la projection GPS (Australie 20/23, Abu Dhabi 63/10) ; 2 autres ne sont pas comparables faute de géométrie/tour (Bahreïn 4/11, Japon 44/81). Ces désaccords sont conservés sans arbitrage automatique.
- Tous les événements restent pass_confirmed=false. Le flux position donne des rangs, pas la position latérale ; les snapshots postérieurs ne couvrent que 7/48 événements. Aucun dépassement n'est déclaré confirmé.
- Travail réalisé : V196 et V197 fusionnés sur main ; artefacts inspectés ; tests V196 (3) et V197 (3) verts ; les 18 circuits restent dans le périmètre.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape : investiguer les deux désaccords GPS/positions (Australie 20/23 et Abu Dhabi 63/10), vérifier la qualité d'alignement et les flux sources ; ne pas modifier les coefficients ou règles et ne pas confirmer automatiquement les événements.


## Reprise tâche 56 — V198 en revue, 26 décembre 2026, 11h18 Europe/Paris

- Référence vérifiée : `main` était à `3fda1a4ef097aeb2e80297a32b1f1abd835466ac`. La branche `work/v198-position-gps-pointwise-audit` est en avance de 5 commits, sans retard sur main ; comparaison GitHub : 4 fichiers ajoutés pour V198 et sa CI. Aucun fichier existant de règles sportives n'est remplacé.
- V198 compare chaque timestamp commun exact du flux de positions V190 au plus proche échantillon GPS enregistré de chaque pilote, après projection sur les centerlines V141 disponibles. Les offsets temporels individuels, distances à la centerline et erreurs d'alignement sont conservés. Aucun GPS ni rang interpolé, aucun seuil, aucune inférence latérale ; `pass_confirmed=false` reste imposé.
- Le cas Australie 20/23 (positions : inversion 0,388 s après l'événement ; GPS V195 : écart longitudinal -2,934 m puis -3,565 m) et Abu Dhabi 63/10 (inversion de rang 0,047 s après ; GPS V195 : +1,272 m puis +0,644 m) motivent le contrôle point par point. Ces valeurs confirment un désaccord entre sources, pas un dépassement.
- PR #59 V198 existante retrouvée et passée de brouillon à prête pour revue : https://github.com/arnorafter/jeu-f1/pull/59. Elle n'est pas fusionnée.
- Contrôle CI du SHA de tête de PR `16f1ad4f7a47e66f1a9dc810411fe394de19fd4` : aucune exécution pull_request ou push n'est encore retournée par l'API GitHub au moment de ce relevé. Les tests et l'audit complet V198 ne sont donc pas déclarés réussis. Pas de fusion avant preuve CI et inspection de l'artefact.
- Travail de ce passage : inspection réelle des artefacts V197 et V195 ; vérification du désaccord des deux cas ; revue du code V198 et de son workflow ; PR rendue prête pour revue ; relevé append-only ajouté sur la branche V198.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée. Aucun coefficient, règle, pondération ou calendrier modifié.
- Prochaine action : vérifier le déclenchement CI V198, corriger toute régression, inspecter l'artefact pointwise pour Australie 20/23 et Abu Dhabi 63/10, puis mettre à jour le suivi avec les résultats réellement observés.


## Clôture de l'audit V198 — 26 décembre 2026, 11h24 Europe/Paris

- V198 a été complété par la mesure explicite du décalage temporel signé et absolu entre les échantillons GPS retenus pour les deux pilotes. Le test unitaire correspondant est inclus.
- PR #59 : https://github.com/arnorafter/jeu-f1/pull/59. Branche `work/v198-position-gps-pointwise-audit`, toujours distincte de main à l'heure de ce relevé.
- CI V198 : run **51933897986**, conclusion success. Étapes toutes vertes : installation, **3 tests unitaires**, téléchargement des artefacts V190/V192, audit point par point, téléversement de l'artefact **17906527073**.
- Régression V86 élargie : run **51933898029**, conclusion success, **337 tests passed, 1 skipped**. Le job a aussi exécuté les téléchargements V190/V192 et l'audit V198 ; artefact V198 produit.
- Résultat V198 inspecté : 18 circuits, 48 candidats conservés ; 31 candidats comparables avec les géométries V141, 12 sans centerline et 5 sans correspondance de tour. 35 comparaisons point par point : 23 accords, 12 désaccords. 0 dépassement confirmé.
- Les 35 paires GPS comparées utilisent le même timestamp entre les deux pilotes (skew relatif max 0,000 s). Le décalage individuel GPS/snapshot de position atteint 0,187 s. Ce constat ne résout pas la différence de timestamp entre le flux de classement et le GPS.
- Australie 20/23 : au timestamp candidat, rang attaquant devant mais GPS défenseur devant (échantillon GPS à -0,088 s ; écart -2,934 m). Au snapshot suivant à +0,388 s, rang et GPS indiquent défenseur devant (GPS à -0,016 s ; écart -4,281 m).
- Abu Dhabi 63/10 : au timestamp candidat, rang et GPS indiquent attaquant devant (GPS à -0,012 s ; +1,272 m). Au snapshot suivant à +0,047 s, le rang s'inverse, mais le GPS disponible reste l'échantillon de -0,059 s ; aucune preuve GPS postérieure n'est disponible pour ce changement.
- La revue ne permet toujours pas d'inférer le placement latéral ni de distinguer de façon certaine un dépassement en piste d'un changement de classement dû à une autre cause. Tous les candidats restent non confirmés. Aucune règle, seuil, fenêtre, coefficient, pondération ou donnée sportive validée n'a été modifié.
- Travail réalisé dans ce passage : revue des artefacts V197/V195 ; renforcement V198 sur le skew temporel des paires GPS ; intégration V198 à la régression V86 existante pour déclencher une CI applicable à la PR ; PR #59 rendue prête pour revue ; tests et audit réels exécutés avec succès ; résultats V198 documentés dans `V198/README_V198.md` et dans le présent suivi.
- Avancement global maintenu à **76 %**, delta **+0 point** : le diagnostic de la tâche 56 est amélioré, mais les critères empiriques permettant de confirmer un dépassement ne sont toujours pas établis. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : examiner la provenance et le timing des événements de classement face aux flux GPS, puis chercher une preuve latérale indépendante ou une source de positions suffisamment dense. Ne pas promouvoir les 12 désaccords ni les autres candidats automatiquement.


## Intégration V198 sur main — 26 décembre 2026, 11h26 Europe/Paris

- PR #59 fusionnée par squash : https://github.com/arnorafter/jeu-f1/pull/59. Commit main : `c270f726d00c14ae012e613cbea3133cd099d66e`.
- Preuve pré-fusion sur le commit de code/workflow V198 : run V198 `51933897986` success (3 tests unitaires, téléchargement V190/V192, audit, artefact `17906527073`) ; régression V86 `51933898029` success (**337 passed, 1 skipped**) avec l'audit V198 complet.
- Le suivi append-only et le README V198 ont été fusionnés avec le code et les workflows. Main est maintenant à `c270f726d00c14ae012e613cbea3133cd099d66e`.
- CI post-fusion main : run V86 `51934165374` déclenché sur le commit fusionné ; statut encore en cours au moment de ce relevé. Ne pas annoncer la validation post-fusion avant sa conclusion.
- Aucun dépassement confirmé ; tâche 56 partielle ; avancement global 76 %, delta +0 point. Aucune règle sportive ni coefficient modifié.


## Correction post-fusion V198 — 26 décembre 2026, 11h24 Europe/Paris

- PR #59 fusionnée : commit c270f726d00c14ae012e613cbea3133cd099d66e. Main actuel vérifié : 4aa35b4bbe9290b4d7844c2bf3cf26aea4c47d88.
- Régression V86 post-fusion : run 51934165374 terminé avec succès ; **337 tests passés, 1 ignoré en 37,18 s**. Les étapes moteur/Safety Car/V92/V93 et audit V198 ont toutes réussi. Artefact V198 post-fusion : 17906678026.
- Audit V198 : 48/48 snapshots de position communs à l'horodatage candidat ; 35 comparaisons position/GPS possibles, 23 accords, 12 désaccords ; aucun dépassement confirmé.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 partielle ; tâche 57 non démarrée. Aucun coefficient ou règlement sportif modifié.
- Prochaine action : traiter les 12 désaccords comme ambigus et investiguer la précision temporelle et géométrique avant toute utilisation pour le moteur.


## Reprise tâche 56 — V200 en revue — 26 décembre 2026

- Référence relue : dépôt `arnorafter/jeu-f1`, branche `main`. Les livraisons V198 et V199 sont déjà fusionnées ; PR #60 / commit V199 `ed43835e40ef80e617122ea1fa48d2b33db4ba48`. La CI V199 run `51934553362` est terminée avec succès ; l'artefact source est `17905844256`.
- V199 a produit 35 brackets GPS complets sur les snapshots de position comparables : 23 soutiennent le rang, 11 le contredisent de façon stable, 1 traverse un changement d'ordre longitudinal. 48 candidats conservés ; 12 sans centerline V141 et 5 sans tour apparié. Aucun dépassement confirmé.
- V200 ajoute une analyse descriptive de la résolution temporelle de ces brackets : offsets avant/après, largeur totale, distributions globales, par statut et par circuit, conservation des lignes individuelles et rejet des brackets qui n'encadrent pas le snapshot. L'entrée est l'artefact V199 vérifié ; aucune nouvelle collecte réseau n'est déclenchée.
- Garde-fous : aucun seuil ajouté, aucune interpolation, aucune promotion de candidat ; `pass_confirmed=false` partout. Aucun paramètre sportif, coefficient, pondération ou calendrier modifié.
- Branche de travail : `work/v200-gps-bracket-density-audit`. Fichiers V200 ajoutés : analyse, 5 tests unitaires, README et workflow dédié téléchargeant l'artefact V199 et publiant l'artefact V200. PR et CI à vérifier avant toute fusion.
- Avancement global maintenu à 76 %, delta +0 point : diagnostic temporel supplémentaire, sans preuve suffisante pour clôturer la tâche 56. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : vérifier la CI V200 et examiner les distributions réelles. Les écarts descriptifs ne doivent pas être convertis en seuils décisionnels sans validation empirique.


## Résultats CI V200 — 26 décembre 2026, 11h37 Europe/Paris

- PR #61 ouverte : https://github.com/arnorafter/jeu-f1/pull/61 ; branche `work/v200-gps-bracket-density-audit`. Pas de fusion effectuée.
- Workflow V200 run `51935454018` : conclusion **success**. Les 5 tests unitaires sont verts ; téléchargement de l'artefact V199 `17905844256` réussi ; analyse complète terminée ; artefact V200 `17907630182` publié.
- Résultat inspecté dans les logs du job : 48 événements, 35 snapshots analysés, 35 brackets complets et aucun incomplet. Statuts : 23 accords, 11 désaccords stables, 1 bracket traversant un changement d'ordre.
- Largeur des brackets GPS : minimum 0,160 s ; médiane 0,320 s ; P95 nearest-rank 0,440 s ; maximum 0,440 s.
- Désaccords stables : médiane 0,300 s (0,200–0,360 s). Accords : médiane 0,360 s (0,160–0,440 s). Le bracket traversant un changement d'ordre : 0,320 s.
- Les distributions d'accords et de désaccords se chevauchent. La largeur temporelle seule ne sépare pas les deux groupes ; aucun seuil temporel ne serait justifié. Les 11 désaccords restent non résolus. Aucun dépassement confirmé.
- Aucun seuil ajouté, aucune interpolation, aucune règle sportive, coefficient, pondération ou calendrier modifié. Les 18 circuits restent dans le périmètre et les absences de données restent celles de V199.
- Travail de ce passage : audit de la tête réelle main et des fichiers de continuité/règles ; V200 développé sur branche dédiée ; 5 tests automatisés réussis ; artefact V199 consommé et artefact V200 produit ; résultats documentés dans `V200/README_V200.md` et dans ce suivi append-only.
- Avancement global maintenu à **76 %**, delta **+0 point** : cette mesure caractérise la résolution temporelle mais ne produit pas la preuve latérale indépendante nécessaire à la tâche 56. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : rechercher une preuve indépendante de position latérale ou une source de positions plus dense ; les largeurs observées ne doivent pas devenir un seuil de validation.


## Intégration V200 sur main — 26 décembre 2026, 11h38 Europe/Paris

- PR #61 fusionnée par squash : https://github.com/arnorafter/jeu-f1/pull/61. Commit main : `87da429f45c740643524bf2233bd13c1410da894`.
- CI PR V200 run `51935454018` : succès ; 5 tests unitaires passés ; téléchargement de l'artefact V199, audit temporel et téléversement de l'artefact V200 réussis. Artefact : `17907630182`.
- Aucun run V200 post-fusion distinct n'a été déclenché : le workflow dédié est configuré sur pull_request et workflow_dispatch, sans déclencheur push. La preuve citée est la CI PR avant fusion.
- Résultat : 35 brackets GPS complets ; largeur médiane 0,320 s, P95 nearest-rank 0,440 s, min 0,160 s, max 0,440 s. Désaccords stables : médiane 0,300 s ; accords : médiane 0,360 s. Les distributions se chevauchent ; la largeur seule ne distingue pas les groupes et ne justifie aucun seuil.
- 23 accords, 11 désaccords stables, 1 bracket traversant un changement d'ordre ; 48 candidats conservés. Aucun dépassement confirmé.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 partielle ; tâche 57 non démarrée. Aucun paramètre sportif modifié.


## Livraison V201 — diagnostic latéral GPS — 26 décembre 2026, 11h43 Europe/Paris

- Dépôt vérifié : `arnorafter/jeu-f1`, branche `main`. V201 PR #62 fusionnée par squash ; commit main `c9f0d48ecc06a7446e844022606f4a00cf7ff2c0`.
- CI PR V201 sur la tête finale avant fusion : run `51936297270`, conclusion **success**. Les 5 tests unitaires sont passés ; l'artefact V192 vérifié a été téléchargé ; l'audit latéral a été exécuté ; artefact V201 `17906394826` publié.
- 48 candidats conservés sur les 18 circuits : 31 événements avec centerline et tours GPS appariés, 12 sans centerline V141, 5 sans correspondance de tour. Les 31 événements fournissent 11 773 timestamps GPS exactement communs.
- Le timestamp commun le plus proche de chaque candidat est à une distance temporelle absolue médiane de 0,059 s, maximum 0,187 s.
- Au point commun le plus proche de l'événement, les 31 paires sont du même côté de la centerline. La différence latérale absolue attaquant/défenseur a une médiane de 0,490 m et un maximum de 1,996 m. L'erreur quadratique d'alignement combinée médiane est 5,478 m ; elle dépasse la différence latérale pour les 31 événements. La précision actuelle ne permet donc pas de conclure sur une position côte à côte.
- Les 3 012 timestamps de tour complet montrant des offsets de signes opposés ne sont pas une preuve de position simultanée au moment du candidat. Ils décrivent les tours entiers.
- Tous les événements restent `pass_confirmed=false`. Aucun dépassement confirmé ; aucun seuil, interpolation, règle sportive, coefficient, pondération ou calendrier modifié.
- Le workflow V201 est déclenché sur pull_request/workflow_dispatch, pas sur push : la preuve disponible est la CI PR pré-fusion. Aucun run V201 post-fusion distinct n'est revendiqué.
- Avancement global maintenu à **76 %**, delta **+0 point**. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine piste technique : mesurer les offsets latéraux après un alignement rigide commun aux deux pilotes d'une même séance. L'alignement V194/V201 est indépendant par pilote et peut introduire des décalages relatifs ; un recalage partagé pourrait préserver la géométrie relative des deux trajectoires. Cette hypothèse doit être testée avant toute interprétation, sans changer de règle sportive.


## Livraison V202 — alignement GPS partagé — 26 décembre 2026, 11h50 Europe/Paris

- V202 PR #63 fusionnée par squash sur `main` : commit `dbacd4656139770e42864e32f19f6e2c4968e2d1`. Tête main vérifiée après fusion.
- CI pré-fusion sur la tête finale de PR : run `51936903145`, conclusion **success**. Les 5 tests unitaires sont réussis ; les artefacts V192 et V201 vérifiés ont été téléchargés ; l'audit partagé a été exécuté ; artefact V202 `17907374853` publié.
- 48 candidats conservés sur les 18 circuits : 31 alignements partagés calculés, 12 sans centerline V141, 5 sans correspondance de tour.
- Au point GPS commun le plus proche de l'événement, les 31 paires restent du même côté de la centerline.
- Différence latérale absolue médiane : 0,235 m en alignement partagé (maximum 1,779 m), contre 0,490 m en alignement indépendant V201 (maximum 1,996 m).
- RMSE de l'alignement partagé : médiane 3,842 m, maximum 9,118 m. Elle est inférieure à la RMSE combinée des alignements indépendants pour les 31 événements (médiane 5,478 m), mais reste supérieure à la différence latérale pour les 31 cas. L'alignement partagé améliore le recalage sans résoudre la précision latérale.
- Aucun dépassement confirmé ; `pass_confirmed=false` partout. Aucun GPS interpolé, aucun seuil, aucune hypothèse de largeur de piste/voiture, aucune règle sportive, aucun coefficient, pondération ou calendrier modifié.
- Le workflow V202 est déclenché sur pull_request/workflow_dispatch, pas sur push : le run cité est la CI PR pré-fusion ; aucun run V202 post-fusion distinct n'est revendiqué.
- Avancement global maintenu à **76 %**, delta **+0 point**. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine piste : mesurer directement la distance GPS brute entre les deux pilotes aux timestamps strictement communs (coordonnées d'une même séance), sans dépendre de la projection sur centerline. Cela restera une mesure de séparation, pas une preuve de chevauchement des carrosseries.


## Livraison V203 — distance GPS brute entre pilotes — 26 décembre 2026, 11h53 Europe/Paris

- V203 PR #64 fusionnée par squash sur `main` : commit `f44b5da19375bdfd3230b4b96b0779b824ce2817`.
- CI pré-fusion sur la tête finale de PR : run `51937252386`, conclusion **success**. Les 5 tests unitaires sont passés ; les artefacts V192 et V202 vérifiés ont été téléchargés ; l'audit complet a réussi ; artefact V203 `17907494649` publié.
- 48 candidats conservés sur les 18 circuits : 43 événements disposent de deux tours GPS et de timestamps communs exacts ; 5 restent sans correspondance de tour. Cette mesure brute n'exige pas de centerline et inclut donc les 12 événements que V141 ne pouvait pas projeter.
- Distance euclidienne brute au timestamp commun le plus proche de l'événement : minimum 0,141 m, médiane 7,852 m, maximum 41,348 m. L'échantillon retenu est à une distance temporelle absolue médiane de 0,065 s, maximum 0,194 s du timestamp candidat.
- Contrôle croisé des 31 événements avec centerline : la distance GPS brute correspond à la distance reconstruite avec les composantes longitudinales/latérales V202 à une différence absolue médiane de 0,001 m, maximum 1,372 m.
- Cette mesure est la distance entre deux points GPS, pas entre les carrosseries. Elle ne sépare pas à elle seule longitudinal et latéral et ne permet pas de confirmer un chevauchement physique. Les coordonnées sont quantifiées et l'incertitude GPS/carrosserie n'est pas calibrée.
- Aucun dépassement confirmé ; `pass_confirmed=false` partout. Aucun seuil, interpolation, largeur/longueur de voiture, règle sportive, coefficient, pondération ou calendrier ajouté/modifié.
- Le workflow V203 ne se déclenche pas sur push ; la preuve est la CI PR pré-fusion. Aucun run V203 post-fusion distinct n'est revendiqué.
- Avancement global maintenu à **76 %**, delta **+0 point**. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : confronter les distances GPS brutes aux changements de rang enregistrés et examiner la précision/quantification de la source, sans fixer de seuil de proximité ni assimiler la distance entre points à un chevauchement des voitures.


## Livraison V204 — recoupement rangs / GPS — 26 décembre 2026, 11h57 Europe/Paris

- V204 PR #65 fusionnée par squash sur `main` : commit `e6a7e1999045976784f2da768779a3eb6a3e1976`.
- CI pré-fusion sur la tête finale de PR : run `51937685237`, conclusion **success**. Les 5 tests unitaires sont passés ; les artefacts V190 et V192 vérifiés ont été téléchargés ; l'audit complet a réussi ; artefact V204 `17908451180` publié.
- 48/48 candidats disposent d'un snapshot de position commun exactement au timestamp de l'événement.
- 7/48 événements disposent d'un snapshot de position commun suivant : 5 inversions d'ordre en faveur du défenseur, 2 ordres inchangés ; 41 n'ont pas de snapshot commun postérieur dans la capture.
- Les cinq inversions suivantes sont conservées sans promotion : Bahreïn 4/11 (+1,894 s), Japon 44/81 (+0,035 s, sans GPS apparié), Australie 20/23 (+0,388 s), Espagne 55/44 (+2,643 s), Abu Dhabi 63/10 (+0,047 s).
- Pour les 43 événements avec GPS apparié, les brackets autour du snapshot candidat fournissent 86 mesures de distance : médiane 6,903 m, min 0 m, max 41,348 m. Pour les snapshots de position suivants, 6 événements ont des brackets GPS (12 mesures) : médiane 6,700 m, min 0 m, max 29,611 m.
- Les distances GPS sont des distances point-à-point, pas entre carrosseries. Les changements de rang sont rares et ne prouvent pas à eux seuls un dépassement en piste. Aucun seuil ni interpolation.
- Aucun dépassement confirmé ; `pass_confirmed=false` partout. Aucun règlement, coefficient, pondération ou calendrier modifié.
- Le workflow V204 est déclenché sur pull_request/workflow_dispatch, pas sur push : le run cité est la CI PR pré-fusion ; aucun run V204 post-fusion distinct n'est revendiqué.
- Avancement global maintenu à **76 %**, delta **+0 point**. Tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : traiter les cinq inversions comme cas d'étude individuels, vérifier la qualité des flux et la chronologie, sans classifier automatiquement un dépassement.


## Livraison V205 — expertise ciblée des inversions de rang — 26 décembre 2026

- V205 PR #66 fusionnée par squash sur `main` : commit `120a7c8e9aff0b1e8593e6e25ba1b37d295a51dd`.
- CI dédiée PR : run `51938641379`, conclusion **success**. Les 5 tests unitaires sont réussis ; le diagnostic source V204 a été téléchargé ; l'audit V205 a été exécuté ; artefact `v205-rank-reversal-forensics` publié : `17908296737`.
- Le code isole les changements d'ordre où le défenseur passe devant, contrôle la stricte chronologie du snapshot suivant et distingue la disponibilité des brackets GPS événement/snapshot suivant.
- Les distances GPS sont reprises telles quelles de V204 : aucun recalcul, aucune interpolation, aucun seuil. Le cas sans GPS reste explicitement sans preuve GPS.
- `pass_confirmed=false` est conservé dans tous les cas, y compris si une distance est nulle. Aucun dépassement n'est promu.
- Aucun règlement, coefficient, pondération, calibration ou calendrier modifié.
- Avancement global maintenu à **76 %**, delta **+0 point** : V205 améliore l'analyse des preuves mais ne livre pas encore le producteur natif intra-tour attendu par la tâche 56.
- Prochaine priorité : exploiter les cinq fiches V205 et confronter les flux sources/horodatages individuels ; ensuite reprendre le chantier structurant du producteur natif de snapshots intra-tour, sans inventer de règle sportive.


## Relevé complémentaire — V205 analyse de phase de départ — 26 décembre 2026

- Travail conduit dans la PR [#68](https://github.com/arnorafter/jeu-f1/pull/68), branche `work/v205-start-phase-case-review-main`, sans modification de `main`.
- Correction de robustesse : les échantillons de télémétrie voiture et les chronologies de positions sont désormais triés explicitement par horodatage avant sélection ; l'ordre de retour des sources n'est plus supposé. Un test dédié utilise volontairement des lignes désordonnées.
- Correction CI : l'artefact V204 téléchargé est isolé dans `V204/verified-source/` pour ne pas entrer en collision avec le fichier V204 que le workflow vient de recalculer.
- Correction de concurrence : le workflow V205 de phase de départ utilise désormais un groupe de concurrence propre à son workflow ; il ne s'annule plus à cause du workflow V205 de forensics.
- CI sur le commit testé `e8321527fc06684bd7211c23e077eaa598f9ef99` :
  - V205 phase de départ : run [51939204845](https://github.com/arnorafter/jeu-f1/actions/runs/51939204845), **6 tests réussis**, téléchargements V190/V192/V204 réussis, audit exécuté et artefact publié.
  - V205 forensics : run [51939204883](https://github.com/arnorafter/jeu-f1/actions/runs/51939204883), **5 tests réussis**, audit et artefact publiés.
  - Workflow combiné V204/V205 : run [51939204804](https://github.com/arnorafter/jeu-f1/actions/runs/51939204804), tests V204 et V205 réussis, audit V204/V205 exécuté et artefacts publiés.
- Résultat V205 phase de départ : 5 inversions étudiées ; 5 horodatages SESSION STARTED retrouvés ; écarts min 6,919 s, médiane calculée 8,250 s, max 10,483 s ; 4 événements avec correspondance de tour GPS ; 0 dépassement confirmé.
- Une erreur initiale CI V204 a été diagnostiquée dans les logs : extraction de l'artefact sur un fichier déjà créé par l'audit du workflow. Le répertoire isolé corrige cette collision ; le run combiné ultérieur est vert.
- La médiane documentaire a été rectifiée de 8,194 s à 8,250 s pour correspondre au calcul effectif sur les cinq valeurs.
- Aucun coefficient, règle sportive, pondération, calibration ou calendrier modifié. Progression globale maintenue à **76 %**, delta **+0 point** : cette livraison améliore la qualité des audits mais ne livre pas le producteur natif intra-tour de la tâche 56.
- État au dernier contrôle : PR #68 ouverte ; commit de branche ultérieur `8a8135aad333fea12fd23dc295d1bf965d3ffdcc` ne modifie que la correction documentaire de médiane. Le dernier cycle CI vert couvre le code et les workflows au commit `e8321527fc06684bd7211c23e077eaa598f9ef99`. La fusion sur `main` n'est pas revendiquée.


### Addendum append-only — conservation de l'historique V205

- Le README V205 existant a été conservé intégralement ; l'analyse de phase de départ a été ajoutée à sa suite. Le diff final de la PR #68 est additif : **6 fichiers, 467 ajouts, 0 suppression** au dernier contrôle.
- Après les tests verts sur `e8321527fc06684bd7211c23e077eaa598f9ef99`, les commits suivants ont porté uniquement sur la correction de médiane documentaire, la conservation additive du README et le présent suivi. Aucun code exécuté par les tests n'a changé après le commit testé.
- Tête de branche PR au moment de cet addendum : `630a118662b2f8d299a949995519d3fa76cf96d8`. `main` reste sur `c1f691138a1cf90a8d7622525dfbc6b3da1275c4` tant que la PR n'est pas fusionnée.


### Rectificatif append-only — fusion V205 phase de départ

- Rectificatif au statut provisoire inscrit dans l'addendum précédent : la PR [#68](https://github.com/arnorafter/jeu-f1/pull/68) a depuis été **fusionnée** sur `main`.
- Commit de fusion vérifié : `c03da0216ca88856464f21fa45645f15fcc40dba`. Le commit précédent `c1f691138a1cf90a8d7622525dfbc6b3da1275c4` n'est plus la tête de `main`.
- La PR finale conserve le README V205 initial et ajoute le complément de phase de départ. Le diff annoncé par GitHub avant fusion était de 6 fichiers, 467 ajouts et 0 suppression.
- Les preuves CI restent celles du commit de code `e8321527fc06684bd7211c23e077eaa598f9ef99` : V205 phase de départ 6/6, V205 forensics 5/5, workflow combiné V204/V205 vert. Les commits postérieurs à ce commit de test n'ont modifié que la documentation et le suivi.
- Aucun changement de règle sportive, coefficient, pondération, calibration ou calendrier. Progression maintenue à 76 %, delta +0 point.


## Livraison V206 — affectation carburant par voiture et par tour — 26 décembre 2026, 12h15 Europe/Paris

- PR #69 fusionnée par squash sur main : commit 4b3ff2ad6a7b145857828e917c9e085820c3d7c1.
- CI PR run 51939709094 : conclusion success, 22 tests passés : 6 tests V206, 4 tests V168, 12 tests V86. Le run pré-fusion couvre le code fusionné ; aucun run post-fusion distinct n'est revendiqué.
- V168 utilisait un seul numéro de tour pour les 18 voitures dans chaque frame. V206 ajoute une affectation lap_by_car et lit la masse de carburant du ledger V86 pour chaque couple exact voiture/tour.
- Les contrôles rejettent les affectations incomplètes, tours hors course, retours de tour, lignes de ledger absentes, commandes incomplètes, horodatages non monotones et pas de temps irréguliers.
- V168 reste inchangé ; ses équations de force sont conservées. Les paramètres physiques restent externes et non calibrés. Aucune règle, coefficient, note, pondération ou calendrier modifié.
- V206 est un correctif de liaison, pas une validation physique finale ni un producteur natif complet. Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- Prochaine priorité selon la continuité main : tâche 54 — retrouver les paramètres historiques validés du départ, sans créer de valeurs par défaut. Ensuite seulement, tâche 56.


## Contrôle tâche 54 — preuve CI V187 et recherche des paramètres — 26 décembre 2026, 12h20 Europe/Paris

- Run global V86 dependency regression 51934165374, commit c270f726d00c14ae012e613cbea3133cd099d66e : **success**, 337 passed, 1 skipped, 37,18 s. La commande exécutée inclut V187/test_f1_starting_grid_v187.py.
- La réussite confirme la régression de la grille existante V187 ; elle ne couvre pas la séquence de feux, le tour de formation, le temps de réaction, l'envol ni les incidents.
- Recherche des paramètres historiques dans le classeur V69 et le classeur source V25_2 : aucune durée, aucun seuil de réaction/faux départ et aucune pénalité de départ chiffrés retrouvés. Les fichiers décrivent seulement la formation de grille, l'envol et les incidents possibles ; les règles qualitatives restent celles du fichier de continuité.
- Tâche 54 non clôturée ; progression globale inchangée à 76 %, delta +0 point. Aucun timing, seuil ou pénalité inventé.
- Suite : rechercher une spécification historique supplémentaire ou obtenir la validation explicite des paramètres manquants avant tout codage décisionnel.


## Livraison V207 — enregistrement des événements de départ — 26 décembre 2026, 12h20 Europe/Paris

- PR #71 fusionnée par squash sur main : commit c52f01a5caa8101b073b82c094ea79b44acf822a.
- CI PR run 51940241954 : conclusion success ; **16 tests passés** en 0,04 s. La commande inclut les tests V187 de grille et les tests V207.
- V207 enregistre cinq horodatages de feux, l'extinction réellement observée, le délai variable, le statut fourni du tour de formation et les timestamps de mouvement des 18 voitures.
- L'anticipation est signalée uniquement si le mouvement précède strictement l'extinction. Les réactions positives sont conservées sans classement bonne/tardive ; les valeurs absentes ne sont pas imputées.
- Aucun délai, seuil, bonus, pénalité ou taux d'incident inventé. Aucune procédure de tour de formation prétendue livrée. Tests synthétiques, non calibration F1.
- Tâche 54 toujours partielle ; avancement global maintenu à **76 %**, delta **+0 point**. Aucun règlement, coefficient, pondération ou calendrier modifié.
- Prochaine étape : retrouver/faire valider les paramètres numériques historiques de départ, puis seulement coder les classifications et incidents. La tâche 56 reste après la tâche 54.


## Livraison candidate V207 — contrat strict des entrées de grille — 26 décembre 2026

- Travail réalisé dans la PR [#70](https://github.com/arnorafter/jeu-f1/pull/70), branche `work/v207-starting-grid-input-contract`, tête contrôlée `66e7a634e2627a5d1d87923d473500c668e2a64b`. La branche `main` reste inchangée à `bc2365cf913d2ec8ac48e521c374bc406a28caca`.
- V207 ajoute une frontière de validation additive à V187 : 18 IDs textuels non vides, sans espaces parasites, uniques et identiques entre roster et ordre de qualification ; validation stricte des types de slots et des positions (booléens exclus). L'ordre de qualification est préservé.
- V187 n'est pas modifié. Aucun tour de formation, séquence de feux, délai variable, temps de réaction, seuil de faux départ, pénalité ou aléa n'est inventé. Aucun paramètre sportif modifié.
- CI dédiée PR : run [51940205111](https://github.com/arnorafter/jeu-f1/actions/runs/51940205111), échec de collecte dû à un nom d'import erroné ; corrigé dans le commit `09116b48778fdd623017baeedc984fa79e2c0a98`. Run [51940263210](https://github.com/arnorafter/jeu-f1/actions/runs/51940263210), 17 réussis / 6 échecs : import manquant du type `StartingGridSlotV187`, corrigé dans `d39f28647e095ad82e438733f36e20673c17992e`. Run [51940310844](https://github.com/arnorafter/jeu-f1/actions/runs/51940310844), 22 réussis / 1 échec : expression régulière d'un test trop stricte par rapport au message du validateur, corrigée dans `ed5d305063e7ed388e83baa1424d92c199554c69`.
- Le dernier commit documentaire de branche est `66e7a634e2627a5d1d87923d473500c668e2a64b`. Au dernier contrôle, aucun run Actions n'était encore associé à cette tête après la dernière correction ; aucun succès final V207 n'est revendiqué. La PR reste ouverte et non fusionnée.
- Avancement global maintenu à 76 %, delta +0 point : durcissement d'entrée et tests, sans livraison du tour de formation/feux/envol. La tâche 54 reste partielle.
- Prochaine preuve requise : exécuter la CI sur la dernière tête `66e7a634e2627a5d1d87923d473500c668e2a64b`, obtenir les 23 tests V207+V187 verts, puis seulement examiner une fusion. Les paramètres historiques chiffrés du départ ne sont toujours pas retrouvés ; aucune valeur ne doit être inventée.


### Rectificatif append-only — V207 déjà livré sur main, abandon du doublon #70 — 26 décembre 2026

- Une synchronisation tardive a révélé que la tête de main contenait déjà la livraison V207 réelle : PR #71, commit `c52f01a5caa8101b073b82c094ea79b44acf822a`, CI run `51940241954` success, 16 tests.
- La PR #70 créée pendant cette reprise portait à tort le même numéro V207 pour un validateur de grille redondant. Elle a été **fermée sans fusion** ; aucun de ses quatre fichiers n'a été promu sur main.
- Le candidat de branche secondaire créé pendant le contrôle a été nettoyé de ses deux fichiers Python ajoutés ; il ne fait l'objet d'aucune PR.
- V207 existant sur main reste la seule version de référence : enregistreur des cinq feux et mouvements, sans seuil de réaction, délai, pénalité ou aléa inventé.
- Le compte rendu provisoire ci-dessus qui présentait PR #70 comme candidate active est historique et rectifié par cette entrée. La progression reste 76 %, delta +0 point ; tâche 54 partielle.


## Livraison V208 — validation stricte des horodatages du départ — 26 décembre 2026

- PR #72 fusionnée par squash sur `main` : commit `ed7dfb422b74e4f54c0c21f35fc7cd832df8e903`.
- CI PR run `51940789235` : conclusion `success`. Le job a exécuté les tests V208, V207 et V187 ; les trois suites se sont terminées avec succès.
- Le nouvel adaptateur refuse les booléens, les chaînes numériques, NaN et les valeurs infinies pour les horodatages des feux, de l'extinction et des mouvements. Il exige exactement cinq horodatages de feux et une correspondance voiture → mouvement ; `None` reste une mesure manquante.
- Le résultat validé est transmis à l'enregistreur de départ existant. Les règles d'interprétation de celui-ci et la grille des 18 voitures restent inchangées.
- Aucun délai, seuil de réaction, règle de départ tardif, bonus, pénalité ou probabilité d'incident n'est ajouté. Aucune règle sportive, note, coefficient, pondération ou calendrier modifié.
- La tâche départ reste partielle : les mesures sont désormais mieux contrôlées, mais la simulation du tour de formation et les critères validés de réaction/envol/incidents restent à terminer. Avancement global maintenu à 76 %, delta +0 point.
- Prochaine étape : poursuivre l'assemblage de la procédure de départ avec les seules règles disponibles, puis identifier précisément les paramètres manquants à faire valider. Ne pas inventer de valeurs.


## Livraison V209 — ordre observé des premiers mouvements au départ — 26 décembre 2026 — 12h29 Europe/Paris

- PR [#73](https://github.com/arnorafter/jeu-f1/pull/73) fusionnée par squash sur `main` : commit `1003a25584761f10ba583647bc316f82827f85fa`.
- CI finale : run [51941266820](https://github.com/arnorafter/jeu-f1/actions/runs/51941266820), conclusion `success`, **40 tests passés** en 0,07 s (V209 + V208 + V207 + V187).
- V209 calcule l'ordre chronologique des premiers mouvements horodatés pour les 18 voitures. Des timestamps identiques partagent le même rang de compétition (ex. 1, 1, 3) ; une mesure manquante reste sans rang.
- La détection d'anticipation V207 est conservée. V209 n'infère ni position sur la piste, ni places gagnées, ni envol bon/tardif ; aucun seuil, délai, bonus, pénalité ou incident n'est ajouté.
- La CI a d'abord révélé une fixture d'égalité incorrecte ; le cas de test a été corrigé puis la suite complète a réussi sur la tête finale de PR. Les échecs initiaux ne sont pas présentés comme des échecs du code livré.
- Tâche 54 toujours **partielle** : grille, enregistrement et contrôle des horodatages, puis ordre de mouvement observé sont disponibles. La simulation physique du tour de formation, les critères approuvés de réaction/envol et les incidents de départ ne sont pas livrés faute de paramètres validés retrouvés.
- Avancement global conservé à **76 %**, delta **+0 point**. Aucun règlement, coefficient, pondération, calibration, note pilote ou calendrier modifié.
- Prochaine étape : retrouver la spécification validée du tour de formation, de la réaction tardive, du mauvais envol et des incidents ; ne pas coder de seuil ni de pénalité par défaut.


## Livraison candidate V210 — procédure de départ validée — 26 décembre 2026 — 12h38 Europe/Paris

- PR [#74](https://github.com/arnorafter/jeu-f1/pull/74) ouverte depuis `feature/v210-start-procedure`, tête `69d33139668804cfbe44bf8816070f5eaf3daf87`. La livraison n'est pas encore fusionnée sur `main`.
- V210 ajoute le plan d'un tour de formation en ordre de grille, poleman en tête, dépassement interdit sauf rétablissement de l'ordre après retard. Le champ `physical_lap_simulated=false` indique explicitement que la trajectoire physique du tour n'est pas encore intégrée à la boucle de course.
- Séquence reproductible : pré-départ bleu 5 s ; cinq feux rouges espacés d'une seconde ; extinction après un délai pseudo-aléatoire seedé de 1 à 3 s.
- Réactions classées selon les seuils validés : 0–0,20 exceptionnelle ; 0,21–0,30 excellente ; 0,31–0,40 bonne ; 0,41–0,50 moyenne ; 0,51–0,65 lente ; >0,65 mauvaise.
- Anticipation avant extinction : faux départ et pénalité fixe de 5 s. Une réaction lente ne reçoit aucune pénalité. Aucun 13e attribut pilote ajouté ; aucune place gagnée n'est déduite des seuls horodatages.
- CI dédiée [run 51942191139](https://github.com/arnorafter/jeu-f1/actions/runs/51942191139) : conclusion `success`, **35 tests passés** en 0,10 s (V187 + V209 + V210).
- Limites restantes : le plan de formation n'est pas une simulation physique complète ; les incidents aléatoires de départ restent non activés car aucune probabilité ni conséquence n'a été validée. La tâche 54 reste donc **partielle**.
- Avancement global maintenu à **76 %**, delta **+0 point**. Aucun autre bloc n'est commencé ; tâche 56 reste après clôture de la tâche 54.


### Rectificatif final — V210 fusionnée sur main — 26 décembre 2026 — 12h41 Europe/Paris

- La PR [#74](https://github.com/arnorafter/jeu-f1/pull/74) a été fusionnée par squash. Commit main : [af0b516038481a7ee6cb0d3437e510e35600a23d](https://github.com/arnorafter/jeu-f1/commit/af0b516038481a7ee6cb0d3437e510e35600a23d).
- Vérification post-fusion : les trois fichiers V210 et le workflow dédié sont présents sur `main`.
- CI post-fusion sur main : [run 51942308619](https://github.com/arnorafter/jeu-f1/actions/runs/51942308619), conclusion `success`, **35 tests passés** en 0,08 s. La CI PR précédente était également verte (run 51942191139, 35 tests).
- La tâche 54 demeure **partielle** : le plan du tour de formation est construit mais sa trajectoire n'est pas encore simulée physiquement dans la boucle ; les incidents aléatoires de départ ne sont pas activés. Pas de hausse artificielle du cumul : **76 %**, delta **+0 point**.
- Aucune mise à jour Render n'est nécessaire : livraison limitée au moteur Python et aux tests, sans changement de l'interface web.


### Précision de périmètre V210 — application de la pénalité — 26 décembre 2026

V210 détecte le faux départ et calcule une pénalité de 5,0 secondes par voiture concernée dans son rapport de départ. Cette valeur n'est pas encore raccordée au classement officiel final V95 : il ne faut donc pas prétendre qu'elle modifie déjà le résultat de course. Le raccordement au registre central des pénalités et à la classification finale reste une sous-tâche de la tâche 54, à tester sur une course complète. Les autres limites (trajectoire physique du tour de formation et incidents) demeurent inchangées.


## Livraison V211 — raccordement du faux départ au classement officiel — 26 décembre 2026

- PR [#75](https://github.com/arnorafter/jeu-f1/pull/75) fusionnée par squash sur `main` : commit [feb4349d44806cbbd779ff012189433e8fc0a81f](https://github.com/arnorafter/jeu-f1/commit/feb4349d44806cbbd779ff012189433e8fc0a81f).
- Fichiers V211 confirmés sur main : `V211/f1_start_penalty_classification_v211.py`, tests et README, plus workflow `.github/workflows/v211-start-penalty-classification.yml`.
- CI de la PR [run 51942951023](https://github.com/arnorafter/jeu-f1/actions/runs/51942951023) : success, **47 tests passés** en 0,10 s (V95, V187, V209, V210 et V211). Le workflow post-merge n'a pas fourni de run associé au commit de fusion lors du contrôle ; ne pas le présenter comme post-merge vérifié.
- V211 applique exactement +5,0 s au temps final des voitures signalées en faux départ, recalcule l'ordre et les écarts, puis appelle le classement V95 inchangé. Le barème 10/6/4/3/2/1 et le partage en cas d'égalité restent inchangés. Les traces tour par tour et le ledger physique restent inchangés.
- Limite : V211 est un pont de classification pour un résultat V93 déjà simulé. Il n'orchestre pas encore la séquence V210 dans V103 ; le tour de formation n'est toujours pas simulé physiquement dans la boucle de course. Les flux V161/V167 ne sont pas une physique causalement synchronisée avec V86/V91 et ne sont pas utilisés comme substitut.
- Tâche 54 toujours **partielle**. Avancement global conservé à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 après clôture de la tâche 54.



## Livraison V212 — noyau cinématique du tour de formation — 26 décembre 2026

- PR [#76](https://github.com/arnorafter/jeu-f1/pull/76) fusionnée par squash sur `main` : commit [fe61e0efbfd68ddaa321b3af351a1f3f7e7e6daa](https://github.com/arnorafter/jeu-f1/commit/fe61e0efbfd68ddaa321b3af351a1f3f7e7e6daa).
- Fichiers présents sur `main` : `V212/f1_formation_lap_kinematics_v212.py`, tests, README et workflow `.github/workflows/v212-formation-lap-kinematics.yml`.
- CI de la PR [run 51944100509](https://github.com/arnorafter/jeu-f1/actions/runs/51944100509) : success, **9 tests passés**. Le contrôle initial avait détecté une erreur de syntaxe ; elle a été corrigée, puis la tête finale de PR a passé les 9 tests.
- V212 simule la progression cinématique d'un tour pour exactement 18 voitures, avec ordre de grille conservé, 17 écarts adjacents explicitement fournis, vitesses échantillonnées par voiture, pas de temps et durée maximale explicites. Le poursuivant ne peut pas dépasser son prédécesseur. Les temps de franchissement sont interpolés dans le pas de temps.
- Chaque voiture parcourt une longueur de circuit complète depuis son emplacement de grille. Aucun espacement, vitesse, longueur de circuit, consommation, réglage ou paramètre sportif n'est inventé : ces valeurs sont des entrées obligatoires.
- **Limite majeure conservée honnêtement :** V212 est un noyau cinématique isolé. Il n'est pas encore raccordé à l'état interne ni à la boucle historique V86/V91/V103, et ne transmet donc pas encore le carburant, les pneus ou l'état moteur au départ V210. La tâche 54 n'est pas clôturée.
- V210, V211, V95 et les moteurs historiques restent inchangés. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.
- Avancement global maintenu à **76 %**, delta **+0 point** : livraison technique utile, mais pas encore intégration complète du tour de formation dans la course réelle.
- Prochaine étape : construire l'adaptateur entre le modèle de véhicule du moteur de course et V212, en identifiant les vrais champs d'état à préserver et sans substituer de paramètres arbitraires. Vérifier ensuite une course complète avant de clore la tâche 54.


## Correctif V213 — validation géométrique de la grille — 26 décembre 2026 — 13h02 Europe/Paris

- Branche candidate : `feature/v213-v212-grid-geometry-guard`, créée depuis `main` au commit `4e8def3b786edc6d9e11ed407b6da2e2ab53af98`.
- V212 rejetait les espacements non positifs, mais n'empêchait pas que leur somme atteigne ou dépasse la longueur du circuit. Dans ce cas, une cible de franchissement pouvait être égale ou antérieure à la position initiale d'une voiture, provoquant un tour impossible à terminer.
- Correctif additif : validation `sum(grid_gaps_m) < track_length_m` avant la simulation. Aucun espacement, longueur de circuit, vitesse ou paramètre sportif n'est créé ou modifié.
- Deux tests de régression couvrent les cas égal et supérieur à la longueur de circuit. Le test existant du cas nominal et les huit autres tests V212 sont conservés.
- V210, V211, V91, V95, le calendrier, les coefficients et les règles validées restent inchangés.
- CI à confirmer sur la PR avant toute qualification de succès. Pas de hausse de progression annoncée : tâche 54 partielle, cumul 76 %, delta +0 point.
- Prochaine étape après validation : reprendre l'adaptateur physique en respectant les limites de données du moteur V91 ; ne pas assimiler les chronos moyens à une télémétrie instantanée.


### Correctif de fixture V213 après premier run CI — 26 décembre 2026 — 13h04 Europe/Paris

- Premier run PR #77 : GitHub Actions [run 51944962462](https://github.com/arnorafter/jeu-f1/actions/runs/51944962462), échec de la suite V212 : **9 tests réussis, 1 échec**.
- Analyse du log : le premier cas du nouveau test utilisait des espacements totalisant 220 m sur un circuit de 1 000 m ; la fixture n'était donc pas invalide et l'attente de rejet était incorrecte. Le second cas (170 m sur 170 m) était correctement construit.
- Correction limitée au test : le premier cas utilise maintenant une longueur de 219 m pour tester strictement le dépassement ; le second conserve l'égalité. Le code de production n'a pas été modifié après ce run.
- Nouveau run CI à attendre. La PR reste ouverte ; aucune fusion ni validation n'est annoncée à ce stade. Progression 76 %, delta +0 point.


### Livraison V213 fusionnée — 26 décembre 2026 — 13h05 Europe/Paris

- PR [#77](https://github.com/arnorafter/jeu-f1/pull/77) fusionnée par squash sur `main` : commit [99bcd5b43faaed5de3fc2700597fcf5b833cb329](https://github.com/arnorafter/jeu-f1/commit/99bcd5b43faaed5de3fc2700597fcf5b833cb329).
- Correctif présent sur `main` : V212 rejette désormais les grilles dont la somme des 17 espacements est égale ou supérieure à la longueur du circuit.
- CI PR [run 51945022175](https://github.com/arnorafter/jeu-f1/actions/runs/51945022175) : conclusion `success`, **10/10 tests V212 réussis** en 0,009 s. Le premier run [51944962462](https://github.com/arnorafter/jeu-f1/actions/runs/51944962462) avait échoué à cause d'une fixture erronée ; la fixture a été corrigée et le nouveau run est vert.
- Contrôle post-fusion : PR #77 fermée et fusionnée ; code, tests, README et les deux suivis sont présents sur `main`. Aucun run `push` associé au commit de fusion n'était retourné au contrôle ; la preuve CI annoncée reste donc celle de la PR.
- Aucun paramètre sportif, vitesse, espacement, longueur de circuit, carburant, pneu, état moteur, coefficient ou règle validée n'a été changé. V210, V211, V91 et V95 restent intacts.
- Tâche 54 toujours partielle ; progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc commencé ; tâche 56 reste après clôture de la tâche 54.
- Prochaine étape : concevoir l'adaptateur de formation à partir des états réels V91. Le moteur fournit des chronos de tour moyens et les états de carburant/pneus/moteur par fin de tour, mais pas de vitesses instantanées ni de restauration complète de l'état de pneu. Ne pas simuler le raccordement par des vitesses ou états inventés.


## Livraison V214 — pont tour de formation → départ — 26 décembre 2026 — 13h10 Europe/Paris

- PR [#78](https://github.com/arnorafter/jeu-f1/pull/78) fusionnée sur `main` par squash : commit [29aa5df55e8c387e19e28e5f883750619fadbbd6](https://github.com/arnorafter/jeu-f1/commit/29aa5df55e8c387e19e28e5f883750619fadbbd6).
- Nouveau module `V214/f1_formation_start_bridge_v214.py` : prend un run V161 synchronisé fourni explicitement, contrôle les 18 IDs, l'ordre de grille, la longueur de circuit indépendante, la cadence et les vitesses positives ; transmet les échantillons de vitesse réels à V212 avec les 17 espacements fournis ; n'appelle V210 qu'après achèvement du tour.
- V210 conserve les feux, les catégories de réaction et la pénalité approuvée de 5 s pour faux départ. V212 conserve l'ordre des 18 voitures et ses contrôles de durée/géométrie.
- CI PR [run 51945604264](https://github.com/arnorafter/jeu-f1/actions/runs/51945604264) : **7 tests passés** en 0,11 s. Un premier run [51945480803](https://github.com/arnorafter/jeu-f1/actions/runs/51945480803) a échoué car le workflow n'incluait pas les chemins PYTHONPATH V207–V209 ; la CI a ensuite révélé un test de longueur qui comparait le run à sa propre longueur au lieu d'une longueur de référence indépendante. Les deux points ont été corrigés ; le run final est vert.
- Limite critique explicitement conservée dans README V214 : le profil V161 est un mouvement paramétré fourni séparément ; le pont ne couple pas causalement l'état carburant/pneus/moteur de V91. V91 expose une physique par tour, pas encore l'API temporelle nécessaire pour reprendre/restaurer cet état après le tour de formation. Il serait faux d'annoncer l'intégration complète à V91 ou la clôture de la tâche 54.
- Aucun paramètre sportif, coefficient, note, réglage, calendrier ou version historique n'a été remplacé. V210/V211/V212/V213 restent intacts ; V214 est additif.
- Tâche 54 : enrichie mais toujours partielle. Progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.
- Prochaine priorité technique : faire évoluer V91 avec un contrat explicite de snapshot/restauration temporelle de l'état pneu, carburant et moteur, puis exécuter une formation et la course sur une même continuité d'état. Ne pas reconstruire ces états à partir des chronos moyens ni d'un mouvement V161 indépendant.


## Livraison V215 — continuité d'état physique V91 entre segments — 26 décembre 2026 — 13h24 Europe/Paris

- PR [#79](https://github.com/arnorafter/jeu-f1/pull/79) fusionnée par squash sur main : commit [a664b26ede93b4b995c548f5d463303a3841b802](https://github.com/arnorafter/jeu-f1/commit/a664b26ede93b4b995c548f5d463303a3841b802).
- Nouveau contrat RacePhysicsSnapshotV215 : copie profonde des objets réels TyreState V40 et EngineState V41, plus carburant, horloge cumulée, dernier tour, arrêts, mode, temps de franchissement et composés déjà utilisés. Le snapshot est associé à un identifiant voiture et ne peut pas être restauré sur une autre voiture.
- V91 accepte désormais un snapshot initial par voiture et restitue 18 snapshots finaux. Les champs start_lap et end_lap permettent de découper une course en segments tout en conservant race_laps et l'index global du tour pour les décisions IA. Ces champs ont été ajoutés en fin de configuration pour préserver l'ordre des paramètres positionnels existants.
- Test de référence V215 : une course V91 complète de 4 tours est comparée à la même course coupée après le premier tour, avec capture puis restauration des 18 états. Les ledgers physiques, décisions, arrêts, classement final et états finaux sont identiques. Les copies profondes des objets pneus/moteur et le rejet d'un snapshot attribué à une autre voiture sont aussi testés.
- CI PR V215 [run 51946834255](https://github.com/arnorafter/jeu-f1/actions/runs/51946834255) : **341 tests réussis, 1 ignoré** en 37,43 s. Régression V211 [run 51946834145](https://github.com/arnorafter/jeu-f1/actions/runs/51946834145) : **47 tests réussis**. Contrôles post-fusion main : V86 run 51947010667 et V211 run 51947010537, tous deux success.
- Première régression détectée : les workflows V211 puis V125/V126/V127 n'avaient pas encore V215 dans leur PYTHONPATH. Les erreurs d'import ont été identifiées dans les logs, sans être masquées, puis corrigées dans le PR #80 ci-dessous.
- Limite conservée : V215 assure la continuité carburant/pneus/moteur à chaque frontière de tour dans V91. Il ne convertit pas les temps moyens en vitesse instantanée et ne raccorde pas encore causalement les vitesses V161/V212/V214 à la physique V91. Ne pas déclarer la tâche 54 terminée.
- Aucun règlement, seuil de départ, pénalité, coefficient, pondération, note, réglage, calibration ou calendrier gelé n'a été modifié. Tâche 54 toujours partielle ; progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.


## Correctif CI V215 — dépendances des workflows V125 à V127 — 26 décembre 2026 — 13h24 Europe/Paris

- PR [#80](https://github.com/arnorafter/jeu-f1/pull/80) fusionnée par squash sur main : commit [9d9643c9a71cc6ccdda742c789e5c203888d592d](https://github.com/arnorafter/jeu-f1/commit/9d9643c9a71cc6ccdda742c789e5c203888d592d).
- Ajout de V215 aux chemins d'import et aux filtres de déclenchement des workflows V125, V126 et V127. Ces trois workflows exécutent désormais aussi leurs tests sur la tête d'une pull request, au lieu de ne vérifier que main.
- CI PR #80 : V125 **10 tests réussis** (4 V124 + 6 V125), V126 **13 tests réussis**, V127 **35 tests réussis**. Contrôles post-fusion main 51947249272 (V125), 51947249255 (V126) et 51947249316 (V127) : tous success.
- La chaîne de dépendances V91 → V215 est donc couverte par les workflows V86/V91, V211, V125, V126 et V127. Les échecs initiaux liés au chemin d'import sont corrigés et les exécutions finales sont vertes.
- Aucun code métier ni paramètre sportif modifié dans ce correctif. Avancement global maintenu à **76 %**, delta **+0 point** ; tâche 54 partielle.

### Prochaine action — V216

Composer explicitement la séquence V214 de formation/départ avec les snapshots V215 : capturer l'état V91 au terme du tour de formation, ne libérer la procédure V210 qu'après validation V214, puis reprendre V91 au tour global suivant. Garder distinctes les données cinématiques V161/V212 et la physique par tour V91 tant qu'une synchronisation temporelle réelle n'existe pas. Tester une course complète de 18 voitures avant toute clôture de la tâche 54.



## Livraison V216 — orchestration formation → départ → course complète — 26 décembre 2026 — 13h38 Europe/Paris

- PR [#81](https://github.com/arnorafter/jeu-f1/pull/81) fusionnée sur `main` par squash : commit [8ec307b953c7cb85a125a695acce3150569c4090](https://github.com/arnorafter/jeu-f1/commit/8ec307b953c7cb85a125a695acce3150569c4090).
- V216 compose V92 (potentiel appliqué une fois), V94 (validation pneus), V91 (tour de formation physique et course complète), V214/V212 (formation cinématique puis départ V210), V215 (snapshots réels) et V211/V95 (pénalité et classement).
- La formation V91 avance les états physiques pneus, carburant et moteur. Le chrono officiel de course repart à zéro ; le temps physique cumulé est conservé séparément. La grille de départ est conservée en cas d'égalité.
- V216 compare les 18 durées de formation V91 et V212 à 1 microseconde près. Toute différence ou longueur de circuit incohérente bloque le départ et la course. Les faux départs sont transmis à V211/V95 avec la pénalité approuvée de 5 secondes.
- Tests ciblés V216 inclus dans la suite globale : le log CI confirme **347 tests réussis, 1 ignoré** en 36,49 s sur la tête finale de PR ; après fusion, la régression V86 du commit main confirme de nouveau **347 réussis, 1 ignoré** en 37,90 s (run [51948804180](https://github.com/arnorafter/jeu-f1/actions/runs/51948804180)). Le workflow V211 post-fusion est également vert : **47 tests réussis** (run [51948804209](https://github.com/arnorafter/jeu-f1/actions/runs/51948804209)). Le workflow V127 post-fusion est vert : **35 tests réussis** (run [51948804167](https://github.com/arnorafter/jeu-f1/actions/runs/51948804167)). V125 et V126 sont également en succès sur main (runs [51948804264](https://github.com/arnorafter/jeu-f1/actions/runs/51948804264) et [51948804232](https://github.com/arnorafter/jeu-f1/actions/runs/51948804232)).
- **Limite majeure toujours explicite :** le modèle cinématique V161/V212 et le modèle physique par tour V91 ne sont pas couplés causalement à chaque pas de temps à l'intérieur du tour. V216 exige seulement une égalité de durée à la frontière du tour et transfère le snapshot V91 exact. Aucune simulation synchronisée instantanée n'est revendiquée.
- Aucun règlement, seuil, barème, coefficient, pondération, note, réglage, calibration ou calendrier gelé n'a été modifié.
- **Tâche 54 : encore partielle**, car la synchronisation intra-tour et la validation complète des règles de départ restant à retrouver/valider ne sont pas résolues. **Progression globale maintenue à 76 %, delta +0 pt**. La tâche 56 reste interdite avant clôture formelle de la tâche 54.
- Prochaine action : vérifier le raccordement des 18 vitesses/positions de formation avec le départ, puis rechercher les paramètres validés manquants de la tâche 54. Ne pas inventer de seuil ou de chronologie et ne pas ouvrir la tâche 56.



## Livraison V217 — registre des incidents observés au départ — 26 décembre 2026 — 13h45 Europe/Paris

- PR [#82](https://github.com/arnorafter/jeu-f1/pull/82) fusionnée par squash sur `main` : commit [39b143c018414ada730fd172ed88d46b70ff7dc0](https://github.com/arnorafter/jeu-f1/commit/39b143c018414ada730fd172ed88d46b70ff7dc0).
- V217 ajoute un registre d'observations explicites : identifiant événement, code source, horodatage, voitures concernées, provenance et détail. Il valide la grille et le contexte V210 sur exactement 18 voitures, rejette les timestamps invalides, identifiants dupliqués et voitures inconnues, puis trie les événements de façon déterministe.
- V217 ne génère aucun incident et n'applique aucune sanction, abandon, neutralisation ou tour supplémentaire : aucune taxonomie, probabilité ni matrice de conséquences n'a été validée. Les faits fournis restent distincts des décisions sportives.
- CI sur la tête finale de PR : **360 tests réussis, 1 ignoré** en 32,36 s. CI post-fusion sur main, commit `39b143c018414ada730fd172ed88d46b70ff7dc0`, run [51949499367](https://github.com/arnorafter/jeu-f1/actions/runs/51949499367) : **360 tests réussis, 1 ignoré** en 32,10 s.
- Fichiers V217 confirmés sur main : `V217/f1_start_incident_evidence_v217.py`, tests et README. Workflow V86 inclut le test V217 dans sa régression.
- Aucun paramètre de départ V210, pénalité V211, barème V95, règle, coefficient, pondération, note, réglage, calibration ou calendrier gelé n'a été modifié.
- **Tâche 54 toujours partielle** : le registre d'incidents est un réceptacle de faits externes, pas un générateur ni un moteur de conséquences. Le couplage V91/V161 reste limité à une vérification de durée à la frontière du tour. **Cumul global maintenu à 76 %, delta +0 pt** ; tâche 56 non reprise.
- Prochaine action : raccorder le registre V217 à l'orchestration complète sans lui attribuer d'effet sportif, puis auditer ce qui manque encore à la tâche 54. Les probabilités et conséquences d'incidents restent en attente d'une spécification approuvée.



## Livraison V218 — rattachement des incidents au résultat complet — 26 décembre 2026

- PR [#83](https://github.com/arnorafter/jeu-f1/pull/83) fusionnée sur `main` : commit [5dd97b7c1d507883e14721dc828089eebe027392](https://github.com/arnorafter/jeu-f1/commit/5dd97b7c1d507883e14721dc828089eebe027392).
- V218 exécute l'orchestration complète V216 puis attache au résultat le registre V217 provenant de la procédure V210 effectivement exécutée. Les observations ne modifient ni la physique, ni les pénalités, ni le classement.
- Tests de la PR #83 : **363 tests réussis, 1 ignoré** en 38,69 s (run [51949798107](https://github.com/arnorafter/jeu-f1/actions/runs/51949798107)). Le run post-fusion main [51950005502](https://github.com/arnorafter/jeu-f1/actions/runs/51950005502) était encore en cours au moment de ce relevé ; ne pas le présenter comme vert avant son résultat final.
- Les tests V218 vérifient le chemin complet sur 18 voitures, la conservation d'un incident explicite, l'absence d'incident inventé lorsque le registre est vide, le rejet d'une voiture inconnue et l'identité du classement/pénalités par rapport à V216 seul.
- Aucune taxonomie, probabilité ou conséquence d'incident n'est inventée. Tâche 54 toujours partielle ; progression globale maintenue à 76 %, delta +0 pt. Tâche 56 non reprise.



## Vérification post-fusion V218 — 26 décembre 2026

- Le run post-fusion main [51950005502](https://github.com/arnorafter/jeu-f1/actions/runs/51950005502), sur le commit de fusion V218 `5dd97b7c1d507883e14721dc828089eebe027392`, est terminé avec succès.
- Résultat : **363 tests réussis, 1 ignoré** en 35,12 s.
- La régression V86 exécute désormais les tests V216, V217 et V218 dans le même ensemble. Les tests de V218 confirment que le registre d'incidents est attaché au résultat de course sans altérer la classification ni les pénalités.
- Tâche 54 reste partielle ; progression globale 76 %, delta +0 pt.


## Relevé horaire — 26 décembre 2026, 14h08 (Europe/Paris)

**Cumul global conservé : 76 %** · **Delta : +0 point**. Livraison V219 fusionnée et vérifiée : prévalidation des observations d'incidents avant simulation, normalisation selon la grille officielle et rejet des entrées invalides avant lancement du moteur. PR #84, commit `d4e08ea297ba75c56f727668966b923974b7d33d`, CI post-fusion run 51951937233 : success. Les paramètres sportifs, pénalités, chronos et classement restent inchangés. Tâche 54 partielle ; priorité suivante : étudier une interface temporelle commune V91/V161 pour un couplage causal intra-tour, sans inventer de physique ni modifier les règles gelées. Tâche 56 reste gelée.

| 26/12/2026 14h08 | 76 % | +0 pt | V219 fusionnée, PR #84, CI post-fusion 51951937233 success |


## Relevé horaire — 26 décembre 2026, 16h05 (Europe/Paris)

- Vérification du dépôt : branche de référence `main`, dernier commit avant intervention `6db42bf4ac8637c738f336b4349c5bc4b675e7f2`. Branche de travail V220 : `feature/v220-strict-incident-identifiers`, tête PR `5565e1350581570c111c5435e2edac732496d46b`.
- PR [#85](https://github.com/arnorafter/jeu-f1/pull/85) fusionnée en squash sur `main` : commit [31c75a7d992328b36d6274c6c93dcab38248ece6](https://github.com/arnorafter/jeu-f1/commit/31c75a7d992328b36d6274c6c93dcab38248ece6). V220 ajoute le contrôle strict des types d'identifiants de grille et d'incidents avant délégation à V219 ; aucune règle sportive, pénalité, physique ou classification n'est modifiée.
- CI PR [run 51958053369](https://github.com/arnorafter/jeu-f1/actions/runs/51958053369) : succès confirmé ; le journal du job indique **376 tests réussis, 1 ignoré en 38,08 s**. Le run post-fusion déclenché sur `push` n'est pas retourné par l'API au contrôle de 16h05 ; aucun succès post-fusion n'est revendiqué.
- Relecture du tableau maître : tâche 55 terminée ; tâche 54 toujours partielle. V216 garantit une égalité de durée à la frontière du tour mais documente explicitement l'absence de couplage causal V91/V161 à chaque pas de temps. V161/V160/V212/V214 restent des modèles/bridges distincts ; V91 fait évoluer pneus, carburant et moteur par tour. La synchronisation intra-tour demeure la prochaine priorité technique, sous réserve de ne pas inventer de paramètres dynamiques ni de règles de départ non validées.
- Aucun pourcentage global supplémentaire acquis : **76 % conservés, delta +0 pt**. Tâche 56 maintenue gelée. Aucun paramètre, tableau, version antérieure ou résultat n'a été remplacé.


## Livraisons interface — V235 et V236 — 26 décembre 2026, 18h38 (Europe/Paris)

### V235 — réglages conseillés visibles par circuit
- PR [#101](https://github.com/arnorafter/jeu-f1/pull/101) fusionnée sur main ; commit `668b5cd781b8e91d020e7bbc8c0ece5743686d10`.
- Écran « Nouvelle partie » : sélection d'un des 18 GP et consultation des huit recommandations de départ V229 et des plages de vitesse lentes/moyennes/rapides et ligne droite.
- Les recommandations restent provisoires et ne sont pas injectées dans les performances en course.
- Tests ciblés V235 et régression V86 avant fusion : succès. Contrôles post-fusion V235 run `51990472777` et V86 run `51990472751` : succès.
- Déploiement Render du commit V235 : live.

### V236 — planificateur interactif des essais libres
- PR [#102](https://github.com/arnorafter/jeu-f1/pull/102) fusionnée sur main ; commit `806c8f860c9fb723e8a2eec29a8abba62a2986e9`.
- L'écran permet de choisir les programmes des trois séances, compte les tests de chaque paramètre et applique les plages d'information validées : 70 / 30 / 13 / 5 points.
- Les deux retours des coéquipiers ne peuvent être attribués qu'à deux paramètres non testés ; la plage correspondante est de 30 points.
- Les optima restent cachés. Aucun malus chronométrique ni effet physique n'est calculé à ce stade ; aucune valeur cible n'est inventée.
- Tests ciblés V236 post-fusion run `51991013856` : succès. Régression globale V86 post-fusion run `51991013876` : succès.
- Déploiement Render du commit V236 : live sur le service gratuit existant, auto-déploiement main activé.

### Limites et prochaine priorité
- Ces deux livraisons rendent les réglages et les essais libres consultables/interactifs ; elles ne rendent pas encore la saison simulable de bout en bout.
- Prochaine priorité : raccorder les optima cachés par GP/session et le calcul du malus chronométrique validé (`0,00526316 s) par point d'écart), sans confondre recommandations provisoires et optima approuvés.
- Les règles, notes, pondérations et coefficients figés restent inchangés. Ne pas modifier artificiellement le pourcentage global de la tâche 54 : ces livraisons UI sont distinctes de sa clôture.



## Livraison V238 — optima de réglage par circuit et par saison — 26 décembre 2026

- Nouvelle branche additive : `feature/v238-seasonal-setup-optima`, créée depuis `main` au commit de référence `0153b2590f996c603ed0596bb6721d1150195c3b`.
- À la demande de l'utilisateur, V238 définit 144 optima internes par saison (18 GP × 8 paramètres validés) sur une échelle abstraite de jeu de 0 à 100 points. Les valeurs sont des cibles de conception, pas des unités physiques ni des mesures télémétriques.
- Le snapshot initial 2027 est archivé dans `V238/seasonal_optima_2027.json`. Les valeurs sont dérivées des profils géométriques simplifiés V115 : charge aéro adaptée au tracé, compromis hauteur de caisse, modes moteur, suspension, freinage et différentiel. Exemple de cohérence : Monza reçoit moins d'appui que Zandvoort.
- Le générateur des saisons suivantes exige le snapshot immédiatement précédent. Chaque paramètre de chaque GP évolue individuellement de 2 à 8 points par saison, à la hausse ou à la baisse, de façon déterministe et reproductible. Les limites 0–100 sont respectées ; l'objet de la saison précédente n'est jamais muté.
- Ajout de 7 tests ciblés couvrant les 18 circuits, les 144 valeurs, l'ordre officiel, la cohérence Monza/Zandvoort, les variations annuelles 2–8, le déterminisme, l'absence de mutation et le rejet des années sautées.
- Workflow GitHub Actions dédié créé : `.github/workflows/v238-seasonal-setup-optima.yml`. Les tests sont déclenchés sur les changements V238 et ses dépendances.
- **État CI au moment de ce relevé : en attente de retour GitHub Actions.** Aucun résultat de test n'est annoncé avant lecture du run.
- V229, V235, V236 et V237 restent intacts. Le coefficient de malus V237 (0,00526316 s/point), les règles sportives, les notes, pondérations et le calendrier ne sont pas modifiés. V238 ne raccorde pas encore les optima au calcul de performance ou à l'écran joueur.
- Progression globale conservée à **76 %**, delta **+0 pt** : registre et génération annuelle livrés en branche, intégration fonctionnelle à poursuivre après validation CI. Aucun autre projet ni tâche de course sans rapport n'est démarré.



## Vérification et fusion V238 — 26 décembre 2026

- PR [#104](https://github.com/arnorafter/jeu-f1/pull/104) fusionnée par squash dans `main` ; commit : `097aa08b6e9ff58b225a727269c9f4483f421ee0`.
- Workflow V238 [run 51994394487](https://github.com/arnorafter/jeu-f1/actions/runs/51994394487) : **7 tests réussis, 0 échec**.
- Régression générale V86 [run 51994394558](https://github.com/arnorafter/jeu-f1/actions/runs/51994394558) : **383 tests réussis, 1 ignoré**, conclusion du workflow `success`. L'étape moteur et l'audit V198 ont terminé avec succès.
- Les sept fichiers V238 et les modifications de raccordement CI sont intégrés dans `main`. Les fichiers historiques V229/V235/V236/V237 et les anciens relevés n'ont pas été remplacés.
- Le snapshot 2027 constitue l'archive de départ. Les snapshots 2028 et suivants devront être ajoutés sous de nouveaux noms après génération depuis la saison immédiatement précédente.
- Limite restante : V238 n'est pas encore raccordé à l'interface d'essais libres ni au calcul de malus V237. Prochaine priorité : adapter le registre V238 au contrat V237 (résolution par GP/séance sans exposer la cible), puis brancher le calcul du malus au résultat des essais libres. Ne pas appliquer les optima directement à la performance course avant cette intégration et ses tests.
- Avancement global du projet maintenu à **76 %**, delta **+0 pt** : V238 est une livraison technique validée, mais ne clôture pas à elle seule une tâche métier du tableau maître.



## Restauration V237 — moteur de calcul du malus des réglages — 26 décembre 2026, 20h15 (Europe/Paris)

- Audit réel de l'arborescence `main` : aucun dossier ni module V237 n'était présent, malgré les références historiques au coefficient et à l'intégration V237. La spécification de référence `SPECIFICATIONS/REGLAGES_ESSAIS_LIBRES_REFERENCE.md` était bien présente et reste la source de vérité.
- PR [#106](https://github.com/arnorafter/jeu-f1/pull/106) fusionnée par squash dans `main` ; commit [5e1cc1a](https://github.com/arnorafter/jeu-f1/commit/5e1cc1a717f5791275873f2f57861f09e5466eb0).
- Restauration additive de `V237/setup_penalty_engine_v237.py` : somme des écarts absolus sur les huit paramètres × **0,00526316 seconde par point et par tour**. Validation stricte des huit valeurs entières 0–100 et de la séance (qualification/course). Le résultat ne renvoie ni optimum caché ni détail d'écart par paramètre.
- Workflow PR [run 51995395764](https://github.com/arnorafter/jeu-f1/actions/runs/51995395764) : **7 tests réussis, 0 échec**. Les tests couvrent l'égalité parfaite, un écart de 5 points, le scénario de calibration à 285 points (1,5000006 s/tour), la symétrie, les séances, les entrées invalides et la non-divulgation des optima.
- **Limite d'intégration conservée volontairement :** les snapshots V238/V239/V240 sont actuellement déclarés `ALL_SESSIONS`, tandis que la spécification exige des optima distincts qualification/course. V237 reçoit donc des optima déjà résolus par son appelant ; aucune valeur de séance n'est inventée et aucun branchement joueur/course n'est revendiqué à ce stade.
- V239/V240 : PR [#105](https://github.com/arnorafter/jeu-f1/pull/105) toujours ouverte. Son workflow [run 51995036777](https://github.com/arnorafter/jeu-f1/actions/runs/51995036777) confirme **6 tests réussis, 0 échec** sur les 18 circuits et les deux états météo. Ces fichiers ne sont pas encore intégrés à `main`.
- Aucun règlement, barème, coefficient, pondération, note, historique saisonnier ou résultat antérieur n'a été modifié. Progression globale maintenue à **76 %**, delta **+0 pt** : moteur V237 restauré et testé, mais raccordement aux optima de séance et aux essais libres non terminé.

| 26/12/2026 20h15 | 76 % | +0 pt | V237 restaurée, PR #106 fusionnée, CI PR 7/7 ; PR #105 météo 6/6 encore ouverte |



## Intégration des référentiels météo V239/V240 — 26 décembre 2026, 20h16 (Europe/Paris)

- PR [#105](https://github.com/arnorafter/jeu-f1/pull/105) fusionnée par squash dans `main` ; commit [724fdeb](https://github.com/arnorafter/jeu-f1/commit/724fdeb9f24a114fb1af00302e5d71459f7d7a12).
- Les deux référentiels sont désormais publiés : **V239 piste humide** et **V240 piste détrempée**, chacun avec 18 GP × 8 paramètres. Contrôle de cohérence réalisé sur les 18 GP et l'ordre officiel : appui avant/arrière supérieur au sec en humide, puis encore supérieur en détrempé ; hauteur de caisse plus élevée en détrempé ; ajustements de moteur, suspension, freinage et différentiel respectent les sens et amplitudes documentés.
- CI PR [run 51995036777](https://github.com/arnorafter/jeu-f1/actions/runs/51995036777) : **6 tests réussis, 0 échec**. La nouvelle exécution post-fusion main [run 51995600251](https://github.com/arnorafter/jeu-f1/actions/runs/51995600251) est déclenchée et encore en cours à l'heure du relevé ; résultat à confirmer.
- Le référentiel sec V238 reste inchangé. Les snapshots 2027 sont des points de jeu abstraits 0–100 dérivés des profils géométriques simplifiés, pas des mesures télémétriques.
- **Raccordement joueur/course non encore effectué :** V238/V239/V240 utilisent actuellement `ALL_SESSIONS` pour leurs lignes de cible, alors que la spécification validée demande des optima distincts qualification/course. Le moteur V237 est maintenant présent sur `main`, mais il attend des optima de séance déjà résolus. Il faut d'abord créer les deux cibles de séance sans inventer leur écart, puis relier les trois programmes d'essais libres, le calcul du malus et les résultats de course.
- Aucun coefficient, règle, barème, historique ou paramètre figé n'a été changé. Avancement global maintenu à **76 %**, delta **+0 pt** : référentiels météo fusionnés et testés sur PR, intégration fonctionnelle à poursuivre.

| 26/12/2026 20h16 | 76 % | +0 pt | V239/V240 fusionnées, PR #105, CI PR 6/6 ; CI post-fusion en cours |



## Confirmation post-fusion V239/V240 — 26 décembre 2026

- Le workflow post-fusion sur `main` [run 51995600251](https://github.com/arnorafter/jeu-f1/actions/runs/51995600251) est terminé avec succès : **6 tests réussis, 0 échec**.
- Les fichiers V239/V240 et leur workflow dédié sont bien présents sur `main`. Les tests couvrent les 18 × 8 cibles, la progression d'appui entre sec/humide/détrempé, l'évolution annuelle 2–8 points et l'immuabilité des saisons antérieures.
- Le cumul reste **76 %**, delta **+0 pt** : le référentiel météo est désormais livré et validé, mais les cibles qualification/course et le raccordement aux essais libres restent à terminer.


## Livraison candidate V242 — résolution des optima par séance — 26 décembre 2026

- Branche additive : `feature/v242-session-specific-setup-optima`, PR [#108](https://github.com/arnorafter/jeu-f1/pull/108), ouverte vers `main`.
- Ajout du résolveur V242 : les six réglages non moteur utilisent une cible `ALL_SESSIONS` partagée ; les deux réglages moteur exigent une cible explicite `QUALIFYING` et une cible `RACE`. La sélection est stricte par GP, saison et météo (DRY/WET/SOAKED).
- Intégration du calcul V237 sans exposer les optima ni les écarts individuels. Les valeurs non approuvées, doublons, valeurs hors 0–100 et cibles moteur manquantes sont refusés.
- Les tests V242 couvrent les 18 GP × 3 météos avec des fixtures explicitement synthétiques ; ces nombres ne sont pas des cibles réelles du jeu.
- **Limite métier confirmée :** V238/V239/V240 ne contiennent actuellement qu'une cible `ALL_SESSIONS` pour chaque paramètre. Les valeurs moteur qualification/course doivent encore être calibrées et approuvées. V242 refuse donc volontairement le calcul réel tant que ces cibles manquent. Aucune valeur moteur n'a été inventée et aucun snapshot historique n'a été modifié.
- Workflow V242 dédié ajouté. Résultat CI de la PR #108 : en attente de vérification ; aucune réussite de test n'est revendiquée à ce relevé.
- PR #107 (régression globale) reste ouverte ; son run 51995705754 est terminé avec conclusion GitHub `success`, mais le relevé de jobs consulté ne montre pas explicitement une étape de tests V237/V238/V239/V240. Ne pas considérer leur couverture globale comme acquise avant audit du diff et des logs.
- Avancement global maintenu à **76 %**, delta **+0 pt** : V242 constitue un contrat de résolution testable, mais les cibles moteur approuvées et le branchement complet à l'interface d'essais libres/course restent à faire.


## Confirmation de fusion V242 — 26 décembre 2026

- PR [#108](https://github.com/arnorafter/jeu-f1/pull/108) fusionnée par squash dans `main` ; commit de fusion : [fe09448c](https://github.com/arnorafter/jeu-f1/commit/fe09448c48f2f35297fc76d470bf142d5466ffdb).
- Le workflow V242 sur la branche de livraison a terminé avec succès : run [51996605670](https://github.com/arnorafter/jeu-f1/actions/runs/51996605670), **5 tests réussis, 0 échec**. Les tests couvrent les 18 identifiants de GP du référentiel V238 et les trois météos, avec des valeurs synthétiques de test uniquement.
- Vérification post-fusion : le résolveur, les tests, le README et le workflow V242 sont présents sur `main`. Les fichiers V238/V239/V240 sont inchangés.
- Correction du relevé précédent : PR #108 n'est plus ouverte et son CI n'est plus en attente ; elle est fusionnée et les 5 tests V242 sont verts.
- La calibration des deux cibles moteur par séance reste à produire et à approuver. Aucune valeur n'a été inventée ; l'exécution réelle du malus reste volontairement bloquée tant que ces cibles manquent.
- Progression globale maintenue à **76 %**, delta **+0 pt** : le résolveur est livré et testé, mais les données moteur de séance et le branchement complet à l'interface d'essais libres/course restent nécessaires.


## Intégration de la régression globale V241 et préparation V243 — 26 décembre 2026

- PR [#107](https://github.com/arnorafter/jeu-f1/pull/107) fusionnée par squash dans `main` ; commit [c2539863](https://github.com/arnorafter/jeu-f1/commit/c25398637e470de383cb03067c17731eb0d9f96c).
- Audit du fichier workflow de la PR et des logs du job : la batterie générale inclut bien V237, V238 et V239/V240. Le run PR [51995705754](https://github.com/arnorafter/jeu-f1/actions/runs/51995705754) a terminé avec succès : **396 tests réussis, 1 ignoré, 5 sous-tests réussis**.
- Après fusion, le workflow V86 sur `main` contient bien les imports et appels de tests V237, V238 et V239/V240. Aucun résultat post-fusion n'est revendiqué à ce stade.
- PR [#109](https://github.com/arnorafter/jeu-f1/pull/109) ouverte : elle ajoute V242 à la régression générale (déclenchement sur V242, chemin d'import et exécution de son test). Le run push [51996769243](https://github.com/arnorafter/jeu-f1/actions/runs/51996769243) est en cours au moment du relevé ; résultat à contrôler avant fusion.
- V242 est déjà fusionnée (PR #108, commit fe09448c) et ses tests dédiés ont réussi (5/5). Les cibles moteur distinctes qualification/course restent à calibrer et approuver ; aucune valeur n'a été créée artificiellement.
- Avancement global conservé à **76 %**, delta **+0 pt**. Ces livraisons renforcent les fondations et les tests, sans encore raccorder les optima approuvés à l'écran d'essais libres et au moteur de course.


## Fusion V243 et régression globale — 26 décembre 2026

- PR [#109](https://github.com/arnorafter/jeu-f1/pull/109) fusionnée dans `main` par squash ; commit [2f1d5079](https://github.com/arnorafter/jeu-f1/commit/2f1d50796031a756a53d818ddca6c183c8d00805).
- Avant fusion, workflow global sur la branche PR terminé avec succès : run [51996769243](https://github.com/arnorafter/jeu-f1/actions/runs/51996769243), **401 tests réussis, 1 ignoré, 5 sous-tests réussis**. Le journal confirme l'exécution de `V242/test_session_specific_setup_optima_v242.py` en plus des tests V237/V238/V239-V240.
- Les étapes d'audit GPS et de génération d'artefact V198 ont également terminé avec succès. Aucun run post-fusion n'a été émis par le filtre du workflow pour ce commit ; le succès mentionné est celui du commit de PR avant fusion.
- Avancement global maintenu à **76 %**, delta **+0 pt** : la régression protège désormais V242, mais les cibles moteur distinctes et le raccordement aux écrans et à la course ne sont pas encore livrés.


## Fusion V244 — lecture des vrais référentiels météo — 26 décembre 2026

- PR [#110](https://github.com/arnorafter/jeu-f1/pull/110) fusionnée dans `main` ; commit [63780075](https://github.com/arnorafter/jeu-f1/commit/63780075534d0b71031f5efa540d0b56aac6cbdc).
- Le workflow global de la PR a réussi : run [51997360984](https://github.com/arnorafter/jeu-f1/actions/runs/51997360984), **408 tests réussis, 1 ignoré, 5 sous-tests réussis**. Le journal confirme l'exécution du test V244, de la suite globale, de l'audit GPS et de l'upload de l'artefact V198.
- V244 lit maintenant les vrais snapshots JSON V238/V239/V240 et extrait **324 cibles approuvées réelles** pour les six réglages non moteur (18 GP × 3 météos × 6 réglages). Il exige une calibration moteur distincte, approuvée et complète de **216 valeurs** avant tout calcul (18 GP × 3 météos × 2 modes moteur × 2 séances).
- Vérification post-fusion : les modules et le workflow V244 sont présents sur `main`. Les empreintes des trois JSON V238/V239/V240 sont identiques à celles relevées avant V244 ; les archives n'ont pas été modifiées.
- Les valeurs moteur dans les tests sont synthétiques et réservées aux tests. Aucun fichier de calibration moteur réel n'a été ajouté. Le calcul réel reste bloqué tant que les 216 cibles n'ont pas été calibrées et approuvées.
- Avancement global maintenu à **76 %**, delta **+0 pt** : la lecture des vrais optima partagés est maintenant raccordée au résolveur, mais la calibration moteur et l'intégration finale dans les écrans et le moteur de course restent à faire.


## Fusion V245 — état de disponibilité des réglages visible dans l'application — 26 décembre 2026

- PR [#111](https://github.com/arnorafter/jeu-f1/pull/111) fusionnée dans `main` ; commit [cf3fdf0e](https://github.com/arnorafter/jeu-f1/commit/cf3fdf0ec91c68c09497146de7c1d2355c390bd2).
- La batterie générale de la PR a terminé avec succès : run [51997882321](https://github.com/arnorafter/jeu-f1/actions/runs/51997882321), **412 tests réussis, 1 ignoré et 5 sous-tests réussis**. Le journal confirme le test HTTP réel de `/api/new-game/setup-optima-status` et la batterie moteur complète.
- Vérification après fusion : le module V245, le service API et l'écran de nouvelle partie sont présents sur `main`. Le workflow post-fusion n'a pas produit de run associé au commit de fusion dans la consultation effectuée ; le succès certifié est celui de la PR avant fusion.
- L'écran peut désormais afficher le statut des réglages sans révéler les optima : 324 cibles communes chargées, 216 cibles moteur distinctes attendues, calcul bloqué tant que leur calibration n'est pas approuvée.
- Avancement global maintenu à **76 %**, delta **+0 pt** : la visibilité du blocage est meilleure, mais les optima moteur et leur raccordement au calcul de course restent à terminer.


## Fusion V246 — raccord essais libres / prévol course / état des réglages — 26 décembre 2026

- PR [#112](https://github.com/arnorafter/jeu-f1/pull/112) fusionnée dans `main` ; commit [75c1833b](https://github.com/arnorafter/jeu-f1/commit/75c1833b815956fab9ef2835a2dad91b801d8039).
- Batterie générale de la PR réussie : run [51998565938](https://github.com/arnorafter/jeu-f1/actions/runs/51998565938), **416 tests réussis, 1 ignoré et 5 sous-tests réussis**. Les workflows ciblés V235 (recommandations circuit) et V236 (essais libres) ont aussi terminé avec succès.
- V246 expose un état commun dans les réponses des essais libres, de la validation de nouvelle partie et du prévol des 18 plans de course. L'écran des essais libres affiche maintenant explicitement que les retours sont actifs mais que le malus de réglage n'est pas encore appliqué aux chronos.
- Vérification post-fusion : module, tests, service, écran et workflow présents sur `main`. Trois workflows post-fusion sont en file d'attente au moment de la vérification ; les résultats certifiés ci-dessus sont ceux du commit PR avant fusion.
- Avancement global maintenu à **76 %**, delta **+0 pt** : le raccord de statut est livré, mais pas le calcul de malus moteur ni son application aux chronos de course.


## Livraison V247 + correctif de régression — 26 décembre 2026 — 20h59 Europe/Paris

- La PR [#114](https://github.com/arnorafter/jeu-f1/pull/114) a été fusionnée par squash sur `main` : commit [a63c647c934e9de6242902fb75e49bb150b1cf1c](https://github.com/arnorafter/jeu-f1/commit/a63c647c934e9de6242902fb75e49bb150b1cf1c).
- Cette livraison intègre V247 et ses 216 cibles moteur par GP, météo et séance, avec la règle approuvée de 7 points d'écart entre les deux modes selon la séance. Les fichiers V247 et la calibration moteur ont été vérifiés présents sur `main` après fusion.
- Correctif des attentes devenues obsolètes dans les tests V111 et V246 : le statut doit maintenant reconnaître les 216 cibles moteur approuvées et disponibles, sans exposer les optima cachés. Le statut précise toujours que le malus n'est pas encore appliqué aux chronos de course.
- CI de la tête de PR avant fusion : [run 51999761331](https://github.com/arnorafter/jeu-f1/actions/runs/51999761331), **420 tests réussis, 1 ignoré et 5 sous-tests réussis** en 36,16 s ; audit GPS/V198 et publication de l'artefact également réussis.
- Le run post-fusion sur le commit de fusion n'était pas encore visible au moment du relevé ; ne pas le présenter comme confirmé.
- La PR #113 est devenue redondante après cette fusion et a été fermée sans modification supplémentaire.
- Audit des données : les snapshots V238/V239/V240 sont acceptés par le validateur sur 0–100, mais leurs optima existants ne couvrent pas réellement cette échelle. La recalibration complète reste un chantier distinct ; les snapshots historiques n'ont pas été modifiés.
- Aucun malus n'est encore raccordé à la boucle de course V86. Avancement global conservé à **76 %**, delta **+0 pt** : la disponibilité de calibration est corrigée, mais aucun gain gameplay complet n'est revendiqué.


## Fusion V248–V251 — recalibration complète des optima sur l'échelle 0–100 — 26 décembre 2026

- PR [#115](https://github.com/arnorafter/jeu-f1/pull/115) fusionnée par squash dans `main` ; commit [d68837a3](https://github.com/arnorafter/jeu-f1/commit/d68837a38bd5215c5a6ef7601500db70ca811867).
- Nouveaux snapshots immuables : V248 sec, V249 humide et V250 détrempé, soit 18 GP × 8 réglages × 3 météos = **432 optima**. V251 ajoute **216 cibles moteur** (18 GP × 3 météos × 2 modes × 2 séances).
- Les données utilisent désormais réellement l'échelle complète : sur les 432 optima météo, minimum **0**, maximum **100**, 45 valeurs sous 20 et 40 au-dessus de 80. En sec, on trouve notamment 10 et 95. Les valeurs sont des points abstraits de réglage, normalisés séparément par paramètre à partir des profils géométriques des 18 circuits, et non des mesures physiques.
- Les règles météo sont conservées : davantage d'appui et de hauteur de caisse en piste détrempée ; les modes moteur sont réduits et restent compatibles avec l'écart de 7 points entre séances. Les six réglages non moteur gardent la même cible en qualification et en course.
- Le résolveur V244 et l'état de disponibilité V245 lisent maintenant les nouveaux snapshots et la calibration V251. Le statut joueur reste limité aux nombres et à la disponibilité ; aucun optimum caché n'est exposé.
- CI complète de la PR réussie : [run 52005609572](https://github.com/arnorafter/jeu-f1/actions/runs/52005609572), **429 tests réussis, 1 ignoré et 5 sous-tests réussis** en 39,73 s ; audit GPS/V198 et publication de l'artefact également réussis.
- Vérification post-fusion : les quatre fichiers JSON, les modules de calibration, l'adaptateur et le workflow sont présents sur `main`. Le workflow post-fusion [run 52005779590](https://github.com/arnorafter/jeu-f1/actions/runs/52005779590) était encore en cours lors de cette mise à jour.
- Les snapshots V238/V239/V240 et l'ancienne calibration V244 ont été conservés sans écrasement. Le premier passage CI avait révélé une différence de métadonnée dans le test de reproductibilité ; elle a été corrigée et la seconde exécution complète a réussi.
- Le calcul du malus n'est toujours pas injecté dans la boucle des chronos de course V86 : cette livraison corrige et élargit la calibration, mais ne revendique pas encore son application en course. Avancement global conservé à **76 %**, delta **+0 pt**.



## Intégration V252 — malus de réglage appliqué à chaque tour dans V86 — 26 décembre 2026 — 21h50 Europe/Paris

- PR [#116](https://github.com/arnorafter/jeu-f1/pull/116) fusionnée par squash dans `main` ; commit de fusion [5666d3fd](https://github.com/arnorafter/jeu-f1/commit/5666d3fd7b23a9de072049506ff9ab1168d67c1c).
- V252 charge les snapshots approuvés V248/V249/V250 et la calibration moteur V251, calcule le malus RACE pour les huit réglages de chacun des 18 pilotes et le transmet au moteur V86.
- Le moteur ajoute le malus au chrono de chaque tour avant l'accumulation du temps total. Un mode strict bloque le départ si une seule voiture ne possède pas de malus approuvé. Les simulations historiques restent compatibles lorsqu'elles n'activent pas ce mode.
- Les optima cachés et les écarts par paramètre ne sont pas exposés. L'intégration V86 est explicitement limitée au sec ; la physique des pneus pluie/intermédiaires reste non intégrée.
- Batterie générale de la PR réussie : [run 52006631462](https://github.com/arnorafter/jeu-f1/actions/runs/52006631462), **434 tests réussis, 1 ignoré et 5 sous-tests réussis** en 40,00 s. Les étapes d'audit GPS/V198 et de publication de l'artefact ont également réussi.
- Vérification post-fusion : le moteur V86 modifié, le module V252, ses tests et le workflow de régression sont présents sur `main`.
- **Limite restante importante :** le lanceur de saison actuellement utilisé par l'API (V119/V103, construit à partir des plans V117/V91) n'est pas encore raccordé à cette nouvelle intégration V86. V252 est une intégration réelle et testée dans V86, mais le parcours complet depuis l'écran de nouvelle partie jusqu'aux chronos de la saison n'est donc pas encore validé.
- Avancement global conservé à **76 %**, delta **+0 pt** : la brique de calcul et d'application par tour est livrée dans V86 ; son branchement au lanceur et au flux réel de la saison reste à faire.



## Intégration V253 — raccord au moteur de saison V91/V101 — 26 décembre 2026 — 21h58 Europe/Paris

- PR [#117](https://github.com/arnorafter/jeu-f1/pull/117) fusionnée par squash dans `main` ; commit de fusion [0472733d](https://github.com/arnorafter/jeu-f1/commit/0472733d2e54feea13ea7ba23f3be2cbe01e75a8).
- Audit du flux réel : le lanceur V119 construit des plans V103 ; ceux-ci passent par V102 puis le moteur événementiel V101, qui porte sa propre boucle physique. Le simple raccord V91 ne suffisait donc pas ; V101 a également été corrigé pour ajouter le malus au chrono de chaque tour.
- V253 prépare un plan V103 avec les optima approuvés V248–V251 pour les 18 pilotes et le GP concerné. Le verrou strict empêche une course de démarrer si un malus manque. Les tours de formation restent non pénalisés.
- Test de bout en bout réussi dans le vrai chemin V103 → V102 → V101 : le malus est bien visible dans le chrono du premier tour et dans le temps cumulé. Le test vérifie également le verrou de sécurité, l'exhaustivité des 18 réglages, le refus de la météo non sèche et l'absence de malus pendant la formation.
- CI générale de la PR réussie : [run 52007536456](https://github.com/arnorafter/jeu-f1/actions/runs/52007536456), **439 tests réussis, 1 ignoré et 5 sous-tests réussis** en 40,16 s. Les workflows spécialisés V125, V126, V127, V211, V225 et V227 ont également réussi.
- Vérification post-fusion : les fichiers V91, V101, V253, ses tests et le workflow de régression sont présents sur `main`. Le workflow post-fusion V86 [run 52007691438](https://github.com/arnorafter/jeu-f1/actions/runs/52007691438) est encore en file d'attente au moment de ce relevé.
- **Limite restante :** le contrat HTTP et l'écran de nouvelle partie V119 ne transmettent pas encore les réglages choisis pour chaque pilote et chaque GP. V253 sait préparer les plans du moteur actif, mais l'interface doit encore fournir les réglages des 18 pilotes. Il faut définir la logique de choix des réglages pour les cinq équipes adverses avant d'automatiser cette saisie sans inventer leur comportement.
- Avancement global maintenu à **76 %**, delta **+0 pt** : le calcul par tour est désormais raccordé et testé dans le moteur réellement utilisé par la saison ; le branchement UI/API complet et les choix IA des équipes adverses restent à terminer.



## Fusion V254–V255 — IA adverse aux essais et fenêtres de pneus par portion — 26 décembre 2026 — 21h22 Europe/Paris

- PR [#119](https://github.com/arnorafter/jeu-f1/pull/119) fusionnée par squash dans `main` ; commit de fusion [113053af](https://github.com/arnorafter/jeu-f1/commit/113053afa713ff4a690c13c89ccd86cdf14c709d).
- **V254 — décisions IA des cinq écuries adverses :** les 15 pilotes adverses choisissent chacun trois programmes d'essais parmi les quatre programmes validés et huit valeurs de réglage 0–100. Les choix reposent sur la géométrie publique du circuit et le style du pilote ; son attribut « réglages » module l'amplitude des erreurs. Les choix sont déterministes avec une graine, mais varient par pilote, circuit et graine. Aucun optimum caché V238–V251 n'est lu.
- **V255 — fenêtres pneus selon l'eau présente sur chaque portion :** sec 0–20, intermédiaire 30–60, pluie 70–100. Les transitions 21–29 et 61–69 restent volontairement indécises ; à 25, sec/intermédiaire sont à égalité, et à 65 intermédiaire/pluie. Les valeurs continues sont également gérées dans les intervalles ouverts (20,30) et (60,70). L'analyse utilise les 1 350 portions V132, pondérées par leur longueur, et accepte un niveau d'eau distinct par portion ou quatre niveaux par catégorie de portion.
- Écran « Nouvelle partie » : prévisualisation des choix des cinq IA et analyse interactive des fenêtres pneus. API dédiées ajoutées. V118 reflète désormais que les réglages sont partiellement disponibles ; V246 indique que le pont V253 est prêt mais pas encore alimenté par le lanceur V119.
- Tests ciblés sur la tête de PR : [run 52010116113](https://github.com/arnorafter/jeu-f1/actions/runs/52010116113), **22 tests réussis** en 1,11 s. Les contrôles couvrent les 15 pilotes adverses, les trois séances, les huit valeurs, l'effet du niveau « réglages », la reproductibilité, les cas 25/65 et les valeurs continues, les 1 350 portions, les API HTTP et l'écran.
- Régression générale avant fusion : [run 52010120785](https://github.com/arnorafter/jeu-f1/actions/runs/52010120785), **461 tests réussis, 1 ignoré et 5 sous-tests réussis** en 43,87 s ; audit GPS/V198 et publication de l'artefact réussis.
- Vérification post-fusion : modules V254/V255, API V111, écran V113, état V118/V246 et workflows présents sur `main`. Les tests ciblés post-fusion [run 52010343933](https://github.com/arnorafter/jeu-f1/actions/runs/52010343933) ont également réussi, **22/22**. La régression générale post-fusion [run 52010343951](https://github.com/arnorafter/jeu-f1/actions/runs/52010343951) était encore en cours lors de ce relevé.
- **Limites à ne pas masquer :** V254 est une prévisualisation de décisions IA ; ses réglages ne sont pas encore automatiquement injectés par V119 dans les plans de saison. Pour les pneus, V255 classe les fenêtres d'utilisation, mais ne calcule aucun écart chronométrique : aucun coefficient en secondes n'a été validé. La physique intermédiaire/pluie de V91/V101 reste bloquée ; aucun départ humide n'est activé.
- Avancement global maintenu à **76 %**, delta **+0 pt** : les décisions IA et l'analyse des pneus sont maintenant visibles et testées, mais leur raccord au lancement complet d'une saison et la physique humide restent à terminer.



### Confirmation post-fusion V254–V255 — 26 décembre 2026

- Le workflow général post-fusion [run 52010343951](https://github.com/arnorafter/jeu-f1/actions/runs/52010343951) est terminé avec succès : **461 tests réussis, 1 ignoré et 5 sous-tests réussis** en 44,49 s ; audit GPS/V198 et publication de l'artefact réussis.
- Le workflow ciblé post-fusion [run 52010343933](https://github.com/arnorafter/jeu-f1/actions/runs/52010343933) est également terminé avec succès : **22 tests réussis**.
- Le workflow de recommandations visibles V235 [run 52010343986](https://github.com/arnorafter/jeu-f1/actions/runs/52010343986) a aussi réussi.
- Les modules et les deux aperçus interactifs sont donc confirmés sur `main`. Les limites fonctionnelles notées dans le relevé V254–V255 restent inchangées : les choix adverses ne sont pas encore injectés automatiquement par V119 ; la physique pluie/intermédiaire et les écarts de chrono associés restent à implémenter et calibrer.



## V257 — intégration réelle des cinq IA dans le lancement de saison — 26 décembre 2026

- PR [#120](https://github.com/arnorafter/jeu-f1/pull/120) fusionnée par squash dans `main` ; commit de fusion [fa60be67](https://github.com/arnorafter/jeu-f1/commit/fa60be67442d4ddbfb11e15df587a6702eaa2708).
- **Les cinq IA sont maintenant raccordées au vrai lancement V119/V103**, et non plus seulement à un aperçu. Pour chacun des 18 GP, les 15 pilotes adverses produisent leurs choix, qui sont réunis avec les réglages explicitement fournis pour les trois pilotes de l'écurie humaine. Le pont V253 applique ensuite le même calcul de pénalité de réglage aux 18 pilotes avant la simulation.
- **Équité d'information :** chaque pilote adverse choisit trois programmes parmi les quatre proposés au joueur ; les largeurs d'information sont strictement celles de V236 (0 test = 70, 1 = 30, 2 = 13, 3+ = 5). L'IA choisit également deux retours de coéquipier parmi les paramètres non testés. Son niveau « réglages » module la marge d'erreur. Le troisième programme peut être ajusté pour conserver deux paramètres disponibles au retour coéquipier.
- Les décisions IA utilisent uniquement la géométrie publique du circuit, les attributs de pilote disponibles et la graine de simulation. Elles sont prises **avant** l'appel au résolveur V253 ; elles ne reçoivent ni optimum caché, ni pénalité calculée, ni météo future. Un test de source vérifie l'absence d'import de snapshots ou calibrations cachés dans le module de décision.
- **Sécurité d'entrée :** le lancement refuse de deviner les réglages humains. Il exige explicitement les huit valeurs (0–100) pour chacun des trois pilotes de l'équipe du joueur sur chacun des 18 GP. Les données manquantes ou invalides bloquent la préparation.
- Lancement V119 de bout en bout testé avec 5 équipes adverses, 15 pilotes IA, 3 pilotes humains et les 18 GP. Chaque voiture reçoit son malus de réglage approuvé dans le vrai moteur de saison.
- **Température pneus :** le résultat V255 est désormais explicitement marqué comme préliminaire : `tyre_temperature_assessed=false`, `final_tyre_choice_available=false`. L'écran avertit qu'un intermédiaire froid à 30 peut rester inefficace. Aucun choix final n'est autorisé sur la seule humidité. Les fenêtres thermiques et coefficients ne sont pas inventés ; ils devront provenir du modèle physique et d'une calibration validée.
- Tests ciblés pré-fusion : [run 52011530063](https://github.com/arnorafter/jeu-f1/actions/runs/52011530063) réussi ; tests de pratique et d'écran réussis. Régression générale pré-fusion [run 52011530085](https://github.com/arnorafter/jeu-f1/actions/runs/52011530085) : **469 tests réussis, 1 ignoré et 5 sous-tests réussis** en 50,39 s ; audit GPS/V198 et artefact réussis.
- Vérification post-fusion : modules V257/V254/V255, raccord V119, réponse API V111, écran V113 et workflow présents sur `main`. Régression générale post-fusion [run 52011756589](https://github.com/arnorafter/jeu-f1/actions/runs/52011756589) : **469 tests réussis, 1 ignoré et 5 sous-tests réussis** en 49,59 s. Workflows ciblés post-fusion V236 [run 52011756722](https://github.com/arnorafter/jeu-f1/actions/runs/52011756722) et V235 [run 52011756650](https://github.com/arnorafter/jeu-f1/actions/runs/52011756650) réussis.
- **Limites restantes :** l'écran ne collecte pas encore toutes les 8 valeurs de l'équipe humaine pour chacun des 18 GP ; le contrat V119/V257 les exige et refuse de les inventer. Les courses humides restent bloquées tant que la physique intermédiaire/pluie et la température de ces gommes ne sont pas implémentées et calibrées. V255 ne donne donc qu'une préférence d'humidité provisoire, pas une recommandation finale.
- **Avancement global : 81 % (+5 points)**. Cette hausse correspond à l'intégration effective et testée des cinq équipes IA dans le moteur de saison. Le raccord de saisie joueur, la température et la physique des pneus intermédiaires/pluie restent ouverts.


## V258 — interactions de course en direct — 26 décembre 2026

- PR [#121](https://github.com/arnorafter/jeu-f1/pull/121) fusionnée dans `main` ; commit [11514efc](https://github.com/arnorafter/jeu-f1/commit/11514efcf853e4af32600d17b177efbe7ebeb159).
- Nouvelle brique `V258/live_grand_prix_interaction_v258.py` :
  - Flashs d'événement limités à un à la fois, dédoublonnés et déclenchés uniquement par un signal observé ; un tour sans événement ne génère aucun flash.
  - Radio ingénieur : demandes sur les concurrents, la météo, les pneus, la stratégie et le timing des stands ; réponse limitée aux données réellement disponibles, sans météo future inventée ni accès aux optima cachés.
  - Arrêt manuel : appel aux stands, bouton STOP activé uniquement lorsque le repère de la zone d'arrêt est visible, puis bouton RELEASE verrouillé jusqu'à la fin du service et au signal du mécanicien.
  - Caméra dédiée aux tentatives de dépassement et de défense (vue embarquée immersive ou TV), ainsi qu'à l'entrée, l'arrêt et la sortie des stands.
- **Tests de la PR :** régression générale [run 52013403811](https://github.com/arnorafter/jeu-f1/actions/runs/52013403811) réussie : **482 tests réussis, 1 ignoré et 5 sous-tests réussis** en 40,36 s. Les tests V258 vérifient les tours calmes, la priorité et l'anti-répétition des flashs, les réponses factuelles de l'ingénieur, les deux boutons des stands et les vues caméra.
- Après fusion, les trois fichiers V258 et le workflow de régression ont été relus sur `main`.
- **Limite explicite :** V258 fournit les règles d'interaction et les machines d'état testées ; elles ne sont pas encore reliées à la boucle de course V101/V103 ni à une interface graphique de course en direct. Les dépassements réels, leurs seuils, les signaux météo/Safety Car et la chronologie des arrêts doivent encore être fournis par le moteur, sans fréquence artificielle ni coefficients inventés.
- **Avancement global : inchangé.** Une brique logique testée n'est pas comptée comme une fonctionnalité de course terminée tant que le joueur ne peut pas l'utiliser de bout en bout.
- **Prochaine étape :** raccorder V258 à un vrai déroulement de course interactif : génération d'événements à partir de la situation réelle, réponses radio alimentées par les états V101, séquence de stand pilotable et bascule caméra sur les duels. Conserver les tours calmes possibles.


## V260 — point d'entrée des décisions joueur entre les tours — 26 décembre 2026

- PR [#123](https://github.com/arnorafter/jeu-f1/pull/123) fusionnée dans `main`, commit [409a376a](https://github.com/arnorafter/jeu-f1/commit/409a376acb4baf57014b7426202e52bbca7e9d73).
- Modification additive de `V101/f1_event_driven_race_engine_v101.py` : nouveau callback facultatif `lap_control_source`, appelé au début de chaque tour et alimenté uniquement par les classements, données physiques et arrêts des tours déjà terminés.
- Le callback peut fournir un mode moteur pour le tour qui commence et un composé slick pour un arrêt à la fin de ce tour. Les choix sont réellement appliqués par le moteur physique V101.
- Si le callback renvoie un objet vide, la simulation poursuit normalement : aucune décision joueur n'est imposée à chaque tour.
- Garde-fous : refus des voitures inconnues, modes moteur invalides, composés non slick, directives non autorisées et doubles arrêts sur le même tour. Les anciennes utilisations de V101 restent compatibles sans callback.
- Tests PR #123 : régression générale [run 52014527940](https://github.com/arnorafter/jeu-f1/actions/runs/52014527940) réussie : **494 tests réussis, 1 ignoré et 5 sous-tests réussis** en 49,44 s ; audit GPS/V198 et artefact réussis.
- Les workflows post-fusion sont lancés sur `main` : régression générale [run 52014714732](https://github.com/arnorafter/jeu-f1/actions/runs/52014714732) et workflows complémentaires V125/V126/V127 en attente de vérification finale.
- **Limite explicite :** ce point d'entrée permet à la simulation d'accepter les décisions par tour ; il ne constitue pas encore une session web interactive qui attend les clics. L'interface, le déclenchement sélectif des pauses sur événements significatifs, la caméra d'action et les commandes STOP/RELEASE restent à raccorder.
- **Avancement global : inchangé** tant que les décisions ne sont pas utilisables de bout en bout dans l'écran de course.
- **Prochaine étape :** construire la session de course interactive et son interface, avec pause uniquement lorsqu'un événement pertinent nécessite une décision, informations ingénieur à la demande, et poursuite automatique des tours calmes.


## Relevé — 26 décembre 2026, 23h06 (Europe/Paris) — V261 session de Grand Prix

- Référentiel vérifié au début du cycle : `main` = `649122ab92da9a5e7a655247854c0cee4fe48b42`. Dépôt public `arnorafter/jeu-f1`, aucune modification de `main` effectuée pendant ce cycle.
- Branche additive : `feature/v261-live-grand-prix-session`, PR [#124](https://github.com/arnorafter/jeu-f1/pull/124), tête vérifiée `a231b88ab8d416847231da18bf4492d279fe3f33`. PR ouverte, non fusionnée.
- V261 ajoute une page de course `/race`, un démarrage de GP sur le moteur V101 avec les 18 voitures, un classement de fin de tour, les commandes moteur/pneus entre les tours et une radio ingénieur fondée sur les observations déjà terminées. Le tableau de bord V105 pointe vers la nouvelle page ; l'API V111 expose les routes de session.
- La première régression a révélé une fuite entre tests : une session de course du test ingénieur restait active et empêchait les tests suivants de créer une autre session. Le test attend désormais la fin de chaque course avant de terminer ; ce correctif est inclus dans la tête PR `a231b88`.
- CI PR #124 : [run 52015500669](https://github.com/arnorafter/jeu-f1/actions/runs/52015500669), **success**. Régression générale : **500 tests réussis, 1 ignoré et 5 sous-tests réussis** en 40,20 s ; audit GPS/V198 et téléversement de l'artefact réussis.
- Workflows complémentaires V235 et V236 sur la même tête : runs [52015500575](https://github.com/arnorafter/jeu-f1/actions/runs/52015500575) et [52015500572](https://github.com/arnorafter/jeu-f1/actions/runs/52015500572), tous deux **success**.
- Limites V261 conservées et documentées : session en mémoire du processus (pas de reprise après redémarrage), course sèche seulement, pas encore de séquence visuelle STOP/RELEASE au stand ni d'animation continue/caméras immersives. Les fonctionnalités non raccordées ne sont pas annoncées comme terminées.
- Aucun barème, coefficient, optimum, règle sportive ni résultat historique n'a été modifié. Avancement global maintenu à **81 %**, delta **+0 pt** : PR non fusionnée et limites de l'expérience live encore ouvertes.

| Date/heure Europe/Paris | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 26/12/2026 23h06 | 81 % | +0 pt | V261 PR #124 ; V86 run 52015500669 : 500 passed, 1 skipped, 5 subtests ; V235/V236 success |


## V261 — écran de Grand Prix et session interactive sur le moteur réel — 26 décembre 2026

- PR [#124](https://github.com/arnorafter/jeu-f1/pull/124) fusionnée dans `main`, commit [4ce21d7a](https://github.com/arnorafter/jeu-f1/commit/4ce21d7af08c4300da6979e856f2fc0a960b0bac).
- Nouvelle page `/race`, accessible depuis le tableau de bord. Fichiers principaux : `V261/race.html`, `V261/live_race_session_v261.py`.
- Nouvelles routes API : création de session, lecture de l'état, commandes joueur et radio ingénieur.
- Le serveur exécute un vrai Grand Prix d'un seul circuit avec 18 voitures à travers le moteur physique V101. Si le brouillon complet active les cinq IA, la préparation V257 est réutilisée.
- Le classement est publié à chaque fin de tour : positions, écarts, temps, composés, usure et carburant. La température des pneus provient du registre physique V101 et est affichée sur l'écran.
- Les commandes joueur moteur et composé sont réellement transmises à V101. Le composé choisi remplace celui d'un arrêt planifié ou ajoute un arrêt à la fin du tour commandé. Les tours continuent automatiquement après une fenêtre de commande ; pas de validation obligatoire à chaque tour.
- La radio ingénieur répond à partir des données observées uniquement. Les flashs de dépassement confirmé/défense sont maintenant reconnus par V258.
- Tests PR et dernier head avant fusion : [run 52015793928](https://github.com/arnorafter/jeu-f1/actions/runs/52015793928), **500 tests réussis, 1 ignoré et 5 sous-tests réussis** en 39,74 s ; téléchargements des références GPS, audit V198 et artefact réussis.
- Contrôle post-fusion lancé sur `main` : régression générale [run 52015977150](https://github.com/arnorafter/jeu-f1/actions/runs/52015977150), et workflows complémentaires V125/V126/V127/V235/V236 également en cours.
- Limites explicites :
  1. Les sessions sont en mémoire du processus ; un redémarrage serveur interrompt la course.
  2. La simulation reste sèche ; pneus intermédiaires/pluie et modèle thermique humide non activés.
  3. Le formulaire actuel `/new-game` ne génère pas encore le payload de course complet V117. L'écran accepte ce payload complet par import JSON, mais le parcours utilisateur de création de partie doit encore collecter les entrées validées et produire ce fichier avant un lancement direct depuis le formulaire.
  4. La séquence manuelle STOP au repère du box puis RELEASE au signal mécanicien, l'animation des stands, les caméras immersives/TV et la détection géométrique des duels ne sont pas encore reliées à la session.
- Aucun pourcentage global augmenté à cette étape : le moteur et l'écran de session sont reliés et testés, mais la création complète des entrées, les commandes de stand et les vues d'action restent nécessaires pour une expérience de bout en bout.
- Prochaine priorité : raccorder le formulaire de nouvelle partie au contrat V117 avec collecte explicite des entrées manquantes, sans inventer de chronos, carburant, météo ou stratégie ; puis raccorder la séquence STOP/RELEASE et les caméras aux événements réels.


## Vérification de déploiement V261 — 26 décembre 2026

- Le build Render a été étendu pour compiler les modules V101 et V237–V261, en particulier le nouveau service de session et l'écran de course.
- Service Render `jeu-f1-manager-j9um` (offre Free, région Frankfurt, branche `main`) : déploiement du commit `7ff5468744666da2e0c27171bae2031bc566b7d7` confirmé `live` après build, y compris le sync Blueprint.
- La régression post-fusion du commit V261 a également réussi : **500 tests réussis, 1 ignoré et 5 sous-tests réussis** ; audit GPS/V198 réussi.
- Aucun changement de plan payant ni dépense n'a été demandé ou appliqué.


## V263 — correction de fraîcheur de la télémétrie carburant — 27 décembre 2026

- Branche de travail : `feature/v262-live-fuel-telemetry`, issue de `main` après vérification du dernier commit.
- Défaut constaté dans `V261/live_race_session_v261.py` : le panneau physique choisissait le premier enregistrement du pilote dans tout le registre, au lieu de celui du dernier tour terminé. Le carburant et l'indicateur Safety Car du panneau pouvaient donc rester figés au tour 1.
- Correction additive : sélection du couple pilote + numéro du dernier tour terminé (`lap - 1`). Aucun modèle de consommation ni coefficient n'est modifié.
- Test ajouté : session réelle 18 voitures, contrôle au début du tour 3 que la télémétrie décrit le tour 2, que la Safety Car active sur ce tour est reflétée et que le carburant après tour correspond au classement.
- Exécution locale non disponible dans ce cycle via le connecteur GitHub ; la validation d'exécution sera faite par GitHub Actions sur la PR. Aucun résultat de test n'est revendiqué avant ce retour.
- Avancement global inchangé : correction de fiabilité d'affichage, sans clôture d'un bloc fonctionnel complet.


## V263 — correction après retour CI — 27 décembre 2026, 10h

- La première exécution GitHub Actions de la PR #145 (run [52078615702](https://github.com/arnorafter/jeu-f1/actions/runs/52078615702)) a échoué : 498 tests réussis, 1 ignoré, 5 sous-tests réussis et 3 échecs dans la suite V261.
- Cause 1 : le registre physique conserve le carburant avec une précision supérieure au classement, qui publie une valeur arrondie à 0,01 kg. Le test exigeait à tort une égalité à 0,00001 kg.
- Cause 2 : l'échec de cette assertion interrompait le test avant la fin de course ; la session unique restait active et faisait échouer les deux tests suivants.
- Correction additive sur la branche PR : comparaison au centième de kilogramme, conformément à la précision du classement, et attente de fin de course dans un bloc `finally` pour libérer systématiquement le slot de session.
- Documentation V261 complétée sur la différence de précision entre registre physique et classement. Aucun code de consommation, arrondi de production, coefficient ou règle sportive n'a été changé.
- Commit correctif du test : `ff569576f8071f680173e814191070d4cbdf9953`. La nouvelle exécution CI doit confirmer la correction ; aucun succès n'est revendiqué à ce stade.
- Avancement global maintenu à 81 % (+0 pt).


## Relevé horaire — 27 décembre 2026 — 15h00 Europe/Paris — V264 raccordement backend

- Branche additive depuis la tête de `main` : `feature/v264-v117-input-manifest-main-integration` (base `90867b6674c1961d0760bb534453da2de09f61d9`).
- V264 et ses tests ont été portés sur cette branche. Le serveur V111 expose maintenant `GET /api/new-game/input-manifest` ; un test HTTP vérifie les 18 pilotes, 6 équipes, 18 GP, 198 champs encore non résolus et l'absence de démarrage de simulation.
- Le workflow V86 inclut le test V264. Au moment du relevé, le run de tête [52119446054](https://github.com/arnorafter/jeu-f1/actions/runs/52119446054) est encore en cours ; aucun résultat vert n'est revendiqué.
- PR [#151](https://github.com/arnorafter/jeu-f1/pull/151) ouverte en brouillon vers `main`. Pas de fusion et pas de déploiement revendiqués.
- Le manifeste distingue explicitement les données disponibles, générables sans règle sportive, et les entrées encore bloquantes. Aucune valeur de chrono, carburant course, stratégie, météo ou politique Safety Car n'est fabriquée.
- Travail restant : afficher le manifeste dans le formulaire Nouvelle partie, puis raccorder les seules valeurs disposant d'une source approuvée. Le lancement doit rester bloqué tant que les entrées V117 manquantes ne sont pas résolues.
- Progression globale inchangée : **76 %**, delta **+0 pt** (raccordement backend partiel, pas une livraison de lancement complet).


## V264 — affichage du manifeste V117 dans Nouvelle partie — 27 décembre 2026 — 16h00 Europe/Paris

- Reprise depuis la tête réelle de la PR #151 : `a7e705afa8db73edfab8e51f33611ead895741dc`, basée sur `main` au SHA `90867b6674c1961d0760bb534453da2de09f61d9`. Le dépôt est public et le droit d'écriture GitHub est disponible.
- Contrôles précédents vérifiés sur cette tête : V86 run `52119538920` success ; V235 run `52119538927` success ; V236 run `52119538949` success.
- La page `V113/new_game.html` consomme maintenant `GET /api/new-game/input-manifest` et affiche les effectifs, le total des champs non résolus, les compteurs par statut et le détail dépliable pour chaque pilote et chaque GP.
- L'affichage ne préremplit aucune donnée, ne modifie pas le brouillon existant et ne lance aucune simulation. Les entrées non approuvées restent bloquantes.
- Le test HTTP de la route `/new-game` vérifie la présence du panneau et de son appel API. Le README V264 distingue maintenant l'API du raccordement visuel effectivement réalisé.
- Tests locaux non exécutables via le connecteur GitHub ; les workflows PR doivent valider la modification. Aucun succès de test nouveau n'est revendiqué à cette étape.
- La PR #151 reste en brouillon jusqu'à la CI complète après cette mise à jour. Aucune fusion vers `main` n'est effectuée dans ce cycle.
- Aucune règle sportive, chronométrique, pneu, carburant ou réglage n'a été modifiée. Aucune facturation ou dépense.


## Relevé — 27 décembre 2026 — commande explicite de reprise en course live V261

- Référentiel : branche `main`, après la livraison V264. Aucun changement de règle sportive, de chronométrage ou de physique.
- Constat : le moteur V261 acceptait déjà `continue: true` sur l'API de commande pour réveiller la boucle au cours d'une fenêtre de décision, mais l'écran `/race` ne proposait aucun bouton de reprise explicite.
- Correction additive : ajout du bouton « Valider et continuer », activé uniquement lorsque la session indique qu'elle attend une décision du joueur. Le bouton appelle l'API existante avec `continue: true`. Les choix moteur/pneu saisis restent en attente et sont appliqués au tour ciblé ; le délai de reprise automatique demeure inchangé si le joueur ne clique pas.
- Commits : écran `a32a2defc129a0ebeccb477696d3f0676881158c` ; test HTTP `1ee05a399d3ed0a15369ade3a8bea15e08c8ed46` ; README V261 `ae8ab0ba1b444f0e2eeae0d5e08ebef53b6ae0c5`.
- Le test de route vérifie la présence du bouton, son libellé et le branchement vers `command({continue:true})`. CI à vérifier sur la tête après les commits de suivi.
- Limite : ceci ne réalise pas encore les commandes physiques STOP/RELEASE au box ; cela rend simplement accessible dans l'interface la reprise de la boucle déjà implémentée.
- Avancement global : inchangé, delta +0 pt ; amélioration d'ergonomie et de contrôle, pas clôture du parcours complet.


## Relevé — 27 décembre 2026 — garde-fou API reprise V261

- Code : `queue_player_command_v261` rejette maintenant `continue` si la valeur n'est pas strictement `true`, ou si aucune fenêtre de décision joueur n'est ouverte. Cela empêche les reprises prématurées qui auraient été absorbées avant le prochain tour.
- Test : nouveau test d'intégration de session réelle. Il contrôle le rejet des commandes invalides, attend l'ouverture d'une fenêtre joueur, envoie la reprise, constate l'avancement du tour et libère la session dans `finally`.
- Commits : module `22933af8725c3ca6c6f96d9d1c88941bb0f664d1`, test `48e2149a0900935145845397e4d77ad8d96ced7c`, README à venir.
- Workflow V86 déclenché sur le commit du test : run `52133666511`, en cours au moment du relevé. Ne pas annoncer de réussite avant la conclusion GitHub Actions.
- Aucun changement des temps, de la physique, des pneus ou des règles sportives. La procédure physique STOP/RELEASE reste non raccordée et n'est pas simulée par cette amélioration.
- Avancement global : inchangé, delta +0 pt ; correction de robustesse et test d'intégration, sans clôture du parcours stands.

## Relevé — 27 décembre 2026 — longueurs géométriques V115 dans Nouvelle partie

- Intégration additive V264 : les 18 longueurs au tour V115 sont maintenant présentes dans le manifeste par GP, avec unité km et portée `geometry_only_not_race_calibration` ; l'UI les affiche sans les confondre avec la distance de course.
- Le test vérifie les 18 valeurs et confirme que les autres champs ne reçoivent pas de valeur. Aucun champ V117 n'est prérempli et la simulation reste verrouillée.
- Commits code `cd6a0b05e9a3fe2bb9914e61983d763ed86e634e`, test `7f6c00cc20ca943b3e11e2aa085ae9d6f3599763`, UI `becb864ef13f90ec0b74765153a116bf607f847b`, documentation `f9b3826ba058052945a0bc922e4de37818b72c4f`.
- CI V235 et V236 : succès sur le commit UI. CI V86 : run `52133875234` sur le commit UI encore en cours à la dernière vérification. Le run V86 précédent avait échoué uniquement sur le nouveau test V261 non déterministe (1 échec, 507 réussites, 1 ignoré, 5 sous-tests) ; correction de déterminisme publiée dans `4e6bedc035c82984f9b10c6008ad79c83d50796c`, run `52133929470` à vérifier.
- Aucun paramètre de course, chrono, pneu ou carburant modifié. Avancement global : 76 %, delta +0 pt ; donnée géométrique raccordée, pas de clôture de la génération complète de partie.

## V272 — intégration des deux circuits allemands dans les chronos de base — 27 décembre 2026 — 21h00 Europe/Paris

- Reprise effectuée depuis `main`, tête vérifiée avant écriture : `1df086f7b389a3b3a19b50ef3e80e5cf5c5dd6f1` (2026-12-27T15:58:45Z). Le dépôt de référence est `arnorafter/jeu-f1`.
- Hockenheim reçoit une ancre de qualification Q2 officielle 2018 : 1:12.152 (Valtteri Bottas, meilleure performance Q2). Nürburgring reçoit une ancre Q2 officielle 2020 : 1:25.390 (Lewis Hamilton, meilleure performance Q2). Sources : FIA Hockenheim 2018 et Formula1.com Eifel 2020.
- Les deux temps restent explicitement historiques (2018/2020), distincts des 16 références 2024. Aucun Q3 n'est utilisé. L'offset voiture parfaite de -1,000 s, les vitesses de catégorie provisoires et les paramètres V120 restent inchangés.
- Extension du calcul de base et de la matrice détaillée de 16 à 18 circuits ; la matrice équipe/circuit passe de 96 à 108 cellules (6 équipes × 18 GP). Les temps par quatre catégories continuent à être normalisés sur l'ancre de chaque circuit.
- L'API V133 et l'écran Nouvelle partie sont mis à jour pour afficher les deux ancres et inclure les deux circuits dans les résultats. L'audit V129 distingue désormais l'absence de référence historique 2024 d'une absence de chrono de base.
- Tests ciblés modifiés : V130, V132, V133 et V129, avec assertions sur les deux années, Q2, les 18 chronos et les 108 cellules.
- Statut des tests : à confirmer par GitHub Actions après publication du commit. Aucun résultat de test local n'est revendiqué.
- Aucune règle sportive, pondération, note pilote, coefficient voiture ou règle de qualification n'est modifiée. Q1/Q2 uniquement ; Q3 exclu.


## Complément de validation V272 — 27 décembre 2026 — 21h00 Europe/Paris

- Chaîne de commits sur `main` : `17af7ac` (ancres + matrices + API/audit), `c973601` (affichage Nouvelle partie et texte d'audit), `451633e` (dimensions 18/108), `791971e` (premiers correctifs de régression), `4f024de` (alignement des tests V111/V131).
- Première régression V86 : échecs de tests historiques qui attendaient encore 16 circuits, plus une URL de test contenant directement le caractère Unicode de Nürburgring. Les assertions obsolètes ont été alignées sur les 18 GP et les URL HTTP de test encodées.
- Validation finale : GitHub Actions V86 dependency regression, run [52164517416](https://github.com/arnorafter/jeu-f1/actions/runs/52164517416), commit testé `4f024de2d65ea005225f64c624745fce27c318a4`, conclusion **SUCCESS**. Résultat pytest : **506 réussis, 1 ignoré, 5 sous-tests réussis** ; audit V198 et publication de son artefact également réussis.
- Vérification finale : la tête de `main` est `4f024de2d65ea005225f64c624745fce27c318a4`. Les deux GP allemands sont présents dans les 18 chronos de base et dans les 108 cellules équipe/GP.
- Limites inchangées : les ancres allemandes sont historiques (Q2 2018/2020), pas des résultats 2024 ; les vitesses de catégorie restent provisoires ; les réglages et le pilote ne sont pas inclus dans le chrono détaillé. Le référentiel historique de course 2024 reste à 16 GP, ce qui est distinct de la présence des chronos de base allemands.
- Progression globale conservée à **76 %**, delta **+0 pt** : intégration ciblée validée, mais pas de clôture du moteur ni d'autorisation de lancer une saison complète. Aucune règle sportive, pondération, note ou coefficient modifié.


## Dernière tête documentaire V272 — 27 décembre 2026

- Après la validation V86 sur le commit code `4f024de2d65ea005225f64c624745fce27c318a4`, le README V272 et les fichiers de continuité ont été publiés dans `736a6d40adedf0770893c5e3b78ae51c4c66c958`.
- Ce dernier commit ne modifie aucun code moteur ni aucune donnée de chrono ; le commit de code validé par les 506 tests reste `4f024de2d65ea005225f64c624745fce27c318a4`.
- Tête actuelle de `main) : `736a6d40adedf0770893c5e3b78ae51c4c66c958`.


## V273 — génération déterministe des graines de saison — 27 décembre 2026 — 21h15 Europe/Paris

- Contrôle initial : dépôt `arnorafter/jeu-f1`, branche de référence `main`, tête vérifiée `d53c6e888dae0607e511dceca3906942f0514c39`. Le dépôt GitHub permet les écritures. L'API distante ne donne pas accès à un éventuel état de travail local non committé ; aucune affirmation n'est faite à ce sujet.
- Audit : V264 déclarait les graines comme auto-assignables et citait `POST /api/new-game/seeds` / V265, mais aucun dossier V265, générateur V265 ni route correspondante n'existait dans l'arbre de la tête contrôlée. La capacité était annoncée sans implémentation.
- Livraison additive V273 : nouveau générateur SHA-256 stable, une graine technique par GP du calendrier officiel, déterminée par le nom de saison et le nom du GP. Les graines explicitement fournies sont conservées sans altération ; les entrées inconnues, booléennes ou mal formées sont rejetées.
- API V111 : ajout de `POST /api/new-game/seeds`. La réponse contient les 18 GP dans l'ordre officiel, la provenance de chaque graine et un indicateur de reproductibilité. Cette opération ne lance aucune simulation et ne modifie aucun paramètre sportif.
- V264 : correction de la référence de provenance V265 → V273. Le nombre de champs bloquants ne change pas : la graine était déjà correctement classée auto-assignable dans le manifeste ; l'implémentation est maintenant réelle.
- Tests ajoutés : déterminisme, différence entre noms de saison, conservation d'une graine explicite, rejet des payloads invalides et tests HTTP de la route. Le workflow V86 inclut V273 et son test.
- Commits de la branche : générateur `f0c87fd867cb54646be38b6bd8dd9434ddd98abb`, tests `86cbfbdbfa89e57fa23e0c9554a3848de78b45de`, API `5383ca164683e3c9858fcc662002b56f0ddc5550`, tests HTTP `108bc14cf29c520c57e5ce6c6d8b244cdacd44d1`, correction manifeste `2dab3efb093d3eddb3a5796284ec22435b1d00ed`, workflow `9c33fb6b30715cc18f7d042fcd6abab12a033a5a`.
- PR brouillon #155 ouverte vers `main` : https://github.com/arnorafter/jeu-f1/pull/155. Comparaison Git : branche en avance de 9 commits, sans retard sur `main`.
- CI : V235 run `52165391632` success ; V236 run `52165391604` success ; régression V86 run `52165391672` toujours `in_progress` au relevé. Le résultat V86 reste non validé tant que le run n'est pas terminé.
- Règles, calibrations, coefficients, résultats antérieurs et calendrier inchangés. Progression globale inchangée à 76 %, delta +0 point : cette brique technique est utile mais ne débloque pas le lancement V117.


## Résultat CI V273 — 27 décembre 2026 — 21h17 Europe/Paris

- La régression globale V86 a terminé avec succès sur le commit code + workflow `9c33fb6b30715cc18f7d042fcd6abab12a033a5a` : run [52165299411](https://github.com/arnorafter/jeu-f1/actions/runs/52165299411), **512 tests réussis, 1 ignoré, 11 sous-tests réussis** en 55,77 s. L'étape V198 et le dépôt de son artefact ont également réussi.
- Contrôles complémentaires V235 run [52165391632](https://github.com/arnorafter/jeu-f1/actions/runs/52165391632) et V236 run [52165391604](https://github.com/arnorafter/jeu-f1/actions/runs/52165391604) : success.
- Le commit testé `9c33fb6` contient le générateur V273, l'API V111, les tests unitaires/HTTP, la correction V264 et le workflow V86. Les commits ultérieurs du relevé et de continuité sont documentaires uniquement.
- PR #155 reste ouverte en brouillon vers `main`; le run V86 déclenché par l'événement pull_request sur la tête documentaire ultérieure était encore en cours au contrôle. Aucun merge ni déploiement n'est revendiqué.
- Vérification Git : branche V273 en avance de 9 commits sur la base main au moment de la comparaison, sans commit manquant derrière main. La tête courante de main reste inchangée.
- Avancement global : 76 %, delta +0 pt. Les graines sont maintenant réellement générables ; tous les autres champs bloquants V117 demeurent bloquants.


## Fusion V273 sur main — 27 décembre 2026 — 21h18 Europe/Paris

- PR [#155](https://github.com/arnorafter/jeu-f1/pull/155) fusionnée par squash. Commit de livraison sur `main` : `f22e8975863b78036ddd93f1431baa39aa7f29e2`.
- La preuve CI avant fusion porte sur le commit code V273 `9c33fb6b30715cc18f7d042fcd6abab12a033a5a` : V86 run [52165299411](https://github.com/arnorafter/jeu-f1/actions/runs/52165299411), **512 passed, 1 skipped, 11 subtests passed**. V235 et V236 PR runs success.
- Les workflows post-fusion main sont déclenchés sur le commit de merge : V86 run `52165603663`, V235 run `52165603668`, V236 run `52165603609`. Ils étaient queued/in progress au moment du relevé ; leur succès post-fusion n'est pas encore revendiqué.
- La branche de référence `main` pointe sur le commit de fusion V273. Aucun déploiement Render n'est revendiqué dans cette livraison.
- Progression globale inchangée à **76 %**, delta **+0 pt** : une capacité technique de graine manquante est intégrée, mais les autres entrées V117 bloquent toujours le lancement réel.


## Relevé — 28 décembre 2026 — V119 raccord automatique des réglages joueur

- Depuis la tête main `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`, création de la branche `fix/v119-auto-bind-player-setups`.
- Correction : V119 sélectionne désormais le chemin V257 lorsque le payload contient `player_setups_by_gp`, même si l'ancien booléen `opponent_ai_enabled` est absent. Cela évite de laisser les choix du joueur inutilisés. La validation stricte V257 reste inchangée.
- Test de régression ajouté avec les 18 GP, les trois pilotes de l'écurie du joueur et les huit réglages explicites ; vérifie les cinq écuries adverses et leurs quinze pilotes.
- Commits : code `3141936d488a2cbb9235db1e90ecd9f24c5ab5ee`, test `1f7ddb7617cbf395a8fab073ee399674b3d9c2b5`. CI V86 déclenchée par la PR à confirmer ; aucun succès n'est revendiqué à ce stade.
- Avancement global non modifié : correction d'un raccordement backend, sans validation du formulaire complet ni de la saison complète.


## Reprise V119 — 28 décembre 2026 — contrôle fail-closed

- Relecture effectuée de la continuité, du suivi horaire, de V118, V117, V119 et V257 sur `fix/v119-auto-bind-player-setups`. `main` reste à `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; comparaison Git : branche V119 en avance de 5 commits, 0 en retard.
- Audit du formulaire V113 : il ne transmet pas encore `player_setups_by_gp`. Le raccord V119/V257 est donc backend seulement ; le parcours utilisateur complet n'est pas livré. Les plans V117 restent fournis explicitement et les données de test synthétiques ne sont pas des valeurs de production.
- Ajout ciblé d'un test fail-closed : si la clé `player_setups_by_gp` est présente mais incomplète (`{}`), V119 doit appeler V257, lever `OpponentSeasonBindingError` et ne publier aucun fichier de saison.
- Commit test : `3846b5f39c218e920a98a07126339293c1b36607`. Test ajouté à `V119/test_f1_season_launcher_v119.py`. Le workflow V86 inclut déjà V119 dans ses filtres et sa commande pytest ; l'exécution CI de ce nouveau commit reste à confirmer.
- PR #165 reste ouverte en brouillon vers `main`. Aucun merge, déploiement ou lancement réel revendiqué. Règles, notes, coefficients, chronos, 18 GP et qualification Q1/Q2 inchangés ; aucune Q3. Aucun coût engagé.


## Relevé automatisé — 28 décembre 2026 — garde de payload V119

- Contrôle initial du dépôt : `main` pointe sur `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; la branche `fix/v119-auto-bind-player-setups` est issue de cette tête, en avance de 9 commits et sans retard avant ce relevé. PR #165 reste ouverte en brouillon.
- Audit V118/V117/V264 : le lancement complet demeure verrouillé tant que les entrées obligatoires sans source approuvée ne sont pas fournies. Aucune valeur par défaut ni donnée sportive n'est ajoutée.
- V119 : garde de frontière ajoutée. Les payloads de premier niveau qui ne sont pas des objets JSON sont rejetés par `ValueError` avant inspection de la destination ou lancement du constructeur. Les destinations existantes restent protégées par le contrôle antérieur.
- Test ajouté pour `None`, liste et chaîne ; chaque cas vérifie qu'aucun fichier de saison n'est créé. Documentation V119 complétée.
- Commits : code `54639b3ee379daaab3c020fe62b31a72a85a8d3d`, tests `fb41654c04b78c204a71528cb0f155a34a89fada`, documentation `7bc60d5cb52ef5da910dc25d7d5e544a42cb0d8f`.
- Les workflows GitHub Actions déclenchés par la PR doivent encore valider la tête après ces commits ; aucun résultat vert n'est revendiqué à ce stade. Le connecteur GitHub permet les écritures distantes mais pas l'exécution locale des tests dans ce contexte.
- Aucun paramètre, coefficient, chrono, classement, calendrier, règle de pneus ou qualification n'est modifié. Aucun merge, déploiement, achat ou activation de facturation.
- Avancement global : inchangé ; correction de robustesse, pas clôture du parcours Nouvelle partie ni du lancement de championnat.


## V119 — interface de saisie des huit réglages joueur — 28 décembre 2026

- Reprise depuis le dépôt public réel `arnorafter/jeu-f1`. Référence `main` contrôlée au SHA `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`. La branche historique `feature/v276-race-fuel-season-launcher` est divergente (268 commits en avance, 29 en retard) et n'a pas été fusionnée.
- Poursuite sur la branche PR #165 `fix/v119-auto-bind-player-setups`, issue de la tête main sans retard. Le raccord backend V119→V257 y est déjà présent et son contrat strict exige 18 GP × 3 pilotes humains × 8 entiers explicites entre 0 et 100.
- Modification UI V113 commitée : `a733a95d11059d90fec5569f9efd413c12e3cca7`. Le formulaire propose un éditeur compact par GP et pilote, avec les huit champs numériques, tous vides initialement. Les pilotes sont chargés du roster officiel serveur et les clés GP utilisent les identifiants V114 exacts.
- Les valeurs partielles sont conservées dans `player_setup_draft`. Le brouillon inclut aussi `player_setups_by_gp`, limité aux fiches complètes. Le compteur affiche le nombre de fiches complètes sur 54 ; aucune donnée par défaut n'est inventée.
- Test HTTP V111 étendu pour vérifier le panneau, les deux sélecteurs, le compteur, les huit paramètres et les identifiants officiels des circuits. Commits de test successifs : `94edd2080d14bee108041a074ac6d9afa559fe5a`, puis correction de l'assertion dynamique à enregistrer.
- La sauvegarde ne lance pas de simulation. Le lancement réel reste fail-closed tant que le payload V117 complet et les 54 fiches de réglages ne sont pas valides. Aucun coefficient, optimum, note, chrono, pneu, calendrier ou règle Q1/Q2 n'est modifié ; aucune Q3.
- Tests locaux non exécutés via le connecteur GitHub. Attendre la conclusion GitHub Actions V86 après les commits de code et de test ; aucun succès n'est revendiqué à ce stade. Aucun merge, déploiement, paiement ou changement de facturation.
- Progression globale non augmentée : la saisie explicite est désormais présente, mais le parcours Nouvelle partie → payload V117/V119 → saison jouable n'est pas encore validé de bout en bout.


### Complément de validation UI — 28 décembre 2026

- Assertion du test V111 ajustée pour reconnaître les identifiants générés dynamiquement des huit champs. Commit : `7521e261a464f9d631a5c9875cf328cadfe3af35`.
- Contrôle ergonomique complémentaire : l'action « Effacer le brouillon » réinitialise également l'éditeur et les sélecteurs pilote, sans recréer un brouillon vide. Commit : `87bac557e3d503297fc43af7ce2478a478eb9fa5`.
- GitHub Actions déclenché sur la tête courante : V86 run `52244179289`, V235 run `52244179240`, V236 run `52244179220`. Tous trois sont en cours au relevé ; aucun succès n'est revendiqué.


### Complément de contrat V257 — identité équipe — 28 décembre 2026

- Vérification du chemin serveur `/api/new-game/run-season` : V119/V257 attend explicitement `player_team`, tandis que le formulaire historique conservait le champ d'affichage `team`. Le brouillon transmet maintenant les deux noms, avec `player_team: team`, sans changer le schéma historique du champ `team`.
- Test HTTP V111 complété pour exiger cette transmission. Commits : UI `86a2814d8a8ca5c685859de7fa8d4be19e432131`, test `779e03136f4e39b403aadd668a4659d07fae8dca`.
- La route `run-season` reste protégée par le readiness V118 et ne démarre pas la simulation tant que les entrées obligatoires V117 manquent. Aucune saison n'a été lancée.


### Garde de cohérence après changement d'écurie — 28 décembre 2026

- Un changement d'écurie recalcule maintenant immédiatement `player_setups_by_gp` pour les trois pilotes nouvellement sélectionnés, tout en conservant les saisies partielles de l'écurie précédente dans le brouillon. Cela évite d'associer silencieusement les réglages d'une ancienne équipe au nouveau champ `player_team`.
- Test HTTP V111 : présence de l'écouteur de changement d'écurie qui reconstruit l'affichage et resauvegarde le payload. Commits UI `c67fd42f3a397c7950d44e13bb72d7c651124375`, test `2a0ae6a9faba86ddc607af7056e867ec7f4cb26a`.
- Régression V86 déclenchée sur le nouveau commit de test ; attendre son résultat avant validation finale.


### Vérification exacte du contrat du panneau de réglages — 28 décembre 2026

- V86 run 1327 (commit antérieur `2a0ae6a9faba86ddc607af7056e867ec7f4cb26a`) est terminé avec succès. Ce succès ne couvre pas les tests ajoutés après ce SHA.
- Contrôle statique comparatif effectué depuis les fichiers GitHub : le tableau de GP du nouvel éditeur correspond exactement aux 18 valeurs `OFFICIAL_GPS` V114 ; les huit paramètres correspondent exactement à `PARAMETER_ORDER` V257 ; les deux scripts utilisent la même clé locale ; `player_team` et la sérialisation des fiches complètes sont présents.
- Nouveau test HTTP V111 ajouté pour verrouiller ces invariants. Correctifs de portée/regex successifs : commits `7250b9a6712bb0c8788cf286a00625b662f24627`, `f73317adec4d4a4f7acce156dc79f6443569bd1b`, `c7d602b34ba9e8d6b4ffcbd30c6b5af667f911a6`, `1f067c68bab9e1b05d44f8e8772d11c8ba7bb47e`.
- Aucun run Actions associé aux derniers commits de test n'a été retourné par GitHub au dernier contrôle. Le nouveau test n'est donc pas déclaré exécuté ni réussi. Contrôle statique JS/contrat effectué séparément, sans le présenter comme test d'intégration.
- PR #165 actualisée avec le périmètre, les résultats et la limite CI. Branche 34 commits en avance sur main, aucun retard au dernier compare avant les deux derniers commits ; PR toujours brouillon, aucun merge ni déploiement.
- V117/V118 conservent les blocages des entrées course non renseignées (198 instances manifestes). La saisie des réglages ne prétend pas débloquer artificiellement une saison.


### Découplage V224/V161 et contrôle des 18 circuits — 28 décembre 2026

- Vérification du chemin réel V119 → V103 → V92 → V91 : la course standard applique le potentiel statique V120 et fonctionne par tours. V161 est un solveur séparé de mouvement longitudinal intra-tour qui exige un profil de limites de vitesse et trois paramètres physiques par voiture ; il ne fait pas partie du chemin de saison V91/V92/V103.
- V224 expose maintenant séparément `lap_based_season_status=READY_V91_V92_V103_STATIC_PATH` et `time_step_motion_required_for_lap_based_season=false`, tout en conservant `motion_readiness=NOT_READY_MISSING_PHYSICAL_CALIBRATION` pour V161. Aucun chiffre physique n'a été inventé et aucune dépendance V161 n'a été supprimée de son propre contrat. Commit code `8ba2e4d4040af13f6c82cff263fc5aec8508d0ec`, test `0596f693338b6c004bcd23eb8c9344296a6beda9`, documentation `e207b2e1fdba6ae7a1d5719cfe7483d97bf6a68f`.
- V229 confirme des réglages de départ et enveloppes de vitesse provisoires de conception pour les 18 GP, sans prétention de télémétrie par voiture. V292 est absent de la branche de travail, de main et de la branche historique V276 après inspection des arbres Git ; aucun code V292 n'a été supposé.
- V130/V132 contiennent et testent bien les 18 ancres : 16 références 2024 + Hockenheim Q2 2018 + Nürburgring Q2 2020. Addenda de clarification ajoutés aux deux README ; commits `08698dd3487bb641d9668ac0d6d0da9813e28026`, `fc83e1145414953bb9082861347dad4994008b5c`.
- Les noms trompeurs des tests V130/V132 annonçant 96 cellules ont été corrigés en 108 (18 GP × 6 équipes), sans changer les assertions déjà exactes : commits `fc75cc07175375b6b3ae2235e588fbc46f9a2189` et `1912596c81b9fecabfd9eb11298f36aa3bd3b5ba`.
- Aucun nouveau workflow GitHub Actions n'a été retourné pour ces derniers commits. Les nouveaux tests V224/V111 et les renommages restent à exécuter sur un runner ; V86 run 1327 ne couvre pas ces modifications. PR #165 mise à jour et toujours en brouillon. Aucun merge, déploiement, facturation ou dépense.


### Résultats PR sur la tête courante — 28 décembre 2026

- Sur la tête PR #165 `c36d088c69d7933c6826d1e267a31590dc54c1f6`, GitHub Actions V235 run `52245543389` est terminé `success` (test des recommandations de réglage et de l'écran) et V236 run `52245543278` est terminé `success` (planification essais libres et écran).
- V225 run `52245543354` a terminé l'installation des dépendances et est encore en cours sur l'étape `Validate official grid bridge` au dernier relevé. Aucun résultat final annoncé.
- Aucun nouveau run V86 n'est associé au dernier SHA via push ou pull_request au relevé ; le run V86 1327 reste le succès de régression complète antérieur au dernier groupe de modifications.
- V224, V130 et V132 tests ont été ajoutés/corrigés mais restent à confirmer par un runner sur la tête courante. Aucun succès de test local n'est revendiqué.


### Clôture V225 — 28 décembre 2026

- V225 run `52245543354` est terminé `success`. Étapes validées : restauration des dépendances historiques, installation et `Validate official grid bridge`.
- V235 run `52245543389` et V236 run `52245543278` sont également terminés `success` sur la tête PR contrôlée `c36d088c69d7933c6826d1e267a31590dc54c1f6`.
- V86 complet n'a pas été relancé sur les derniers changements. Les nouveaux tests V224/V111 et les renommages V130/V132 restent non vérifiés par un run dédié sur le dernier SHA. Ne pas généraliser les trois workflows réussis à l'ensemble des tests.


## Vérification automatisée — 28 décembre 2026 — 09h04 Europe/Paris

- Dépôt réel `arnorafter/jeu-f1`, branche de référence `main` au SHA `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; branche de travail PR #165 `fix/v119-auto-bind-player-setups` au SHA `f71a5da4beac6ed954e25b421337022d92405f8e` avant ce relevé.
- Comparaison Git directe : branche de travail en avance de 51 commits, en retard de 0 sur `main`. PR #165 ouverte, brouillon, déclarée mergeable ; aucun merge effectué.
- Huit checks GitHub Actions sur la tête contrôlée : V86 régression, V224 contrat véhicule, V223 adaptateur 18 circuits, V234 mouvement multi-circuit, V225 pont grille/course, V227 session physique, V235 recommandations de réglage et V236 essais libres — tous terminés `success`.
- Le périmètre V119/V113 contrôlé inclut la saisie explicite des huit réglages par GP et pilote, la conservation des brouillons partiels, la sérialisation des seules fiches complètes, le transfert de `player_team`, l'activation du raccord V257 et les gardes fail-closed. Les 18 GP et les deux ancres allemandes sont conservés.
- Le succès CI ne vaut pas validation d'un championnat complet : le manifeste V117 comporte encore des entrées obligatoires non résolues. Tâche 54 toujours partielle ; ne pas inventer les entrées absentes et ne pas modifier les règles, notes, chronos ou coefficients gelés.
- Aucun test local n'est revendiqué ; aucune dépense, facturation, paiement, fusion ou mise en production n'a été effectuée. Les résultats CI et la comparaison ont été consignés dans le commentaire de la PR #165.


## V117 — raccordement direct du générateur de graines V273 — 28 décembre 2026 — 09h22 Europe/Paris

- Contrôle du dépôt réel `arnorafter/jeu-f1` : `main` reste sur `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`. Reprise sur la branche PR #165 `fix/v119-auto-bind-player-setups`, sans retard sur `main` ; PR toujours ouverte en brouillon.
- Audit : V264 et son endpoint `GET /api/new-game/input-manifest` sont déjà intégrés à `main`. V273 et `POST /api/new-game/seeds` sont également intégrés. En revanche, le constructeur V117 exigeait encore une graine explicite pour chacun des 18 GP : le générateur annoncé comme source de ces graines n'était pas appelé par V117.
- Modification V117 : ajout du raccord direct à `generate_season_seeds_v273`. Si `season_name` est fourni, les graines manquantes sont générées de façon déterministe pour les GP officiels. Les graines explicitement fournies dans `rounds[].seed` sont conservées exactement. Si une graine manque sans nom de saison, le constructeur échoue avec une instruction explicite ; aucun autre champ n'est rempli.
- Tests V117 ajoutés : génération reproductible des 18 graines manquantes, conservation d'une graine explicite au milieu des 18 manches, refus d'une graine absente sans `season_name`. L'assertion cible le champ réel `GrandPrixPlanV103.config.seed`.
- Commits publiés sur la branche : code `a14a23cf2b59f3836f534069737a0c36f6a3e035`, tests `8ad490541ac1b0643b581947099c404d20dfa03a` puis correction d'accès au champ `64e454e2a55040f09ccf09eb60c38f19a7cf7f87`, documentation V117 `126d3be68d8581a483373ed627a5c02311b6886c`.
- GitHub Actions déclenchés sur la tête documentaire `126d3be68d8581a483373ed627a5c02311b6886c` : V86 run `52256233699` queued, V224 run `52256233673` queued, V223 run `52256233714` queued, V225 run `52256233722` queued, V234 run `52256233725` queued, V235 run `52256233729` queued, V236 run `52256233756` queued, V227 run `52256233701` in progress. Push V86 run `52256226580` in progress. Aucun succès de ces runs n'est revendiqué à ce relevé.
- Aucun test local n'a été exécuté via le connecteur GitHub. Aucun merge, déploiement, lancement de saison ou dépense n'est revendiqué. Règles sportives, coefficients, chronos, pneus, calendrier 18 GP et qualifications Q1/Q2 inchangés ; aucune Q3.
- Le raccord V273 ne réduit que les 18 entrées techniques de graine ; les autres entrées V117 non résolues restent bloquantes. Progression globale non augmentée avant validation CI et intégration des autres sources approuvées.



## V119 — test de bout en bout des graines V273 — 28 décembre 2026

- Reprise et contrôle du dépôt réel : `main` à `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`; PR #165 sur `fix/v119-auto-bind-player-setups`, tête antérieure `b275d13f6f4f822fda3d880ee9bf14207e3430cf`, branche en avance de 59 commits et sans retard sur main. PR ouverte, brouillon, mergeable.
- Vérification des huit workflows déclenchés sur la tête précédente `b275d13` : V86, V223, V224, V225, V227, V234, V235 et V236 sont tous terminés `success`. Cette validation couvre la livraison V117/V273 précédente, pas le nouveau test V119 ci-dessous.
- Tâche réalisée : ajout du test d'intégration `test_launches_all_18_rounds_with_v273_generated_seeds` dans `V119/test_f1_season_launcher_v119.py`. Il supprime les 18 graines du payload, fournit `season_name`, appelle le vrai `launch_season_v119` puis vérifie la publication des 18 GP et des classements de 18 pilotes. Le test utilise le vrai chemin V119 → V117 → V273 → V103/V110 ; aucun mock de simulation.
- Documentation V119 complétée dans `V119/README_V119.md` pour préciser la génération des graines, la préservation des graines explicites et le maintien des autres contrôles fail-closed.
- Commits publiés : test `353d901805581433ebd83e2f2cb3e8052b49c8e1`, documentation `b16a9a0b6077c8a64ba4457f6e0e6dc2bd901a9a`.
- Workflow V86 inclut explicitement le test V119, V117 et V273, avec les chemins d'import correspondants. CI sur la nouvelle tête à vérifier ; aucun résultat vert du nouveau test n'est revendiqué à ce relevé.
- Aucun test local n'a été exécuté via le connecteur GitHub. Pas de modification des règles, coefficients, pneus, chronos, roster, circuits ou qualifications. Aucune Q3, aucun merge, aucun déploiement, aucune dépense.
- Les autres champs V117 non alimentés restent bloquants ; le test valide uniquement le raccord des graines, pas l'état prêt à simuler d'une saison réelle.


## Vérification automatisée — 28 décembre 2026 — garde API V111

- Contrôle initial du dépôt réel : `main` = `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; branche PR #165 `fix/v119-auto-bind-player-setups` = `fd02703c7cc7f4840b77447aaab1297b6f75b7bb`, 63 commits d'avance et 0 en retard selon l'état relevé ; PR ouverte, brouillon, mergeable.
- Les huit workflows de la tête initiale `fd02703` sont terminés `success` : V86, V223, V224, V225, V227, V234, V235 et V236. Cela valide les changements présents avant cette exécution, pas la modification ci-dessous.
- Chantier réalisé : `POST /api/new-game/run-season` rejette maintenant un JSON de premier niveau qui n'est pas un objet avant de calculer la readiness globale. Les valeurs `null`, tableau et chaîne produisent HTTP 400 `invalid_new_game_input` ; elles ne déclenchent ni contrôle de disponibilité ni publication de saison.
- Test HTTP V111 ajouté : vérifie les trois formes malformées, le statut 400, l'absence d'appel au calcul de readiness et l'absence de fichier de saison. Documentation V111 mise à jour.
- Commits confirmés : code `1fca31ec4936b9b414b7f45719178559f1a0e7ec`, test `974a913d89ad9dfff917aa530c14b65d6359ff5a`, documentation à suivre dans la séquence de commits.
- Tests locaux non exécutés via le connecteur GitHub. Attendre les workflows GitHub Actions déclenchés sur la nouvelle tête avant de déclarer ce test réussi. Aucun paramètre, coefficient, chrono, pneu, calendrier ou règle de qualification modifié ; aucune Q3. Aucun merge, déploiement, paiement ou activation de facturation.
- Avancement global inchangé : garde de robustesse API, sans résolution des champs de simulation V117 encore non alimentés.


## Relevé horaire — 28 décembre 2026, 10h30 (Europe/Paris) — clarification V224/V225/V227

- État initial contrôlé : `main` = `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`; PR #165 ouverte en brouillon, branche `fix/v119-auto-bind-player-setups` à `4167ded8bed237bf3d115fb8110b41b62c6a8835` (68 commits en avance, 0 en retard).
- V117/V273 : le générateur de graines déterministes est déjà raccordé au constructeur V117 ; les graines explicites sont conservées et les graines absentes sont dérivées du nom de saison. V86 push et PR sont verts sur les commits de cette livraison.
- Vérification des workflows sur la tête documentaire V117 `126d3be68d8581a483373ed627a5c02311b6886c`: V86, V224, V225, V227, V223, V234, V235 et V236 terminés `success`.
- Modification ciblée : V227 précise désormais dans son rapport que `production_ready=false` concerne uniquement la session physique optionnelle V161. Le même rapport expose explicitement le chemin saison standard `V117 → V225 → V91/V92/V103`, disponible sans données cinématiques V161.
- Test V227 renforcé pour verrouiller cette séparation ; test V225 ajouté pour démontrer que la grille officielle V91 reste constructible lorsque le statut de mouvement V161 est `NOT_READY`.
- Aucun paramètre physique, coefficient, chrono, note, règle sportive, pneu ou calendrier n'est inventé ou modifié. Les données physiques manquantes restent un verrou du seul chemin V161. 18 GP, Hockenheim et Nürburgring conservés ; qualifications Q1/Q2 uniquement, aucune Q3.
- Tests ciblés des nouveaux changements à confirmer par GitHub Actions après publication. Aucun test local revendiqué via le connecteur. Aucun merge, déploiement, paiement ou activation de facturation.


## Relevé horaire — 28 décembre 2026, 10h35 (Europe/Paris) — intégration complète V119/V117/V273/V257

- État initial vérifié : dépôt `arnorafter/jeu-f1`, branche de travail `fix/v119-auto-bind-player-setups` à `ef9d77f5560616679198d631105b6422a6eb9254`. `main` est à `20e4bea032460cbec406626485384d8cc1ffd01d` ; la comparaison PR est en avance de 69 commits et en retard de 2. Les deux commits supplémentaires de `main` n'ont pas été réécrits ni fusionnés dans ce cycle.
- Le workflow V86 sur `ef9d77f5560616679198d631105b6422a6eb9254` est terminé avec succès (run 52266976475). V224, V225, V227 et V234 sont également verts sur le commit précédent.
- Modification de code : ajout dans V119 d'un test d'intégration qui omet les 18 graines, laisse V273 les générer depuis `season_name`, fournit les 54 fiches de réglages explicites de l'équipe humaine, laisse V257 construire les choix des cinq équipes rivales, puis lance réellement V119/V110/V103 et vérifie les 18 classements complets.
- Le test utilise des valeurs de réglage synthétiques explicites uniquement dans sa fixture de test. Aucune valeur n'est ajoutée au moteur ou aux valeurs par défaut de production.
- V86 inclut déjà `V119/test_f1_season_launcher_v119.py` et les chemins V273/V257 dans son PYTHONPATH : le nouveau test sera donc couvert par le workflow de régression existant.
- Aucun test local n'est revendiqué via le connecteur. La CI du nouveau commit doit confirmer le résultat.
- Aucun paramètre sportif, coefficient, chrono, pneu, nombre de tours, calendrier ou qualification modifié ; 18 GP conservés, Q1/Q2 uniquement, aucune Q3. Aucun merge, déploiement, paiement ou facturation.
- Avancement global inchangé : ce test ferme un trou de couverture d'intégration, mais ne résout pas les sources approuvées encore absentes du manifeste V264 (198 instances).


## Relevé horaire — 28 décembre 2026, 10h45 (Europe/Paris) — réduction du manifeste V264 (V274)

- État initial vérifié : branche `fix/v119-auto-bind-player-setups` à `8c58ab228b8a59ad0f8b70dca9c06ea6aba88710`, `main` à `20e4bea032460cbec406626485384d8cc1ffd01d`. Le workflow V86 run `52274611146` sur la tête initiale est terminé `success`.
- Analyse de contrat : V117 accepte explicitement `safety_car=None` pour une manche sans déploiement. Le manifeste V264 classait pourtant ce champ comme bloquant sur les 18 GP. Ces 18 occurrences n'étaient donc pas des entrées obligatoires manquantes.
- Correction V274 : le champ devient `optional_no_deployment`, exclu du décompte des entrées non résolues. Une Safety Car effectivement déclenchée reste soumise à une politique dynamique ; aucun incident, tour de déploiement ou horaire fixe n'est inventé.
- Nouveau total vérifiable : 180 occurrences non résolues au lieu de 198, soit 18 de moins. Tests V264 renforcés pour vérifier le statut facultatif et le nouveau total.
- Les autres 180 occurrences restent bloquantes : 90 champs pilote (chrono de base, carburant course, pneu de départ, compétence des stands, variation de rythme) et 90 champs GP (nombre de tours, températures, perte voie des stands, stratégie d'arrêts/compounds). Aucun statut n'est abaissé sans source approuvée.
- Aucun changement des règles sportives, des coefficients, du calendrier de 18 GP, des notes, des chronos de production ou des qualifications Q1/Q2 ; aucune Q3. Pas de merge, pas de déploiement, aucune dépense.
- Les tests locaux ne sont pas exécutés via le connecteur. La CI du commit V274 doit confirmer la correction avant validation finale.

- Complément CI V274 : le workflow V86 ne surveillait pas encore le dossier V264 et n'exécutait pas son test. Le workflow est maintenant étendu à `V264/**` et lance `V264/test_f1_v117_input_manifest_v264.py`, afin que la correction du compteur soit effectivement contrôlée sur la PR.


## Relevé horaire — 28 décembre 2026, 11h59 (Europe/Paris) — V275, réduction à 144

- CI V86 run `52275278631` : 521 tests réussis, 1 échoué, 1 ignoré. L'unique échec était une assertion API V111 restée à 198 après la baisse à 180 ; correction publiée dans `728a0bc19a97792007445d64af4cad47eaf77196`.
- Audit V91 : `RaceCarV91` définit déjà `crew_skill=70` et `pace_variation_s=0.0` comme valeurs par défaut. V117 reprend désormais ces valeurs exactes uniquement si les champs sont omis ; les entrées explicites restent prioritaires et validées.
- V264 classe ces deux champs `engine_default`, expose les valeurs et leur provenance, et les exclut des non-résolus. Tests ajoutés à V117/V264/V111 ; le workflow exécute déjà le test V264.
- Total : 144 occurrences non résolues (54 pilote : chrono, carburant, composé de départ ; 90 GP : nombre de tours, températures, perte voie des stands, plans d'arrêts/compounds). Réduction de 36 supplémentaires, 54 au total depuis 198.
- Les chronos V130/V129, les médianes météo et distances V123, et les expériences V152/V153 ne sont pas des sources de production approuvées ; aucune donnée historique ou expérimentale n'est promue en paramètre de course.
- Aucun changement des règles sportives, coefficients, roster, calendrier 18 GP ou Q1/Q2 ; aucune Q3. Pas de merge, pas de déploiement, aucune dépense. CI du nouveau commit en attente.


## Relevé horaire — 28 décembre 2026, 12h00 Europe/Paris — V272, 18 nombres de tours sourcés

- Base vérifiée : branche `fix/v119-auto-bind-player-setups` à `a1d32692f534848836f32de2ab64c1054a8602a1`; CI V86 run `52281395617` terminée `success` (régression complète et audit V198 inclus).
- Référentiel V272 repris de la branche de travail documentée : nombres de tours publiés pour la dernière édition réelle de F1 disputée sur chacun des 18 tracés, avec distance officielle, année et URL conservées. Hockenheim : 2019 / 67 tours ; Nürburgring : 2020 / 60 tours.
- V117 reprend le nombre de tours V272 seulement si `race_laps` est absent du payload. Une valeur explicitement fournie, y compris invalide, n'est pas remplacée et reste soumise à la validation existante. V264 expose les valeurs et leur provenance ; la longueur géométrique V115 n'est pas utilisée pour calculer les tours.
- Tests V117/V264/V272/V111 et workflow V86 étendus. Nouveau compteur attendu : 126 occurrences non résolues (18 de moins), à confirmer par la CI du nouveau commit.
- Le carburant reste bloquant : aucun calcul automatique n'est encore raccordé ici. Les règles de réserve de deux tours et la correction de consommation liée à la note tactique devront être respectées lors de l'intégration carburant. Météo, composé de départ, perte voie des stands et plans d'arrêts restent non résolus.
- Aucune règle sportive, coefficient, calendrier, chrono de production ou donnée physique par voiture n'est modifié. Q1/Q2 uniquement ; aucune Q3. Pas de merge, pas de déploiement, aucune dépense.


### Correctif CI V272 — 28 décembre 2026

- V86 run `52282243851` : 523 tests réussis, 8 échoués, 1 ignoré. Les 8 échecs ont une cause unique : le manifeste V264 appelait `get_official_race_distance_v272` sans importer cette fonction ; la route V111 a été interrompue par la même exception.
- Correctif : import explicite de la fonction V272 dans V264. Le workflow V86 surveille désormais également les changements du dossier V272 sur push. Le calcul des 18 valeurs et le contrat V117 ne sont pas modifiés.
- Nouveau run CI requis ; aucun succès n'est revendiqué pour le commit de correction.


### Alignement du test Safety Car après V272 — 28 décembre 2026

- V86 run `52282587206` : 530 tests réussis, 1 échoué, 1 ignoré. L'unique échec était une assertion restée à 144 dans le test Safety Car V264 ; le manifeste calcule désormais correctement 126 après l'ajout des 18 nombres de tours V272.
- Correction du seul attendu obsolète (144 → 126). Aucune logique de production modifiée. Nouveau run CI requis.
- Documentation : intitulé corrigé pour identifier le raccordement comme V272, sans réutiliser le numéro V276 déjà affecté à un autre chantier dans une branche parallèle.


### Déclenchement CI sur V264 — 28 décembre 2026

- Le correctif d'assertion V264 (144 → 126) ne déclenchait pas le workflow sur push, car le filtre `push.paths` ne contenait pas `V264/**`. Le filtre est maintenant ajouté explicitement ; le workflow continue aussi à surveiller `V272/**`.
- Le commit précédent corrige uniquement le test. Le prochain run doit valider V117/V264/V272 et la régression complète ; aucune réussite n'est revendiquée avant sa conclusion.


## Relevé de reprise — 28 décembre 2026 — CI V264/V272 et cadrage carburant

- Vérification réelle au départ : branche `fix/v119-auto-bind-player-setups` à `e116dfb6488ad60a980b865bb56dd4bb141eef52` ; `main` à `20e4bea032460cbec406626485384d8cc1ffd01d`. PR #165 toujours ouverte, en brouillon, non fusionnée.
- GitHub Actions V86 run [52283002077](https://github.com/arnorafter/jeu-f1/actions/runs/52283002077) terminé `success` sur le commit `e116dfb6488ad60a980b865bb56dd4bb141eef52`. Le filtre de déclenchement sur `V264/**` / `V272/**` et la régression du manifeste sont maintenant validés sur cette tête.
- V264 reste à **126 occurrences non résolues** : 54 champs pilote (chrono de base, carburant initial, composé de départ) et 72 champs GP (températures air/piste, perte voie des stands, plans d'arrêts/compounds). Aucun champ carburant n'est retiré du compte.
- Audit carburant : les versions V279/V280 existent sur la branche parallèle `feature/v276-race-fuel-season-launcher`, pas sur la branche de cette PR. V279 calcule `(tours + 2) × consommation théorique Performance` et V280 remplace un placeholder de construction avant simulation ; ces versions ne sont donc pas encore intégrées au lancement de la branche courante.
- Point de sécurité identifié avant intégration : la règle tactique validée (1 % de variation de consommation par point d'écart à 75) doit agir à la fois sur le calcul de charge initiale et sur le carburant effectivement brûlé à chaque tour. V91 calcule actuellement l'usure carburant via le `PhysicsConfig` commun ; le raccordement par voiture et la source exacte de la note tactique doivent être confirmés dans les dépendances runtime avant modification. Ne pas intégrer V279 tel quel comme si cette règle était déjà appliquée.
- Aucun test local n'est revendiqué via le connecteur. La CI V86 est verte, mais elle ne valide pas encore un raccord carburant tactique, qui n'est pas livré.
- Avancement global inchangé : **aucun point ajouté**. Prochaine étape : établir le champ tactique autoritaire et le point d'injection par voiture dans V91, puis implémenter une version additive testée avant de résoudre les 18 carburants V264.
- 18 GP conservés, dont Hockenheim et Nürburgring ; qualifications Q1/Q2 uniquement, aucune Q3. Aucun merge, rebase, déploiement, paiement ou activation de facturation.


## Relevé de travail — 28 décembre 2026 — V282 audit de la note tactique source

- Tête vérifiée avant modification : `2678ba19e709d658208e9897cc2c22e95dfbabac`; branche `fix/v119-auto-bind-player-setups`; `main` reste distincte. PR #165 reste ouverte et en brouillon.
- Ajout V282 : audit des champs du dataclass `DriverProfileV51` réellement chargé depuis l'archive runtime épinglée, pour les 18 profils officiels V53. L'audit affiche uniquement le schéma, les candidats de champ tactique et les notes associées ; il ne modifie aucune note.
- Ajout d'un test dédié et raccordement du test au workflow V86 afin d'obtenir la preuve CI du nom exact du champ tactique avant le changement du moteur V91.
- Aucun multiplicateur carburant n'est encore injecté dans V91 ; aucune entrée V264 n'est retirée. Cette étape évite de coder contre un nom de champ supposé.
- Aucun paramètre sportif modifié, aucun Q3, aucune fusion, aucun déploiement, aucun paiement ni activation de facturation.



### V282 — formalisation testée de la règle tactique carburant

- La règle validée est désormais codée dans un helper pur : multiplicateur = `1 + (75 - note_tactique) / 100`. Valeurs vérifiées : 60 → 1,15 ; 75 → 1,00 ; 100 → 0,75.
- Contrôles de rejet ajoutés pour notes hors plage, booléens, nombres non entiers et consommations de base non positives/non finies.
- Ce helper ne modifie aucun `PhysicsConfig` et n'est pas encore raccordé à V91/V117 ; le carburant reste non résolu dans V264 jusqu'à l'intégration complète de la charge initiale et du burn réel.
- CI V86 de l'audit du schéma V51 (commit `952dac01651b535022aaf7ff22a6fc592131607e`) est toujours en cours au moment de ce relevé ; aucun résultat n'est anticipé.


## Relevé de livraison — 28 décembre 2026 — V282 carburant tactique intégré et validé

- État réel avant mise à jour documentaire : branche `fix/v119-auto-bind-player-setups` à `fb9b5d90597a6d86b7c9c43439cfc4c43106a561`; PR #165 toujours ouverte et en brouillon, non fusionnée. `main` reste distincte.
- Audit V51 confirmé par CI : le champ exact est `DriverProfileV51.tactics`, présent dans les 18 profils officiels ; valeurs observées de 64 à 97, aucune note modifiée.
- V91 applique le facteur `1 + (75 - tactics) / 100` au carburant réel de chaque voiture en transmettant une copie de PhysicsConfig ne changeant que `fuel_burn_kg_per_km`. Le calcul de marge de tours utilise la même configuration par voiture.
- V282 calcule le carburant initial manquant par pilote et GP avec le burn V40 en Performance, les tours V272 et deux tours de réserve. Les charges explicitement fournies restent inchangées.
- V119 expose `prepare_season_plans_v119`, qui construit les plans et remplace les marqueurs de construction avant simulation. V111 utilise cette préparation pour l'endpoint de validation ; le test vérifie que le payload sans carburant est validé sans démarrer de course. Le scénario V273/V257 avec cinq équipes rivales teste aussi les 18 charges manquantes.
- V264 : 108 occurrences non résolues (contre 126 avant le calcul V282). Les 18 carburants sont classés `launcher_calculation`. V118 : distance V272 et carburant V282 disponibles ; readiness global reste fermé par le chrono de base et la politique d'incidents/Safety Car dynamique.
- CI V86 run [52288045999](https://github.com/arnorafter/jeu-f1/actions/runs/52288045999) sur le commit `32a2e2b157439ac73bc72d3a14fbd6c40e75732c` : **539 passed, 1 skipped, 17 subtests passed**, audit V198 success.
- CI sur la tête `fb9b5d90597a6d86b7c9c43439cfc4c43106a561` : V86 run [52288543836](https://github.com/arnorafter/jeu-f1/actions/runs/52288543836) success ; V236 run [52288543831](https://github.com/arnorafter/jeu-f1/actions/runs/52288543831) success ; V235 run [52288543812](https://github.com/arnorafter/jeu-f1/actions/runs/52288543812) success. Le V86 sur cette tête confirme également 539 tests réussis, 1 ignoré et 17 sous-tests réussis, plus V198.
- Aucun paramètre sportif gelé, chrono de base, météo, composé de départ ou plan d'arrêt inventé. 18 GP, Hockenheim et Nürburgring conservés ; Q1/Q2 uniquement, aucune Q3. Pas de merge, rebase, déploiement, paiement ou facturation.
- Avancement global non recalculé : aucune modification artificielle de pourcentage. Le bloc carburant est réellement raccordé et testé ; les 108 autres occurrences restent à traiter avec sources/règles approuvées.


## V275 — raccordement des chronos neutres des 18 GP — 28 décembre 2026

- Branche de travail vérifiée : `fix/v119-auto-bind-player-setups`. Intégration du module V275 depuis la branche séparée #171, sans merge ni rebase de cette PR.
- V275 lit les 18 chronos neutres V132 dans l'ordre officiel et les valide avant de construire les plans. V117 n'utilise plus le champ `base_lap_time_s` pilote ; il affecte le chrono propre à chaque circuit à chacune des 18 voitures du GP.
- Le chrono V132 reste neutre. V92 applique ensuite le potentiel moteur/châssis V120 une seule fois. La course interactive V261 passe désormais elle aussi par V92 avant V101, ce qui supprime le contournement de la correction voiture dans ce parcours.
- Test V275 : couverture des 18 GP, des 18 voitures, de la séparation Hockenheim/Nürburgring, du caractère neutre puis du gain V120 une seule fois, et rejet des grilles/chronos invalides.
- V117 : test de liaison des 18 chronos et de la couche V92/V120 ; V261 : test d'une course live Hockenheim confirmant le chrono neutre et le gain voiture.
- V264 déplace le champ chrono du niveau pilote au niveau GP, le classe disponible par V132 et passe de 108 à 90 occurrences non résolues. V118 conserve un blocage de rythme pilote : aucune conversion note pilote→secondes n'est inventée.
- Qualifications : les références allemandes restent Q2 (Hockenheim 2018, Nürburgring 2020). Aucun Q3, aucun coefficient de performance pilote créé.
- Aucun test n'est revendiqué avant la fin du workflow V86 sur le commit d'intégration. Pas de merge, rebase, déploiement, paiement ou facturation.


### Validation CI V275 — 28 décembre 2026

- Workflow V86 run [52291172075](https://github.com/arnorafter/jeu-f1/actions/runs/52291172075), commit testé `36a6ebc175d8f25babb92f6b2171018c3b41f134) : **546 tests réussis, 1 ignoré, 17 sous-tests réussis** ; étapes de téléchargement et audit GPS V198 également réussies.
- L'échec précédent sur le commit `d5a16d533bc34f44e4cfeeb8e0ef07acc2f5b022` était un attendu de test V264 resté à 108 après passage réel à 90 ; correction dans `36a6ebc175d8f25babb92f6b2171018c3b41f134`.
- Tête de branche actuelle au moment du relevé : `4c8018925d1b4b679bd590ffd49d9b1def7ef47d`. Elle ne change que les documentations après le commit testé ; code et tests V275 sont identiques.
- PR #165 reste ouverte et en brouillon. PR #171 source non fusionnée. Aucun déploiement, rebase, merge ou frais.


## V283 — comparaison isolée des 18 réponses pilote — 28 décembre 2026

- Extension reproductible de V153 : 18 simulations distinctes, une par pilote cible, avec la cible en première position de grille et les 17 autres voitures décalées de +10 s par tour. Toutes les autres entrées restent identiques : Australie, voiture de référence V153, 40 kg, Medium puis Hard au tour 5, équipe 70, variation 0 s, graine 20261221.
- 180 tours pilotes isolés sont mesurés ; les chronos par tour, modes de conduite, usure, delta physique, état moteur et positions sont conservés. Le résultat est comparé au même pilote dans la grille complète V153 pour documenter l'effet des interactions.
- Cette mesure reste exploratoire et ne crée aucun coefficient note→secondes. Les résultats V40/V41 ne sont pas promus en calibration de production ; aucun coefficient V4, note ou règle sportive n'est modifié.
- CI V86 [run 52292088865](https://github.com/arnorafter/jeu-f1/actions/runs/52292088865), commit testé `2812415838bb5d17eab901e6ac82197abeb66821` : **549 tests réussis, 1 ignoré, 17 sous-tests réussis** ; audit GPS V198 success.
- V118 garde le rythme individuel comme catégorie manquante. Prochaine étape de ce sous-chantier : vérifier les sources traçables des quatre notes FP/FM/AP/AM et la reproduction V178, sans forcer une calibration.


## Livraison V94 — inventaire complet des pneus par pilote — 28 décembre 2026

- Le contrat de validation V94 expose désormais, pour chacun des 18 pilotes, l'inventaire du week-end : 6 trains slicks (dont 2 réservés aux essais, soit 4 au maximum en course), 3 trains intermédiaires et 3 trains pluie.
- La validation dry conserve l'obligation d'utiliser au moins deux composés slicks et ne consomme pas artificiellement les trains pluie/intermédiaires.
- Tests V94 étendus pour vérifier les stocks intermédiaires/pluie sur les 18 allocations et les limites slick existantes.
- Limite explicite : V91 reste fail-closed sur la pluie ; ce changement ne simule ni l'usure ni la performance des pneus intermédiaires/pluie et ne crée aucun plan d'arrêt.
- Aucun paramètre sportif gelé modifié. Pas de merge, rebase, déploiement, paiement ou facturation.


## Raccordement V264 — inventaire pneus visible dans la nouvelle partie — 28 décembre 2026

- V264 importe maintenant les constantes d'inventaire V94 et expose le stock de pneus pour chacun des 18 pilotes dans le manifeste de nouvelle partie/API.
- Les champs affichent explicitement 6 slicks, 2 réservés aux essais, 4 disponibles en course, 3 intermédiaires et 3 pluie.
- Le stock humide est clairement distingué de la disponibilité physique : V91 reste sec uniquement. Aucun plan d'arrêt ni aucune performance pluie n'est généré.
- Test dédié ajouté sur les 18 profils ; le nombre de blocages de course reste inchangé à 90.


## Relevé horaire — 28 décembre 2026, 14h14 (Europe/Paris)

**Chantier livré : V284 — raccordement des stratégies pneus par Grand Prix.** La tête de branche est `7b29d856cbeb99fd3b807eb87e3e8c9e10c419be` sur `fix/v119-auto-bind-player-setups`, PR [#165](https://github.com/arnorafter/jeu-f1/pull/165), toujours ouverte et en brouillon. Aucun merge ni déploiement.

### Travail réellement réalisé
- V117 accepte désormais un composé de départ distinct pour chaque pilote et chaque GP via `starting_compounds`. Les anciens payloads qui n'utilisent pas ce champ gardent leur comportement antérieur.
- V284 raccorde les choix explicites des trois pilotes du joueur pour chacun des 18 GP.
- V284 appelle une politique IA séparée pour chacune des cinq écuries adverses et chacune des 18 manches, soit 90 appels de politique et 270 décisions adverses attendues.
- Les 18 pilotes sont couverts à chaque manche : 324 décisions de stratégie sur la saison.
- Chaque décision contient le composé de départ et les arrêts explicites (tour + composé). Validation stricte : composés autorisés, tours entiers avant le dernier tour, pas de doublon, maximum quatre trains slicks en course après les deux réservés aux essais, et au moins deux types slicks par pilote.
- Les arrêts sont convertis en `pit_plans` V117 ; la validation sportive existante V94 reste l'arbitre final.

### Garde-fous et limites restantes
- Aucun composé de départ ni tour d'arrêt n'est fabriqué : les trois choix du joueur sont requis et le fournisseur de décisions IA est obligatoire.
- Le fournisseur IA ne reçoit aucun optimum caché ; il reçoit seulement GP, écurie, ses trois pilotes, tours sourcés V272 et graine technique.
- V284 ne fabrique pas la météo, la dégradation, la perte de temps de voie des stands, ni une physique pluie/intermédiaire.
- Le manifeste V264 reste donc à **90 champs bloquants** : les choix de stratégie sont maintenant raccordables, mais la météo, la perte de voie des stands et le fournisseur IA de stratégie doivent encore être intégrés au lanceur et à l'interface. Aucun faux déblocage n'est compté.

### Preuves de tests
- Workflow dédié [V284 — run 52302475872](https://github.com/arnorafter/jeu-f1/actions/runs/52302475872) : **24 tests réussis**, incluant les tests V284, la régression V117 et V94.
- Régression historique V86 sur le changement V117 : [run 52301730329](https://github.com/arnorafter/jeu-f1/actions/runs/52301730329), succès.
- La CI V284 a nécessité l'alignement de son PYTHONPATH sur l'environnement complet déjà validé du workflow V86 ; les échecs initiaux étaient des dépendances de test absentes, pas des régressions fonctionnelles. Le workflow dédié final est maintenant vert.

### Commits de la livraison
- `e56735b` — V117, composé de départ par GP.
- `92aaa2b` — module V284.
- `f06429a` — tests V284.
- `8a19f41` — workflow CI dédié.
- `c715b22` — documentation V284.
- `3c49a97`, `0ea34fa`, `6090e57`, `0697443`, `1d4b2ce`, `7b29d85` — corrections progressives de l'environnement CI, terminées par une exécution verte.

**Prochaine tâche :** fournir la véritable politique de décision pneus des cinq IA à partir des informations de course autorisées, puis raccorder la saisie des choix joueur à l'écran Nouvelle partie et transmettre les stratégies au lanceur V119. Les données météo et la perte de temps de voie des stands restent des entrées séparées à sourcer ; ne pas les remplacer par des valeurs fixes.


## Relevé horaire — 28 décembre 2026, 14h36 (Europe/Paris)

**Livraison fonctionnelle : V285 — saisie et validation des stratégies pneus du joueur.** Branche `fix/v119-auto-bind-player-setups`, PR [#165](https://github.com/arnorafter/jeu-f1/pull/165), toujours ouverte et en brouillon. Aucun merge ni déploiement.

### Travail réellement livré
- V113 comporte un nouvel éditeur de stratégie de course pour les 18 GP et les trois pilotes de l'écurie choisie.
- Chaque fiche demande explicitement le composé de départ, le nombre d'arrêts (1 à 3), puis le tour et le composé de chaque arrêt. Aucun tour ni composé n'est prérempli.
- Les brouillons incomplets sont conservés dans le stockage local ; seules les fiches complètes alimentent `player_tyre_strategies_by_gp` et le payload de configuration sauvegardé.
- Nouvelle API `POST /api/new-game/validate-tyre-strategies` ; V285 valide exactement 54 décisions, à partir du roster officiel V114 et des distances par GP V272.
- V285 réutilise le validateur public V284/V94 : au moins deux composés slicks, au maximum quatre trains slicks en course après les deux réservés aux essais, tours d'arrêt entiers, uniques et strictement avant le dernier tour.
- La validation répond `validated_not_started` ; elle ne démarre aucune simulation.
- V264 documente désormais que les trois pilotes du joueur peuvent saisir et faire vérifier leurs stratégies, tandis que les quinze pilotes adverses attendent encore le fournisseur IA. Le compteur reste à **90 occurrences bloquantes**.

### Preuves CI
- Workflow dédié [V284/V285 — run 52306061371](https://github.com/arnorafter/jeu-f1/actions/runs/52306061371), commit testé `b8e035d21bf448447439670987dfefdb96c386cd` : **31 tests réussis** (V284/V285/V117/V94) et **4 tests API/UI réussis** (V111).
- Le workflow a été étendu à V264 et son test de manifeste ; exécution finale [run 52306247397](https://github.com/arnorafter/jeu-f1/actions/runs/52306247397) en attente au moment du relevé. Ne pas attribuer le succès V284/V285 à cette modification documentaire V264 tant que ce run n'est pas terminé.
- Les premiers runs dédiés ont échoué sur un test de comptage trop strict des clés de brouillon dans le HTML ; l'assertion est maintenant résiliente et le contrôle explicite du nouveau module pneus est conservé.

### Limites non résolues — ne pas masquer
- Les choix joueur sont saisis, validables et sauvegardés, mais **V119 ne consomme pas encore `player_tyre_strategies_by_gp`**.
- Aucune politique IA de stratégie d'arrêt n'est encore produite pour les cinq écuries adverses. V284 reste un adaptateur qui exige un fournisseur explicite ; V254 concerne les réglages/essais libres, pas les arrêts pneus.
- La météo, la dégradation pneus, la perte de temps de voie des stands et la physique intermédiaire/pluie restent séparément non raccordées. Aucun composé ni tour d'arrêt n'est généré automatiquement.
- Aucun champ V264 n'est reclassé disponible et aucun des 90 blocages n'est artificiellement retiré.

### Prochaine tâche
Créer la politique IA de course uniquement lorsque ses entrées autorisées et sa règle de décision sont clairement définies ; raccorder ensuite le payload V285 au lanceur V119. Traiter séparément les sources météo et voie des stands. Aucun changement de règle sportive, coefficient, pondération, note ou calibration gelée.


### Complément de validation CI — 28 décembre 2026, 14h37 (Europe/Paris)

Le workflow dédié [V284/V285 — run 52306247397](https://github.com/arnorafter/jeu-f1/actions/runs/52306247397) est terminé avec succès sur le commit testé `fe24a4556193f208ad12e984dea793636099e855` :
- **40 tests réussis** : V284, V285, V117, V94 et manifeste V264.
- **4 tests API/UI réussis** : endpoint V285, rejets de saisies incomplètes, affichage de l'éditeur et contrat historique de l'éditeur de réglages.
- Le manifeste V264 conserve bien **90 occurrences non résolues** après la mise à jour descriptive.
- Le run confirme les changements code et manifeste ; les commits documentaires ultérieurs du tableau de bord/continuité ne modifient pas les fichiers exécutés.


## V286 — raccordement des stratégies pneus aux plans préparés V257/V119 — 28 décembre 2026, 14h42

- V286 applique les 18 décisions explicites de chaque GP aux plans V103 déjà préparés par V257. Il préserve les pénalités de réglages V253, la météo, la perte voie des stands, les graines et les autres champs de configuration.
- Les 54 décisions joueur et 270 décisions adverses sont validées par V284 ; le fournisseur IA est appelé 90 fois (cinq écuries × 18 GP). Les arrêts sont convertis en objets PitPlanV91, puis l'allocation est revalidée par V94.
- V119 accepte désormais un paramètre d'injection `opponent_tyre_strategy_provider`. Si le payload comprend `player_tyre_strategies_by_gp`, V119 exige le parcours V257 et un fournisseur IA explicite, puis appelle V286.
- V117 exige un plan slick sec valide pour construire ses plans. V119 n'autorise leur remplacement par les décisions joueur/IA qu'après réception des deux entrées complètes ; V286 refuse toujours par défaut le remplacement non autorisé.
- Tests V286 : composition de 324 décisions, 90 appels IA, conservation des pénalités de réglages, changement des composés par GP, rejet des décisions manquantes et rejet du remplacement non autorisé.
- CI dédiée [V284/V285/V286 — run 52307267514](https://github.com/arnorafter/jeu-f1/actions/runs/52307267514), commit testé `e5f047e7987b5bcc5b9f772e8aeb8b47b6f7218f) : **47 tests réussis** (stratégies, V119, V117, V94, V264) et **4 tests API/UI réussis**.
- **Limite de production :** aucun fournisseur IA pneus n'est encore installé dans le serveur V111. La voie d'injection Python V119 est testée, mais un lancement HTTP avec stratégies pneus reste bloqué explicitement tant que la véritable politique IA n'est pas branchée. V254 reste uniquement l'IA des essais/réglages, pas une politique d'arrêts.
- V264 conserve **90 occurrences non résolues**. Météo, dégradation, perte voie des stands et physique intermédiaire/pluie restent non raccordées. Aucun tour d'arrêt ni composé IA n'est inventé.
- Aucun pourcentage global ou par bloc recalculé. Aucun changement de règle sportive, coefficient, pondération, note, calibration ou circuit. Aucun merge ni déploiement.


### Complément de régression complète — 28 décembre 2026, 14h44

- GitHub Actions V86 [run 52307267513](https://github.com/arnorafter/jeu-f1/actions/runs/52307267513), commit testé `e5f047e7987b5bcc5b9f772e8aeb8b47b6f7218f) : **553 tests réussis, 1 ignoré et 17 sous-tests réussis**.
- Le job intégré moteur/Safety Car/V92/V93 a réussi ; les téléchargements des sources V190/V192, l'audit GPS ponctuel V198 et l'upload de son artefact ont également réussi.
- Cette régression complète confirme que le raccord V119/V286 ne casse pas le socle historique. Elle ne constitue pas une preuve de politique IA pneus en production : le fournisseur V111 reste à brancher.


## Reprise V287 — couverture unitaire de la politique IA pneus — 28 décembre 2026, 15h04 Europe/Paris

- Vérification du dépôt : dépôt public `arnorafter/jeu-f1`, référence `main`. La PR #165 reste ouverte, en brouillon et non fusionnable ; sa tête de travail observée après cette intervention est `7b27c4bf4552a642ff6f36a52e263a267e3da7a0`. Aucun rebase, merge ou déploiement.
- Confirmation du raccordement V111 sur la branche de travail : `POST /api/new-game/validate-engine-inputs` injecte `build_opponent_tyre_strategies_v287` dans V119. Le contrôle porte sur les 18 GP et les 324 choix (54 joueur + 270 IA), sans démarrer la simulation.
- Les workflows déjà terminés sur le commit `a6c213352b5067d556fe472afd9d995f6aaf3ffa` sont verts : V284 run [52309944824](https://github.com/arnorafter/jeu-f1/actions/runs/52309944824) et V86 run [52309944835](https://github.com/arnorafter/jeu-f1/actions/runs/52309944835). Les jobs et toutes leurs étapes sont en succès. Ils valident le test HTTP V111 ajouté sur ce commit, mais ne valident pas encore le nouveau test unitaire V287.
- Travail additionnel publié : ajout de `V287/README_V287.md`, qui décrit les entrées autorisées, les heuristiques provisoires, les limites physiques et le raccordement. Commit `7b27c4bf4552a642ff6f36a52e263a267e3da7a0`.
- Renforcement CI publié dans `.github/workflows/v284-tyre-strategy-binding.yml` : ajout de `V287/**` aux filtres push/PR et exécution de `V287/test_opponent_tyre_strategy_policy_v287.py` avant les tests V284/V285/V286/V117/V94/V264. Commit `4dcf83f08344d4aae746f3ead328a785cfe38b46`.
- Le test V287 existant couvre les cinq équipes sur les 18 GP, la validation des arrêts par V284, la reproductibilité à graine identique, la variation entre graines, les entrées invalides et les limites déclarées. Le workflow modifié et le README sont bien présents sur la branche. Aucun run GitHub Actions n'a été retourné pour les commits `4dcf83f` et `7b27c4b` au moment de ce relevé : le nouveau test unitaire n'est donc pas déclaré exécuté ni réussi.
- Limite de production conservée : V287 est une heuristique sèche de comportement IA, pas un modèle d'usure/calibration. Elle n'utilise ni météo, ni dégradation, ni optimum caché, ni perte pit lane. Le manifeste V264 reste à 90 occurrences non résolues ; aucune donnée manquante n'est déclarée disponible par effet de documentation.
- Aucun coefficient, note, pondération, paramètre physique, règle sportive, chrono, pneu ou calendrier modifié. Les 18 GP dont Hockenheim et Nürburgring restent conservés ; qualifications Q1/Q2 uniquement, aucun Q3. Aucune dépense, facturation ou activation de paiement.
- Prochaine action : obtenir une exécution CI du workflow mis à jour sur la tête PR, corriger uniquement à partir d'un échec réel, puis clarifier le statut de la validation HTTP V287 versus le lancement effectif de saison V119.


## Réduction vérifiée du manifeste V264 — raccord stratégies pneus V285/V286/V287 — 28 décembre 2026

- Relecture du manifeste, de ses tests et du lanceur sur la branche PR #165 avant modification. Le compteur de 90 était composé de 18 champs `starting_compound`, 18 champs `pit_plans`, 18 températures d'air, 18 températures de piste et 18 pertes de voie des stands.
- Confirmation du parcours réellement présent dans le code : V111 injecte `build_opponent_tyre_strategies_v287` dans V119 pour `validate-engine-inputs` et `run-season` ; V119 appelle V286 lorsque les stratégies joueur sont fournies ; V286 construit les `PitPlanV91` pour les 18 pilotes et les valide par V284/V94. V285 valide les 54 choix explicites joueur et V287 produit les 270 décisions adverses.
- Modification additive de V264 : `starting_compound` est maintenant classé `player_input_and_ai_policy` et `pit_plans` `launcher_strategy_binding`, avec les sources et la condition de saisie joueur documentées. Ces deux statuts sont comptés séparément comme résolus par raccordement conditionnel, pas comme valeurs par défaut.
- Le compteur est calculé depuis les statuts du manifeste et passe de **90 à 54** ; le champ additionnel `resolved_strategy_field_instances` expose les **36** occurrences raccordées. Les 54 restantes sont exactement 18 températures d'air + 18 températures de piste + 18 pertes pit lane.
- Tests V264 modifiés : attente du compteur 54, vérification des 36 occurrences stratégie et assertions des deux statuts/source V285/V286/V287/V284/V94. Fichier de test ajouté à la suite déjà déclenchée par le chemin V264 du workflow V86.
- README V264 complété par un addendum daté ; les anciens relevés historiques ne sont pas réécrits.
- Commits : manifeste `87fe6dd9c792afbc20f5def9cdc984c8803f3b9a`, tests `8fefad70967fee577c5a99b14f03019144b50512`, documentation `f0c5d271323f0c67d14f454c5b34815e1899dfe4`.
- Aucun test local n'est revendiqué : l'environnement d'exécution n'est pas exposé par le connecteur GitHub. Les exécutions Actions pour les nouveaux commits doivent être contrôlées avant de déclarer les tests verts.
- Les 54 champs météo/pit lane restent bloquants faute de source météo course et de calibration pit lane approuvées. Aucun chiffre n'est inventé, aucun modèle physique modifié. Les règles pneus, stocks, coefficients, 18 GP (Hockenheim et Nürburgring inclus) et Q1/Q2 sans Q3 sont conservés. Aucun merge, rebase, déploiement, paiement ou facturation.
- Prochaine action : vérifier les workflows V86 et V284 sur la tête PR après ces changements, corriger tout échec réel, puis travailler sur une source dynamique météo et une calibration pit lane sourcée, séparément.


### Complément de régression V111 — compteur V264 mis à jour — 28 décembre 2026

- L'audit des tests a révélé une assertion HTTP historique dans `V111/test_f1_web_service_v111.py` qui attendait encore 90. Elle a été alignée sur le manifeste : 54 occurrences non résolues et 36 occurrences de stratégie raccordées, avec assertions explicites des deux statuts.
- README V111 complété pour décrire le statut exact de l'endpoint de manifeste et distinguer validation préalable et lancement soumis à readiness globale.
- Commits additionnels : test HTTP `ed10cdd740a2893473edc975b4e10386323bf680`, documentation `b615db80ac0fa3046de58eba409949b26ed45aa0`.
- Les tests V264 et V111 n'ont pas encore été exécutés dans cette session. Le workflow V86 est configuré pour les chemins V264/V111 ; le workflow V284 inclut les tests V287 et V264. Résultats à confirmer par GitHub Actions avant déclaration de succès.


## V287 — première politique pneus IA et CI complète verte — 28 décembre 2026, 14h15

- Vérification du dépôt et de la branche publiée : travail poursuivi sur `fix/v119-auto-bind-player-setups`, PR #165 toujours en brouillon. Aucun merge ni déploiement.
- V287 fournit une politique déterministe et reproductible pour les cinq écuries adverses. V111 l'injecte dans V119 pour les parcours `validate-engine-inputs` et `run-season`. V119 transmet ensuite les décisions à V286 ; V286 construit les plans d'arrêts pour les 18 pilotes et les fait valider par V284/V94.
- Le test V287 a été corrigé pour exercer exactement les cinq adversaires de l'équipe du joueur, pas les six écuries à la fois.
- V264 : correction d'une assertion historique qui attendait encore 90 champs non résolus ; le manifeste courant en compte **54**, avec **36 occurrences de stratégie raccordées conditionnellement**. Les 54 restantes sont 18 températures d'air, 18 températures de piste et 18 pertes de temps voie des stands.
- V111 : l'endpoint de validation indique maintenant explicitement `engine_plans_ready=true` et `strategy_binding_complete=true`, mais `ready_for_simulation=false`. Valider les plans et les 324 choix pneus ne contourne donc pas le verrou global de disponibilité du championnat.
- CI V284/V285/V286/V287/V119/V264/V111 [run 52312159237](https://github.com/arnorafter/jeu-f1/actions/runs/52312159237), commit testé `ad5f9cd8e75228c21c72b835ef8fe39e0776c15b` : **53 tests stratégie/régression réussis + 5 tests API/UI réussis**.
- Régression complète V86 [run 52312159229](https://github.com/arnorafter/jeu-f1/actions/runs/52312159229), même commit : **555 tests réussis, 1 ignoré et 17 sous-tests réussis** ; audit GPS V198 et upload de l'artefact réussis.
- La politique V287 constitue une première baseline déterministe ; ses seuils et fractions de relais restent des heuristiques IA à calibrer, pas des règles sportives gelées. Aucun coefficient ou règle de course validée n'a été modifié. Pas de pourcentage global recalculé.
- Prochain chantier : rendre la baseline IA plus intelligente et configurable par niveau de difficulté sans fuite d'information cachée, puis traiter séparément les 54 dépendances externes. La météo V239 concerne les réglages/pratique et ne fournit pas une météo de course ; V272 ne fournit que les distances. Ne pas détourner ces sources ni inventer températures ou pertes pit lane.


## V288 — difficulté adaptative IA raccordée à V111/V119 — 28 décembre 2026, 15h43

- Vérification du dépôt réel : branche `fix/v119-auto-bind-player-setups`, PR #165 toujours ouverte en brouillon. Aucun merge, rebase ni déploiement.
- Création additive de V288 ; V287 reste inchangé comme baseline de stratégie. V288 ajoute les modes `easy`, `normal`, `hard`, `adaptive`.
- En mode adaptatif, le niveau est déterminé exclusivement par la moyenne de sept attributs publics V53 des trois pilotes de l'équipe du joueur (gestion pneus, tactique, risque, sec, dépassement, défense, qualification) : moins de 75 = easy ; 75 à moins de 85 = normal ; 85 ou plus = hard.
- Le niveau agit seulement sur le tour choisi pour les arrêts : easy avance la fenêtre de 2,5 % de la distance officielle ; hard la retarde de 2,5 % ; normal conserve la décision V287. Composés, nombre d'arrêts, inventaires et règles V284/V94 ne changent pas.
- V111 injecte le fournisseur V288 dans la validation `/api/new-game/validate-engine-inputs` et dans le parcours V119 de lancement. Le payload accepte `opponent_ai_difficulty`; l'absence signifie `adaptive`. La réponse restitue le niveau demandé et résolu.
- Aucun réglage joueur, résultat de course, optimum caché, météo ou usure n'est lu par V288. Il s'agit d'une adaptation initiale au niveau public de l'équipe, pas encore d'une adaptation en cours de saison aux résultats de course.
- Première CI V288 [run 52318379952](https://github.com/arnorafter/jeu-f1/actions/runs/52318379952) : **58 tests stratégie/régression + 5 tests API/UI réussis** sur le commit `6ecbee129890cca8d05605825a3bab68307b4211`. Une assertion supplémentaire a ensuite été ajoutée pour vérifier que easy/hard modifient réellement le tour d'arrêt sans modifier les composés ni le nombre d'arrêts ; sa CI est en attente.
- Régression V86 [run 52318356315](https://github.com/arnorafter/jeu-f1/actions/runs/52318356315) encore en cours au moment de ce relevé. Ne pas annoncer de résultat avant son achèvement.
- Aucune règle sportive, aucun coefficient physique, aucune pondération, note, calibration, circuit, stock ou format de qualification modifié. Q1/Q2 uniquement ; aucun Q3. Les 54 champs météo/pit lane restent non résolus et le lancement complet reste verrouillé.
- Prochain chantier : poursuivre la difficulté IA sans fuite d'information et établir une adaptation en cours de saison fondée uniquement sur des résultats effectivement observés ; ne pas la simuler avant que le flux de résultats soit disponible.


### Complément V288 — sélecteur joueur et correction de compatibilité — 28 décembre 2026

- V113 expose maintenant un sélecteur visible : adaptatif (par défaut), facile, normal ou difficile. Le choix est restauré depuis le brouillon local et transmis dans `opponent_ai_difficulty`.
- Correction de compatibilité V111 : V288 n'est construit que lorsqu'un payload contient explicitement `player_tyre_strategies_by_gp`. Les anciens parcours de prévalidation et de lancement qui n'ont pas encore de stratégie pneus continuent sans exiger artificiellement `player_team` ni une difficulté.
- Le rapport de difficulté est ajouté à la réponse uniquement lorsqu'une politique V288 a réellement été exécutée.
- Sur le commit `148b4e407db58acdd500d213215426ad92564828`, CI V284 [run 52319029941](https://github.com/arnorafter/jeu-f1/actions/runs/52319029941) : **58 tests stratégie/régression + 5 tests API/UI réussis**, incluant le sélecteur V113 et le contrôle que facile/difficile changent effectivement les tours d'arrêt.
- CI V86 [run 52319029781](https://github.com/arnorafter/jeu-f1/actions/runs/52319029781) encore en cours à l'heure de cet ajout ; la tentative antérieure sur df07 a échoué à cause du raccord V288 inconditionnel, corrigé ensuite dans 148b4e. Attendre la nouvelle régression avant validation finale.


### Vérification finale V288 — toutes les CI requises vertes — 28 décembre 2026, 15h51

- V284/V288 [run 52319029941](https://github.com/arnorafter/jeu-f1/actions/runs/52319029941), commit testé `148b4e407db58acdd500d213215426ad92564828` : **58 tests stratégie/régression + 5 tests API/UI réussis**.
- V86 [run 52319029781](https://github.com/arnorafter/jeu-f1/actions/runs/52319029781), même commit : **555 tests réussis, 1 ignoré, 17 sous-tests réussis** ; audit GPS V198 terminé et artefact publié.
- La première régression V86 df07 avait exposé le raccord V288 inconditionnel ; la correction conditionnelle de V111 est incluse dans le commit testé 148b4e et la régression complète passe désormais.
- La livraison V288 et son sélecteur V113 sont donc testés par les deux workflows. Les commits de documentation postérieurs ne changent pas le code.
- PR #165 reste ouverte en brouillon et signalée en conflit par GitHub ; ne pas fusionner ni rebaser automatiquement. Aucun déploiement.


## V289 — boucle d'adaptation IA entre les Grands Prix — 28 décembre 2026, 15h20

- Vérification du dépôt réel : branche `fix/v119-auto-bind-player-setups`, PR #165 ouverte en brouillon, conflit GitHub toujours présent. Aucun merge, rebase ni déploiement.
- Création additive de V289 : le classement constructeur est recalculé exclusivement depuis les points V95 des courses déjà achevées. Les ex aequo conservent le même rang ; chaque équipe doit avoir trois pilotes classés par GP.
- Avant chaque GP suivant, V289 régénère les stratégies pneus des quinze pilotes IA avec le fournisseur V288, puis applique une réaction tactique limitée au tour d'arrêt : rang constructeur 1–2 = un tour plus tôt ; rang 5–6 = un tour plus tard ; autres rangs = décision V288 conservée.
- La stratégie des trois pilotes du joueur est conservée à l'identique. Composés, nombre d'arrêts, inventaires, météo, pertes aux stands, circuits, points, coefficients physiques et règles de course ne sont pas modifiés. V94 revalide les stratégies avant simulation.
- V103 accepte désormais un ajusteur séquentiel qui ne reçoit que les classements des GP précédents. Il refuse les modifications du circuit, de la météo, du moteur, du Safety Car, du roster ou des paramètres physiques ; seuls les composés de départ et les plans d'arrêt peuvent être modifiés.
- Raccordement effectué dans V110 puis V119. V111 crée l'ajusteur V289 au lancement si le joueur a fourni ses stratégies pneus ; le rapport de chaque GP est renvoyé après simulation. Le premier GP n'a aucun résultat antérieur et conserve donc la stratégie V288 sans adaptation.
- Tests ciblés V284/V288/V289 et API/UI : [run 52324539534](https://github.com/arnorafter/jeu-f1/actions/runs/52324539534), commit testé `b86e529d9c716c8ba9b3b6aa7c2e0005b7aacbd4` : **62 tests stratégie/régression + 5 tests API/UI réussis**.
- Régression générale V86 sur le commit précédent `c3ae630199676e14e6c0770d38011f9f300692f8` : [run 52324317645](https://github.com/arnorafter/jeu-f1/actions/runs/52324317645), **561 tests réussis, 1 ignoré, 17 sous-tests réussis**, audit GPS V198 et artefact publiés. La nouvelle exécution complète intégrant le dernier test V289 et le test V110 est encore en cours : [run 52324539463](https://github.com/arnorafter/jeu-f1/actions/runs/52324539463).
- Le lancement de saison demeure conditionné par la porte globale V118 : les 54 champs météo/pit lane précédemment recensés restent non résolus. V289 est raccordé au moteur mais ne permet pas de contourner ce verrou.
- Aucun pourcentage global recalculé ; aucune règle sportive gelée modifiée. Aucun paiement, merge ou déploiement.


## Relevé de développement — V290 météo historique — 28 décembre 2026, 16h24 Europe/Paris

- Branche additive : feature/v290-historical-race-weather ; PR #173 ouverte en brouillon vers fix/v119-auto-bind-player-setups. Aucun merge ni rebase.
- V290 ajoute un fournisseur FastF1 pour charger uniquement les sessions de course (R) de l'année de référence V272 et calculer les médianes AirTemp/TrackTemp à partir de paires observées. Les résultats incluent la provenance, l'année, la méthode et le nombre de relevés.
- Les 18 GP disposent d'un mapping FastF1 explicite ; Hockenheim 2019 utilise German Grand Prix et Nürburgring 2020 utilise Eifel Grand Prix.
- Tests unitaires ajoutés : 5 cas couvrant calendrier, médianes, données absentes/invalides, session Eifel 2020 et couverture des 18 GP.
- Commits code/tests/doc/CI : 603b0670e4785dd245455214fb1c640ef2cbac41 ; 0787053bb0fe6f1ae5e982c034e5ff32075ffbfd ; 9baa04402f6d05b3917586589ab3e40c1cdfbaa6 ; d79f0743c2b4dae2770ec8eba8baae1dbd0b3be4. Raccord CI V86 : d24c6a625bfa232b1bddbaf6e0ec6c6daa9d2018 puis f78e980dee0f8f7a89f35f8414ae2ce88308afec.
- Premier workflow V290 run 52325061826 : échec à la collecte, car V272 importe f1_race_physics_v40 depuis l'archive historique. Correctif ajouté pour restaurer les modules runtime depuis l'archive versionnée. Run V290 de correction 52325269492 en cours au moment de ce relevé ; V86 PR run 52325215933 également en cours. Ne pas annoncer de réussite avant leur conclusion.
- Aucun des 36 champs météo n'est encore déclaré résolu : V290 construit et teste le fournisseur, mais la disponibilité et l'extraction réelle des 18 sessions restent à confirmer. Les 18 pertes pit lane restent non résolues. Le verrou V118 reste en place.
- Aucune valeur météo n'est inventée, aucune donnée d'essais/qualification n'est utilisée, aucune règle sportive ou physique n'est modifiée. Q1/Q2 uniquement ; aucun Q3. Pas de dépense, facturation, merge, rebase ni déploiement.


### Correctif V290-A — test de session simulée — 28 décembre 2026, 16h31 Europe/Paris

- Le run V290 52325269492 a échoué avec 4 tests réussis et 1 échec : le faux objet FastF1 du test d'intégration ne définissait pas la méthode load(), appelée correctement par le fournisseur. Ce n'était pas un échec du calcul météo.
- Le test a été corrigé pour simuler load(**kwargs) ; commit `b49ecf739cba07f78f8e3bf9aff428a330ad81b4`.
- Nouveau run V290 52325477397 : workflow lancé, installation des dépendances en cours ; étape pytest pas encore démarrée au dernier contrôle. V86 de régression également lancé.
- Aucun test n'est encore déclaré vert. Le décompte V264 reste à 54 : le fournisseur météo est codé, mais les 18 sessions n'ont pas encore été extraites et intégrées ; les 18 valeurs pit lane restent non résolues.


### Validation V290 — 28 décembre 2026, 16h35 Europe/Paris

- Correctif mock publié au commit b49ecf739cba07f78f8e3bf9aff428a330ad81b4.
- GitHub Actions V290 [run 52325477397](https://github.com/arnorafter/jeu-f1/actions/runs/52325477397) : conclusion success, **5 tests réussis en 0,99 s**, sur le commit b49ecf7.
- Le workflow restaure désormais les modules runtime historiques nécessaires à V272 ; le test de session Eifel 2020 vérifie l'appel FastF1 et les médianes retournées.
- La régression complète V86 [run 52325477246](https://github.com/arnorafter/jeu-f1/actions/runs/52325477246) est encore en cours ; ne pas la déclarer verte avant sa conclusion.
- Cette preuve valide le code et ses tests unitaires mockés, pas encore l'extraction réseau des 18 sessions. Les 36 champs météo restent comptés non résolus jusqu'à extraction, vérification des données et intégration à V264/V118. Les 18 champs pit lane restent non résolus.


## V290-B — extraction réseau réelle des 18 courses — 28 décembre 2026

- Vérification GitHub : la régression globale V86 [run 52325477246](https://github.com/arnorafter/jeu-f1/actions/runs/52325477246) est terminée avec conclusion **success**. La CI V290 précédente [run 52325477397](https://github.com/arnorafter/jeu-f1/actions/runs/52325477397) a également validé 5 tests unitaires.
- Nouveau script V290/collect_real_race_weather_v290.py : tente individuellement les 18 sessions de course FastF1, conserve chaque succès et chaque erreur, et produit un rapport JSON horodaté. Aucun chiffre n'est inventé et une session indisponible n'est pas silencieusement omise.
- Workflow V290 étendu : après les tests, exécute la collecte réseau réelle et téléverse le rapport comme artefact GitHub Actions, même si une session échoue. Cela permet d'identifier précisément les sessions et champs manquants.
- Commits de cette étape : script 9dc9686900eb8a6b47450270151d10ae6ff0e300 ; workflow b0be92d6bb50188e6e63805441d878497d0d658a.
- Résultat de collecte en attente de l'exécution CI déclenchée par ces commits. Le compteur V264 demeure à 54 : aucune des 36 valeurs météo n'est comptée résolue avant lecture du rapport, vérification des 18 courses et intégration V264/V118. Les 18 durées pit lane restent distinctes.
- Aucune règle sportive/physique modifiée ; 18 GP conservés, Q1/Q2 uniquement, aucun Q3. PR #173 reste en brouillon. Aucun merge, rebase, déploiement, activation de facturation ou dépense.


## V291 — définition stricte de la perte pit lane — 28 décembre 2026

- Lecture du contrat V91 : chaque arrêt ajoute pit_lane_loss_s + tyre_change_s. Le champ manquant est donc une perte distincte du temps de changement de pneus.
- Vérification des sources : OpenF1 distingue lane_duration (temps passé dans la voie) et stop_duration (immobilisation, disponible seulement à partir du GP des États-Unis 2024). FastF1 expose PitInTime/PitOutTime mais indique que ces horodatages sont reconstruits et ne garantissent pas la précision à la milliseconde. Les rapports FIA et Paddockwise donnent des durées de passage/arrêt ou des cumuls, pas directement une perte nette équivalente à celle ajoutée par V91.
- Création V291/README_V291.md, commit 23620dfc3f67aa6207eb99a0b0327eaf4a48da4e : contrat, provenance, distinction des mesures et règle de non-confusion documentés. Les valeurs brutes ne seront pas copiées directement dans pit_lane_loss_s ; cela risquerait de compter deux fois le service pneus.
- Le workflow d'extraction météo réel [run 52325994524](https://github.com/arnorafter/jeu-f1/actions/runs/52325994524) est encore en cours au relevé : tests V290 verts, extraction des sessions en cours, artefact pas encore disponible.
- Les 18 pit_lane_loss_s restent bloquantes ; les 36 températures météo ne sont pas déclarées résolues avant l'artefact complet et l'intégration. Aucune valeur inventée, aucune règle sportive ou physique modifiée.


## V290-C — résultat réel 0/18 et garde-fou CI — 28 décembre 2026

- Inspection de l'artefact GitHub #18062787195 du run 52325994524 : rapport JSON complet, mais **0 succès / 18 échecs**. Chaque GP échoue avec FastF1 `DataNotLoadedError` après le chargement de session. Les 18 GP sont présents dans le rapport ; aucune valeur n'a été créée.
- Vérification publique : l'issue FastF1 #978 décrit des HTTP 401 du flux livetiming et un miroir incomplet depuis octobre 2026. OpenF1 donne l'accès météo historique gratuit depuis 2023 seulement ; il ne couvre donc pas les références 2019 et 2020 des deux circuits allemands.
- Modification concrète : V290/collect_real_race_weather_v290.py sort maintenant en erreur si une seule des 18 sessions manque, tout en laissant téléverser le rapport grâce au step always. Commit 0299ad580234a2c67a17cf45065ebe84ff6a3e8f.
- V86 sur le commit précédent [run 52325967543](https://github.com/arnorafter/jeu-f1/actions/runs/52325967543) : **success**. Nouveau run du garde-fou à contrôler après le commit.
- V264 demeure à 54 : 36 valeurs météo non intégrées + 18 pertes pit lane. Ne pas remplacer les températures de piste par une température de sol ou des normales météo : ce ne serait pas la même mesure. Aucun changement de règle, aucune Q3, aucun merge/rebase/déploiement ni dépense.

## V290-C — diagnostic de l'échec réel et correction du client FastF1 — 28 décembre 2026

- Lecture de l'artefact du run [52332227472](https://github.com/arnorafter/jeu-f1/actions/runs/52332227472) : 0/18 GP chargés, tous en DataNotLoadedError. Lecture des logs complets : FastF1 3.10.0 échoue à charger tous les endpoints F1 et affiche « Failed to authenticate with Formula 1 account » puis « Failed to load weather data ». Ce n'était pas un problème de mapping des 18 GP ni du calcul des médianes ; le client FastF1 3.10.0 dépendait d'un flux d'authentification F1 sans identifiants disponibles dans le runner.
- Correction appliquée : épinglage de FastF1 3.8.3 (client antérieur au changement d'authentification observé) avec pandas <3 dans le workflow, et chargement météo uniquement (laps=False, telemetry=False, messages=False) pour éviter les endpoints non nécessaires.
- Commits correctifs : workflow d7092b808b4062be4063428dd357cbc2ca1f5cbc ; adaptateur d6fa648fe298dc1fc7f34da55877c86d8b5279de.
- Nouveaux runs à vérifier : [V290 52333095558](https://github.com/arnorafter/jeu-f1/actions/runs/52333095558) et [V86 52333095454](https://github.com/arnorafter/jeu-f1/actions/runs/52333095454), en attente au moment de cette note.
- Aucun chiffre météo n'est validé tant que le rapport n'affiche pas des observations de course réelles. V264 reste à 54. Règles sportives inchangées ; aucune dépense ni fusion.


## V292 — météo procédurale déterministe des 18 GP — 28 décembre 2026

- Décision validée par l'utilisateur : la météo nécessaire au gameplay peut être générée par le jeu ; les archives météo historiques ne doivent pas bloquer le moteur.
- Livraison additive V292 : 18 profils climatiques de gameplay, Hockenheim et Nürburgring distincts ; température air/piste, humidité, vent, humidité de piste 0–100 et évolution par tour.
- Génération déterministe à graine stable, scénario sec/pluie, fenêtre de pluie et décroissance progressive de l'humidité de piste. Sortie explicitement marquée comme générée, jamais comme observation historique.
- V290 et V291 conservées sans écrasement ; aucune règle sportive, coefficient, fenêtre pneumatique V255, ni donnée historique modifiée.
- Tests ajoutés : couverture exacte des 18 GP, reproductibilité, variation par graine, scénarios sec/pluie, bornes physiques et validation des entrées. Workflow CI V292 dédié créé ; résultat CI à contrôler après déclenchement.
- Commits V292 : moteur c5f1521805d778613536d40334a0f611b0b0b8cc ; tests 413040e41c66af7f4091f849b21b7e45d391d6b1 ; documentation f6ab8f8e5b5f5fcff8f162efc89b47cf9ebe7792 ; workflow 297ca3b5dee6d398b1d83b0ffd56e7fa1093b56c.
- Branche additive : feature/v292-procedural-weather, créée depuis le HEAD vérifié 62feac34ba6ed027dbb413bf29ed9fa424154de9 de feature/v290-historical-race-weather. PR V290 #173 reste distincte ; aucun merge/rebase/déploiement, aucune dépense.
- Limite de cette livraison : météo générée disponible par API Python, mais pas encore raccordée au générateur de plans V117/V119 ni aux pneus en course. Aucun effet chronométrique ou usure de gomme revendiqué.


## V292 — résultat de régression CI — 28 décembre 2026

- Workflow GitHub Actions V292 [run 52333844119](https://github.com/arnorafter/jeu-f1/actions/runs/52333844119) terminé **success**.
- Log pytest confirmé : **7 tests réussis en 0,06 s** ; couverture exacte des 18 profils, déterminisme, différenciation des graines, scénario sec, scénario pluvieux, bornes de sortie et validation des entrées.
- Le test est exécuté sur Python 3.12 avec les modules historiques requis restaurés depuis l'archive déjà versionnée. Aucune dépendance réseau ou météo externe dans le générateur.
- PR #174 reste en brouillon et non fusionnée. Le run déclenché par l'événement pull_request est séparé et son état doit être suivi ; aucun résultat n'est anticipé.


## V293 — raccord météo procédurale aux plans de saison — 28 décembre 2026, 17h39 Europe/Paris

- Branche additive : feature/v293-season-weather-binding, basée sur feature/v292-procedural-weather. HEAD validé après CI : 13df803025731f2644aa8a9e5020da1195e89950. PR brouillon #175 vers feature/v292-procedural-weather : https://github.com/arnorafter/jeu-f1/pull/175. PR #174 V292 reste distincte ; aucune fusion.
- Nouveau module V293/season_weather_binding_v293.py : build_season_plans_v293(payload) appelle le constructeur V117 réel après avoir complété les températures manquantes à l'aide de V292.
- Les températures explicitement fournies restent inchangées. Les graines explicitement fournies restent prioritaires ; les graines manquantes utilisent le générateur validé V273 et season_name. Le payload utilisateur n'est jamais muté.
- Pour chaque GP où au moins une température manque, V293 produit une timeline sèche V292 déterministe et ne remplit que le ou les champs manquants à partir du premier tour. Le rapport retourné conserve la timeline complète, la provenance, la graine et les champs remplis. Hockenheim et Nürburgring gardent leurs profils propres.
- Tests V293 : 7 tests couvrant construction des 18 plans, météo manquante, conservation exacte des entrées explicites, remplissage partiel, reproductibilité V273/V292, non-mutation du payload et rejet d'un calendrier désaligné.
- CI finale GitHub Actions : push [run 52338845121](https://github.com/arnorafter/jeu-f1/actions/runs/52338845121) et pull_request [run 52338854696](https://github.com/arnorafter/jeu-f1/actions/runs/52338854696), tous deux success sur HEAD 13df803025731f2644aa8a9e5020da1195e89950. Log pytest : **7 passed in 0.34s**.
- Les premiers runs CI ont révélé des chemins d'import incomplets ; le workflow V293 a été corrigé pour reprendre le PYTHONPATH déjà validé par la régression V86. Les runs ultérieurs sur b870062 et 13df803 sont verts. Les anciens échecs restent dans l'historique Actions et ne sont pas effacés.
- Limite physique vérifiée dans V91 : intensité de pluie non nulle explicitement rejetée. V293 est donc volontairement sec et ne transmet au moteur que la température de référence statique du premier tour. La timeline est conservée pour le futur raccordement, mais aucun effet tour par tour sur chronos, usure ou stratégie pneus n'est revendiqué. Fenêtres V255 inchangées (sec 0–20, intermédiaire 30–60, pluie 70–100).
- Aucun fichier V91/V117/V119 historique modifié ; aucune règle sportive, aucun coefficient, aucune donnée de référence historique ou paramètre de qualification modifié. Aucun Q3 introduit. Aucun paiement, activation de facturation, fusion ou déploiement.


### V293-A — robustesse des champs météo absents — 28 décembre 2026, 17h40 Europe/Paris

- Correctif V293 : une température absente ou explicitement à null est maintenant traitée comme manquante. Les valeurs numériques explicites restent prioritaires et inchangées.
- Test de régression supplémentaire : les deux températures à null sont automatiquement générées et consignées dans filled_fields.
- CI sur le HEAD de code/test 1622b11f0b7030eb3980dd75446cbb9af4f667ba : push [run 52339060583](https://github.com/arnorafter/jeu-f1/actions/runs/52339060583) et pull_request [run 52339072939](https://github.com/arnorafter/jeu-f1/actions/runs/52339072939), tous deux success. **8 tests réussis en 0,56 s**.
- Aucune extension du périmètre physique : météo générée sèche uniquement, V91 statique, pluie non raccordée aux chronos/usure. PR #175 reste en brouillon et non fusionnée.


### V293-B — lancement de saison raccordé à V119 — 28 décembre 2026, 17h42 Europe/Paris

- Ajout de launch_season_v293(payload, destination, ...) : le payload météo complété passe au véritable lanceur V119, qui conserve l'exécution des 18 GP, l'IA rivale, le calcul du carburant, les stratégies pneus et l'export. Le rapport météo V293 est ensuite ajouté au tableau de saison produit.
- Test de bout en bout ajouté : lance une saison synthétique complète de 18 GP sans températures explicites, vérifie le statut completed, les 18 résultats et la persistance du rapport météo procédurale dans l'export.
- Régression finale GitHub Actions : push [run 52339348208](https://github.com/arnorafter/jeu-f1/actions/runs/52339348208) et pull_request [run 52339388315](https://github.com/arnorafter/jeu-f1/actions/runs/52339388315), success. **9 tests réussis** (0,94 s et 0,63 s respectivement).
- V293 est maintenant raccordé au parcours de lancement de saison V119 pour les entrées météo sèches manquantes. La pluie reste désactivée tant que V91 rejette l'intensité non nulle ; aucune incidence chronométrique, usure ou décision de pneus liée à la pluie n'est annoncée.


## V294 — activation contrôlée de la pluie dans le moteur de course — 28 décembre 2026, 17h56 Europe/Paris

- Diagnostic V40 effectué via le runtime historique réellement restauré depuis F1_Race_Physics_V57_research_package.zip et inspecté dans GitHub Actions. V40 implémente déjà les effets pluie sur les slicks : wet_slick_loss_s = slick_wet_grip_penalty_s_at_full_rain × rain_intensity ; usure slick multipliée par (1 - 0.20 × rain_intensity) ; cible thermique diminuée de 8°C × rain_intensity ; consommation carburant diminuée de 4 % × rain_intensity.
- Création additive V294/rain_enabled_race_v294.py : nouvel adaptateur RainEnabledRaceConfigV294. Il valide explicitement rain_by_lap (tours et intensités 0..1), puis exécute toutes les validations V91 restantes via une configuration sèche miroir avant d'appeler sans modification simulate_integrated_race_v91. V91 reste fail-closed sur ses appels directs.
- V294 transmet réellement l'intensité tour par tour au pilote et au moteur V40 pour les 18 voitures. La simulation conserve les slicks Soft/Medium/Hard ; aucun pneu intermédiaire/pluie n'a été inventé.
- Pont météo V292 ajouté : rain_schedule_from_timeline_v294 lit les tours RAIN/NONE et exige une intensité de scénario explicite. simulate_procedural_weather_race_v294 transmet un scénario V292 à la simulation complète. Aucun mapping arbitraire wetness → rain_intensity n'est fait.
- Coefficients sportifs V40 réutilisés tels quels, sans modification : 1,20 s de perte d'adhérence slick à pluie 1.0, usure slick réduite de 20 % à pluie 1.0, refroidissement de 8°C par unité de pluie, carburant réduit de 4 % par unité de pluie.
- Fenêtres V255 inchangées (sec 0–20, intermédiaire 30–60, pluie 70–100). V255 demeure une grille d'analyse humide ; pas de décision pneus intermédiaires/pluie finale, car V40 n'implémente pas ces composés.
- Tests V294 : physique isolée comparant sec/pluie et contrôlant les coefficients, simulation de 18 voitures sur 4 tours avec pluie, injection V292→V294→V40, reproductibilité, validation de plages, maintien du blocage direct V91 et rejet de pluie en tour de formation.
- GitHub Actions push run [52341915525](https://github.com/arnorafter/jeu-f1/actions/runs/52341915525) success : **9 tests réussis, 6 sous-cas validés**. Les premiers runs ont détecté une mauvaise appellation de champ du résultat V40 ; corrigée à partir du vrai objet runtime, et le run final est vert.
- Limite restante : pneus intermédiaires/pluie, sélection automatique et stratégie de changement de composé non intégrés ; V292 ne calibre pas encore l'intensité de précipitation, qui reste un paramètre explicite du scénario. Aucun coefficient nouveau, aucune règle sportive modifiée, aucune fusion ni dépense.


### V294-A — pont météo V292 vers physique de course — 28 décembre 2026, 17h57 Europe/Paris

- Extension testée : rain_schedule_from_timeline_v294 transforme uniquement les tours RAIN/NONE de la timeline V292 en entrées rain_by_lap, avec une intensité de scénario explicitement fournie. Le niveau d'humidité de piste n'est jamais utilisé comme intensité de pluie.
- simulate_procedural_weather_race_v294 connecte maintenant la météo V292 à la simulation physique complète V91/V40 des 18 voitures.
- CI push finale [run 52341915525](https://github.com/arnorafter/jeu-f1/actions/runs/52341915525) : success, 9 tests et 6 sous-cas.
- CI pull_request V294 [run 52342074655](https://github.com/arnorafter/jeu-f1/actions/runs/52342074655) : success. CI de non-régression V293 [run 52342074539](https://github.com/arnorafter/jeu-f1/actions/runs/52342074539) : success, 9 tests réussis en 0,71 s.
- PR #176 brouillon, non fusionnée. PR #175 V293 non fusionnée. Les fichiers V40/V91/V255 et leurs coefficients/règles n'ont pas été modifiés.


## V295 — pluie procédurale sur les 18 Grands Prix — 28 décembre 2026, 18h1x Europe/Paris

- Création additive de V295/season_rain_integration_v295.py : orchestration des 18 plans officiels V103, météo déterministe V292 par GP, pluie tour par tour via l'adaptateur V294, classification inchangée V95 et cumul championnat V96.
- Les seeds, plans de course, arrêts, composés slicks, températures statiques fournies, pilotes, équipes et plans Safety Car sont conservés. Les profils Hockenheim et Nürburgring sont générés séparément par V292.
- Pour chaque GP pluvieux, l'intensité doit être fournie explicitement dans rain_intensity_by_gp. Aucun calcul arbitraire depuis track_wetness n'est ajouté. Un scénario sec n'exige aucune intensité.
- Ajout de cinq tests couvrant championnat 18 GP sous pluie forcée, traces physiques par tour humide, reproductibilité, rejet des intensités manquantes/superflues et verrouillage du calendrier.
- Limite : V295 produit le résultat structuré du championnat et le rapport météo, mais ne remplace pas encore le dashboard/export du runner V110 appelé par le parcours UI V119. Les températures tour par tour V292 sont consignées mais non injectées dans V40 ; seule la pluie tour par tour est active.
- Validation GitHub Actions : déclenchée sur la branche V295 ; résultats à consigner après consultation des jobs. PR à créer en brouillon après validation. Aucun changement de règle sportive, aucun Q3, aucune fusion, dépense ou activation de facturation.


### V295-A — correction runtime et validation finale — 28 décembre 2026, 18h12 Europe/Paris

- La première CI V295 a révélé une erreur d'import de type Safety Car. Le type a été importé depuis son module de définition V102, puis la suite a été relancée sur le commit final 41e846300f1dc53e1db5f02d9288f5cdcbe1b76e.
- GitHub Actions push V295 [run 52344450448](https://github.com/arnorafter/jeu-f1/actions/runs/52344450448) : success, **5 tests réussis en 1,14 s**.
- GitHub Actions pull_request V295 [run 52344463311](https://github.com/arnorafter/jeu-f1/actions/runs/52344463311) : success. Non-régression V294 [run 52344463315](https://github.com/arnorafter/jeu-f1/actions/runs/52344463315) : success.
- Le test de saison exécute bien les 18 GP avec pluie forcée, vérifie les tours pluvieux dans les 18 journaux physiques, les 18 classifications, le championnat de 18 pilotes et 6 équipes, puis la reproductibilité.
- PR #177 ouverte en brouillon, non fusionnée : https://github.com/arnorafter/jeu-f1/pull/177. PR #176 reste distincte et non fusionnée. Aucune fusion n'a été effectuée.
- Correction de suivi : l'entrée V295 initiale comportait un horaire provisoire « 18h1x » et indiquait que la PR restait à créer ; le présent addendum établit l'heure de clôture et l'état réels.


## V296 — publication du championnat pluvieux dans le dashboard V104 — 28 décembre 2026, 18h16 Europe/Paris

- Ajout de V296/rain_season_dashboard_v296.py : projection du résultat V295 vers le schéma JSON historique V104, sans modifier les champs existants de classement, de championnat ou de Safety Car.
- Le dashboard ajoute weather_by_gp et weather_integration : provenance V292/V294/V295, seeds, timelines, pluie par tour et caractère déterministe.
- Publication atomique dans un nouveau fichier JSON ; un tableau de saison existant n'est jamais écrasé.
- Le test de bout en bout contrôle 18 GP, 18 classements de 18 voitures, championnat de 18 pilotes et 6 équipes, métadonnées météo et refus d'écrasement.
- Correction V296 : le test ne suppose plus un ordre de clés dans un objet JSON ; l'ordre officiel du calendrier reste contrôlé dans grand_prix_order. Le sérialiseur conserve aussi les clés d'insertion.
- CI sur le HEAD 0d8fb7073963df6aeb53624a5a0da297de84e318 : pull_request V295/V296 [run 52345195890](https://github.com/arnorafter/jeu-f1/actions/runs/52345195890), success, **6 tests réussis en 1,42 s** ; non-régression V294 [run 52345195844](https://github.com/arnorafter/jeu-f1/actions/runs/52345195844), success.
- PR #177 reste en brouillon, non fusionnée. V296 fournit un dashboard compatible V104 mais ne détourne pas automatiquement le parcours UI V119 : ce dernier raccord reste à réaliser. Aucun Q3, aucune règle sportive ou coefficient modifié, aucune fusion, dépense ou activation de facturation.


## Complément de validation — V298 / 28 décembre 2026

Régression générale V86 terminée : **570 tests réussis, 1 ignoré et 17 sous-tests réussis en 68,35 s** ([run 52351245433](https://github.com/arnorafter/jeu-f1/actions/runs/52351245433)). La suite ciblée V295/V296/V297/V298 + V261/V290/V111 est verte : **80 tests et 10 sous-tests réussis en 39,88 s** ([run 52351245350](https://github.com/arnorafter/jeu-f1/actions/runs/52351245350)). V294, V284, V235 et V236 sont également verts. La collecte historique externe V290 reste en échec sur les appels réseau de sessions historiques ; elle n'est pas utilisée par le moteur de jeu, qui génère sa météo via V292. Le cumul de référence reste 76 % (+0 pt) : le raccord live météo est livré, mais la tâche 54 et les blocages readiness ne sont pas clos. Détail : SUIVI/ADDENDA_HORAIRE_V298.md.


## Relevé horaire — 28 décembre 2026 — V299 pont physique pluie live

**Cumul conservé : 76 % · delta global : +0 pt.** V299 démontre que V101 peut utiliser la configuration gardée V294 sans modifier sa boucle : validation polymorphique V294, lecture de rain_by_lap par V101 et transmission de l'intensité explicite à V40 à chaque tour. Le pont est testé sur 18 voitures et garde les callbacks de contrôle/commandes par tour.

- Module : V299/live_rain_bridge_v299.py ; tests : V299/test_live_rain_bridge_v299.py.
- CI ciblée [run 52352085184](https://github.com/arnorafter/jeu-f1/actions/runs/52352085184) : **84 tests et 10 sous-tests réussis en 39,60 s**.
- Régression générale V86 incluant désormais V299 : [run 52352351593](https://github.com/arnorafter/jeu-f1/actions/runs/52352351593), en attente au moment du relevé.
- Aucune conversion track_wetness → rain_intensity ni intensité par défaut. V261 n'active pas automatiquement la pluie tant qu'une politique d'intensité n'est pas approuvée. Slicks uniquement, paramètres V40 inchangés.
- PR #177 reste en brouillon, non fusionnée. Aucun déploiement ou dépense.
- Détail : SUIVI/ADDENDA_HORAIRE_V299.md.


## Complément horaire — V299 et régression V86 — 28 décembre 2026, 19h23 Europe/Paris

- V299 — pont entre la météo V292/V294 et la boucle physique V101 — est maintenant validé à deux niveaux : CI ciblée [run 52352085184](https://github.com/arnorafter/jeu-f1/actions/runs/52352085184), **84 tests + 10 sous-tests**, puis régression générale V86 [run 52352351593](https://github.com/arnorafter/jeu-f1/actions/runs/52352351593), **574 tests réussis, 1 ignoré et 17 sous-tests réussis en 69,24 s**.
- Commit testé par la régression complète : `05a7eba8d61813a8d6af6b4882beb3efa03fe139`. Le job intégré et ses étapes de récupération/audit GPS sont tous en succès.
- Audit GPS V198 : 48 événements candidats, 35 comparaisons positionnelles (23 accords, 12 désaccords), 12 sans centerline V141, 5 sans tour correspondant ; **aucun dépassement confirmé**. Ces événements restent non confirmés et ne sont pas utilisés pour fabriquer des dépassements.
- Avancement global maintenu à **76 %**, delta **+0 pt** : V299 et sa régression sont validés, mais la calibration d'intensité pluie et les blocages de readiness de lancement ne sont pas clôturés. Pas de pourcentage de bloc inventé.
- Prochaine action technique : préparer un banc de sensibilité reproductible sur des intensités explicitement fournies, isolé des paramètres de production, puis documenter les effets mesurés sans choisir ni figer une calibration à la place de l'utilisateur. Ne pas convertir `track_wetness` en `rain_intensity` sans validation.
- Aucun coefficient ou règle sportive gelée modifié, aucun Q3, aucun merge/rebase/déploiement, aucun paiement ni facturation.


## Relevé horaire — V300 banc de sensibilité pluie — 28 décembre 2026, 19h23 Europe/Paris

- Création additive V300 : banc reproductible qui compare plusieurs intensités V40 explicitement données par l'appelant sur une même timeline V292 et la boucle live V101/V299.
- Le rapport ventile les mesures physiques et de course entre tours pluvieux et secs : delta d'usure, consommation carburant, delta physique pneus, temps au tour, gomme restante, carburant restant, temps final et couverture.
- Statut strict : `EXPLORATORY_NOT_APPROVED`. Les valeurs 0,25 / 0,50 / 0,75 ne sont que les scénarios du test automatisé ; aucune n'est approuvée, proposée comme défaut ou injectée en production.
- Garde-fous : 18 voitures obligatoires, timeline contiguë, intensités finies/uniques/dans [0,1], aucune conversion humidité de piste → intensité, aucune modification V40/V41/V261.
- CI ciblée [run 52357674686](https://github.com/arnorafter/jeu-f1/actions/runs/52357674686) : en cours au moment du relevé. Régression générale V86 [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730) : en attente. Résultats à confirmer.
- Avancement global conservé à **76 %**, delta **+0 pt** jusqu'à validation des tests et fermeture des blocages de lancement. Aucun Q3, aucun merge/rebase/déploiement, aucune dépense ni facturation.


### Complément de validation V300 — 28 décembre 2026

- CI ciblée [run 52357674686](https://github.com/arnorafter/jeu-f1/actions/runs/52357674686) : **87 tests réussis et 15 sous-tests réussis**.
- Les trois scénarios explicites sont bien évalués sur la grille de 18 pilotes et les quatre tours ; les mesures de journal physique et de classement sont complètes. Les tests de rejet des entrées invalides passent.
- Régression générale V86 [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730) encore en cours ; son résultat reste à confirmer.


### Complément V300 — régression générale V86 — 28 décembre 2026

- Régression générale [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730) : **577 tests réussis, 1 ignoré et 22 sous-tests réussis**. V300 est désormais couvert dans la suite générale, avec V299/V298 et le socle historique.
- CI ciblée [run 52357674686](https://github.com/arnorafter/jeu-f1/actions/runs/52357674686) : **87 tests + 15 sous-tests réussis**.
- Le runner de rapport JSON et son upload d'artefact sont ajoutés au workflow ciblé ; nouvelle exécution [run 52358099278](https://github.com/arnorafter/jeu-f1/actions/runs/52358099278) en cours pour vérifier ce livrable reproductible.
- Avancement global maintenu à **76 % (+0 pt)** ; le banc d'expérience n'approuve aucune calibration de pluie et ne l'active pas en production.


### Correctif runner V300 — 28 décembre 2026

- Le premier runner JSON a échoué avant simulation sur une dépendance d'import manquante : le module de snapshot V215 n'était pas exposé dans son PYTHONPATH. Aucun défaut V299/V300 ou physique n'a été constaté dans cet échec.
- Correction minimale : V215 ajouté au PYTHONPATH du runner ; nouveau run ciblé [52358298487](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487) en attente.
- La régression générale V86 [run 52358099375](https://github.com/arnorafter/jeu-f1/actions/runs/52358099375) est toujours en cours. Ne pas anticiper son résultat.


### Deuxième validation V86 et précision de périmètre V300 — 28 décembre 2026

- Régression générale V86 [run 52358099375](https://github.com/arnorafter/jeu-f1/actions/runs/52358099375) : **577 tests réussis, 1 ignoré et 22 sous-tests réussis**.
- Précision de périmètre ajoutée au rapport V300 : seuls les marqueurs RAIN/NONE de V292 sont utilisés pour les tours concernés. Températures et vent de la timeline ne sont pas appliqués au moteur physique ; les températures statiques de la configuration V91 restent en vigueur et sont inscrites dans le rapport.
- Tests mis à jour et nouveau run V300/V86 [52358474578](https://github.com/arnorafter/jeu-f1/actions/runs/52358474578) / [52358474727](https://github.com/arnorafter/jeu-f1/actions/runs/52358474727) en attente.


### Résultats numériques exploratoires V300 — 28 décembre 2026

- Le runner [run 52358298487](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487) a généré l'artefact JSON [v300-rain-sensitivity-report](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487/artifacts/18077660320).
- Protocole : 18 voitures, 4 tours, un seul tour pluvieux (tour 2), températures/vent de base fixes, 18 arrêts identiques au tour 2.
- Intensité 0,25 : temps moyen 92,2732 s/tour ; temps final moyen 390,9471 s ; delta physique pneus moyen du tour humide 1,3361 s.
- Intensité 0,50 : 92,3524 s/tour ; 391,2642 s ; delta pneus 1,6531 s.
- Intensité 0,75 : 92,4317 s/tour ; 391,5812 s ; delta pneus 1,9701 s.
- Sur ce seul tour humide, usure et consommation diminuent légèrement lorsque l'entrée augmente, conformément aux effets existants de V40. Cela ne constitue pas une calibration : scénario court, une seule manche pluvieuse, température/vent fixes. Aucun mapping ou paramètre de production approuvé.


## Relevé horaire — V301 comparaison appariée de pluie — 28 décembre 2026

- Ajout de V301 : comparaison de scénarios de pluie avec contrôle explicite d'intensité 0.0. Les deltas des indicateurs V300 sont ventilés par tours RAIN, tours NONE et course entière.
- Le contrôle 0.0 conserve les marqueurs météo V292 RAIN/NONE : **ce n'est pas une course sèche**. Il sert uniquement de référence de comparaison pour isoler l'effet des intensités physiques V40 fournies explicitement.
- Aucun contrôle n'est injecté automatiquement ; le module refuse une liste qui n'inclut pas explicitement 0.0.
- Statut toujours `EXPLORATORY_NOT_APPROVED` ; aucun mapping track_wetness → rain_intensity, aucun composé humide, aucun changement V40/V41 ou activation V261.
- Runner JSON et artefact CI ajoutés. CI ciblée [run 52363537862](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862) et régression générale [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649) en attente.
- Avancement global maintenu à **76 % (+0 pt)** jusqu'à validation des tests et fermeture d'une tâche de readiness. Aucun Q3, aucun merge/rebase/déploiement, aucune dépense ni facturation.


### Validation V301 et artefacts de comparaison — 28 décembre 2026

- CI ciblée [run 52363537862](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862) : **89 tests réussis, 15 sous-tests réussis**.
- Rapport V300 : [artefact JSON](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862/artifacts/18078458196).
- Rapport V301 : [artefact JSON apparié](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862/artifacts/18078691861), avec contrôle explicite 0.0 et deltas pour 0.25 / 0.50 / 0.75. Ce contrôle conserve les marqueurs RAIN/NONE : ce n'est pas une course sèche.
- Régression générale V86 [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649) toujours en cours ; ne pas la déclarer verte avant la fin.


### Régression générale V86 V301 — 28 décembre 2026

- Régression générale [run 52363540649](https://github.com/arnorafter/jeu-f1/actions/runs/52363540649) : **579 tests réussis, 1 ignoré et 22 sous-tests réussis** en 65,27 s.
- Cette suite couvre désormais les tests V299, V300 et V301 en plus du moteur intégré, Safety Car, météo, V261 et des dépendances historiques.
- CI ciblée [run 52363537862](https://github.com/arnorafter/jeu-f1/actions/runs/52363537862) : 89 tests + 15 sous-tests réussis ; rapports V300 et V301 téléversés comme artefacts.
- Avancement global maintenu à **76 % (+0 pt)** ; aucun bloc majeur de readiness n'est clôturé par ce banc d'expérience.


## Réconciliation des branches V295/V301 — 30 décembre 2026

- Synchronisation de `feature/v301-v119-rain-launch` avec la tête V295 `3ad8a08a` via un commit de fusion à deux parents `4a160145`. GitHub confirme maintenant PR #182 `mergeable=true`, `mergeable_state=unstable` (CI en cours).
- Collision de version détectée et corrigée : V301 existait déjà sur la branche V295 pour la comparaison appariée de pluie. Cette version est conservée intégralement dans `V301/`. Le raccord de lancement pluvieux issu de l'ancienne branche V301 est renuméroté V321 dans `V321/`.
- V111 appelle désormais `V321.launch_rain_season_v321` ; tests HTTP et documentation mis à jour. V302 conserve le readiness overlay et mentionne V321.
- Workflow fusionné : exécute toujours le rapport et les tests V301 appariés, et ajoute les tests V302 et V321. La collecte météo historique reste facultative.
- Contrôles déclenchés sur le nouveau HEAD `4a160145` : V86, V235, V236, V284, V290 et V295/V296 ; résultats encore en cours au moment de ce relevé.
- Aucun merge de PR, déploiement, paiement ou dépense. Q1/Q2 uniquement ; aucune Q3. Aucune règle sportive, donnée gelée ou calibration modifiée.


## V321 — lancement pluvieux depuis les entrées de nouvelle partie V119 — 28 décembre 2026, 19h38 Europe/Paris

- Vérification du dépôt et des branches de continuité : V297 était déjà affectée au dashboard météo et V300 aux scénarios de sensibilité de pluie. Le nouveau raccord de lancement est donc numéroté V321 ; les versions existantes V297/V300 et leurs rapports restent intacts.
- Ajout de V321/rain_season_launch_v321.py : prépare les 18 plans avec prepare_season_plans_v119, puis exécute V295 et publie le dashboard V104 via V296.
- Contrôle météo : rain_intensity doit être explicitement fourni entre 0 et 1 ; il s'applique uniquement aux GP dont la timeline V292 déterministe comporte de la pluie. Aucun mapping depuis track_wetness.
- V111 expose POST /api/new-game/run-rain-season, mais seulement après le readiness gate V118. Le payload doit être un objet JSON. Le lancement standard reste inchangé.
- V295 accepte maintenant le plan_adjuster V103/V289 et reproduit ses limites : seuls starting slicks et pit plans peuvent changer ; l'ajusteur ne reçoit que les classements des GP précédemment terminés. Les paramètres et températures statiques ne sont pas altérés.
- Tests ajoutés : 4 tests V321 (pluie forcée sur 18 GP, sec forcé, intensité invalide, anti-écrasement), 3 tests HTTP V111 (payload invalide, HTTP 423 avec verrou fermé, délégation V321 après ouverture simulée) et un test V295 pour la chronologie de l'ajusteur.
- Limite de production confirmée dans V118 : base_pace et incident_policy restent manquants ; settings, tyre_strategy et weather_safety_car restent partiels. Le serveur doit donc refuser le lancement réel par HTTP 423. Aucune fixture synthétique n'est assimilée à une configuration de production ; aucun bouton de lancement n'est ajouté à l'écran.
- Les validations CI finales du HEAD seront consignées après consultation des jobs. Aucune fusion, règle sportive, coefficient, Q3, donnée météo historique ou dépense.


### Validation finale V321 — 28 décembre 2026, 19h41 Europe/Paris

- GitHub Actions push V295/V296/V321 [run 52359971403](https://github.com/arnorafter/jeu-f1/actions/runs/52359971403) : **success, 95 tests réussis et 20 sous-tests réussis en 43,04 s**. Le rapport de sensibilité V300 a aussi été généré et téléversé dans le même workflow.
- GitHub Actions pull_request V295/V296/V321 [run 52360017208](https://github.com/arnorafter/jeu-f1/actions/runs/52360017208) : **success, 95 tests réussis et 20 sous-tests réussis en 42,24 s**.
- Régression pluie V294 pull_request [run 52360017141](https://github.com/arnorafter/jeu-f1/actions/runs/52360017141) : success. V284 stratégies pneus et V235/V236 ont également réussi sur ce HEAD.
- PR #182 ouverte en brouillon, non fusionnée et fusionnable selon GitHub : https://github.com/arnorafter/jeu-f1/pull/182. Elle est basée sur le HEAD actuel de la branche V295. PR #181, issue de la première tentative de numérotation V300, a été fermée sans fusion après découverte de la collision de versions.
- Le run de régression générale V86 du même commit était encore en cours au moment de ce relevé ; aucune conclusion n'est anticipée. Le readiness gate V118 reste fermé, donc le nouveau endpoint refuse toujours le lancement réel tant que les catégories manquantes/partielles ne sont pas closes.


### Régression générale V86 clôturée — 28 décembre 2026, 19h42 Europe/Paris

- Sur le même HEAD 7116bd75de37ec3961acdd76e3ad84332ec8e092, GitHub Actions V86 [run 52360292398](https://github.com/arnorafter/jeu-f1/actions/runs/52360292398) : **success, 580 tests réussis, 1 ignoré et 22 sous-tests réussis en 63,55 s**.
- Le contrôle intégré moteur/Safety Car/V92/V93 a réussi ; les téléchargements de contexte V190/V192 et l'audit GPS V198 ont également réussi.
- Les validations V295/V296/V321 (95 tests, 20 sous-tests), V294, V284, V235 et V236 sont toutes vertes sur ce HEAD.
- Aucun blocage CI restant identifié. La seule barrière fonctionnelle au lancement d'une saison réelle est le readiness gate V118 décrit plus haut.


### Confirmation sur le HEAD final V321 — 28 décembre 2026, 19h44 Europe/Paris

- HEAD vérifié : 3aec4a072e5f92f41865ec6f250b4d21ae636116.
- GitHub Actions V86 [run 52360706065](https://github.com/arnorafter/jeu-f1/actions/runs/52360706065) : **success, 580 tests réussis, 1 ignoré et 22 sous-tests réussis en 62,17 s**.
- GitHub Actions V295/V296/V321 [run 52360705901](https://github.com/arnorafter/jeu-f1/actions/runs/52360705901) : **success, 95 tests et 20 sous-tests réussis en 43,04 s**.
- GitHub Actions V294 [run 52360706018](https://github.com/arnorafter/jeu-f1/actions/runs/52360706018) : success. Tous les contrôles du HEAD sont verts ; aucun blocage CI restant.


## V302 — correction du readiness des chronos de base — 28 décembre 2026

- Audit réel : V132 calcule déjà les 18 chronos neutres à partir des ancres V130, et V275 les raccorde à chaque plan V117. L'ancien audit V118 les classait pourtant encore dans le blocage `base_pace`.
- Correctif additif : V302 vérifie la couverture exacte des 18 GP dans l'ordre officiel. V118 classe maintenant `base_pace` comme `available` et isole la conversion des caractéristiques pilote en secondes sous `driver_pace`, toujours `missing`.
- Les chronos neutres restent séparés du gain moteur/châssis V120. Aucun coefficient pilote, chrono ou valeur par défaut n'est inventé ; aucune règle sportive n'est modifiée.
- Tests ajoutés : V302 vérifie les 18 entrées et le maintien du blocage pilote ; V118 vérifie la nouvelle classification et conserve le verrouillage global.
- Limites restantes : `driver_pace` et `incident_policy` manquants ; géométrie, réglages, stratégie pneus et météo/Safety Car encore partiels. Aucun lancement de championnat réel n'est activé.
- Travail de cette exécution : chantier readiness V302, séparation factuelle du chrono circuit et du rythme pilote ; livrables V302 + mise à jour V118/tests/documentation.
- Blocs non travaillés : calibration pilote-vers-secondes, politique d'incidents/Safety Car, complétion réglages/pneus/météo, interface de lancement.
- Validation CI : en attente du run sur le HEAD de la branche V302 ; aucun résultat de test distant n'est anticipé.
- Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### Correctif API V111 et validation V302 — 28 décembre 2026

- Le premier run ciblé a mis en évidence une compatibilité manquante dans V111 : l'API readiness reclassait encore `base_pace` en développement et ne connaissait pas `driver_pace`. Résultat initial : 102 tests réussis, 1 échec, 20 sous-tests.
- Correctif V111 : les 18 chronos neutres passent en statut `available` avec leurs sources V130/V132/V275 ; `driver_pace` est exposé comme composant en développement faute de calibration approuvée. Le message API ne prétend plus que seuls 16 circuits disposent d'un chrono.
- Tests API V111 adaptés au contrat séparé. Le garde-fou reste strict : `ready_for_simulation=false`, pas de lancement réel.
- Validation finale sur le commit `63397b7e3fa77edabcdfea9e651af3860cfec80d` :
  - V295/V296/V321 + V302/V118/V111 : **103 tests réussis, 20 sous-tests réussis** — [run 52364434216](https://github.com/arnorafter/jeu-f1/actions/runs/52364434216).
  - Régression générale V86 : **580 tests réussis, 1 ignoré, 22 sous-tests réussis** — [run 52364434076](https://github.com/arnorafter/jeu-f1/actions/runs/52364434076).
  - V284 stratégies pneus : success — [run 52364434156](https://github.com/arnorafter/jeu-f1/actions/runs/52364434156).
- V302 est livré sur PR #183, brouillon et non fusionnée : https://github.com/arnorafter/jeu-f1/pull/183. V321 reste sur PR #182, non fusionnée. Aucune fusion n'a été effectuée.
- État fonctionnel : readiness encore fermé à cause de `driver_pace`, `incident_policy` et des entrées partielles (géométrie, réglages, stratégie pneus, météo/Safety Car). Aucun coefficient pilote n'a été inventé ; aucune règle sportive, aucun Q3, aucune dépense ni activation de facturation.
- Travail de cette réponse : bloc préparation nouvelle saison — audit des chronos neutres, correction API, tests et CI. Blocs non travaillés : calibration pilote-vers-secondes, incidents/Safety Car, complétion réglages/pneus/météo, interface de lancement.


### V302-A — cohérence du diagnostic chronos / rythme pilote — 28 décembre 2026

- Reprise sur la branche additive `feature/v302-readiness-chrono-audit`, HEAD avant correction `da40d1f317ecf16d0b03232f5ad9ab95596ba9a2`. La branche de référence documentaire `main` n'a pas été modifiée.
- Audit du rapport V118/V302 : V118 distingue déjà les chronos neutres (`base_pace`, 18 circuits) du rythme individuel (`driver_pace`, non calibré), mais l'overlay V302 écrasait à tort `base_pace` en « en développement » et laissait `driver_pace` classé « manquant ». Cela contredisait le README et le message de synthèse.
- Correctif V302 : `base_pace` est désormais `available` avec sources V130/V132/V275 ; `driver_pace` est `in_development` avec profils V51/V116 mais sans conversion secondes approuvée. `incident_policy` reste la seule catégorie `missing`; le verrou de lancement reste fermé.
- Test de régression renforcé : vérifie séparément les statuts des chronos neutres, du rythme pilote, de la politique incidents/Safety Car, et le maintien de `ready_for_simulation=false`.
- README V302 corrigé pour refléter exactement ces statuts.
- Commits : overlay `d164aeced58271297038b74620cb146fd1327fef` ; test `33624087efaf9763a95b6ac5864fa7b1529468e2` ; documentation `5da299c8710072793a62ea07666c7d8e2fd46884`.
- Validation antérieure du parent : run [52364855844](https://github.com/arnorafter/jeu-f1/actions/runs/52364855844), succès, 103 tests et 20 sous-tests ; cette preuve ne couvre pas les trois commits ci-dessus. Nouvelle CI attendue après le commit documentaire.
- Travail de cette exécution : chantier readiness V302, cohérence des catégories et test anti-régression. Blocs non travaillés : calibration pilote-vers-secondes, politique de production incidents/Safety Car, raccord complet réglages/pneus/météo, interface de lancement.
- Progression globale inchangée : aucun point ajouté. Aucun changement de règle sportive, coefficient, calendrier, pneu ou qualification ; Q1/Q2 uniquement, aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ou activation de facturation.


### V303 — verrou de traçabilité des caractéristiques chronométriques pilote — 28 décembre 2026

- Relecture du dossier central de chronométrie 18 pilotes, du contrat V171, du roster V114/V116 et des expériences V150/V152/V153/V154/V283.
- Constat décisif : les 12 attributs généraux du profil V51/V116 ne sont pas les six caractéristiques directes au chrono définies par V171 (FP, FM, VR, VL, AP, AM). Le contrat V171 confirme que ces six notes ne sont ni présentes dans le roster général ni jointes aux 18 pilotes du jeu. Il interdit de les reconstruire depuis les 12 attributs ou depuis les pilotes télémétriques 2024.
- Les expériences V150–V154 et V283 mesurent des réponses de décision ou des effets de simulation exploratoires ; elles ne valident aucune conversion note→secondes. V283 isole partiellement les interactions de trafic mais précise explicitement que son delta n'est pas un coefficient causal.
- Livraison additive V303 : audit qui rapproche les 18 identités V114/V171, distingue les 12 attributs des six notes directes, conserve la couverture de preuve documentaire (13 circuits continus, 3 agrégés, 2 sans télémétrie) et interdit toute conversion en secondes tant que les notes directes ne sont pas sourcées.
- Le diagnostic de préparation V303 classe désormais driver_pace comme manquant, et non simplement en développement. Le lancement reste verrouillé ; incident_policy reste également manquant. Les catégories partielles/en développement ne sont pas promues artificiellement.
- Tests ajoutés : 4 tests V303 couvrant les deux référentiels de caractéristiques, l'identité des 18 pilotes, la couverture télémétrique, l'exclusion de Qualifications et le maintien du verrou.
- CI ciblée V295/V296 mise à jour pour inclure V303 ; CI de régression générale V86 mise à jour pour déclencher et exécuter le test V303.
- Commits V303 : audit `01d741673ac8eceb52340f1d69d29fcd80f4a974`, tests `f6c32eb0cf3f8e9421500c0fa4ceb369c799a65a`, README `98d8faec6637e1bb01af82998347a9320096de93`, CI V295 `ef703776f0d50581ef0355aa19590a51487bda42`, CI V86 `2c28e11d8ed909a78a511089b8178e6a37cda469`.
- Validation distante : en attente du résultat des workflows déclenchés sur le HEAD final ; aucun succès n'est annoncé avant leur clôture.
- Travail de cette exécution : chantier préparation / chronométrie pilote, audit de source et garde-fou de readiness. Blocs non travaillés : récupération des notes FP/FM/AP/VR/VL/AM sources, reproduction télémétrique V178, calibration pilote-vers-secondes, politique de production incidents/Safety Car.
- Aucun score, coefficient V4, chrono, règle sportive, calendrier ou paramètre de course modifié. Qualifications reste hors périmètre ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V303-B — examen du classeur V4 historique — 28 décembre 2026

- Recherche dans la Library : le classeur `Bloc1_socle_chronometrique_pilotes_V4.xlsx` a été retrouvé et lu. Sa feuille Lisez-moi le qualifie explicitement de « travail de calibration, non validé ».
- Le classeur contient 17 profils raccordés ; Damon Hill est explicitement laissé sans notes. Sa formule exploratoire utilise trois attributs généraux (virages rapides, virages lents, pilotage sec) et teste plusieurs coefficients 0,0001 à 0,0030 s/point/tour, sans en valider aucun.
- Conclusion : ce classeur ne fournit pas les six scores directs FP/FM/VR/VL/AP/AM pour les 18 pilotes et ne peut pas être promu en source approuvée. Il est conservé comme référence exploratoire, sans importer ses valeurs ni ses coefficients dans le moteur.
- V303 renforcé : l'audit expose maintenant la provenance V4 et exige son statut non validé ; un test empêche qu'il soit traité comme source des six caractéristiques directes. README complété.
- Commits : code `35af55e04fff87ec5f73f9a2d31602f58d90bfd9`, test `2a3e3717ec95389fd36b617beb10d530db5a924f`, README `b9c97450da34971d21202fad44e5251da7bb6c9f`.
- CI précédente V303/V295 et V86 lancée avant cette dernière précision ; nouvelle CI attendue sur les commits de correction. Aucun résultat n'est anticipé.
- Aucun score, coefficient V4, note pilote ou règle sportive n'est modifié. La qualification reste hors périmètre, Q1/Q2 uniquement dans le jeu, aucune Q3.


### V303-C — contrôle du roster V19 et des classements contextuels — 28 décembre 2026

- Recherche complémentaire Library : le CSV roster actuel et le classeur de référence V19 ont été retrouvés. V19 contient les 18 pilotes du jeu, 12 attributs chacun et un total de 900 points par pilote ; les classements contextuels (rapide/lignes droites, équilibré, technique lent/rapide, pluie, qualification sèche) sont explicitement qualifiés d'exploratoires.
- Ces données confirment l'identité et les profils généraux déjà raccordés dans V114/V116, mais elles ne créent pas les six scores directs FP/FM/VR/VL/AP/AM définis par V171. Les classements contextuels ne sont pas des mesures directes et ne sont pas utilisés comme substituts.
- V303 expose désormais la source exacte du roster général et teste explicitement que les classements contextuels ne sont pas promus en données chronométriques directes.
- Commits : code `1e7201560e18a831ade9f53870cf790565f1207e`, test `2172146c39fafb71d1030ce9d6cbd5f576c480bb`, README `538b5713e078d49928e6cc87b67a5a622aaafc50`.
- Validation CI : run ciblé précédent [52379034116](https://github.com/arnorafter/jeu-f1/actions/runs/52379034116) a passé 107 tests et 20 sous-tests sur la version V303 précédente ; cette extension de traçabilité attend sa propre CI.
- Aucun chiffre, coefficient ou classement contextuel n'est importé dans le calcul chrono. Aucune règle sportive, aucun coefficient gelé et aucune caractéristique Qualifications modifiés.


### V304 — notes pilote récupérées et base V2 sélectionnée — 28 décembre 2026

- Décision utilisateur : poursuivre sur V2 comme base de travail chronométrique ; V1 n'est pas reprise. V2 reste une calibration de travail et n'est pas présentée comme définitivement gelée.
- Récupération des 18 lignes de notes directes FP/FM/VR/VL/AP/AM et R dans l'échange du 21 décembre ; rapprochement exact des 18 identités avec le roster V114/V171. Chaque pilote totalise 525 points, soit 9 450 points pour le roster complet.
- V304 ajoute le jeu de données source et les six coefficients V2 : FP 0,001125 ; FM 0,000954 ; VR 0,000050 ; VL 0,002721 ; AP 0,002414 ; AM 0,001736 seconde/point/événement. Somme : 0,009.
- Note neutre 75 ; delta négatif = gain, delta positif = perte. R (Réflexes) est explicitement exclu du calcul chrono et conservé comme caractéristique distincte.
- V304 fournit un calcul isolé et traçable, avec contributions par trait, validation des identités, totaux et multiplicateur d'événements. Les effets moteur/châssis V120 restent séparés.
- Tests V304 ajoutés aux workflows ciblé V295/V296 et régression V86. Résultats CI déclenchés par cette livraison à vérifier ; aucun statut vert n'est anticipé.
- Étape suivante : exécuter une matrice reproductible 18 pilotes × 18 circuits pour mesurer la distribution V2, les écarts entre pilotes et la cohérence de l'équilibre saisonnier avant raccordement à la boucle de course. Ne pas injecter silencieusement le coefficient dans V101/V132/V261 avant cette validation de distribution.
- Travail de cette exécution : récupération des notes, formalisation V2 et tests du calcul pilote. Blocs non travaillés : intégration production chrono pilote, politique incidents/Safety Car, finalisation des autres entrées de course.
- Aucun changement des règles sportives, coefficients voiture, pneus, calendrier, réglages ou qualifications. Q1/Q2 uniquement ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V305 — audit de couverture de la matrice V2 18 × 18 — 28 décembre 2026

- Reprise des sources techniques historiques V174 (expositions télémétriques) et V178 (validation qualité sur 7 circuits). Le contrôle V305 rapproche les 11 circuits V174 du calendrier officiel V114 sans fabriquer les lignes absentes.
- Couverture réelle V174 : 11/18 circuits. Les 7 circuits sans ligne d'exposition restent explicitement manquants : Mexique, Brésil, Australie, Hockenheim, Nürburgring, Zandvoort et Chine.
- Les pilotes télémétriques 2024 restent des instruments de mesure ; aucune donnée pilote 2024 n'est utilisée pour les 18 profils du jeu.
- V174 signale une couverture télémétrique médiane de 84,59 %, Bahreïn météo non vérifiée et Spa mixte/non filtrable. Le détecteur AP actif mesure 13,5 événements contre 75,25 opportunités de sortie de virage lent sur les 11 circuits (capture ≈17,9 %), insuffisant pour une exposition stable.
- V178 couvre 7 circuits / 42 tours mais garde les définitions d'accélération comme candidates et la normalisation diagnostic uniquement. Cette validation ne comble pas les 7 lignes manquantes V174 et ne prouve pas une conversion en secondes.
- V305 ajoute un audit reproductible de correspondance, couverture, météo et blocage AP. Aucun delta en secondes n'est calculé ; aucun coefficient V2 n'est modifié ; aucune donnée manquante n'est imputée.
- Conclusion : reproduction des moyennes historiques et du spread 0,199 s/GP toujours bloquée par la couverture 11/18, le détecteur AP et l'absence de preuve de la relation événements/volumes → secondes. V2 reste la base de travail sélectionnée ; V1 n'est pas réintroduite.
- Tests V305 intégrés aux workflows ciblé V295/V296 et régression V86. CI déclenchée par le HEAD final ; attendre les résultats avant de déclarer vert.
- Travail de cette exécution : cartographie des expositions réelles, audit des manques et garde-fous de non-imputation. Blocs non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- Aucun changement des règles sportives, des paramètres voiture, des pneus, du calendrier, des réglages ou des qualifications. Q1/Q2 uniquement ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V305-A — correction du test neutre et CI ciblée validée — 28 décembre 2026

- Le premier passage CI a révélé une assertion de test erronée : George Russell n'a pas six notes toutes égales à 75 (VR=78), donc son delta total n'est pas nul. Le test V304 est corrigé pour vérifier la neutralité trait par trait uniquement lorsque la note du trait vaut 75. Aucune note pilote ni aucun coefficient n'a été changé.
- CI V295/V296 sur le commit `4226a7210c4ea1fadc8b32440030b66836671091` : **success** (run 52386638104). La suite a exécuté les tests V302, V303, V304 et V305 ainsi que les tests V118/V295–V321/V261/V290/V111.
- Régression V86 : run 52386681162 sur HEAD `841cf69d153234426a9ada2b9a015d95e2c5311a` toujours en cours au relevé ; le run antérieur 52386638236 sur le commit précédent est également en cours. Aucun succès global annoncé.
- La PR #183 reste ouverte en brouillon, non fusionnée. Aucun déploiement, aucune dépense ni activation de facturation.


### V306 — récupération du support géométrique complet des 18 GP — 28 décembre 2026, 22h37 Europe/Paris

- Source Library retrouvée et matérialisée : `Calcul_geometrie_portions_18_circuits_v1.xlsx`. Son SHA-256 calculé (`91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`) correspond exactement au hash de géométrie déclaré par V178. Les feuilles `Synthèse 18 circuits` et `Portions successives` contiennent les 18 GP du calendrier officiel.
- Extraction reproductible archivée dans `V306/geometry_support_v306.json` : 18/18 circuits, 1 455 portions géométriques, longueurs et portions par catégorie, drapeaux géométriques de freinage/traction. Écart absolu maximal de longueur : 0,393 %.
- Distinction conservée : ce fichier est une géométrie classifiée, pas une télémétrie de comportement. Les zones de freinage estimées (160 m avant un rayon inférieur à 100 m) et les drapeaux traction ne sont pas des événements mesurés par tour. Ils ne peuvent pas être substitués aux expositions V174 ni aux définitions candidates V178.
- V306 ajoute un crosswalk fail-closed avec le calendrier V114 et contrôle que la géométrie ne ferme pas artificiellement le manque de télémétrie : V174 reste à 11/18, avec les sept circuits absents inchangés. Aucun nombre d'événements, delta en secondes ou coefficient n'est inféré.
- Tests V306 ajoutés : couverture exacte 18 GP, tolérance géométrique, maintien du statut télémétrie 11/18, refus des doublons et des circuits inconnus. Le workflow V86 inclut V306 dans ses filtres, son PYTHONPATH et sa suite de tests.
- Commit workflow V86 : `89532a6d0611261305480c83464ff96665920ca8`. Run GitHub Actions `52391573209` : **queued** au relevé ; aucun test V306 ni succès de régression globale n'est encore revendiqué. CI ciblée V295/V296 sur le commit précédent `cc38e8d` : success (run `52386905208`).
- État : V2 demeure la base de travail sélectionnée ; V1 n'est pas réintroduite. La reproduction des moyennes historiques et du spread 0,199 s/GP reste bloquée par les sept expositions télémétriques absentes, la définition AP et la conversion exposition → secondes non retrouvée. Aucun raccordement de V2 au moteur de course.
- Travail de cette exécution : récupération, empreinte et extraction de la source géométrique 18 GP ; audit V306, tests et CI. Blocs non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- PR #183 maintenue ouverte en brouillon, non fusionnée. Aucun rebase, déploiement, changement de règle sportive, coefficient, calendrier, pneu ou réglage. Qualifications Q1/Q2 uniquement, aucune Q3. Aucune dépense ni activation de facturation.


### V307 — provenance des sept expositions télémétriques manquantes — 28 décembre 2026, 23h10 Europe/Paris

- Lecture directe du registre V178 (`V178/seven_circuit_event_validation_v178.json`, SHA `b6dbc3ecef39e4413497e9008e19267c5a6899c5`) : les sept circuits absents V174 sont maintenant expliqués par la source primaire, pas seulement listés.
- Mexique, Chine, Zandvoort et Australie : aucun car_data de qualifications dans l'archive disponible. Brésil : les flux car_data/location disponibles proviennent du sprint, pas des qualifications. Hockenheim et Nürburgring : aucun flux GPS/car_data continu de qualifications dans le jeu de sources actuel.
- V178 valide sept autres circuits (Bahreïn, Silverstone, Spa, Canada, Japon, Monza, Autriche) sur 42 tours. Ils font déjà partie des 11 circuits V174 ; V178 ne rajoute donc aucune couverture au calendrier de jeu. Abu Dhabi et Imola sont exclus de la validation V178 pour mauvais alignement, Espagne/Barcelone dépasse la porte de 10 m, et le dossier étiqueté Austin identifie Miami. Ces exclusions ne doivent pas être confondues avec les sept circuits absents de V174.
- V307 ajoute un crosswalk fail-closed : il relit le JSON V178 dans le dépôt, compare statuts et motifs à l'empreinte épinglée, et vérifie que les sept noms correspondent exactement aux absences V305. Trois tests couvrent les raisons, le non-chevauchement de couverture et le rejet d'un motif falsifié.
- Correction V306 après CI : la validation numérique acceptait mal les écarts de longueur négatifs. Le champ `length_deviation_pct` est maintenant signé ; les longueurs physiques et comptes restent non négatifs et les valeurs non finies sont rejetées. Tests renforcés sur les écarts négatifs/positifs, les longueurs négatives et NaN.
- Le run V86 précédent `52391573209` a révélé 595 tests réussis et 2 échecs V306 sur cette seule règle de signe. La correction est dans `3eaa65c` et ses tests dans `4955f70`. Le run V86 `52395841317` sur `4955f70` était encore en cours au relevé ; le run V86 suivant `52396007683`, déclenché après ajout de V307 au workflow, était queued. Aucun succès de régression n'est revendiqué à ce stade.
- Workflow V86 inclut V307 dans les filtres, PYTHONPATH et tests. V2 reste sélectionnée, non gelée définitivement. Pas de reconstitution de la matrice 18×18, pas de calcul de secondes, pas d'intégration production.
- Travail de cette exécution : correction V306, ajout du registre de provenance V307 et des tests/CI. Non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- PR #183 toujours ouverte en brouillon, aucun merge/rebase/déploiement. Règles inchangées ; qualifications Q1/Q2 uniquement ; aucune Q3. Aucune dépense ni activation de facturation.


## Relevé chronométrique V308–V311 — 28 décembre 2026

- **V308/V309 :** les sept GP absents de l'ancien lot V174 sont maintenant couverts par des sources distinctes : Hockenheim 2019 et Nürburgring 2020 (V308), Mexique, Brésil, Australie, Zandvoort et Chine (V309). V308 sélectionne 38 tours / 19 pilotes à Hockenheim et 40 tours / 20 pilotes au Nürburgring ; les contrôles météo, de coordonnées, de couverture et de non-chevauchement sont conservés. V309 retient 40 tours / 20 pilotes au Mexique, 34 tours secs / 19 pilotes au Brésil, 38 / 19 en Australie, 38 / 19 à Zandvoort et 40 / 20 en Chine. Les 197 tours humides brésiliens sont exclus.
- **V310 :** matrice télémétrique 18 circuits × 6 caractéristiques (FP/FM/VR/VL/AP/AM), sources 11 V174 + 5 V309 + 2 V308. Reconstruction automatique et tests dans le workflow V86. CI [run 52399043243](https://github.com/arnorafter/jeu-f1/actions/runs/52399043243) : **616 tests réussis, 1 ignoré, 51 sous-tests réussis**.
- **V311 :** matrice diagnostic 18 pilotes × 18 GP = **324 lignes**, calculée avec les notes V304 et les expositions par tour V310. Consignes appliquées : événements à 100 %, aucune affinité pilote-circuit, aucun bonus de compensation, gain négatif/perte positive, cumul direct des 18 GP par pilote, objectif d'écart meilleur-pire pilote ; aucune contrainte de somme des coefficients dans ce calcul.
- Résultat du candidat V2 actuel avec la formule explicite V311 : Jenson Button **−4,322210 s**, Kimi Antonelli **+3,330188 s**, écart cumulé **7,652398 s**. Ce n'est pas le résultat historique annoncé de 0,199 s/GP et ce n'est pas une calibration finale.
- Le classeur original nommé « Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx » n'a pas été retrouvé dans la Library ni dans l'arborescence GitHub. Les éléments historiques retrouvés indiquent que son optimisation portait sur des moyennes saisonnières et une somme de coefficients de 0,009 ; cette méthode ne correspond pas à la consigne utilisateur du 21/12 : minimiser l'écart des cumuls individuels sur 18 GP, sans moyenne ni contrainte de somme. Le résultat 0,199 n'est donc pas certifié. Les paramètres V3 proposés par l'assistant (VL=0,001, autres coefficients réduits) n'étaient pas une validation utilisateur et ne sont pas repris.
- **Travail de ce cycle :** récupération et consolidation des 7 sources télémétriques, construction de V310 et matrice pilote-GP V311. La CI V311 doit encore être confirmée sur le commit courant. Aucun coefficient V2 n'est modifié, aucune intégration production, aucun merge ni déploiement.


### Vérification CI V311 — 28 décembre 2026, 22h36

- La suite V86 sur le commit 99db397960a0f3dfbbb70631a7faa001ae96b3a4 a terminé avec succès : **621 tests réussis, 1 ignoré, 51 sous-tests réussis**, run [52400285428](https://github.com/arnorafter/jeu-f1/actions/runs/52400285428).
- Le module V311 a été ajusté pour ne pas imposer la somme des coefficients comme contrainte d'optimisation ; seuls les six coefficients FP/FM/VR/VL/AP/AM sont requis. Les coefficients V2 actuels restent inchangés.
- La mise à jour documentaire suivante est le commit de tête af46bec354de7f8f692881a27e5938043a03dc16. PR #183 toujours ouverte en brouillon, aucun merge ni déploiement.


## V321 — lancement pluvieux depuis les entrées de nouvelle partie V119 — 28 décembre 2026, 19h38 Europe/Paris

- Vérification du dépôt et des branches de continuité : V297 était déjà affectée au dashboard météo et V300 aux scénarios de sensibilité de pluie. Le nouveau raccord de lancement est donc numéroté V321 ; les versions existantes V297/V300 et leurs rapports restent intacts.
- Ajout de V321/rain_season_launch_v321.py : prépare les 18 plans avec prepare_season_plans_v119, puis exécute V295 et publie le dashboard V104 via V296.
- Contrôle météo : rain_intensity doit être explicitement fourni entre 0 et 1 ; il s'applique uniquement aux GP dont la timeline V292 déterministe comporte de la pluie. Aucun mapping depuis track_wetness.
- V111 expose POST /api/new-game/run-rain-season, mais seulement après le readiness gate V118. Le payload doit être un objet JSON. Le lancement standard reste inchangé.
- V295 accepte maintenant le plan_adjuster V103/V289 et reproduit ses limites : seuls starting slicks et pit plans peuvent changer ; l'ajusteur ne reçoit que les classements des GP précédemment terminés. Les paramètres et températures statiques ne sont pas altérés.
- Tests ajoutés : 4 tests V321 (pluie forcée sur 18 GP, sec forcé, intensité invalide, anti-écrasement), 3 tests HTTP V111 (payload invalide, HTTP 423 avec verrou fermé, délégation V321 après ouverture simulée) et un test V295 pour la chronologie de l'ajusteur.
- Limite de production confirmée dans V118 : base_pace et incident_policy restent manquants ; settings, tyre_strategy et weather_safety_car restent partiels. Le serveur doit donc refuser le lancement réel par HTTP 423. Aucune fixture synthétique n'est assimilée à une configuration de production ; aucun bouton de lancement n'est ajouté à l'écran.
- Les validations CI finales du HEAD seront consignées après consultation des jobs. Aucune fusion, règle sportive, coefficient, Q3, donnée météo historique ou dépense.


### Validation finale V321 — 28 décembre 2026, 19h41 Europe/Paris

- GitHub Actions push V295/V296/V321 [run 52359971403](https://github.com/arnorafter/jeu-f1/actions/runs/52359971403) : **success, 95 tests réussis et 20 sous-tests réussis en 43,04 s**. Le rapport de sensibilité V300 a aussi été généré et téléversé dans le même workflow.
- GitHub Actions pull_request V295/V296/V321 [run 52360017208](https://github.com/arnorafter/jeu-f1/actions/runs/52360017208) : **success, 95 tests réussis et 20 sous-tests réussis en 42,24 s**.
- Régression pluie V294 pull_request [run 52360017141](https://github.com/arnorafter/jeu-f1/actions/runs/52360017141) : success. V284 stratégies pneus et V235/V236 ont également réussi sur ce HEAD.
- PR #182 ouverte en brouillon, non fusionnée et fusionnable selon GitHub : https://github.com/arnorafter/jeu-f1/pull/182. Elle est basée sur le HEAD actuel de la branche V295. PR #181, issue de la première tentative de numérotation V300, a été fermée sans fusion après découverte de la collision de versions.
- Le run de régression générale V86 du même commit était encore en cours au moment de ce relevé ; aucune conclusion n'est anticipée. Le readiness gate V118 reste fermé, donc le nouveau endpoint refuse toujours le lancement réel tant que les catégories manquantes/partielles ne sont pas closes.


### Régression générale V86 clôturée — 28 décembre 2026, 19h42 Europe/Paris

- Sur le même HEAD 7116bd75de37ec3961acdd76e3ad84332ec8e092, GitHub Actions V86 [run 52360292398](https://github.com/arnorafter/jeu-f1/actions/runs/52360292398) : **success, 580 tests réussis, 1 ignoré et 22 sous-tests réussis en 63,55 s**.
- Le contrôle intégré moteur/Safety Car/V92/V93 a réussi ; les téléchargements de contexte V190/V192 et l'audit GPS V198 ont également réussi.
- Les validations V295/V296/V321 (95 tests, 20 sous-tests), V294, V284, V235 et V236 sont toutes vertes sur ce HEAD.
- Aucun blocage CI restant identifié. La seule barrière fonctionnelle au lancement d'une saison réelle est le readiness gate V118 décrit plus haut.


### Confirmation sur le HEAD final V321 — 28 décembre 2026, 19h44 Europe/Paris

- HEAD vérifié : 3aec4a072e5f92f41865ec6f250b4d21ae636116.
- GitHub Actions V86 [run 52360706065](https://github.com/arnorafter/jeu-f1/actions/runs/52360706065) : **success, 580 tests réussis, 1 ignoré et 22 sous-tests réussis en 62,17 s**.
- GitHub Actions V295/V296/V321 [run 52360705901](https://github.com/arnorafter/jeu-f1/actions/runs/52360705901) : **success, 95 tests et 20 sous-tests réussis en 43,04 s**.
- GitHub Actions V294 [run 52360706018](https://github.com/arnorafter/jeu-f1/actions/runs/52360706018) : success. Tous les contrôles du HEAD sont verts ; aucun blocage CI restant.


## V302 — correction du readiness des chronos de base — 28 décembre 2026

- Audit réel : V132 calcule déjà les 18 chronos neutres à partir des ancres V130, et V275 les raccorde à chaque plan V117. L'ancien audit V118 les classait pourtant encore dans le blocage `base_pace`.
- Correctif additif : V302 vérifie la couverture exacte des 18 GP dans l'ordre officiel. V118 classe maintenant `base_pace` comme `available` et isole la conversion des caractéristiques pilote en secondes sous `driver_pace`, toujours `missing`.
- Les chronos neutres restent séparés du gain moteur/châssis V120. Aucun coefficient pilote, chrono ou valeur par défaut n'est inventé ; aucune règle sportive n'est modifiée.
- Tests ajoutés : V302 vérifie les 18 entrées et le maintien du blocage pilote ; V118 vérifie la nouvelle classification et conserve le verrouillage global.
- Limites restantes : `driver_pace` et `incident_policy` manquants ; géométrie, réglages, stratégie pneus et météo/Safety Car encore partiels. Aucun lancement de championnat réel n'est activé.
- Travail de cette exécution : chantier readiness V302, séparation factuelle du chrono circuit et du rythme pilote ; livrables V302 + mise à jour V118/tests/documentation.
- Blocs non travaillés : calibration pilote-vers-secondes, politique d'incidents/Safety Car, complétion réglages/pneus/météo, interface de lancement.
- Validation CI : en attente du run sur le HEAD de la branche V302 ; aucun résultat de test distant n'est anticipé.
- Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### Correctif API V111 et validation V302 — 28 décembre 2026

- Le premier run ciblé a mis en évidence une compatibilité manquante dans V111 : l'API readiness reclassait encore `base_pace` en développement et ne connaissait pas `driver_pace`. Résultat initial : 102 tests réussis, 1 échec, 20 sous-tests.
- Correctif V111 : les 18 chronos neutres passent en statut `available` avec leurs sources V130/V132/V275 ; `driver_pace` est exposé comme composant en développement faute de calibration approuvée. Le message API ne prétend plus que seuls 16 circuits disposent d'un chrono.
- Tests API V111 adaptés au contrat séparé. Le garde-fou reste strict : `ready_for_simulation=false`, pas de lancement réel.
- Validation finale sur le commit `63397b7e3fa77edabcdfea9e651af3860cfec80d` :
  - V295/V296/V321 + V302/V118/V111 : **103 tests réussis, 20 sous-tests réussis** — [run 52364434216](https://github.com/arnorafter/jeu-f1/actions/runs/52364434216).
  - Régression générale V86 : **580 tests réussis, 1 ignoré, 22 sous-tests réussis** — [run 52364434076](https://github.com/arnorafter/jeu-f1/actions/runs/52364434076).
  - V284 stratégies pneus : success — [run 52364434156](https://github.com/arnorafter/jeu-f1/actions/runs/52364434156).
- V302 est livré sur PR #183, brouillon et non fusionnée : https://github.com/arnorafter/jeu-f1/pull/183. V321 reste sur PR #182, non fusionnée. Aucune fusion n'a été effectuée.
- État fonctionnel : readiness encore fermé à cause de `driver_pace`, `incident_policy` et des entrées partielles (géométrie, réglages, stratégie pneus, météo/Safety Car). Aucun coefficient pilote n'a été inventé ; aucune règle sportive, aucun Q3, aucune dépense ni activation de facturation.
- Travail de cette réponse : bloc préparation nouvelle saison — audit des chronos neutres, correction API, tests et CI. Blocs non travaillés : calibration pilote-vers-secondes, incidents/Safety Car, complétion réglages/pneus/météo, interface de lancement.


### V302-A — cohérence du diagnostic chronos / rythme pilote — 28 décembre 2026

- Reprise sur la branche additive `feature/v302-readiness-chrono-audit`, HEAD avant correction `da40d1f317ecf16d0b03232f5ad9ab95596ba9a2`. La branche de référence documentaire `main` n'a pas été modifiée.
- Audit du rapport V118/V302 : V118 distingue déjà les chronos neutres (`base_pace`, 18 circuits) du rythme individuel (`driver_pace`, non calibré), mais l'overlay V302 écrasait à tort `base_pace` en « en développement » et laissait `driver_pace` classé « manquant ». Cela contredisait le README et le message de synthèse.
- Correctif V302 : `base_pace` est désormais `available` avec sources V130/V132/V275 ; `driver_pace` est `in_development` avec profils V51/V116 mais sans conversion secondes approuvée. `incident_policy` reste la seule catégorie `missing`; le verrou de lancement reste fermé.
- Test de régression renforcé : vérifie séparément les statuts des chronos neutres, du rythme pilote, de la politique incidents/Safety Car, et le maintien de `ready_for_simulation=false`.
- README V302 corrigé pour refléter exactement ces statuts.
- Commits : overlay `d164aeced58271297038b74620cb146fd1327fef` ; test `33624087efaf9763a95b6ac5864fa7b1529468e2` ; documentation `5da299c8710072793a62ea07666c7d8e2fd46884`.
- Validation antérieure du parent : run [52364855844](https://github.com/arnorafter/jeu-f1/actions/runs/52364855844), succès, 103 tests et 20 sous-tests ; cette preuve ne couvre pas les trois commits ci-dessus. Nouvelle CI attendue après le commit documentaire.
- Travail de cette exécution : chantier readiness V302, cohérence des catégories et test anti-régression. Blocs non travaillés : calibration pilote-vers-secondes, politique de production incidents/Safety Car, raccord complet réglages/pneus/météo, interface de lancement.
- Progression globale inchangée : aucun point ajouté. Aucun changement de règle sportive, coefficient, calendrier, pneu ou qualification ; Q1/Q2 uniquement, aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ou activation de facturation.


### V303 — verrou de traçabilité des caractéristiques chronométriques pilote — 28 décembre 2026

- Relecture du dossier central de chronométrie 18 pilotes, du contrat V171, du roster V114/V116 et des expériences V150/V152/V153/V154/V283.
- Constat décisif : les 12 attributs généraux du profil V51/V116 ne sont pas les six caractéristiques directes au chrono définies par V171 (FP, FM, VR, VL, AP, AM). Le contrat V171 confirme que ces six notes ne sont ni présentes dans le roster général ni jointes aux 18 pilotes du jeu. Il interdit de les reconstruire depuis les 12 attributs ou depuis les pilotes télémétriques 2024.
- Les expériences V150–V154 et V283 mesurent des réponses de décision ou des effets de simulation exploratoires ; elles ne valident aucune conversion note→secondes. V283 isole partiellement les interactions de trafic mais précise explicitement que son delta n'est pas un coefficient causal.
- Livraison additive V303 : audit qui rapproche les 18 identités V114/V171, distingue les 12 attributs des six notes directes, conserve la couverture de preuve documentaire (13 circuits continus, 3 agrégés, 2 sans télémétrie) et interdit toute conversion en secondes tant que les notes directes ne sont pas sourcées.
- Le diagnostic de préparation V303 classe désormais driver_pace comme manquant, et non simplement en développement. Le lancement reste verrouillé ; incident_policy reste également manquant. Les catégories partielles/en développement ne sont pas promues artificiellement.
- Tests ajoutés : 4 tests V303 couvrant les deux référentiels de caractéristiques, l'identité des 18 pilotes, la couverture télémétrique, l'exclusion de Qualifications et le maintien du verrou.
- CI ciblée V295/V296 mise à jour pour inclure V303 ; CI de régression générale V86 mise à jour pour déclencher et exécuter le test V303.
- Commits V303 : audit `01d741673ac8eceb52340f1d69d29fcd80f4a974`, tests `f6c32eb0cf3f8e9421500c0fa4ceb369c799a65a`, README `98d8faec6637e1bb01af82998347a9320096de93`, CI V295 `ef703776f0d50581ef0355aa19590a51487bda42`, CI V86 `2c28e11d8ed909a78a511089b8178e6a37cda469`.
- Validation distante : en attente du résultat des workflows déclenchés sur le HEAD final ; aucun succès n'est annoncé avant leur clôture.
- Travail de cette exécution : chantier préparation / chronométrie pilote, audit de source et garde-fou de readiness. Blocs non travaillés : récupération des notes FP/FM/AP/VR/VL/AM sources, reproduction télémétrique V178, calibration pilote-vers-secondes, politique de production incidents/Safety Car.
- Aucun score, coefficient V4, chrono, règle sportive, calendrier ou paramètre de course modifié. Qualifications reste hors périmètre ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V303-B — examen du classeur V4 historique — 28 décembre 2026

- Recherche dans la Library : le classeur `Bloc1_socle_chronometrique_pilotes_V4.xlsx` a été retrouvé et lu. Sa feuille Lisez-moi le qualifie explicitement de « travail de calibration, non validé ».
- Le classeur contient 17 profils raccordés ; Damon Hill est explicitement laissé sans notes. Sa formule exploratoire utilise trois attributs généraux (virages rapides, virages lents, pilotage sec) et teste plusieurs coefficients 0,0001 à 0,0030 s/point/tour, sans en valider aucun.
- Conclusion : ce classeur ne fournit pas les six scores directs FP/FM/VR/VL/AP/AM pour les 18 pilotes et ne peut pas être promu en source approuvée. Il est conservé comme référence exploratoire, sans importer ses valeurs ni ses coefficients dans le moteur.
- V303 renforcé : l'audit expose maintenant la provenance V4 et exige son statut non validé ; un test empêche qu'il soit traité comme source des six caractéristiques directes. README complété.
- Commits : code `35af55e04fff87ec5f73f9a2d31602f58d90bfd9`, test `2a3e3717ec95389fd36b617beb10d530db5a924f`, README `b9c97450da34971d21202fad44e5251da7bb6c9f`.
- CI précédente V303/V295 et V86 lancée avant cette dernière précision ; nouvelle CI attendue sur les commits de correction. Aucun résultat n'est anticipé.
- Aucun score, coefficient V4, note pilote ou règle sportive n'est modifié. La qualification reste hors périmètre, Q1/Q2 uniquement dans le jeu, aucune Q3.


### V303-C — contrôle du roster V19 et des classements contextuels — 28 décembre 2026

- Recherche complémentaire Library : le CSV roster actuel et le classeur de référence V19 ont été retrouvés. V19 contient les 18 pilotes du jeu, 12 attributs chacun et un total de 900 points par pilote ; les classements contextuels (rapide/lignes droites, équilibré, technique lent/rapide, pluie, qualification sèche) sont explicitement qualifiés d'exploratoires.
- Ces données confirment l'identité et les profils généraux déjà raccordés dans V114/V116, mais elles ne créent pas les six scores directs FP/FM/VR/VL/AP/AM définis par V171. Les classements contextuels ne sont pas des mesures directes et ne sont pas utilisés comme substituts.
- V303 expose désormais la source exacte du roster général et teste explicitement que les classements contextuels ne sont pas promus en données chronométriques directes.
- Commits : code `1e7201560e18a831ade9f53870cf790565f1207e`, test `2172146c39fafb71d1030ce9d6cbd5f576c480bb`, README `538b5713e078d49928e6cc87b67a5a622aaafc50`.
- Validation CI : run ciblé précédent [52379034116](https://github.com/arnorafter/jeu-f1/actions/runs/52379034116) a passé 107 tests et 20 sous-tests sur la version V303 précédente ; cette extension de traçabilité attend sa propre CI.
- Aucun chiffre, coefficient ou classement contextuel n'est importé dans le calcul chrono. Aucune règle sportive, aucun coefficient gelé et aucune caractéristique Qualifications modifiés.


### V304 — notes pilote récupérées et base V2 sélectionnée — 28 décembre 2026

- Décision utilisateur : poursuivre sur V2 comme base de travail chronométrique ; V1 n'est pas reprise. V2 reste une calibration de travail et n'est pas présentée comme définitivement gelée.
- Récupération des 18 lignes de notes directes FP/FM/VR/VL/AP/AM et R dans l'échange du 21 décembre ; rapprochement exact des 18 identités avec le roster V114/V171. Chaque pilote totalise 525 points, soit 9 450 points pour le roster complet.
- V304 ajoute le jeu de données source et les six coefficients V2 : FP 0,001125 ; FM 0,000954 ; VR 0,000050 ; VL 0,002721 ; AP 0,002414 ; AM 0,001736 seconde/point/événement. Somme : 0,009.
- Note neutre 75 ; delta négatif = gain, delta positif = perte. R (Réflexes) est explicitement exclu du calcul chrono et conservé comme caractéristique distincte.
- V304 fournit un calcul isolé et traçable, avec contributions par trait, validation des identités, totaux et multiplicateur d'événements. Les effets moteur/châssis V120 restent séparés.
- Tests V304 ajoutés aux workflows ciblé V295/V296 et régression V86. Résultats CI déclenchés par cette livraison à vérifier ; aucun statut vert n'est anticipé.
- Étape suivante : exécuter une matrice reproductible 18 pilotes × 18 circuits pour mesurer la distribution V2, les écarts entre pilotes et la cohérence de l'équilibre saisonnier avant raccordement à la boucle de course. Ne pas injecter silencieusement le coefficient dans V101/V132/V261 avant cette validation de distribution.
- Travail de cette exécution : récupération des notes, formalisation V2 et tests du calcul pilote. Blocs non travaillés : intégration production chrono pilote, politique incidents/Safety Car, finalisation des autres entrées de course.
- Aucun changement des règles sportives, coefficients voiture, pneus, calendrier, réglages ou qualifications. Q1/Q2 uniquement ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V305 — audit de couverture de la matrice V2 18 × 18 — 28 décembre 2026

- Reprise des sources techniques historiques V174 (expositions télémétriques) et V178 (validation qualité sur 7 circuits). Le contrôle V305 rapproche les 11 circuits V174 du calendrier officiel V114 sans fabriquer les lignes absentes.
- Couverture réelle V174 : 11/18 circuits. Les 7 circuits sans ligne d'exposition restent explicitement manquants : Mexique, Brésil, Australie, Hockenheim, Nürburgring, Zandvoort et Chine.
- Les pilotes télémétriques 2024 restent des instruments de mesure ; aucune donnée pilote 2024 n'est utilisée pour les 18 profils du jeu.
- V174 signale une couverture télémétrique médiane de 84,59 %, Bahreïn météo non vérifiée et Spa mixte/non filtrable. Le détecteur AP actif mesure 13,5 événements contre 75,25 opportunités de sortie de virage lent sur les 11 circuits (capture ≈17,9 %), insuffisant pour une exposition stable.
- V178 couvre 7 circuits / 42 tours mais garde les définitions d'accélération comme candidates et la normalisation diagnostic uniquement. Cette validation ne comble pas les 7 lignes manquantes V174 et ne prouve pas une conversion en secondes.
- V305 ajoute un audit reproductible de correspondance, couverture, météo et blocage AP. Aucun delta en secondes n'est calculé ; aucun coefficient V2 n'est modifié ; aucune donnée manquante n'est imputée.
- Conclusion : reproduction des moyennes historiques et du spread 0,199 s/GP toujours bloquée par la couverture 11/18, le détecteur AP et l'absence de preuve de la relation événements/volumes → secondes. V2 reste la base de travail sélectionnée ; V1 n'est pas réintroduite.
- Tests V305 intégrés aux workflows ciblé V295/V296 et régression V86. CI déclenchée par le HEAD final ; attendre les résultats avant de déclarer vert.
- Travail de cette exécution : cartographie des expositions réelles, audit des manques et garde-fous de non-imputation. Blocs non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- Aucun changement des règles sportives, des paramètres voiture, des pneus, du calendrier, des réglages ou des qualifications. Q1/Q2 uniquement ; aucune Q3. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V305-A — correction du test neutre et CI ciblée validée — 28 décembre 2026

- Le premier passage CI a révélé une assertion de test erronée : George Russell n'a pas six notes toutes égales à 75 (VR=78), donc son delta total n'est pas nul. Le test V304 est corrigé pour vérifier la neutralité trait par trait uniquement lorsque la note du trait vaut 75. Aucune note pilote ni aucun coefficient n'a été changé.
- CI V295/V296 sur le commit `4226a7210c4ea1fadc8b32440030b66836671091` : **success** (run 52386638104). La suite a exécuté les tests V302, V303, V304 et V305 ainsi que les tests V118/V295–V321/V261/V290/V111.
- Régression V86 : run 52386681162 sur HEAD `841cf69d153234426a9ada2b9a015d95e2c5311a` toujours en cours au relevé ; le run antérieur 52386638236 sur le commit précédent est également en cours. Aucun succès global annoncé.
- La PR #183 reste ouverte en brouillon, non fusionnée. Aucun déploiement, aucune dépense ni activation de facturation.


### V306 — récupération du support géométrique complet des 18 GP — 28 décembre 2026, 22h37 Europe/Paris

- Source Library retrouvée et matérialisée : `Calcul_geometrie_portions_18_circuits_v1.xlsx`. Son SHA-256 calculé (`91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`) correspond exactement au hash de géométrie déclaré par V178. Les feuilles `Synthèse 18 circuits` et `Portions successives` contiennent les 18 GP du calendrier officiel.
- Extraction reproductible archivée dans `V306/geometry_support_v306.json` : 18/18 circuits, 1 455 portions géométriques, longueurs et portions par catégorie, drapeaux géométriques de freinage/traction. Écart absolu maximal de longueur : 0,393 %.
- Distinction conservée : ce fichier est une géométrie classifiée, pas une télémétrie de comportement. Les zones de freinage estimées (160 m avant un rayon inférieur à 100 m) et les drapeaux traction ne sont pas des événements mesurés par tour. Ils ne peuvent pas être substitués aux expositions V174 ni aux définitions candidates V178.
- V306 ajoute un crosswalk fail-closed avec le calendrier V114 et contrôle que la géométrie ne ferme pas artificiellement le manque de télémétrie : V174 reste à 11/18, avec les sept circuits absents inchangés. Aucun nombre d'événements, delta en secondes ou coefficient n'est inféré.
- Tests V306 ajoutés : couverture exacte 18 GP, tolérance géométrique, maintien du statut télémétrie 11/18, refus des doublons et des circuits inconnus. Le workflow V86 inclut V306 dans ses filtres, son PYTHONPATH et sa suite de tests.
- Commit workflow V86 : `89532a6d0611261305480c83464ff96665920ca8`. Run GitHub Actions `52391573209` : **queued** au relevé ; aucun test V306 ni succès de régression globale n'est encore revendiqué. CI ciblée V295/V296 sur le commit précédent `cc38e8d` : success (run `52386905208`).
- État : V2 demeure la base de travail sélectionnée ; V1 n'est pas réintroduite. La reproduction des moyennes historiques et du spread 0,199 s/GP reste bloquée par les sept expositions télémétriques absentes, la définition AP et la conversion exposition → secondes non retrouvée. Aucun raccordement de V2 au moteur de course.
- Travail de cette exécution : récupération, empreinte et extraction de la source géométrique 18 GP ; audit V306, tests et CI. Blocs non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- PR #183 maintenue ouverte en brouillon, non fusionnée. Aucun rebase, déploiement, changement de règle sportive, coefficient, calendrier, pneu ou réglage. Qualifications Q1/Q2 uniquement, aucune Q3. Aucune dépense ni activation de facturation.


### V307 — provenance des sept expositions télémétriques manquantes — 28 décembre 2026, 23h10 Europe/Paris

- Lecture directe du registre V178 (`V178/seven_circuit_event_validation_v178.json`, SHA `b6dbc3ecef39e4413497e9008e19267c5a6899c5`) : les sept circuits absents V174 sont maintenant expliqués par la source primaire, pas seulement listés.
- Mexique, Chine, Zandvoort et Australie : aucun car_data de qualifications dans l'archive disponible. Brésil : les flux car_data/location disponibles proviennent du sprint, pas des qualifications. Hockenheim et Nürburgring : aucun flux GPS/car_data continu de qualifications dans le jeu de sources actuel.
- V178 valide sept autres circuits (Bahreïn, Silverstone, Spa, Canada, Japon, Monza, Autriche) sur 42 tours. Ils font déjà partie des 11 circuits V174 ; V178 ne rajoute donc aucune couverture au calendrier de jeu. Abu Dhabi et Imola sont exclus de la validation V178 pour mauvais alignement, Espagne/Barcelone dépasse la porte de 10 m, et le dossier étiqueté Austin identifie Miami. Ces exclusions ne doivent pas être confondues avec les sept circuits absents de V174.
- V307 ajoute un crosswalk fail-closed : il relit le JSON V178 dans le dépôt, compare statuts et motifs à l'empreinte épinglée, et vérifie que les sept noms correspondent exactement aux absences V305. Trois tests couvrent les raisons, le non-chevauchement de couverture et le rejet d'un motif falsifié.
- Correction V306 après CI : la validation numérique acceptait mal les écarts de longueur négatifs. Le champ `length_deviation_pct` est maintenant signé ; les longueurs physiques et comptes restent non négatifs et les valeurs non finies sont rejetées. Tests renforcés sur les écarts négatifs/positifs, les longueurs négatives et NaN.
- Le run V86 précédent `52391573209` a révélé 595 tests réussis et 2 échecs V306 sur cette seule règle de signe. La correction est dans `3eaa65c` et ses tests dans `4955f70`. Le run V86 `52395841317` sur `4955f70` était encore en cours au relevé ; le run V86 suivant `52396007683`, déclenché après ajout de V307 au workflow, était queued. Aucun succès de régression n'est revendiqué à ce stade.
- Workflow V86 inclut V307 dans les filtres, PYTHONPATH et tests. V2 reste sélectionnée, non gelée définitivement. Pas de reconstitution de la matrice 18×18, pas de calcul de secondes, pas d'intégration production.
- Travail de cette exécution : correction V306, ajout du registre de provenance V307 et des tests/CI. Non travaillés : intégration production chrono pilote, incidents/Safety Car, finalisation des entrées pit lane.
- PR #183 toujours ouverte en brouillon, aucun merge/rebase/déploiement. Règles inchangées ; qualifications Q1/Q2 uniquement ; aucune Q3. Aucune dépense ni activation de facturation.


## Relevé chronométrique V308–V311 — 28 décembre 2026

- **V308/V309 :** les sept GP absents de l'ancien lot V174 sont maintenant couverts par des sources distinctes : Hockenheim 2019 et Nürburgring 2020 (V308), Mexique, Brésil, Australie, Zandvoort et Chine (V309). V308 sélectionne 38 tours / 19 pilotes à Hockenheim et 40 tours / 20 pilotes au Nürburgring ; les contrôles météo, de coordonnées, de couverture et de non-chevauchement sont conservés. V309 retient 40 tours / 20 pilotes au Mexique, 34 tours secs / 19 pilotes au Brésil, 38 / 19 en Australie, 38 / 19 à Zandvoort et 40 / 20 en Chine. Les 197 tours humides brésiliens sont exclus.
- **V310 :** matrice télémétrique 18 circuits × 6 caractéristiques (FP/FM/VR/VL/AP/AM), sources 11 V174 + 5 V309 + 2 V308. Reconstruction automatique et tests dans le workflow V86. CI [run 52399043243](https://github.com/arnorafter/jeu-f1/actions/runs/52399043243) : **616 tests réussis, 1 ignoré, 51 sous-tests réussis**.
- **V311 :** matrice diagnostic 18 pilotes × 18 GP = **324 lignes**, calculée avec les notes V304 et les expositions par tour V310. Consignes appliquées : événements à 100 %, aucune affinité pilote-circuit, aucun bonus de compensation, gain négatif/perte positive, cumul direct des 18 GP par pilote, objectif d'écart meilleur-pire pilote ; aucune contrainte de somme des coefficients dans ce calcul.
- Résultat du candidat V2 actuel avec la formule explicite V311 : Jenson Button **−4,322210 s**, Kimi Antonelli **+3,330188 s**, écart cumulé **7,652398 s**. Ce n'est pas le résultat historique annoncé de 0,199 s/GP et ce n'est pas une calibration finale.
- Le classeur original nommé « Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx » n'a pas été retrouvé dans la Library ni dans l'arborescence GitHub. Les éléments historiques retrouvés indiquent que son optimisation portait sur des moyennes saisonnières et une somme de coefficients de 0,009 ; cette méthode ne correspond pas à la consigne utilisateur du 21/12 : minimiser l'écart des cumuls individuels sur 18 GP, sans moyenne ni contrainte de somme. Le résultat 0,199 n'est donc pas certifié. Les paramètres V3 proposés par l'assistant (VL=0,001, autres coefficients réduits) n'étaient pas une validation utilisateur et ne sont pas repris.
- **Travail de ce cycle :** récupération et consolidation des 7 sources télémétriques, construction de V310 et matrice pilote-GP V311. La CI V311 doit encore être confirmée sur le commit courant. Aucun coefficient V2 n'est modifié, aucune intégration production, aucun merge ni déploiement.


### Vérification CI V311 — 28 décembre 2026, 22h36

- La suite V86 sur le commit 99db397960a0f3dfbbb70631a7faa001ae96b3a4 a terminé avec succès : **621 tests réussis, 1 ignoré, 51 sous-tests réussis**, run [52400285428](https://github.com/arnorafter/jeu-f1/actions/runs/52400285428).
- Le module V311 a été ajusté pour ne pas imposer la somme des coefficients comme contrainte d'optimisation ; seuls les six coefficients FP/FM/VR/VL/AP/AM sont requis. Les coefficients V2 actuels restent inchangés.
- La mise à jour documentaire suivante est le commit de tête af46bec354de7f8f692881a27e5938043a03dc16. PR #183 toujours ouverte en brouillon, aucun merge ni déploiement.


### V312 — décomposition des contributions pilote × GP — 29 décembre 2026, 23h06 Europe/Paris

- Ajout d'un audit reproductible des 324 lignes V311 : contributions cumulées par pilote, par trait FP/FM/VR/VL/AP/AM et par Grand Prix.
- Contrôles : couverture exacte 18 × 18, unicité des paires pilote-GP, réconciliation des sommes, cohérence du spread avec V311.
- Les plages individuelles par trait sont explicitement marquées non additives afin de ne pas confondre leurs pilotes extrêmes avec le spread global.
- Résultat source conservé : Jenson Button reste le meilleur cumul, Kimi Antonelli le moins favorable ; spread V311 inchangé à 7,65239775 s. Aucun coefficient V2, note, exposition ou règle n'est modifié.
- V312 est un diagnostic d'explication, pas une calibration ni une intégration production. Le benchmark historique 0,199 s/GP reste non reproduit.
- Workflow V86 étendu à V312 ; résultat CI à attendre avant validation. Branche de travail dédiée : `feature/v312-pilot-contribution-audit`, issue de `feature/v302-readiness-chrono-audit`. Aucun merge, rebase, déploiement, dépense ou activation de facturation.


### V312 — contrôle de cohérence du test et déclenchement CI — 29 décembre 2026, 23h08

- Relecture du test V312 : le total de toutes les contributions pilotes n'a pas à être nul, car les profils validés n'imposent pas une moyenne neutre séparément sur chacun des six traits. Le test a été corrigé pour vérifier la réconciliation indépendante entre sommes par trait et sommes par pilote, sans ajouter de contrainte sportive.
- Commit correctif : `290d4f9c5a9efebd783fa4aa15b9cf3646155e84`.
- GitHub Actions V86 run `52624342979` déclenché sur push : **queued** au dernier contrôle. Aucun succès CI n'est revendiqué avant conclusion.


### V312 — état intermédiaire de la CI — 29 décembre 2026, 23h09

V86 run 52624342979 (push du commit V312 `290d4f9c5a9efebd783fa4aa15b9cf3646155e84`) est passé de queued à **in_progress**. Checkout et restauration du runtime historique sont réussis ; installation des dépendances en cours ; les tests de régression et l'audit GPS V198 n'ont pas encore commencé. Aucun résultat de test n'est annoncé avant la fin du workflow.


### V312 — diagnostic CI V86 #1723 et correction de reproductibilité — 29 décembre 2026

La CI V86 run 52624342979 a terminé en échec : **625 passed, 1 failed, 1 skipped, 51 subtests passed**. L'unique échec était `test_exact_matrix_coverage_and_source_rebuild` : le workflow reconstruisait V310 avant les tests, mais les JSON V311/V312 versionnés n'étaient pas reconstruits ensuite ; le rapport V312 archivé comparé au recalcul frais devenait donc obsolète. Ce n'est pas une divergence des paramètres pilotes ou coefficients, mais un défaut d'ordre de génération des artefacts.

Correction appliquée au workflow : après reconstruction V310, exécuter dans l'ordre `V311/pilot_circuit_chrono_matrix_v311.py` puis `V312/pilot_contribution_audit_v312.py`, avant la suite pytest ; ajouter l'upload de l'ensemble des matrices V310-V312 pour inspection. Commit workflow `505c7f469e6ad6d71cf29b11d0352803dede80e7`. Run V86 #1724 `52626497164` déclenché, statut queued au relevé. Attendre son résultat et vérifier les artefacts avant validation.

Aucune note, coefficient, exposition source, donnée gelée ou règle sportive n'a été modifiée. V312 reste diagnostic uniquement ; aucune intégration production, fusion ou déploiement.


### V312 — second diagnostic CI : chemin d'import de génération — 29 décembre 2026

Le run V86 #1724 `52626497164` s'est arrêté avant pytest : les scripts V311/V312 appelés par chemin de fichier n'avaient pas la racine du dépôt dans `sys.path`, donc `ModuleNotFoundError: No module named 'V114'`. La génération V310 avait réussi. Correction du workflow : préfixer les deux commandes de génération par `PYTHONPATH=.:$PYTHONPATH`, sans modifier le code des modules ni les paramètres. Commit `872ce6c4938e3ebbd58111cb8895b58ada61ab4a`. Run V86 #1725 `52626661114` déclenché, statut queued au relevé.



### V313 — test bout-en-bout du verrou pneus au départ du GP interactif — 29 décembre 2026

Ajout dans `V261/test_live_race_session_v261.py` d'un test qui tente de démarrer le GP interactif avec deux stratégies invalides : un seul composé slick et cinq trains slick affectés à la course. Les deux appels doivent être refusés par V94 via le constructeur V117 avant création de la session live ; le test vérifie que le registre des sessions reste inchangé. Cela vérifie le raccordement réel V94 → V117 → V261, au-delà du test unitaire V94/V93.

Commit test `ea63f6836860a90b3d0403d02d896b2c0a957089`. V86 run #1726 `52626803660` lancé sur ce commit ; run #1725 `52626661114` teste la correction de génération V310→V311→V312 et est en cours au relevé. Aucun résultat vert n'est encore revendiqué.



### V86 #1725 — validation V312 et reconstruction des artefacts — 29 décembre 2026

Run `52626661114` sur commit `872ce6c4938e3ebbd58111cb8895b58ada61ab4a` terminé **success** : **626 passed, 1 skipped, 51 subtests passed**. Les tests intégrés ont réussi, les téléchargements des références V190/V192 ont réussi, l'audit GPS V198 a réussi et les deux artefacts ont été publiés. Artefact `v312-regenerated-chronometric-matrices` (ID `18190136006`, SHA-256 `808b12448efa919092c4b41669b76baa320977d39242c564435af763841e2421`) contient les JSON reconstruits V310, V311 et V312. V312 est maintenant reproductible à partir de la reconstruction V310 dans la CI.

V86 run #1726 `52626803660` inclut en plus le test V313 de rejet des stratégies pneus invalides avant création de session live ; il est encore en cours au relevé.



### V313 — état intermédiaire de validation du garde-pneus live — 29 décembre 2026

Dans V86 run #1726 `52626803660`, l'étape complète de régression intégrée (incluant le nouveau test V261 du refus avant création de session) est **completed / success**. Les téléchargements V190 et V192 sont également réussis ; l'audit GPS V198 est encore en cours au relevé, donc le workflow complet n'est pas encore déclaré vert. Le run V86 #1725 reste entièrement vert : 626 passed, 1 skipped, 51 subtests passed.


### V314 — raccordement opt-in du chrono pilote au GP interactif — 29 décembre 2026

- Création du pont V314/driver_chronometry_live_bridge_v314.py : joint les 18 pilotes et le GP choisi à la matrice candidate V311 ; ajoute exactement une fois le delta candidat en secondes par tour au base_lap_time_s de la voiture préparée V92, avant le moteur V101.
- Raccord dans V261 : désactivé par défaut ; activation uniquement si le payload contient driver_chronometry_enabled: true. Le rapport de lancement et le snapshot de course exposent la provenance et les 18 deltas appliqués.
- V314 n'altère ni les notes V304, ni les coefficients V2, ni les effets voiture/châssis V92/V120, ni les règles sportives. Le pont est expérimental, car V310 reste une exposition diagnostique et le spread historique 0,199 s/GP n'est pas reproduit.
- Garde-fou ajouté après inspection des 18 sources V310 : refus du calcul pour Belgique (mixed_weather_not_filterable) et Bahreïn (weather_unverified). Les circuits vérifiés secs, y compris les deux sources V308 à tours secs sélectionnés, restent admissibles à l'essai opt-in.
- Tests V314 : 18 correspondances pilote-GP, delta par tour appliqué une fois, différenciation par circuit, grilles invalides, GP inconnu, provenance météo et refus des deux circuits non vérifiés. Test V261 vérifie le défaut OFF et l'exposition du rapport 18 pilotes dans le snapshot.
- PR brouillon #184 créée vers feature/v302-readiness-chrono-audit, sans fusion. La CI V86 run #1727 52633175793 a échoué à la collecte car elle a démarré sur le premier commit V261 avant que le dossier V314 ne soit présent dans ce commit (ModuleNotFoundError: V314). Le workflow de la tête inclut maintenant V314 dans PYTHONPATH, dans les tests et dans les chemins push ; une validation CI sur la tête actuelle n'est pas encore confirmée.


### V314 — correction après CI #1738 / V295 #217 — 29 décembre 2026

La première CI sur la PR #184 a révélé deux raccordements manquants :
- V86 run #1738 `52633784397` : erreur d'import, le pont V314 appelait un nom de fonction V310 inexistant (`build_complete_18_gp_exposure_matrix_v310`). Correction : import de la fonction réelle `build_exposure_matrix_v310()` et lecture de sa clé réelle `circuits`.
- V295/V296 run #217 `52633784476` : la suite réutilise le test live V261, qui importe maintenant V314 ; son PYTHONPATH ne contenait pas V314, puis devait aussi contenir les dépendances V310/V311 utilisées par le pont. Workflow corrigé avec `V314:V312:V311:V310:V305:V304` en tête du PYTHONPATH.

Les deux causes sont corrigées sur la tête de branche. Aucun run de validation post-correction n'est encore disponible ; ne pas annoncer V314 validé. V294 rain physics workflow indépendant reste vert. PR #184 reste en brouillon, sans fusion.


### V314 — preuve d'injection jusqu'au moteur V101 — 30 décembre 2026

- Vérification des journaux de la CI V86 #1742 : 635 tests réussis, 1 ignoré, 55 sous-tests réussis ; le journal confirme l'exécution explicite de V314/test_driver_chronometry_live_bridge_v314.py et V261/test_live_race_session_v261.py.
- Ajout dans V261/test_live_race_session_v261.py d'un test d'intégration ciblé : capture des 18 voitures effectivement transmises à simulate_event_driven_race_v101, puis comparaison de leur base_lap_time_s avec la grille V92 préparée plus exactement un delta V311 pour le GP Hockenheim. Cela ferme le trou entre le test unitaire du pont et le simple affichage du rapport de lancement.
- Commit du test : a049abc823a23b894d568223d5b83432bd745501. Trois workflows relancés automatiquement : V86 #1744 (52635470259), V295/V296 #225 (52635470218), V294 #81 (52635470148). Au moment de cette note, les trois exécutions sont en cours ; ne pas annoncer le nouveau test validé avant leur conclusion.
- PR #184 reste en brouillon, aucun merge ni déploiement.


### V314 — correction du test d'injection V101 — 30 décembre 2026

- V294 #81 est vert.
- V295/V296 #225 a échoué sur le test nouvellement ajouté : le fixture synthetic_complete_input() fournit drivers/rounds, pas une clé cars. L'échec est strictement dans le test d'intégration, pas dans le code live V261 ni dans le pont V314 (120 tests passés dans cette suite, 1 test échoué, 26 sous-tests passés).
- Correction : le test capture désormais la grille V92 réellement préparée via un wrapper autour de prepare_grid_v92, puis compare les 18 voitures reçues par le moteur simulé V101 à cette grille + exactement un delta V311. Il ne lit plus de clé fixture inexistante.
- Commit correctif : a45f4b7caf9cc2c5e281ac0a526896d2db82506b. Nouvelle CI déclenchée/attendue ; V86 #1744 et V295/V296 #225 du commit précédent étaient encore en cours / en échec au moment de la correction. Ne pas annoncer la validation du test avant les nouvelles conclusions.
- Aucun paramètre sportif gelé modifié ; aucune fusion ni aucun déploiement.


### V315 — raccordement météo pluvieuse au GP live — 30 décembre 2026

- Constat confirmé dans V261/V298 : le GP interactif exposait les observations V292 mais déclarait explicitement `weather_physics_applied=False` et `wet_race_enabled=False`. La météo en direct n'agissait donc pas sur les pneus.
- Ajout V315 : adaptateur V292 → V294 → V101. Il ne convertit jamais le taux d'humidité ou le track_wetness en intensité de pluie. Pour les tours marqués RAIN par V292, la physique slick sous la pluie V40 est activée uniquement si le payload fournit explicitement `live_rain_intensity` (nombre fini 0..1). Sans cette donnée, la course reste jouable et la météo reste informative ; le rapport annonce clairement l'absence de physique pluie.
- V315 crée une configuration compatible avec le moteur V101 et remplace uniquement le `rain_by_lap` déjà lu par V101 ; les validations V101 originales sont exécutées sur une configuration témoin sèche, puis le calendrier de pluie est contrôlé séparément. Aucun coefficient V40/V41, règle de pneus, note pilote ou paramètre voiture n'est modifié.
- V261 transmet désormais cette configuration au moteur réel et expose le statut de la physique pluie au lancement et dans les snapshots. Le snapshot marque `weather_physics_applied` uniquement sur un tour RAIN effectivement soumis à V40.
- Tests ajoutés : validation des intensités invalides (y compris grands entiers), absence d'intensité, week-end sec, génération déterministe de pluie, et simulation réelle V101 vérifiant les avertissements physiques V40 sur les 18 voitures des tours pluvieux ; test live V261 vérifiant la configuration réellement transmise et le snapshot du tour humide.
- CI V86 #1761 (run `52638109902`) en cours sur le commit `48b35a99c7add9cb941a0c4731023c820b524c2f`. Le workflow inclut maintenant `V315` dans PYTHONPATH et exécute son test. Ne pas annoncer la validation tant que ce run n'est pas terminé.
- Limite volontaire : aucun niveau d'intensité n'est inventé. Un GP pluvieux doit recevoir `live_rain_intensity` explicitement dans le payload pour activer V40 ; sinon il reste en mode météo observée, avec état signalé honnêtement.
- PR #184 reste en brouillon, aucun merge ni déploiement.


### V315 — validation complémentaire et écran de lancement — 30 décembre 2026

- V86 run #1761 (`52638109902`) : succès, **641 tests réussis, 1 ignoré, 60 sous-tests réussis** en 69,55 s. Les journaux confirment l'exécution de V315/test_live_rain_config_v315.py et V261/test_live_race_session_v261.py. La simulation V101 réelle vérifie les entrées pluie V40 dans le ledger des 18 voitures.
- V295/V296 run #249 (`52638397991`) : succès, **122 tests réussis, 26 sous-tests réussis** en 45,54 s ; inclut la suite V261.
- Écran V261/race.html : champ numérique facultatif 0..1, sans valeur par défaut, transmis sous `live_rain_intensity` dans le payload de lancement. Validation côté navigateur ; si le champ reste vide, la météo reste informative et V315 ne prétend pas appliquer la physique pluie. Le statut météo du snapshot affiche la physique appliquée seulement sur les tours effectivement pluvieux.
- Le workflow V86 #1766 (`52638397923`) lancé après la mise à jour de l'écran reste en cours au moment de ce relevé ; le run #1761 valide déjà l'intégralité des changements Python V315/V261. Attendre #1766 pour la dernière vérification de la tête contenant aussi l'écran HTML.
- Le formulaire Nouvelle partie V113 ne génère toujours pas le payload V117 complet : V264 documente encore les températures de course à relier dynamiquement et le temps de voie des stands par circuit sans source approuvée. Aucun chiffre n'a été inventé pour contourner ce verrou.


### V315 — clôture CI de la tête contenant l'écran de course — 30 décembre 2026

- V86 run #1766 (`52638397923`) terminé avec succès sur le commit UI `f8acb4981d9e191a482585ac2168133cc3021f0d` : **641 tests réussis, 1 ignoré, 60 sous-tests réussis** en 73,49 s. Les journaux confirment les tests V315 et V261.
- V295/V296 run #249 (`52638397991`) : **122 tests réussis, 26 sous-tests réussis** en 45,54 s.
- V315 est donc validé par les deux régressions sur le code Python et par V86 sur la tête incluant l'écran HTML de lancement.
- PR #184 reste ouverte en brouillon vers feature/v302-readiness-chrono-audit. Aucun merge ni déploiement. La validation technique V315 est acquise, mais le jeu complet n'est pas encore livré.
- Prochain chantier de production : connecter la qualification Q1/Q2 à la grille de départ et à la course live, sans créer de Q3 ni modifier les données sportives gelées ; puis achever le générateur de payload V117 en résolvant les champs encore sans source approuvée identifiés par V264.


### V316 — raccord classement de qualification → grille du GP live — 30 décembre 2026

- Constat : V187 savait déjà construire une grille de 18 voitures à partir d'un ordre de qualification validé, mais V261 ne consommait jamais ce résultat ; il transmettait simplement l'ordre de la grille préparée par V92.
- V316 connecte maintenant le champ facultatif `qualifying_order_car_ids` du payload de saison à V187. La liste est validée (18 identifiants uniques, roster exact, positions 1–18) puis les 18 RaceCar sont réordonnées avant leur transmission au moteur V101. Aucun reclassement, pénalité ou ordre fictif n'est inventé.
- La réponse de lancement expose `starting_grid` avec source, statut et les 18 places. Sans classement fourni, le comportement historique reste inchangé et le rapport annonce explicitement `NO_QUALIFYING_ORDER_SUPPLIED`.
- Tests ajoutés : ordre inversé transmis inchangé à l'appel réel du moteur live ; rejet d'une liste dupliquée avant création de session. Le test unitaire V187 est ajouté à la CI V86 et son chemin PYTHONPATH.
- Limite : V316 raccorde le classement déjà produit par une future/aval qualification, mais ne fabrique pas encore les séances Q1/Q2. Aucun Q3 n'est introduit. La génération du payload complet V117 depuis Nouvelle partie reste non terminée.
- CI V86 relancée par le commit `e7df736cb75662478fd967ad32c13bad6ff8a6c7` ; validation en attente. Aucun paramètre gelé (pilotes, écuries, voitures, circuits, coefficients, règles) modifié ; aucun merge ni déploiement.


### V316 — clôture CI et audit de récupération des règles Q1/Q2 — 30 décembre 2026

- Vérification GitHub : PR #184 toujours ouverte, brouillon, non fusionnée ; tête confirmée `51f83c065af674bfe13162a3fe90015c0184a7dd`.
- CI de cette tête : V86 dependency regression run `52639266673` terminé avec succès ; V294 rain physics run `52639266714` terminé avec succès ; V295/V296 season integration run `52639266678` terminé avec succès. Les trois jobs de régression sont au statut `completed/success`.
- Le workflow V86 a également régénéré et publié les artefacts V310–V312 et V198. Cela confirme la bonne exécution de la chaîne de régression sur cette tête, mais ne constitue pas encore la validation fonctionnelle des séances Q1/Q2 qui n'existent pas dans V316.
- Audit des sources de règles : V187 définit uniquement le transfert d'un classement déjà établi vers 18 places ; V140 et V180 portent sur l'inventaire de télémétrie de qualifications réelles, pas sur les règles du jeu ; la spécification disponible `SPECIFICATIONS/REGLAGES_ESSAIS_LIBRES_REFERENCE.md` ne couvre que EL1–EL3 et les réglages. Aucun document de la branche consultée ne définit le format de progression Q1→Q2 (effectifs retenus/éliminés, éventuelle réinitialisation des chronos, ou durée).
- Décision de sûreté : ne pas inventer ces règles et ne pas coder un classement Q1/Q2 qui pourrait contredire les décisions antérieures. L'interdiction de Q3 est maintenue. Les résultats qualif explicites restent le seul contrat accepté par V316.
- Prochain travail possible sans altérer les règles : poursuivre le raccord des sources déjà approuvées au lanceur V117 et réduire les champs bloquants V264 ; pour les règles exactes Q1/Q2, il faut retrouver la spécification historique d'origine dans les archives du projet ou les échanges antérieurs avant d'implémenter la progression.
- Aucun paramètre sportif gelé modifié ; aucun merge, aucun déploiement, aucune dépense.


### V317 — raccord météo procédurale au lancement standard — 30 décembre 2026

- V264 a été corrigé : les 36 températures air/piste ne sont plus considérées comme des champs sans source. Le générateur V292 crée une météo de jeu déterministe par GP/graine ; V293 remplit les champs manquants de V117 à partir du premier tour et conserve les entrées explicites.
- V111 `POST /api/new-game/run-season`, après validation du verrou V118, utilise désormais `launch_season_v293` au lieu d'appeler directement V119. Le tableau publié inclut le rapport V293/V292 et les 18 timelines météo. Le parcours pluie V321 reste inchangé.
- Garde-fou explicite : V293 est sec uniquement et ne prétend pas intégrer la physique pluie. Le mode pluie reste séparé, avec les intensités explicites V321/V295/V296. Aucun chiffre météo externe ni paramètre sportif gelé n'a été ajouté.
- V264 compte maintenant **18 occurrences non résolues** (les pertes pit lane par GP), contre 54 auparavant. Les 36 températures sont classées `launcher_weather_binding`. Le temps de voie des stands reste non résolu : pas de valeur inventée.
- Tests adaptés : le test du manifeste vérifie le nouveau compteur et le statut météo ; le test HTTP du lancement vérifie le rapport V293/V292 sur les 18 GP.
- Workflow V86 : PYTHONPATH inclut V292/V293 et les chemins pull_request/push couvrent les deux modules. CI sur la nouvelle tête en attente ; aucun succès annoncé avant la fin.
- PR #184 reste en brouillon ; aucun merge, aucun déploiement, aucune dépense.


### V317 — raccord météo procédurale au lancement standard — 30 décembre 2026

- V264 : les 36 températures air/piste (18 GP × 2) sont désormais classées `launcher_weather_binding`, alimentées par la timeline déterministe V292/V293 et les graines V273. Les valeurs explicitement fournies restent prioritaires. Le manifeste ne compte plus que **18 occurrences non résolues** : les pertes pit lane par GP.
- V111 : après ouverture du verrou V118, `POST /api/new-game/run-season` appelle désormais `launch_season_v293` (qui délègue à V119), puis renvoie et persiste le rapport météo V293/V292 sur les 18 GP. Les tests HTTP suppriment volontairement les températures synthétiques pour vérifier la génération effective des 18 timelines.
- Garde-fou : V293 demeure sec uniquement ; le chemin pluvieux V321/V295/V296 est distinct et exige une intensité explicite. Aucun effet de pluie n'est revendiqué par le lancement standard.
- CI déclenchée sur la tête `76e23608844212675eefd94d334e146208c40bb3` : V86 run `52640585128`, V295/V296 `52640585152`, V284 `52640585179`, V235 `52640585138`, V236 `52640585168`, V290 `52640585158`. Tous sont encore en file d'attente au dernier contrôle ; aucune validation n'est annoncée.
- Commits de production : V264 manifeste `73349a5e`, test V264 `b571db81`, V111 `cd1670bf`, test HTTP `7d5b8fd0`, workflow `76e23608`. Suivis/PR mis à jour sur la même branche.
- PR #184 reste en brouillon. Aucun merge, aucun déploiement, aucune dépense. Les données sportives gelées restent inchangées.


### V318 — correction de la régression V317 et clarification météo — 30 décembre 2026

- Décision utilisateur rappelée et appliquée : la météo historique réelle n'est pas une dépendance du jeu. V292/V293 génèrent la météo de jeu de manière procédurale, déterministe et traçable ; aucune collecte ni archive météo réelle ne doit bloquer la préparation ou le lancement d'une saison.
- CI V317 inspectée : V86 échouait sur deux appels HTTP interrompus par un `NameError` ; la cause était l'absence d'import de `launch_season_v293` dans V111. V295/V296 échouait sur la même cause. Un ancien test du manifeste attendait encore 54 occurrences alors que le total corrigé est 18.
- Correction : import explicite de `launch_season_v293` dans V111 ; attente de 18 occurrences dans le test HTTP du manifeste ; README V111 corrigé pour indiquer que seules les 18 pertes pit lane restent non résolues et qu'aucune météo historique n'est requise.
- Les 18 champs pit lane restent distincts du temps d'immobilisation au stand ; aucune valeur n'est inventée. Les règles Q1/Q2 et le gel des données sportives ne sont pas modifiés.
- Validation : commits correctifs poussés sur `feature/v312-pilot-contribution-audit`. CI à relancer/contrôler sur la nouvelle tête avant toute clôture. PR #184 reste brouillon, aucun merge, aucun déploiement, aucune dépense.


### V319 — météo historique explicitement hors dépendances et réparation CI V317 — 30 décembre 2026

- Décision utilisateur confirmée : aucune donnée météo historique réelle n'est nécessaire au jeu. La météo de course est une météo de jeu générée procéduralement, déterministe et traçable via V292/V293 et les graines V273. Aucune collecte OpenF1 ou archive météo ne doit retarder le développement ou le lancement.
- Audit CI V317 : V86 et V295/V296 avaient échoué sur un import manquant de `launch_season_v293` dans V111 (NameError au POST de lancement) et sur un test HTTP obsolète qui attendait 54 champs non résolus au lieu de 18.
- Correctifs poussés : import explicite V293 dans V111 ; test du manifeste aligné sur 18 ; README V111 clarifié : les températures air/piste sont générées et non bloquantes, seules les 18 pertes pit lane restent non résolues dans V264.
- Commits : V111 import `6a3778850739fafdd725f1515dce5259ef6bc96e` ; test HTTP `64f2cf97f5bf0f6afe763e9479547d6d227ae455` ; README `8c7a80de0e8c870b6ebc6004a28bf4941f68e516`.
- CI des commits correctifs : déclenchement à contrôler sur la nouvelle tête. Aucune réussite n'est revendiquée avant les runs.
- Le verrou V118 reste en place pour les champs réellement nécessaires. La pit lane reste distincte du temps de changement de pneus ; aucun chiffre n'est inventé. Aucune règle Q1/Q2, donnée sportive gelée ou paramètre de voiture n'est modifié. PR #184 reste brouillon, aucun merge, aucun déploiement, aucune dépense.


### V320 — 18 calibrations pit lane raccordées — 30 décembre 2026

- V320 ajoute 18 valeurs circuit par circuit, en secondes, avec provenance, valeur de référence et méthode de calcul documentées pour chaque GP.
- Sémantique moteur vérifiée : V91 calcule `total_loss = config.pit_lane_loss_s + pit.tyre_change_s`. Les valeurs V320 excluent donc une immobilisation nominale de 2,5 s pour éviter de compter deux fois le changement de pneus ; le vrai `tyre_change_s` continue de dépendre du modèle d'arrêt/équipe.
- V117 prend automatiquement la calibration du GP lorsque le payload ne fournit pas `pit_lane_loss_s`. Une valeur explicitement fournie reste prioritaire.
- V264 expose les 18 valeurs, les sources et le périmètre, et reclasse les 18 champs en `launcher_calculation`. Le nombre d'occurrences non résolues passe de 18 à 0 pour ce manifeste.
- Tests V320 couvrent la présence exacte des 18 GP, la positivité, les sources et l'exclusion du temps d'immobilisation. Test V264 adapté pour vérifier les 18 valeurs.
- Aucun paramètre sportif gelé, aucun circuit, aucun pilote, aucun barème et aucune règle Q1/Q2 ne sont modifiés. PR #184 reste brouillon ; aucun merge, déploiement ou achat.
- CI V86 à surveiller après le push complet ; aucun succès n'est annoncé avant son résultat.


### V320 — correction des attentes V111 après résolution pit lane — 30 décembre 2026

- CI sur la tête V320 `3d293d05` : V86 échouait avec 655 tests réussis, 1 ignoré et 60 sous-tests réussis ; V295/V296 échouait avec 123 tests réussis et 26 sous-tests réussis. Les deux échecs avaient la même cause : le test HTTP historique V111 attendait encore 18 champs non résolus alors que V320 les avait ramenés à 0.
- Correction du test `V111/test_f1_web_service_v111.py` : attente de 0 occurrence non résolue et vérification des 18 occurrences `launcher_calculation` pour la pit lane.
- README V111 actualisé : les 18 pertes pit lane sont calculées par V320 ; le manifeste à 0 non résolu ne signifie pas que le verrou global V118 est ouvert ni que le jeu est prêt à démarrer.
- Aucun code moteur sportif, donnée gelée, règle Q1/Q2 ou paramètre de course modifié. Commit test `08d10df5`, documentation `70e0c88d`. Nouvelle CI à contrôler avant clôture. PR #184 reste brouillon, aucun merge, aucun déploiement, aucune dépense.


### V320 — test d'intégration V117 des 18 pertes pit lane — 30 décembre 2026

- Ajout d'un test d'intégration dans `V117/test_f1_season_plan_builder_v117.py` : suppression volontaire du champ `pit_lane_loss_s` des 18 entrées, construction des 18 plans complets et comparaison de chaque valeur injectée à la calibration V320 correspondante.
- Le même test vérifie qu'une valeur explicitement fournie dans le payload (33,3 s sur un GP témoin) reste prioritaire sur la calibration par défaut.
- Commit `09d1e5bf9172cb12fbab402238451de2773fa3b7`. Validation CI sur cette nouvelle tête en attente ; aucun succès annoncé avant la fin.


### V236 — réparation du PYTHONPATH après raccord V293/V117 — 30 décembre 2026

- CI V236 run `52715305096` échouait avant les tests métier : import transitif `V111 → V293 → V117 → V91`, avec `ModuleNotFoundError: f1_driver_ai_v51`. Le workflow V236 ne déclarait plus les dépendances devenues nécessaires depuis le raccord météo V293 et la calibration V320.
- Correction du workflow `.github/workflows/v236-free-practice-planner.yml` : ajout explicite de V51, V117, V119, V123, V272, V273, V275, V292, V293 et V320 au PYTHONPATH. Aucun changement de logique des essais libres ni des réglages.
- Commit `9202e28e25ff5afa419255082bb5a2087c00be74`. CI de validation à contrôler sur la nouvelle tête.


### V236 — seconde correction CI : restauration de l'archive runtime — 30 décembre 2026

- Le run V236 `52715462165` a confirmé que le premier correctif PYTHONPATH ne suffisait pas : le module `f1_driver_ai_v51.py` est stocké dans l'archive historique `F1_Race_Physics_V57_research_package.zip`, et non dans un dossier V51 versionné.
- Le workflow V236 restaure maintenant, comme V86, les sept modules/fichiers runtime requis depuis l'archive, vérifie l'intégrité ZIP et ajoute `runtime` au PYTHONPATH. Le PYTHONPATH inclut aussi les dépendances V111/V293/V117/V320.
- Commit `65a02e0ac24b006d03dde12a346aa33a2cf4644d`. Nouvelle CI à vérifier ; la première correction seule est considérée insuffisante et ne doit pas être déclarée validée.


### V236 — troisième correction CI : dépendances V91 manquantes — 30 décembre 2026

- Le run V236 `52715595216` a confirmé la restauration de l'archive runtime, puis a échoué sur un nouvel import transitif : `f1_physics_state_snapshot_v215` et le fournisseur tactique V282 utilisés par V91.
- Ajout de V215 et V282 au PYTHONPATH du workflow V236. La restauration runtime est conservée. Commit `a87db7b9ab933195dd3b2ab5608c2a34d707f7ec`.
- Cette correction reste en attente de CI ; poursuivre l'inspection si un autre import transitif apparaît, sans masquer les erreurs.


### CI — correction des dépendances et neutralisation de la météo historique externe — 30 décembre 2026

- Sur la tête `74a623cd`, V236 révélait l'import transitif V98 manquant ; V235 ne restaurait pas l'archive runtime historique ; V290 bloquait la CI sur des requêtes météo externes non garanties (OpenF1 404 pour Canada 2026 et sessions FastF1 non chargées pour Hockenheim/Nürburgring) ; V295/V86 retrouvaient un test de manifeste qui attendait 18 calculs lanceur au lieu de 36 (18 carburants + 18 pertes pit lane).
- Corrections poussées : test V111 attend 36 calculs lanceur ; V236 ajoute V98 ; V235 restaure les modules runtime de l'archive et déclare ses dépendances ; V290 conserve les tests unitaires mais retire la collecte réseau obligatoire. La collecte météo historique reste facultative et ne bloque pas la météo procédurale V292/V293.
- Commits : `6cd8ea25` (assertion), `b67da21c` (V98), `9cb8cbcd` (workflow V235), `4f163a7b` (workflow V290). Validations CI sur les nouvelles têtes à contrôler.
- Aucune règle sportive, donnée gelée, Q1/Q2, ni calcul de course modifié. Pas de Q3, pas de fusion, pas de déploiement, aucune dépense.


### Vérification CI complémentaire — V290 validé, dépendance V235 complétée — 30 décembre 2026

- Workflow V290 run `52716748899` sur commit `4f163a7b` : succès après retrait de la collecte météo historique externe obligatoire. Cela confirme que la CI vérifie les contrats sans dépendre de l'API OpenF1/FastF1 ni retarder la météo procédurale.
- V235 run `52716763057` a ensuite identifié un import transitif V98 manquant ; V98 a été ajouté à son PYTHONPATH dans le commit `a1c5b79e`. Nouvelle exécution à contrôler.
- V236 et V295/V296 sont encore en cours sur les têtes récentes ; aucune validation globale annoncée.


### V235/V236 — chaîne d'import sécurité voiture poursuivie — 30 décembre 2026

- Après l'ajout de V98, les runs V235 `52716915106` et V236 `52716915092` ont révélé l'import suivant dans la chaîne historique : `f1_safety_car_control_v87`.
- V87 a été ajouté aux PYTHONPATH des deux workflows (commits `a6553ed1` pour V236 et `2d71d534` pour V235). Les exécutions suivantes doivent confirmer si d'autres imports manquent.
- Les tests V294/V284 ont été verts sur une tête récente ; V290 a déjà validé la suppression de la collecte externe obligatoire. V235/V236/V86/V295 restent sous surveillance.


### V235/V236 — dépendance V89 ajoutée — 30 décembre 2026

- Les exécutions après V87 ont exposé le module suivant manquant : `f1_safety_car_v86_bridge_v89`.
- Ajout de V89 aux chemins Python des workflows V235 et V236 : commits `6382fbd5` (V236) et `9c2d5552` (V235). Nouvelle CI non encore terminée.
- V290 et V294/V284 ont des exécutions récentes réussies. Les workflows de tests V235/V236 continuent de révéler des dépendances transitives de l'ancien moteur ; continuer à les résoudre jusqu'à exécution réelle des tests, sans prétendre que le moteur est validé.


## Relevé horaire — 30 décembre 2026, 10h53 Europe/Paris

**Avancement global conservé : 76 %** · **Delta : +0 point**. Les corrections de provenance V320 et la validation CI sont terminées, mais elles ne clôturent pas les blocages fonctionnels de préparation de saison.

### Livraison et vérifications de cette exécution
- V320 : correction de l'URL officielle du pit-stop summary Nürburgring 2020 vers l'événement Eifel (le slug Tuscan était erroné), commit source `6cce6687e3063da4c6dfd5e5d20bcd6eb3775e01`.
- Test de non-régression de provenance ajouté, commit `a180a387369ee0be83f448bca60bc207114fa1c8`.
- V117 consomme les 18 pertes pit lane V320 lorsqu'une valeur n'est pas fournie ; les valeurs explicites restent prioritaires. V264 rapporte 0 champ non résolu pour le seul contrat V117. Le verrou global V118 reste fermé.
- V86 sur la tête `a180a387` : **658 tests réussis, 1 ignoré, 60 sous-tests réussis** ; GitHub Actions run [52724837375](https://github.com/arnorafter/jeu-f1/actions/runs/52724837375).
- V235 run [52724837316](https://github.com/arnorafter/jeu-f1/actions/runs/52724837316), V236 [52724837499](https://github.com/arnorafter/jeu-f1/actions/runs/52724837499), V284 [52724837252](https://github.com/arnorafter/jeu-f1/actions/runs/52724837252), V294 [52724837202](https://github.com/arnorafter/jeu-f1/actions/runs/52724837202), V290 [52724837234](https://github.com/arnorafter/jeu-f1/actions/runs/52724837234) et V295/V296 [52724837329](https://github.com/arnorafter/jeu-f1/actions/runs/52724837329) : **tous success**.
- Audit GPS V198 relancé et archivé par V86 : 48 événements candidats sur 18 circuits ; 35 comparaisons point par point, 23 accords et 12 désaccords ; 12 événements sans centerline et 5 sans tour apparié ; **0 dépassement confirmé**. Politique diagnostique conservée : aucun passage n'est promu sur la base de cet audit.

### État fonctionnel non clôturé
- V118 reste `ready_for_simulation=false` : conversion pilote-vers-secondes et politique d'incidents/Safety Car de production manquantes ; géométrie, réglages, stratégie pneus et météo/Safety Car encore partielles.
- Q1/Q2 ne sont pas encore générées : le nombre de pilotes retenus/éliminés, les durées et le traitement des chronos ne sont pas définis dans les spécifications présentes. Aucun format ni Q3 ne sera inventé.
- V113 ne construit pas encore le payload V117 complet.
- PR #184 reste ouverte, en brouillon et non fusionnée. Comparaison avec sa base réelle `feature/v302-readiness-chrono-audit` : 158 commits en avance, 0 en retard. Aucun déploiement, paiement ou dépense.

### Prochaine action
Examiner les 12 désaccords GPS (et les 12 cas sans centerline / 5 sans appariement) comme diagnostics de qualité des sources, sans modifier la physique ni les règles. Ensuite poursuivre uniquement les raccordements fonctionnels disposant de règles validées.

### Dépendances de fusion — contrôle complémentaire du 30 décembre 2026

La PR #184 est une PR empilée, pas une livraison directement basée sur `main` :
- #184 cible `feature/v302-readiness-chrono-audit` (tête de #183).
- #183 cible `feature/v321-v119-rain-launch` (tête de #182).
- #182 cible `feature/v295-season-rain-integration` (tête de #177).
- #177 cible `feature/v294-rain-slick-physics` (tête de #176).
- #176 cible `feature/v293-season-weather-binding` (tête de #175).
- #175 est elle-même ouverte en brouillon sur `feature/v292-procedural-weather`.

Les PR #175, #176, #177, #182 et #183 sont ouvertes en brouillon. #182 et #183 sont actuellement non fusionnables. Une fusion isolée de #184 n'atteindrait pas `main`. Aucun rebase, retargeting ou merge de PR parente n'a été tenté. Il faut traiter la pile dans l'ordre et revalider chaque tête.

### Correctif amont V290 — 30 décembre 2026, 10h58 Europe/Paris

- Sur la branche parente `feature/v295-season-rain-integration` (PR #177), le workflow V290 rendait encore obligatoire une collecte de météo historique réelle. Conformément à la décision utilisateur, cette collecte réseau a été retirée du chemin CI ; les tests du contrat V290 restent obligatoires et la météo du jeu demeure procédurale V292/V293.
- Commit `3ad8a08a5bd077123461810d3f3d9a182b322bc3`.
- Sur cette tête, V290 run [52725764354](https://github.com/arnorafter/jeu-f1/actions/runs/52725764354), V235 [52725764216](https://github.com/arnorafter/jeu-f1/actions/runs/52725764216), V236 [52725764283](https://github.com/arnorafter/jeu-f1/actions/runs/52725764283), V284 [52725764388](https://github.com/arnorafter/jeu-f1/actions/runs/52725764388), V294 [52725764396](https://github.com/arnorafter/jeu-f1/actions/runs/52725764396) et V295/V296 [52725764260](https://github.com/arnorafter/jeu-f1/actions/runs/52725764260) : **success**.
- V86 run [52725764219](https://github.com/arnorafter/jeu-f1/actions/runs/52725764219) est encore en cours ; ne pas annoncer la validation complète de la PR #177 avant sa fin.
- La pile reste désynchronisée : comparaison #182/base #177 = 27 commits en avance et 14 en retard ; #183/base #182 = 123 en avance et 8 en retard ; #184/base #183 = 162 en avance et 0 en retard. Aucun rebase, retargeting ou merge tenté.
- Aucun historique météo réel n'est requis pour le jeu ; aucune règle sportive, donnée gelée ou calibration de course n'a été modifiée.

### Clôture CI de la branche parente #177 — 30 décembre 2026, 10h59 Europe/Paris

Le dernier workflow en attente sur `feature/v295-season-rain-integration` est terminé : V86 run [52725764219](https://github.com/arnorafter/jeu-f1/actions/runs/52725764219) **success**, avec **579 tests réussis, 1 ignoré et 22 sous-tests réussis**. Le rapport GPS V198 reconfirme 48 événements candidats, 35 comparaisons, 23 accords, 12 désaccords, 12 événements sans centerline, 5 sans tour apparié et 0 dépassement confirmé.

Les sept contrôles de cette branche sont maintenant verts : V86, V235, V236, V284, V290, V294 et V295/V296. PR #177 reste en brouillon car elle dépend de #176 ; aucune fusion n'a été effectuée. La météo historique réelle reste facultative ; aucune donnée météo historique n'est requise pour le jeu.

## Réconciliation finale V301/V321, readiness V302 et audit V312 — 30 décembre 2026

- #182, #183 et #184 ont été synchronisées avec leurs bases respectives ; GitHub les signale mergeables. La chaîne conserve V301 pour la comparaison appariée de pluie et V321 pour le lancement de saison.
- V302 : la géométrie des 18 circuits est maintenant classée disponible avec réserves explicites ; les simplifications neutres V40 restent mentionnées. Le test V302, V86 et V295/V296 de la tête #183 `f96dde31` sont tous success.
- V312 : le rapport de contributions était désynchronisé du rebuild de la matrice V310. Le workflow V86 régénère désormais V310 puis V312, exécute la suite intégrée et publie les deux fichiers diagnostiques ; le commit généré a été poussé sur la branche PR #184 (HEAD `9f8817ac`). La suite V86 a passé son bloc de tests ; l'audit GPS V198 poursuit son exécution.
- V295/V296 sur l'ancien HEAD a échoué uniquement sur la comparaison exacte du rapport V312 obsolète. Le workflow V295 inclut maintenant le test V310 et se déclenche sur les changements V310 ; une nouvelle validation est déclenchée par ce commit.
- PR #175, #176, #177, #182 et #183 sont mergeables ; leurs validations principales sont vertes. La racine de la pile reste cependant PR #165 : branche 371 commits en avance et 10 en retard sur `main`, donc pas de livraison directe sur `main` sans traiter cette divergence. Aucun merge n'a été exécuté.
- Aucun déploiement, paiement ou dépense. Q1/Q2 uniquement ; aucune Q3. Aucune règle sportive gelée ni calibration physique modifiée.


### Résultats finaux CI sur HEAD e2f5de19 — 30 décembre 2026

- V235, V236, V284, V290, V294, V295/V296 et V86 : **tous success**.
- V86 : **668 tests réussis, 1 ignoré, 65 sous-tests réussis** ; job intégré, upload V310/V312, audit GPS V198 et artefact tous terminés avec succès.
- V295/V296 : **154 tests réussis et 51 sous-tests réussis**.
- V198 : 18 circuits, 48 événements candidats, 35 comparaisons position/GPS ; 23 accords inter-sources, 12 désaccords ; 12 événements sans centerline et 5 sans tour apparié ; **0 dépassement confirmé**. Audit strictement diagnostique, aucune promotion de passage.
- V310 et V312 ont été reconstruits à partir des sources, puis les deux JSON dérivés ont été commités sur la branche PR #184. V295 teste maintenant aussi le contrat V310 et se déclenche sur les changements V310.
- Les PR #182/#183/#184 sont mergeables. La PR #184 cible toujours la branche #183, pas `main`. La racine #165 reste divergée de `main` (+371/-10) ; aucune fusion vers `main` n'est annoncée.


## Fusion effective de PR #184 — 30 décembre 2026

- PR #184 est maintenant **merged** dans sa branche cible `feature/v302-readiness-chrono-audit` (PR #183), merge commit `e929c982bb46a75ee8c8960953bcc9215217bb5d`.
- Le code intégré comprend V312/V314/V315/V320, le lanceur pluvieux V321, le maintien de V301 pour la comparaison appariée, le correctif V302 et les rapports V310/V312 synchronisés.
- Validation avant fusion sur HEAD #184 `62b6780c` : V86, V235, V236, V284, V290, V294 et V295/V296 tous success ; V86 668 tests réussis, 1 ignoré, 65 sous-tests ; V295/V296 154 tests, 51 sous-tests.
- L'audit V198 a terminé : 48 candidats, 35 comparaisons, 23 accords, 12 désaccords, 0 dépassement confirmé.
- PR #183 est maintenant actualisée par le merge et ses workflows de régression sont relancés. Elle cible la branche #182 ; aucun merge vers `main` n'a été réalisé. La racine #165 reste divergée de `main` (+371/-10).
- Aucun déploiement, paiement ou dépense. Règles sportives gelées préservées ; Q1/Q2 uniquement, aucune Q3.


## Exécution du 30 décembre 2026 — audit V302 et régressions

- Branche de travail : `feature/v302-readiness-chrono-audit`, PR #183 vers `feature/v301-v119-rain-launch`. PR #183 est ouverte et GitHub la signale mergeable; aucun merge effectué.
- Sur le commit `e1dca098`, les workflows ciblés V86, V235, V236, V284, V290, V294 et V295/V296 ont tous terminé avec succès.
- Audit de couverture : le nouveau test `V302/test_readiness_pace_audit_v302.py` n'était pas inclus dans la commande de la régression V86. Ajout effectué dans `.github/workflows/v86-dependency-regression.yml`.
- Nouvelle exécution V86 déclenchée sur `f6820aba` (run 52742921160). Au dernier contrôle : installation des dépendances en cours; la suite intégrée n'a pas encore démarré. Ne pas annoncer V86 finalisé sur ce nouveau commit avant le résultat.
- La suite V86 contient également V312, V303/V304/V305, V306/V307/V308/V309/V310/V311 et les ponts V314/V315/V320. V312 reste diagnostic uniquement : aucun coefficient ni réglage sportif modifié.
- V301 est conservé pour la comparaison appariée; le lanceur pluvieux reste V321. Q1/Q2 uniquement; aucune Q3.
- Aucun merge, déploiement, paiement ou dépense. Les validations restent sur les branches de travail.


## Exécution complémentaire — 30 décembre 2026, 13h20 (Europe/Paris)

- V86 du commit `f6820aba34ab9893e9cb335e2cfbaaa7c0864e28` terminé **success**. Étapes intégrées réussies : restauration des modules historiques, installation du runner, régression moteur/Safety Car/V92/V93, génération des diagnostics V310/V312, récupération des sources GPS V190/V192 et audit V198. L'étape de commit des diagnostics a été ignorée car aucun changement n'était à enregistrer.
- Contrôle V302 : l'audit vérifie 18 chronos neutres dans l'ordre officiel et distingue correctement rythme de base et rythme individuel non calibré. Renforcement réel des tests : cas de liste incomplète, ordre incorrect, booléen, texte, zéro et valeur négative.
- Nouveau commit de tests : `0539cbe35f616794b125b62289411acab91134ae`. Les workflows ciblés V86, V235, V236, V284, V290, V294 et V295/V296 ont été relancés sur ce commit ; résultats encore en attente à l'heure du relevé. Ne pas considérer le test renforcé comme validé avant la fin du run V86.
- PR #183 reste ouverte ; aucune fusion vers sa branche cible ni vers `main`. Aucun déploiement, paiement ou dépense.
- Règles gelées conservées : qualifications Q1/Q2 uniquement ; aucune Q3 ; aucun coefficient sportif ajouté.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 30/12/2026 13h20 | 76 % | +0 pt | Renforcement des tests V302 ; commit 0539cbe ; CI complète relancée, résultats en attente |


## Exécution complémentaire — 30 décembre 2026, 13h27 (Europe/Paris)

- V86 du commit `0539cbe35f616794b125b62289411acab91134ae` terminé **success** ; les six autres workflows ciblés V235/V236/V284/V290/V294/V295-V296 ont également terminé **success** sur ce commit.
- Audit d'intégration API : découverte d'un défaut réel dans `GET /api/new-game/readiness`. Le serveur V111 reconstruisait une ancienne table de statut après avoir appelé V118 : elle marquait à tort les distances et le carburant comme en développement et décrivait les incidents/Safety Car comme aléatoires, alors qu'aucune politique de production n'est approuvée. Le nouvel overlay V302 n'était donc pas exposé par l'API publique.
- Correction : l'endpoint appelle désormais directement `build_new_game_readiness_v302()`. Le test HTTP vérifie la version V302, les 18 chronos neutres et distances/carburant disponibles, le rythme pilote non calibré, la politique incident manquante, l'absence de statut aléatoire et le maintien du verrou de simulation. README V111 actualisé.
- Commits : `6b9ecbf` (endpoint), `a3cccfe` (test HTTP), `8f1b458` (documentation). CI complète relancée sur les nouveaux commits ; résultats du commit final `a3cccfe` en attente à ce relevé.
- Le verrou reste fermé : aucune simulation lancée, aucune politique incident/Safety Car inventée. Aucun coefficient ou règle sportive modifié ; Q1/Q2 uniquement, aucune Q3.
- PR #183 ouverte ; aucune fusion, aucun déploiement, aucun paiement ni dépense.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 30/12/2026 13h27 | 76 % | +0 pt | API publique raccordée à V302 ; test HTTP et doc ; CI finale en cours |


## Exécution complémentaire — 30 décembre 2026, contrôle du verrou de lancement V302

- Vérification rétrospective : les sept workflows ciblés V86, V235, V236, V284, V290, V294 et V295/V296 ont tous terminé **success** sur le commit `a3cccfe39127da721f974d13c81efc928f4c8aac`. La correction de l'endpoint de lecture readiness est donc couverte par cette série.
- Défaut supplémentaire identifié dans `V111/f1_web_service_v111.py` : les routes POST `/api/new-game/run-season` et `/api/new-game/run-rain-season` utilisaient encore V118 comme garde, alors que GET readiness exposait V302. Risque d'écart entre le statut affiché et le contrôle de lancement.
- Correction : les deux routes de lancement utilisent maintenant `build_new_game_readiness_v302()`. Les tests HTTP associés ont été migrés vers ce même builder : refus à 423 tant que V302 est incomplet, vérification que le fichier de saison n'est pas créé, contrôle du payload avant le gate, et scénarios d'exécution uniquement lorsque le gate est explicitement ouvert.
- Commits : `b8032bb053c56117a3e54f9e34f3d553a81a4095` (alignement du code), puis `659a1792af50bb5a55015e5b21b21ae687a3583f` (tests HTTP).
- La CI de cette nouvelle correction est en attente ; le seul run observé à ce stade est V295/V296 sur le commit code `b8032bb`, encore queued. Aucun résultat de validation n'est revendiqué pour `659a179`.
- Aucun lancement de simulation, aucune politique incident/Safety Car inventée, aucune règle sportive ou calibration modifiée. Q1/Q2 uniquement ; aucune Q3. Aucun merge, déploiement, paiement ou dépense.
- Avancement maintenu à 76 % (+0 pt) : correction d'intégration utile, mais le bloc readiness n'est pas déclaré fermé avant validation CI complète.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 30/12/2026 — contrôle complémentaire | 76 % | +0 pt | Garde des deux routes de lancement alignée sur V302 ; tests HTTP adaptés ; CI en attente |


## Exécution complémentaire — 30 décembre 2026 — contrôle des invariants readiness V302

- État réel au démarrage : branche `feature/v302-readiness-chrono-audit`, HEAD précédent `34c371e448700b34c5ecbfd735a57f51845efff7`. Les sept workflows ciblés étaient tous terminés avec succès sur ce SHA ; PR #183 ouverte, non fusionnée.
- Audit du code : V118 construit 11 catégories à partir des sources validées ; V302 remplace explicitement les états de géométrie, chronos neutres, rythme pilote, distances, carburant, réglages, stratégie pneus, météo/Safety Car et politique incident. Les listes `missing_categories`, `partial_categories` et `development_categories` sont recalculées depuis les statuts finaux.
- Vérification des dépendances : V272 fournit les 18 distances ; V282/V119/V91 raccordent le carburant ; V130/V132/V275 fournissent les 18 chronos neutres ; V284–V295 couvrent la stratégie slick et la réponse pluie partielle ; V292/V293/V321 raccordent la météo de saison. Le rythme individuel pilote n'a pas de calibration approuvée ; aucune politique de production incidents/Safety Car n'est raccordée.
- Aucun défaut de logique actuellement démontré dans le calcul des listes. Point de fragilité préventivement couvert : les tests précédents ne vérifiaient pas que chaque catégorie issue de V118 était représentée exactement une fois, ni que les index de statuts correspondaient aux checks finaux.
- Test de contrat ajouté dans `V302/test_readiness_overlay_v302.py` : couverture exacte des 11 catégories, unicité, vocabulaire de statuts, cohérence des trois index, maintien de `ready_for_simulation=false`, `simulation_started=false` et de la politique fail-closed. Commit `8951e61975a636be3620513f7934b72211f5220a`.
- CI sur le nouveau commit à contrôler ; aucun succès n'est revendiqué avant la fin des workflows.
- Readiness toujours fermé : aucun lancement ni simulation ; aucune règle sportive, coefficient, calibration ou politique d'incidents inventée. Q1/Q2 uniquement ; aucune Q3. Aucun merge, déploiement, paiement ou dépense.
- Avancement général maintenu à **76 % (+0 pt)** : renforcement de robustesse et de non-régression, sans clôture d'un bloc fonctionnel.

| Date | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 30/12/2026 — audit V302 | 76 % | +0 pt | Invariants de couverture des catégories readiness ajoutés ; commit `8951e619` ; CI en attente |


## Rectification de l'indicateur global — 30 décembre 2026

- Rectification : les **76 %** repris dans les derniers relevés étaient un ancien chiffre du tableau de bord daté du 26/12/2026. Ils n'ont pas été recalculés à partir du tableau maître actuel et ne justifiaient donc pas une baisse du niveau global.
- Le dernier niveau de référence communiqué par l'utilisateur est **81 %**. Il est rétabli comme référence de pilotage ; aucun recalcul arithmétique n'est revendiqué ici.
- Rappel de méthode du classeur maître : Fait = 100 %, En cours = 50 %, Non commencé = 0 %. Cet indicateur mesure la définition/validation des tâches, pas la quantité de code écrite ni le nombre de tests CI.
- Les travaux d'audit API, readiness et tests V302 améliorent la fiabilité technique, mais ne ferment pas à eux seuls une tâche métier du tableau maître. Ils ne doivent donc ni diminuer le cumul historique ni créer artificiellement des points.
- Pour dépasser 81 %, il faut clôturer une ou plusieurs tâches identifiées du tableau maître, avec critères de sortie satisfaits et preuve vérifiable ; puis recalculer le même indicateur à partir des statuts réels, en conservant son dénominateur.
- À ne plus faire : mélanger le statut de préparation à la simulation (V302), l'avancement logiciel et l'indicateur global de pilotage dans un seul pourcentage.

| Date | Cumul de référence | Delta | Rectification |
|---|---:|---:|---|
| 30/12/2026 | 81 % | +0 pt | 76 % reclassé comme ancien relevé du 26/12 ; référence utilisateur 81 % rétablie sans recalcul fictif |


## Relevé de reprise — 30 décembre 2026, 14hxx (Europe/Paris)

- HEAD vérifié avant cette mise à jour : `d1e75b7772999ced9cf5f461eb0548d4d8458dc8`, branche `feature/v302-readiness-chrono-audit`, PR #183 toujours ouverte et non fusionnée.
- Les sept workflows de validation sur ce HEAD sont terminés en succès : V86, V235, V236, V284, V290, V294 et V295/V296. Cela valide le commit précédent, pas les modifications documentaires de ce relevé.
- Synchronisation de la tâche 54 avec les livraisons réellement présentes sur cette branche : V210 (séquence et faux départ), V214 (pont V161/V212), V216 (orchestration V91 → départ → course), V217/V218 (registre des incidents observés). Le statut reste **partiel** : les modèles V91 et V161/V212 ne sont pas causalement couplés à chaque pas de temps ; les incidents ne reçoivent aucun effet sportif faute de politique validée.
- Correction du référentiel : les descriptions précédentes qui affirmaient qu'aucun tour de formation physique ni aucune règle de réaction n'existaient étaient devenues obsolètes après V216. Les preuves et la limite résiduelle sont maintenant distinguées.
- **Avancement global : 81 % conservés · delta +0 pt.** Cette mise à jour corrige le suivi logiciel, mais ne clôt pas une tâche métier du classeur.
- Aucun changement de règle sportive, aucun Q3, aucune simulation déclenchée, aucune fusion, aucun déploiement et aucune dépense.


### Complément de livraison — 30 décembre 2026, 14hxx

- V216 : correction de la documentation pour distinguer les états physiques V91 transférés à la course du format de snapshot V215, qui n'est pas appelé par l'orchestrateur.
- V216 : nouveau test de régression qui intercepte les deux appels moteur et vérifie, pour chacune des 18 voitures, que l'état V91 exact de fin de formation est celui transmis au départ de la course (état complet, carburant, composé et moteur).
- Le test est intégré au fichier de tests V216 déjà inclus dans la suite V295/V296. Le workflow V86 sur le nouveau HEAD est en file d'attente ; aucun résultat n'est revendiqué avant son achèvement.
- Tâche 54 toujours partielle en raison de l'absence de couplage causal V91 ↔ V161/V212 à chaque pas de temps et de politique d'effets incidents validée.
- Avancement global conservé à **81 % · +0 pt** : amélioration de preuve logicielle, pas clôture de tâche métier. Aucune simulation lancée, aucune règle modifiée, aucune fusion, aucun déploiement, aucune dépense.


## Simplification validée — tour de formation V216 — 30 décembre 2026

- Décision utilisateur : conserver deux calculs séparés. V161/V212 gèrent le mouvement et les trajectoires ; V91 fait évoluer pneus, carburant et moteur une seule fois sur le tour.
- Correction V216 : l'écart de durée V91/V212 reste enregistré pour diagnostic, mais l'égalité artificielle à 1 microseconde ne bloque plus le départ. La longueur de circuit et la couverture exacte des 18 voitures restent contrôlées.
- Le transfert exact de l'état physique final V91 (état complet, carburant, composé, moteur) vers les entrées de course est conservé.
- Test de régression ajouté : un écart de durée entre les deux modèles n'empêche plus le départ et l'état physique V91 reste la base de reprise.
- Aucun coefficient, aucune règle sportive et aucune physique nouvelle introduits. Aucune simulation utilisateur lancée ; test automatisé uniquement. PR #183 laissée ouverte, aucune fusion, aucun déploiement, aucune dépense.
- Avancement global : **81 % · +0 pt**. La tâche 54 reste à vérifier sur l'ensemble de ses critères ; cette simplification retire un verrou technique non nécessaire mais ne clôt pas à elle seule les éléments incidents et classement encore à démontrer.


## Confirmation du calcul physique par tour en course — 30 décembre 2026

- Demande utilisateur : appliquer la même simplicité en course ; calcul des pneus et du carburant une fois par tour.
- Audit V91 : la boucle parcourt chaque tour et chaque voiture, appelle une seule fois `simulate_integrated_lap`, puis met à jour carburant, pneus et moteur. Le registre `physics_ledger` conserve une ligne par voiture/tour.
- Audit V101 : le parcours événementiel suit également un appel physique par voiture et par tour. L'arrêt aux stands intervient après le calcul du tour et change le composé ; il ne relance pas la physique de ce tour.
- Ajout d'une régression V216 : 18 voitures × 4 tours = 72 lignes physiques exactement, aucun doublon de couple voiture/tour ; le composé enregistré sur le tour d'arrêt est celui d'avant le changement de pneus.
- Aucun coefficient ni règle sportive modifié. Avancement global maintenu à **81 % · +0 pt** ; validation CI à venir. Aucun merge, déploiement, simulation utilisateur ou dépense.


## Correction du test V216 après retour CI — 30 décembre 2026

- La CI V86 sur le commit `10fc307cc204e2fb6e7f6dd7177f4cb101907489` a révélé une erreur dans l'assertion du test, pas dans le moteur physique : le test utilisait `old_compound`, alors que l'événement V91 expose `compound_before`.
- Correction limitée au nom du champ dans `V216/test_f1_formation_race_orchestration_v216.py`. Aucun changement du moteur, de la fréquence de calcul, des pneus, du carburant ou des règles.
- Commit correctif : `64feb5b485f474e739886d3135b7328f131e6d1b`. La CI de ce nouveau HEAD doit encore confirmer le correctif ; aucun succès n'est présumé.
- Avancement global : **81 % · +0 pt**. PR #183 reste ouverte/non fusionnée. Aucun déploiement, aucune simulation utilisateur et aucune dépense.


## Correction du statut de raccord des réglages — 30 décembre 2026

- Vérification du chemin réel : l'interface V113 conserve les huit valeurs explicites des trois pilotes de l'équipe pour les 18 GP (54 fiches). V119 délègue à V257 lorsque `player_setups_by_gp` est fourni ; V257 complète les 15 pilotes adverses via V254, puis appelle V253 pour calculer et attacher les malus RACE aux 18 voitures avant le moteur V103/V91.
- La calibration moteur V251 est présente et contient 216 enregistrements approuvés ; les snapshots V248/V249/V250 sont lus par V244. Aucun optimum n'est exposé à l'interface ni aux IA.
- Défaut réel corrigé dans V246 : son statut déclarait encore `V253_AVAILABLE_NOT_BOUND_TO_V119` et affirmait que le malus n'était jamais appliqué, ce qui contredisait le raccord effectif V119 → V257 → V253. Le statut indique maintenant la capacité réellement raccordée et ne déclare le malus appliqué que lorsque la réponse V119 confirme la préparation des 18 pilotes.
- Tests V246 renforcés pour distinguer une réponse d'essais libres (raccord disponible, mais non appliqué à cette réponse) d'une validation V119 ayant effectivement préparé les réglages des 18 pilotes.
- Commits : `4b092a00d85f4ea7682f575c9246c3f5a35aba02` (correction), `f76492a3a29d5b902ac1133d6d743355021fa664` (tests).
- La tâche réglages reste en développement dans V302 : les essais libres produisent des indications, mais leur résultat n'est pas automatiquement transformé en valeurs choisies dans les 54 fiches. Cette limite est distincte du raccord de calcul des malus en course, désormais confirmé dans le chemin V119.
- Validation CI des commits de correction à contrôler ; aucun succès n'est présumé. Avancement global conservé à **81 % · +0 pt** : correction d'un statut logiciel erroné, sans clôture de la tâche métier complète.
- Aucun changement de règle sportive, aucun coefficient ajouté, aucune simulation lancée, aucune fusion, aucun déploiement, aucun paiement ni dépense. Q1/Q2 uniquement ; aucune Q3.

| Date | Cumul de référence | Delta | Chantier / preuve |
|---|---:|---:|---|
| 30/12/2026 — correction V246 | 81 % | +0 pt | Statut V253/V257/V119 corrigé ; commits `4b092a00`, `f76492a3` ; CI à confirmer |


### Précision documentaire — raccord V253/V257/V119 — 30 décembre 2026

- Le README V253 a été corrigé : il indiquait encore que le contrat HTTP/UI devait être raccordé, alors que V113 fournit les 54 fiches explicites et que V119 délègue à V257, lequel appelle V253.
- La documentation distingue maintenant la saisie manuelle des réglages, les indications d'essais libres V236 (non injectées automatiquement dans les champs) et l'application effective des malus RACE après validation des 18 pilotes.
- Commit documentaire : `ddcaf09f279527687cd5334de8afeda974c4de9b`.
- Les workflows déclenchés par le commit de code `e609d0257c30de10203505f9ae179a898649ebc7` : V235 et V294 terminés avec succès ; V86, V236, V284, V290 et V295/V296 encore en cours au dernier contrôle. Le commit documentaire ultérieur n'a pas modifié le code.


## Relevé de progression — 30 décembre 2026, 19h00 (Europe/Paris)

**Avancement global de pilotage : 82 %** · **référence précédente : 81 %** · **delta reconnu : +1 point**.

Cette progression reconnaît la livraison fonctionnelle du parcours de réglages :
- 54 fiches pilote/GP prises en charge (3 pilotes × 18 GP).
- 432 valeurs humaines contrôlées (8 paramètres par fiche).
- Huit plages d'ingénieur finalisées par fiche ; les valeurs restent saisies manuellement par le joueur et doivent appartenir aux plages.
- Raccord V113 → V119 → V257 → V253 : le malus RACE est calculé et appliqué aux chronos de course des 18 pilotes après validation des choix.
- Les tests V253/V257/V119 et le workflow V322 ont réussi sur le HEAD précédent `75d177d991e6b49f3c2eb4d7dbc01f12ee008087`. Le nouveau correctif d'interface ci-dessous a ses workflows en cours ; ne pas le déclarer validé avant leur conclusion.

### Travail lancé dans cette exécution — clarification de l'interface
Le texte de V113 présentait encore les réglages comme non intégrés aux performances, alors que le chemin V253 les applique déjà en course. Quatre passages ont été corrigés pour distinguer :
- les chronos de référence par portions (qui ne comprennent pas le malus RACE) ;
- le potentiel voiture moteur/châssis ;
- le malus RACE réellement appliqué par V253 ;
- la contribution chronométrique individuelle du pilote, qui reste à intégrer.

Commit : `73a9d3a684fdc154d69a6f69ea9a1f26ffb142d4`.
PR : [#185](https://github.com/arnorafter/jeu-f1/pull/185), toujours ouverte en brouillon, non fusionnée et non déployée.
Workflows déclenchés sur ce commit : V322 run [52818535927](https://github.com/arnorafter/jeu-f1/actions/runs/52818535927) et V235 run [52818536019](https://github.com/arnorafter/jeu-f1/actions/runs/52818536019), en cours au moment de ce relevé.

### Prochaine tâche
Compléter la contribution chronométrique individuelle du pilote au calcul de performance, sans toucher aux pondérations validées (voiture 10 %, réglages 45 %, pilote 45 %), puis construire un test de bout en bout comparant des choix de réglages distincts sur une même voiture/GP et démontrant que seul le malus validé modifie le chrono. Le test des valeurs réelles sera effectué directement dans les courses par le joueur.

Aucune règle sportive, aucun coefficient gelé, aucune qualification Q1/Q2, aucun calendrier ni aucune donnée historique n'ont été modifiés. Q3 reste exclue. Aucune fusion, aucun déploiement, aucune dépense.


### Correctif de cohérence API/UI — 30 décembre 2026, 19hxx

- Le run V235 `52818536019` a échoué sur un test d'écran qui exigeait l'ancien message « ne sont pas encore appliqués ». Le code de course V253 était déjà raccordé ; c'était le test et la formulation historique qui étaient obsolètes.
- Correction du texte de l'écran V113, de la valeur `usage_policy` de l'API V111 et de l'assertion du test V235. Le contrat précise désormais que les recommandations initiales restent provisoires, tandis que les valeurs de course choisies par le joueur sont appliquées via V253.
- Commits : `73a9d3a684fdc154d69a6f69ea9a1f26ffb142d4` (écran), `5af8d03fac297e244b00219fe90acb8c623660d1` (API), `752b2945783371808b5fa2b514970391fe65b71f` (test).
- Le correctif du test est poussé sur la branche PR #185 ; les nouveaux contrôles V235/V322 doivent encore être observés sur le HEAD final avant validation.
- Avancement de pilotage maintenu à **82 %**. Le delta +1 pt de la livraison des 54 fiches est conservé ; le correctif de cohérence ne crée pas un point supplémentaire.
- Prochaine tâche : contribution chronométrique individuelle du pilote, en conservant les pondérations validées voiture 10 % / réglages 45 % / pilote 45 %. Ne jamais introduire Q3 ; qualifications Q1/Q2 uniquement.

## Travail demandé — points 1 et 2 : chronométrie pilote puis combinaison des trois contributions — 30 décembre 2026

### Point 1 — état technique établi
- Le calcul candidat existe déjà en V304 : 18 profils, six traits chronométriques FP/FM/VR/VL/AP/AM, note neutre 75, coefficients V2 totalisant 0,009 s par point/événement. Les réflexes R sont exclus du chrono.
- V311 construit une matrice diagnostique de 18 pilotes × 18 GP (324 lignes) depuis les expositions V310 ; V312 décompose ces contributions ; V314 peut appliquer une contribution par tour à une grille de 18 voitures en mode opt-in.
- Ce chemin n'est pas encore autorisé en production : V304 qualifie ses coefficients de baseline de travail non définitivement gelée ; V310 qualifie les expositions de diagnostiques ; V314 exige explicitement un opt-in ; surtout V303/V171 signalent qu'aucune source approuvée des six notes directes n'est jointe au roster. Il existe donc une contradiction de provenance entre le jeu de notes V304 et le verrou de source V303. Je ne transforme pas silencieusement le candidat V2 en calibration approuvée.
- Aucun score pilote, coefficient ni pondération n'a été changé.

### Travail concret livré
- Le workflow .github/workflows/v322-engineer-setup-ranges.yml déclenche maintenant aussi les tests V304, V311, V312 et V314, avec les chemins et dépendances Python nécessaires.
- Commit : ff48b82fb11820e3c86dcfc1032e580157fbb337.
- Exécutions sur ce commit au moment du relevé : V322 run 52820925108 et V236 run 52820925459 en cours ; V235 run 52820925211 et V86 run 52820924922 en attente. Aucun succès final n'est revendiqué à ce stade.

### Point 2 — combinaison 10 % / 45 % / 45 %
- Les trois poids validés restent voiture 10 %, réglages 45 %, pilote 45 %.
- Je n'ai pas ajouté de formule de pondération : les modules existants exposent des secondes par tour et des malus de réglage, mais le dépôt ne fournit pas encore de contrat de normalisation/combinaison approuvé qui permette d'appliquer ces trois pourcentages sans changer implicitement l'échelle des contributions. Un test de bout en bout fondé sur une formule inventée donnerait une fausse validation.
- Le test V253 prouve déjà l'effet du malus de réglage sur le vrai chemin de course V103/V91 ; V314 teste isolément l'effet candidat pilote sur une grille. Il reste à écrire le test combiné après résolution du verrou de provenance pilote et récupération de la formule exacte des poids.

### Statut / suite
- Point 1 : calcul candidat et pont diagnostique existants ; validation de provenance et activation en production bloquées.
- Point 2 : tests isolés disponibles ; test combiné pondéré bloqué par l'absence de contrat de normalisation vérifiable.
- Progression globale : maintenue à 82 % ; aucun point supplémentaire attribué pour une activation de production qui n'a pas eu lieu.
- Aucun changement des règles Q1/Q2, aucune Q3, aucun coefficient gelé, aucune fusion ni aucun déploiement.

### Résultats CI complémentaires — 30 décembre 2026, 20hxx
- Le job V322 du commit ff48b82 a terminé avec succès : les tests V304/V311/V312/V314 ajoutés au workflow ont exécuté **22 tests réussis, 0 échec**. Cela valide le calcul V2 candidat, la matrice 18×18, sa décomposition et le pont opt-in sur une grille de 18 voitures — pas son autorisation de production.
- V235 run 52820925211 : success ; V236 run 52820925459 : success.
- V86 run 52820924922 était encore en cours lors du contrôle. Ces exécutions portent sur le commit ff48b82 ; le HEAD a ensuite avancé avec le seul ajout de suivi 924ea931aae630b74f881e97a4dc4af5b8f6110b.
- Aucun point supplémentaire : le résultat positif confirme le sous-système candidat, mais ne résout ni le statut de provenance V303, ni la validation de calibration V2, ni la formule combinée des poids.

## Recherche de provenance pilote et formule des poids — 30 décembre 2026, 20hxx

### Contrôle du dépôt et CI
- Branche contrôlée : `feature/v322-engineer-setup-ranges`, HEAD `ccbe0e4e8cf1b5d38e416a1fec0c9a3bf118a689`. PR #185 ouverte, non fusionnée, non déployée ; base déclarée par GitHub : `feature/v302-readiness-chrono-audit`.
- La régression générale V86 run [52820924922](https://github.com/arnorafter/jeu-f1/actions/runs/52820924922) est maintenant terminée avec succès sur le HEAD de PR associé `ccbe0e4e8cf1b5d38e416a1fec0c9a3bf118a689` (le workflow a été déclenché depuis le commit de code `ff48b82fb11820e3c86dcfc1032e580157fbb337`).

### Résultat de la recherche des notes directes
- V304/README_V304 indique explicitement que les 18 séries de notes FP/FM/VR/VL/AP/AM/R ont été récupérées dans un échange de travail du 21/12/2026, puis rapprochées du roster V114/V171 ; chaque pilote totalise 525 points.
- Cette mention identifie une origine conversationnelle, mais aucun document source approuvé, tableau signé ou export de référence contenant les six notes directes n'est présent dans le dépôt contrôlé. V171/source_contract_v171.json déclare toujours `six_direct_scores_joined=false`, et V303 retourne `missing_approved_source`.
- Le classeur V19/roster ne contient que 12 caractéristiques générales ; V303 interdit explicitement de les convertir ou de les substituer aux six notes directes. Le classeur V4 retrouvé dans la Library est marqué « travail de calibration, non validé », ne contient que 17 profils complets et laisse Damon Hill sans notes ; il n'est donc pas une source de remplacement.
- Conclusion : la provenance de saisie des notes V304 est mieux documentée qu'une absence totale de piste, mais la preuve primaire et l'approbation des six notes restent absentes. Le verrou V303 doit rester actif ; aucune activation de production ni modification des notes.

### Résultat de la recherche de la formule 10/45/45
- Les archives de calibration plus anciennes ne donnent pas la formule actuelle : le classeur du 14/12/2026 `Bloc1_calibration_chronometrique_v1.xlsx` décrit `0,10 × C + 0,45 × R + 0,30 × P + 0,15 × A`, avec affinité A distincte ; il est explicitement provisoire et sa conversion en secondes est ouverte.
- Les scénarios du 12/12/2026 testent trois piliers à poids égaux et des coefficients de conversion exploratoires ; ils ne constituent pas la formule approuvée 10/45/45.
- Aucun artefact inspecté ne documente la normalisation actuelle qui convertirait les contributions voiture, réglages et pilote dans une même échelle avant application des poids 10/45/45. Les poids validés sont conservés comme règle de pondération ; le contrat de normalisation et la conversion finale en secondes restent à retrouver.

### Décision technique et prochaine étape
- Ne pas réactiver le vieux modèle 10/45/30/15, ne pas réutiliser les scénarios à tiers égaux et ne pas créer une conversion score→secondes ad hoc.
- Pour lever les verrous, il faut retrouver ou fournir la source primaire validée des six notes directes des 18 pilotes et le document/formule définissant la normalisation des trois contributions avant pondération. En attendant, V304/V311/V312/V314 restent diagnostiques/opt-in et le test combiné de production n'est pas certifiable.
- Avancement global maintenu à **82 % · +0 pt**. Aucun coefficient, score, règle Q1/Q2, donnée pilote, fusion ou déploiement n'a été modifié.


## Correction de décision — chronométrie pilote et suppression des pondérations globales — 30 décembre 2026

**Décision explicite de l'utilisateur, qui remplace les formulations contradictoires antérieures de ce journal :**

- La note neutre **75** est définitivement validée.
- Le coefficient total des six traits FP/FM/VR/VL/AP/AM est définitivement validé à **0,009 seconde par point et par événement**. Les six coefficients détaillés V304 totalisent exactement 0,009. Une note au-dessus de 75 produit un gain ; une note sous 75 produit une perte.
- Il ne faut plus qualifier ces paramètres de « baseline de travail non gelée », ni demander de les recalibrer ou de les faire approuver à nouveau.
- Les contributions de la voiture, des réglages, du pilote et de l'affinité circuit sont calculées individuellement en secondes. Elles sont combinées directement ; aucune multiplication globale par 10/45/45, 10/45/30/15 ou autre pondération analogue ne doit subsister dans le calcul opérationnel.
- Les anciennes pondérations globales sont retirées complètement du modèle opérationnel. Les anciennes notes de suivi qui les présentaient comme validées sont historiques et annulées par cette décision ; elles ne constituent plus une règle.
- Cette décision ne transforme pas les expositions physiques V310 en données validées : leur statut de preuve reste distinct. Elle ne modifie pas les notes individuelles des pilotes, les coefficients détaillés V304, les règles sportives ou les paramètres voiture.

### Travail lancé dans cette exécution
- V304/README_V304.md : statut et documentation corrigés pour refléter la validation définitive de 75 et de 0,009.
- V304/driver_chronometric_v2_v304.py : statut machine explicite user_validated_fixed ; coefficients et notes numériques inchangés.
- V304/test_driver_chronometric_v2_v304.py : test ajusté pour verrouiller ce statut.
- Aucun poids global n'est appliqué par le calculateur V304 ; les contributions par trait restent exprimées en secondes.
- À contrôler ensuite : exécuter les tests V304 et rechercher dans la branche toutes les références opérationnelles restantes aux anciennes pondérations, puis corriger sans toucher aux valeurs déjà validées.
- Avancement global maintenu à **82 %** jusqu'à validation des raccordements de bout en bout. PR #185 reste ouverte en brouillon, non fusionnée et non déployée.


## Étape suivante — audit du raccordement des quatre contributions chronométriques — 30 décembre 2026

Contrôle réalisé sur le HEAD de la PR #185 après la décision utilisateur définitive sur V304 et la suppression des pondérations globales.

### Architecture effectivement observée
- **Voiture (moteur + châssis)** : V261 appelle V92/V120 au lancement. V92 soustrait une fois le gain voiture V120 du temps de base. Le test V261 existant compare les temps ajustés aux références V120.
- **Pilote** : V261 appelle V314 après V92 uniquement si `driver_chronometry_enabled=true`. V314 ajoute une fois le delta V311 au temps de base. Il reste désactivé par défaut parce que les expositions V310 sont diagnostiques. Cela ne remet pas en cause la validation utilisateur de V304 : note neutre 75 et somme des coefficients 0,009 s/point/événement sont fixes.
- **Réglages** : V253 sait calculer et ajouter le malus RACE par pilote au plan V103/V91. Le test V253 prouve l'effet sur les chronos réels. En revanche, le chemin de lancement interactif V261 inspecté n'appelle pas V253 et ne lit pas de fiche de huit réglages sélectionnés pour le GP : ce raccordement manque dans la course interactive.
- **Affinité circuit** : aucune contribution d'affinité n'est appliquée dans V311/V314 ni dans la séquence V261/V92/V314 contrôlée. V311 déclare explicitement `driver_affinity_applied=false`.

### Conclusion de l'audit
Les quatre effets ne sont donc pas encore réunis dans le moteur live. La voiture est active ; le pilote est calculé mais opt-in sur expositions diagnostiques ; le malus de réglages est actif dans le chemin V103/V91 préparé par V253 mais absent du lancement interactif V261 ; l'affinité circuit n'est pas raccordée dans ce chemin.

Aucune pondération globale n'est requise ni appliquée dans les contributions en secondes. Aucun score, coefficient, réglage validé, règle sportive, ni donnée pilote n'a été modifié.

### Travail lancé dans cette exécution
- Vérification du dépôt et de la PR #185 : toujours ouverte en brouillon, non fusionnée et non déployée.
- Lecture des fichiers de continuité, V304, V310–V314, V92, V120, V253, V261, V91 et V103.
- Ajout du présent constat au README V261 et au journal append-only.
- Prochaine tâche technique : tracer le contrat de données des huit valeurs réellement sélectionnées par le joueur dans le payload V261 et le raccord de l'affinité circuit existant (si présent dans une autre version/module) avant de modifier le lancement live. Ne pas inventer de structure d'entrée et ne pas activer les expositions diagnostiques.
- Avancement global maintenu à **82 %** : audit établit les raccordements manquants mais ne constitue pas encore leur livraison.
- Aucune fusion, aucun déploiement, aucune dépense.


## Livraison V316 — intégration des affinités pilote-circuit — 30 décembre 2026

- Branche de travail : `feature/v302-readiness-chrono-audit`.
- Matrice source V18 extraite et normalisée : 18 pilotes × 18 GP = 324 associations uniques ; par pilote, 3 très favorables, 3 favorables, 6 neutres, 3 peu appréciées et 3 très défavorables.
- Alias calendrier explicites : Mexique→Mexico, Brésil→Brazil, Australie→Australia ; le libellé historique « Défavorable » est normalisé en « Peu apprécié ».
- Nouveau module V316 et données compactes versionnées : barème direct −0,30 / −0,15 / 0 / +0,15 / +0,30 s par tour selon la catégorie.
- V261 applique V316 automatiquement après V92/V120, avant la grille de départ et V101 ; le rapport des 18 contributions est inclus dans la réponse de lancement et le snapshot.
- Test d'intégration ajouté pour comparer les 18 chronos transmis à V101 aux chronos V92 plus le seul delta d'affinité. Les tests V316 couvrent les 324 couples et la non-mutation de la grille source.
- Chronométrie V314 laissée séparée et opt-in ; aucun coefficient pilote V304, aucune règle Q1/Q2, aucun réglage ni pondération globale modifié.
- Avancement global maintenu à **82 %** jusqu'à exécution effective des tests sur le dépôt et CI.
- Aucun merge, aucun déploiement, aucune dépense.


## Raccord du parcours réglages V257 au lancement live — 30 décembre 2026

- Le contrat V257/V253 a été relu : les 54 fiches du joueur (3 pilotes × 18 GP), 432 valeurs choisies manuellement et plages ingénieur finalisées sont obligatoires ; V257 ajoute les choix des 15 adversaires et V253 applique les malus RACE.
- Correction V261 : la présence de `player_setups_by_gp` déclenche désormais V257 même si le commutateur `opponent_ai_enabled` est absent ou faux. Le parcours V117 direct reste inchangé lorsqu'aucune fiche de réglage n'est fournie.
- Le lancement expose le résumé V257 ; un test vérifie que le payload réglages emprunte bien cette route sans dépendre du commutateur IA.
- Aucun réglage humain n'est généré ou rempli automatiquement. Aucun optimum caché n'est exposé.
- Avancement global maintenu à **82 %** jusqu'à réussite des régressions sur le HEAD final.


## Correction affinité V316 — répartition sur la distance — 30 décembre 2026

- Les ±0,30 s / ±0,15 s ne sont plus ajoutés directement à `base_lap_time_s`.
- V316 calcule un taux signé en secondes par mètre à partir de la longueur de chaque circuit fournie par V115.
- Exemple : sur 3 000 m, 0,30 s/tour = 0,0001 s/m = 0,10 s/km ; sur 6 000 m = 0,00005 s/m = 0,05 s/km. Taux × distance retrouve le barème de référence.
- V91 accumule le taux sur chaque tour, vérifie la cohérence de la distance avec V115 (tolérance 2 m) et exclut le tour de formation. Le temps de base reste inchangé.
- Limite : V91 calcule par événements de tour, pas par segment/mètre intermédiaire ; l'accumulation est exacte sur la distance complète.
- Avancement global maintenu à **82 %** jusqu'à réussite des tests et CI sur le HEAD final.


## Exécution V326 — correction définitive du calcul des affinités circuit — 30 décembre 2026

- Audit réel de la branche feature/v324-affinity-matrix-input-guard : V316 contenait encore une conversion en taux temporel fondé sur la distance, V91 stockait ce taux et la longueur du tour, et les tests V316/V91 validaient explicitement cette méthode. La documentation V316 la décrivait également comme méthode active.
- Correction du moteur V316 : suppression du chargement des longueurs de circuits, des fonctions de conversion et des champs/reportings liés à la distance. V316 transmet désormais directement le gain/malus validé par tour.
- Correction du moteur V91 : contrat voiture remplacé par un seul champ de gain par tour ; validation de ce gain ; calcul de trois contributions égales via calculate_circuit_affinity_third_gains_v91. Le total des trois contributions est retranché du temps du tour (gain positif = temps gagné ; malus négatif = temps ajouté). Les tours de formation sont exclus.
- Tests remplacés : les cinq niveaux (+0,30 ; +0,15 ; 0 ; −0,15 ; −0,30) sont testés en trois tiers identiques, avec vérification de la somme, de l'exclusion du tour de formation et du rejet des valeurs non finies. Les tests ne valident plus de conversion liée à la distance.
- Documentation V316 et V91 alignée sur la règle unique. Le workflow V322 exécute les tests d'affinité V316 et V91 et se déclenche aussi sur les modifications du moteur V91.
- Historique : les anciennes versions de fichiers sont conservées dans l'historique Git ; elles ne sont plus les sources actives. Les règles actives et les tests courants ne conservent aucune formule alternative.
- Modifications poussées sur la branche de travail dédiée, sans fusion vers main ni déploiement. Aucun paiement, aucune facturation et aucun moyen de paiement modifié.
- Validation CI : en attente du résultat GitHub Actions déclenché par ces changements. Aucun succès de test n'est revendiqué à ce stade.


### V326 — correction de la dépendance V101 révélée par la CI

- La première exécution GitHub Actions V322 (run 52853426799) a échoué avant les tests métier : V101 importait encore calculate_circuit_affinity_sector_deltas_v91 et utilisait les anciens champs de taux/longueur.
- Correction V101 : suppression de la validation de géométrie liée à la distance, lecture directe du gain par tour, répartition en trois tiers égaux via la fonction V91, puis retranchement du gain positif au temps de tour.
- README V101 aligné sur la règle unique. Le test V101 est désormais inclus dans l'étape de tests d'affinité du workflow V322.
- La première CI est considérée en échec et non validante. Une nouvelle exécution est attendue après ce correctif ; aucun succès n'est revendiqué.


### V326 — correction du chemin de test V101

- La deuxième CI V322 a confirmé que les tests V322 principaux réussissaient après la correction de l'import V101. L'étape de régression affinité a échoué ensuite.
- Vérification du workflow : le test d'intégration V101 était lancé sans le dossier V101 dans PYTHONPATH. Ajout du chemin manquant ; aucune logique métier modifiée.
- Nouvelle CI déclenchée par le correctif. Le test complet des affinités et le test d'intégration V101 restent à confirmer.


### V326 — séparation des suites de régression pour isoler l'échec CI

- La CI V322 principale reste verte, mais l'étape combinée des tests d'affinité échoue. Les commandes ont été séparées en étapes V316, V91, V101 et tests paramétrés V91 afin d'identifier exactement la suite défaillante et éviter qu'une première erreur masque les suivantes.
- Aucun changement des règles ni des données. Nouvelle exécution requise avant validation.


### V326 — correction de précision des assertions de test

- La CI a confirmé que les tests V322 principaux réussissent, puis échouent sur la suite V316. Le calcul du tiers utilise une division flottante (0,30 / 3), dont la représentation binaire ne doit pas être comparée par égalité exacte.
- Les assertions V316 et V91 comparent désormais chaque tiers avec une tolérance numérique, tout en vérifiant que la somme des trois tiers restitue le gain/malus du tour.
- Aucun changement de règle ni de calcul moteur : seule la précision des assertions de test est corrigée. Nouvelle CI attendue.


### V326 — correction du format réel de la matrice V18

- Les logs CI ont identifié la cause des erreurs V316 : le fichier JSON validé contient, pour chaque pilote, un tableau ordonné de 18 codes (indexé par la liste officielle des GP), et non un dictionnaire indexé par nom de circuit.
- Le validateur V316 accepte désormais ce format versionné et le normalise en dictionnaire interne par GP. Les matrices explicitement injectées sous forme de dictionnaires restent strictement contrôlées ; les tableaux doivent contenir exactement 18 codes valides.
- Aucune association ni aucun code du fichier JSON n'a été modifié. Nouvelle CI attendue.


### V326 — suppression de la dépendance pytest non installée

- Les trois suites unittest passent : V316 (10 tests), V91 (3 tests) et V101 (3 tests).
- La dernière étape CI échouait uniquement parce que pytest n'est pas installé dans ce workflow. Cette étape paramétrée était redondante : les mêmes cinq barèmes, la somme des trois tiers, le tour de formation et les valeurs invalides sont déjà couverts par les tests unittest V91/V316.
- Suppression du test pytest redondant et de son étape CI ; le workflow reste sans installation de dépendance supplémentaire.
- Nouvelle CI attendue pour valider l'ensemble du workflow.


### V326 — validation finale des régressions — 30 décembre 2026

- GitHub Actions V322 run 52854105337 : **success** sur le commit testé cb97c5a32877f06225ad9ca377a4c4ad372c585c.
- Étapes toutes vertes : suite V322 engineer/API ; 10 tests V316 (matrice 324 associations et garde-fous) ; 3 tests unitaires V91 (cinq niveaux, somme des trois tiers, tour de formation et valeurs invalides) ; 3 tests d'intégration V101 ; vérification syntaxique JavaScript de l'écran.
- Les anciens champs et fonctions de calcul par distance ont été retirés des moteurs actifs V316, V91 et V101. La matrice V18 conserve exactement ses 324 associations ; son format tableau indexé par l'ordre officiel des 18 GP est normalisé sans modifier les données.
- Les tests actuels ne contiennent plus de conversion liée à une longueur de circuit. Les noms de fichiers de test historiques ambigus ont été supprimés/remplacés par des noms centrés sur les tiers.
- PR #187 mise à jour ; elle reste ouverte en brouillon, sans fusion vers main. Le commit testé est le commit de code ; les commits ultérieurs ne changent que le suivi documentaire.
- Aucun déploiement, aucune dépense, aucune activation de facturation et aucun moyen de paiement ajouté.


## Exécution V327 — alignement des régressions live sur les affinités en trois tiers — 30 décembre 2026, 23h56 Europe/Paris

- Contrôle du dépôt réel : branche de référence `main` ; tête de `main` au dernier contrôle `925799f8b631d02aad2c64978b6ee7054daabe3b`. Branche de travail PR #187 : `feature/v324-affinity-matrix-input-guard`, tête avant cette livraison `ece18bb63a179cc59c5daedb9dc2c16219b462cb`. PR #187 reste ouverte, en brouillon, non fusionnée ; base `feature/v302-readiness-chrono-audit`.
- Audit des runs déclenchés sur la tête précédente : V322 run 52854105337 **success** sur le commit code `cb97c5a32877f06225ad9ca377a4c4ad372c585c`. En revanche, V86 run 52854225376 échouait avant les tests car son manifeste appelait deux anciens fichiers V91 supprimés. V295/V296 run 52854225388 échouait dans deux assertions V261 encore écrites selon l'ancien contrat secondes/mètre.
- Correction ciblée de `V261/test_live_race_session_v261.py` : les tests live vérifient désormais `circuit_affinity_delta_s_per_lap`, le rapport `three_equal_lap_thirds` et la restitution des trois contributions. Suppression des assertions obsolètes sur `applied_once_as_distance_rate`, longueur de tour et secondes par mètre. Les tests de chronométrie pilote vérifient également le champ par tour.
- Correction de `.github/workflows/v86-dependency-regression.yml` : remplacement des deux chemins de tests V91 supprimés par la suite active `V91/test_circuit_affinity_thirds_v91.py`. La suite V316 reste incluse.
- Commits confirmés : `0c9318fd975bca0a468fcb9b4a332a11a04a0ea8` (tests V261), puis `cdc751308eb391bfce3d198a692132da69c5344a` (workflow V86).
- Limite : les tests locaux ne peuvent pas être exécutés faute de worktree Python local dans cette session. Les workflows GitHub Actions déclenchés par ces deux commits doivent encore confirmer les corrections. Aucun résultat de test post-correctif n'est revendiqué.
- Prochaine action : vérifier les exécutions V86 et V295/V296 sur la nouvelle tête ; corriger uniquement les éventuelles régressions réellement démontrées par leurs logs. Ne pas modifier les 324 associations, le barème, les règles Q1/Q2 ni introduire Q3.
- Aucun merge, déploiement, paiement, activation de facturation ou ajout de moyen de paiement.


## Exécution V328 — confirmation CI des corrections V327 — 31 décembre 2026, 00h58 Europe/Paris

- Vérification GitHub Actions sur les commits de correction publiés : V86 run 52857525422 (**success**) et V295/V296 run 52857525519 (**success**) sur le commit `cdc751308eb391bfce3d198a692132da69c5344a`. Les autres workflows associés à ce commit retournés par GitHub sont également terminés avec conclusion success : V322, V225, V227, V125, V126, V127 et V294, ainsi que V211.
- Contrôle comparatif : le commit de tests antérieur `0c9318fd975bca0a468fcb9b4a332a11a04a0ea8` avait V86 en échec (run 52857516646) ; le correctif de workflow publié ensuite est bien couvert par le V86 vert 52857525422. V295/V296 est vert sur ce même commit de correction.
- La PR #187 demeure ouverte en brouillon et non fusionnée. Aucune fusion vers main ni retargeting de la pile. La tête de main observée dans le suivi est `925799f8b631d02aad2c64978b6ee7054daabe3b`; le connecteur ne fournit pas ici un état de worktree local.
- Aucun nouveau défaut moteur n'est démontré par ces résultats. Aucun changement de règle, de matrice d'affinité, de coefficients ou de données historiques n'est justifié dans cette exécution ; ne pas créer un changement artificiel. Prochaine priorité : contrôler la cohérence de la pile de PR et traiter les blocages réels du readiness V118 / contrat V117 uniquement avec des sources approuvées. Q1 et Q2 seulement, jamais Q3.
- Aucune exécution locale Python revendiquée. Aucun déploiement, paiement, activation de facturation ou moyen de paiement ajouté.


## Exécution V329 — garde-fous du contrat de distances V272 — 31 décembre 2026, 02h05 Europe/Paris

- Reprise depuis les fichiers de continuité et le tableau horaire sur la branche V324 ; PR #187 vérifiée ouverte en brouillon, tête `d7f42601b4e947da22515868fde75446ba4f7bce`. Les workflows associés à cette tête sont tous terminés avec succès, dont V86 run 52857567627 et V295/V296 run 52857567573. La référence `main` reste distincte de cette pile ; aucun worktree local n'est exposé par le connecteur.
- Audit V118/V272 : le readiness récupérait les 18 distances par nom de GP, mais ne contrôlait pas explicitement le nom retourné, les bornes complètes, la finitude des distances ni la provenance HTTPS au niveau de son propre contrat. V272 est déjà strict, mais V118 dépend maintenant d'un garde-fou local explicite contre une dérive d'adaptateur ou une source substituée.
- Livraison additive V329 sur la branche `feature/v329-v118-race-distance-contract-guard`, PR #188 empilée sur V324 : validation de l'ordre exact des 18 GP, nombre de tours 3..200, longueur et distance finies/positives, rejet des booléens et URL HTTPS obligatoire. Tests négatifs ajoutés pour ordre inversé, NaN, booléen, URL HTTP et tours booléens.
- Commits : code `e22a0fab78b302c7cad503a7462107af13fd4b35`, tests `5137fbf59f14179f2e9760b91b20c305cb25416b`. Comparaison GitHub : 2 commits en avance, 0 en retard par rapport à V324 ; deux fichiers modifiés, 41 ajouts et 2 suppressions.
- CI V329 : aucun run PR retourné au premier contrôle après ouverture ; aucun test local Python exécuté, faute de worktree d'exécution. La validation reste en attente de GitHub Actions. Aucun résultat de test n'est revendiqué.
- Aucun nombre de tours, distance, longueur, chrono, coefficient, règle de pneus, matrice d'affinités, association pilote-circuit, ni règle Q1/Q2 n'a été changé. Aucun Q3. Aucun merge, déploiement, paiement ou activation de facturation.


### V329 — déclenchement CI constaté — 31 décembre 2026, 02h08 Europe/Paris

- Après l'ouverture de la PR #188 et la publication des relevés, GitHub Actions a créé les runs push V86 #52875887189 et V295/V296 #52875886930 sur le commit de code V329 ; les deux sont encore `in_progress`. Le job V86 a terminé checkout, setup Python et restauration runtime ; l'installation des dépendances est en cours. V295/V296 a terminé l'installation, la génération du rapport V300 et son upload est en cours.
- Les runs PR #52875930738 (V295/V296) et #52875930739 (V294) sont également en file d'attente. Aucun succès final n'est revendiqué à ce stade. Le test V118 est inclus dans la commande de régression V86.
- La tête de branche est maintenant le commit documentaire `ef1727ef725a332aa7d262dd68f967294be130ae`; les runs push ciblent le commit de code `5137fbf59f14179f2e9760b91b20c305cb25416b`. La PR #188 reste brouillon, ouverte et non fusionnée.


## Exécution V333 — validation du port des URL de provenance V272 — 31 décembre 2026, 06h59 Europe/Paris

- Contrôle initial : dépôt arnorafter/jeu-f1, branche de référence main à 925799f8b631d02aad2c64978b6ee7054daabe3b ; PR #188 ouverte en brouillon, branche feature/v329-v118-race-distance-contract-guard à f0f76b91e205bffd022a68e69b3f80838f978aa5, base V324 à d7f42601b4e947da22515868fde75446ba4f7bce. PR #187 reste ouverte en brouillon, tête V324. Worktree local non exposé par le connecteur.
- CI vérifiée sur f0f76b91 : V86 run 52905700599 success, V295/V296 run 52905700634 success et V294 run 52905700630 success. Étapes de tests intégrés et tests pluie toutes terminées avec succès. Ces runs valident le HEAD antérieur, pas le correctif V333.
- Défaut limite constaté dans V118 : urlsplit().hostname accepte une URL dont le port est syntaxiquement invalide (ex. :bad) ou hors plage (99999), car le champ .port n'était jamais lu.
- Correctif ciblé publié dans V118/f1_new_game_readiness_v118.py : lecture contrôlée de parsed_source_url.port ; un ValueError entraîne le rejet fail-closed. Tests négatifs ajoutés dans V118/test_f1_new_game_readiness_v118.py pour :bad et 99999.
- Commits confirmés : code 72b0e710bcb925fb1c021f95351357ec57fcea4f ; tests d5b1b53558c578b996220079dd56ae51137ad2e1. Les workflows de confirmation doivent encore s'exécuter sur ces nouveaux commits ; aucun test local n'a été exécuté faute de worktree.
- Aucun référentiel V272, nombre de tours, longueur, distance, chrono, coefficient, réglage, stratégie, matrice d'affinités ou règle sportive modifié. Q1/Q2 uniquement ; aucun Q3. Aucun merge, déploiement, paiement, activation de facturation ou moyen de paiement ajouté.
- Prochaine action : vérifier les workflows V86/V295/V296/V294 sur la tête V333 et examiner leurs logs avant toute nouvelle modification.


## Relevé horaire — V336 — 31 décembre 2026, 10h00 Europe/Paris

- **Cumul global conservé : 81 %** ; **delta : +0 point**. La correction débloque la préparation de V332 mais la simulation complète des 18 GP et sa validation CI ne sont pas encore confirmées.
- **Défaut identifié par preuve CI :** le run V86 `52930900581` a échoué sur les deux tests V332 (708 réussis, 2 échoués, 1 ignoré, 87 sous-tests réussis). Le payload V332 passait une liste d'arrêts vide à V117 ; la validation V94 rejetait alors la stratégie avant l'injection ultérieure de V287.
- **Correction publiée :** le payload V332 reçoit désormais les composés de départ et les arrêts décidés par V287 pour les 18 pilotes de chaque GP avant la validation V117/V94. Test de couverture ajouté ; l'assertion accepte le nombre d'arrêts V287 variable (un ou deux par pilote).
- **Commits :** code `29c0c954605ea12ccae9b6665109c819ce863c18`, test `b16361823900ce21099d8c43cf135914c4cf6656`, ajustement test `c442d1d6ca22d56cfc3ad4bfcba4749062930063`.
- **CI post-correctif :** runs V86 en attente/en cours au dernier relevé ; aucun résultat vert revendiqué. Aucun test local, faute de worktree disponible.
- **Règles et paramètres préservés :** politique V287, validation V284/V94, allocations pneus, chronométrie V318, affinités et coefficients inchangés. Aucun Q3.
- Détail : [SUIVI/EXECUTIONS/V336-2026-12-31.md](https://github.com/arnorafter/jeu-f1/blob/feature/v332-full-season-integrated-simulation/SUIVI/EXECUTIONS/V336-2026-12-31.md).


### Complément V336 — contrôle CI — 31 décembre 2026, 10h03 Europe/Paris

- V318 a réussi sur le commit V332 code/test `c442d1d6ca22d56cfc3ad4bfcba4749062930063`, run [52936000248](https://github.com/arnorafter/jeu-f1/actions/runs/52936000248).
- V86 sur ce commit reste en attente / en cours ; les runs sur la tête documentaire courante sont en file d'attente. La correction du défaut V332 n'est donc pas encore certifiée par la régression globale.
- PR #194 reste ouverte ; tête observée `6bc3c7038c47989cd8b382e649d1627889a3757b`. Aucun merge.


## Relevé horaire — 31 décembre 2026, 11h00 (Europe/Paris)

**Référence globale conservée : 81 %** · **Delta : +0 point**. La simulation V332 n'est pas encore validée.

### Travail lancé dans cette exécution — V332, démarrage de la simulation complète
- Lecture du README, du tableau horaire, de l'état central chronométrique, de la note V332 et du code/test V332.
- Contrôle GitHub : `main` à `485b9244548257fa1895f7b34a8a70824c30e102`; branche V332 en avance de 12 commits et sans retard par rapport à main au moment de la comparaison.
- Analyse du run V86 `52935991967` : 711 tests passés, 1 ignoré et 87 sous-tests ; l'étape de lancement saison échoue immédiatement avec `ModuleNotFoundError: No module named 'f1_integrated_race_engine_v91'`.
- Correction ciblée publiée dans `V332/full_season_ai_simulation_v332.py` : import explicite `V91.f1_integrated_race_engine_v91`, cohérent avec l'arborescence réelle du dépôt et le PYTHONPATH du workflow.
- Commit confirmé : [08851a35](https://github.com/arnorafter/jeu-f1/commit/08851a35b903d591d1cf6ec9cc822fe4827bcd3c).

### Validation et limite
- Le run antérieur prouve que les 711 tests de régression précédant l'orchestration saisonnière passent ; il ne valide pas V332.
- Aucun test local n'a été exécuté : aucun worktree local n'est exposé.
- Aucun run GitHub Actions n'est encore retourné pour le nouveau commit `08851a35` lors du contrôle (push et pull_request interrogés). Le correctif n'est donc pas déclaré validé et les 18 GP ne sont pas déclarés exécutés.

### Prochaine tâche
Vérifier l'exécution CI sur `08851a35`. Si l'import est résolu, traiter la prochaine erreur réelle du lancement, puis obtenir l'artefact `v332-full-season-ai-baseline` avec 18 GP terminés avant toute déclaration de simulation complète.

Aucune règle sportive, donnée pilote, note, coefficient, chrono, matrice d'affinité, stratégie V287 ou calendrier n'a été modifié. Q1/Q2 uniquement ; aucun Q3. Aucun merge, déploiement, paiement, activation de facturation ou moyen de paiement ajouté.


## Relevé horaire — V338 — 31 décembre 2026, 11h02 Europe/Paris

- **Cumul global conservé : 81 %** ; **delta : +0 point**. La simulation complète des 18 GP reste à valider.
- Le run V86 push #52944288018 a exécuté avec succès la régression préalable : **711 tests réussis, 1 ignoré et 87 sous-tests réussis**. L'étape V332 échouait ensuite avec `ModuleNotFoundError: No module named 'f1_driver_ai_v51'`.
- Analyse : le workflow restaure le module historique dans `runtime/`, mais l'étape de lancement V332 n'héritait pas du `PYTHONPATH` déclaré sur l'étape précédente.
- Correctif CI publié : réutilisation exacte du `PYTHONPATH` de la régression intégrée dans l'étape de simulation V332. Commit [ce40b3ac](https://github.com/arnorafter/jeu-f1/commit/ce40b3aca694ea4f5335fb9a06c802aeed85922d).
- Validation en attente : aucun nouveau run associé au commit correctif n'était encore retourné au dernier contrôle. Aucun test local exécuté, aucun artefact saison complète disponible ; les 18 GP ne sont pas déclarés terminés.
- Règles, coefficients, données pilotes, chronos, affinités, réglages, stratégies et calendrier inchangés. Q1/Q2 uniquement ; aucun Q3. Aucun merge, déploiement, paiement, activation de facturation ou moyen de paiement ajouté.
- Détail : [SUIVI/EXECUTIONS/V338-2026-12-31.md](https://github.com/arnorafter/jeu-f1/blob/feature/v332-full-season-integrated-simulation/SUIVI/EXECUTIONS/V338-2026-12-31.md).


## Correction de continuité — référence générale 82 % — 31 décembre 2026

- À la demande de l'utilisateur, la référence d'avancement général est maintenue à **82 %**, niveau précédemment validé.
- L'affichage à 81 % dans le présent tableau provenait d'une reprise erronée d'un relevé ancien ; il est corrigé ici. Ne pas recalculer à la baisse sur la seule base de ce relevé.
- Le delta de la présente exécution reste **+0 point** : la correction porte sur la continuité du chiffre de référence, pas sur une nouvelle livraison métier.
- La validation de la simulation complète V332 reste indépendante et en attente de CI.


## Relevé horaire — 31 décembre 2026, V340

**Avancement général : 82 %** · **Delta : +0 point** (correction technique publiée, validation complète encore attendue).

### Travail lancé dans cette exécution
- **Bloc travaillé :** intégration saison complète V332.
- **Diagnostic :** la CI V86 a confirmé 712 tests réussis, 1 ignoré et 87 sous-tests réussis, puis la simulation a échoué sur un manque de carburant au tour 50.
- **Correctif publié :** garde carburant V340, calculée sur les modes moteur effectivement programmés dans V101/V40 et deux tours de réserve ; la cible V282 est conservée comme minimum.
- **Test ajouté :** contrôle de la couverture de carburant pour toutes les voitures et tous les tours planifiés.
- **Rapport :** [V340 — diagnostic et correction carburant](https://github.com/arnorafter/jeu-f1/blob/feature/v332-full-season-integrated-simulation/SUIVI/EXECUTIONS/V340-2026-12-31.md).

### Validation
- V294 : réussi.
- V318/V319 : réussi.
- V295/V296 : réussi, artefacts V300 et V301 publiés.
- V86 : régression générale réussie (712 tests), mais l'exécution V332 a échoué avant V340 sur le carburant.
- Le correctif V340 est publié ; son workflow post-correctif doit encore confirmer la simulation et produire l'artefact des 18 GP.

### Blocs non travaillés
Aucun travail sur l'interface, le développement économique, les incidents/Safety Car dynamiques ou les autres blocs. Aucun paramètre sportif gelé n'a été modifié.



## Relevé horaire — 31 décembre 2026, V341

**Avancement général : 87 %** · **Delta : +5 points** (livraison majeure : simulation complète de saison V332, 18 GP terminés et artefact vérifié).

### Travail lancé dans cette exécution
- **Bloc travaillé :** simulation intégrée de saison / fiabilité des résultats.
- Vérification de l'artefact V332 #18323402187 : 18 GP, 18 pilotes, six équipes, 324 départs pilotes et 540 arrêts aux stands.
- Contrôle des cumuls : 468 points pilotes et 468 points constructeurs ; les tableaux de championnat se réconcilient avec les résultats GP.
- Ajout du module V341 d'audit JSON et de quatre tests unitaires ; ajout d'une étape de contrôle dans le workflow V86.
- Rapport : [V341 — audit et équilibre sportif](https://github.com/arnorafter/jeu-f1/blob/feature/v332-full-season-integrated-simulation/SUIVI/EXECUTIONS/V341-2026-12-31.md).

### Travail restant / limites
- Le run V332 est réussi sur le commit précédent. Le nouveau contrôle V341 attend encore un run CI postérieur à son ajout.
- L'équilibre des victoires est insuffisant : McLaren 7, Ferrari 5, Red Bull 5, Williams 1, Benetton 0, Mercedes 0.
- Aucun réglage sportif gelé, rating pilote, coefficient, chrono ou règle n'a été modifié.
- **Blocs non travaillés :** interface joueur, budget/développement, politique dynamique Safety Car/incidents et scénarios pluie/intermédiaires.



## Relevé horaire — 31 décembre 2026, V342 (12h02)

**Avancement général conservé : 87 %** · **Delta : +0 point** (verrou qualité additif livré ; validation CI post-commit en attente).

### Travail lancé dans cette réponse
- **Bloc travaillé :** intégrité de la simulation complète et des tableaux de championnat.
- Ajout de V342 pour exiger l'unicité et l'exhaustivité des identités pilotes/écuries dans les deux championnats, en comparaison avec les 18 classifications GP.
- Ajout de trois tests ciblés et raccordement des tests/audit au workflow V86.
- Rapport : [V342 — verrou d'identité des classements](SUIVI/EXECUTIONS/V342-2026-12-31.md).

### Validation / limites
- V341 a été confirmé par le run V86 #52951087216 (succès).
- La tête V342 59c84fe354c552bc39016e09f7a00cffcf51c4a1 n'a pas encore de run CI retourné au contrôle ; les tests V342 ne sont donc pas déclarés réussis.
- Avancement maintenu à 87 % ; pas de hausse avant une nouvelle livraison fonctionnelle majeure validée.
- **Blocs non travaillés :** interface joueur, budget/développement, politique dynamique Safety Car/incidents et scénarios pluie/intermédiaires.
- Aucun paramètre sportif gelé modifié ; aucune fusion, aucun déploiement, aucune dépense.


# V343 — scénarios pluie et fenêtres de composés

Date : 31 décembre 2026, 12h22 Europe/Paris.

## Vérification préalable du dépôt
- Dépôt réel : `arnorafter/jeu-f1`.
- Branche de travail de la PR #194 : `feature/v332-full-season-integrated-simulation`.
- PR #194 : ouverte, non fusionnée ; son périmètre reste la simulation complète baseline sèche V332.
- La branche contient bien les livraisons V341 et V342 ; le journal V342 indiquait explicitement que sa propre validation CI restait à confirmer. Les runs de régression observés sur la tête antérieure incluaient V86, V294 et V295/V296 en succès, mais ils ne suffisent pas à certifier V342 ni les nouveaux fichiers V343.
- Les documents V294/V295 confirment que la pluie active existante ne modélise encore que les slicks via V40. V94 conserve l'inventaire validé : 6 trains slicks dont 2 réservés aux essais, 3 trains intermédiaires et 3 trains pluie par pilote. V255 définit les fenêtres approuvées et les bandes de transition, mais n'émet pas de choix final faute de validation thermique.

## Livraison additive V343
- Nouveau module `V343/wet_tyre_scenario_v343.py` : classification tour par tour des candidats slick/intermédiaire/pluie à partir de `track_wetness`, en réutilisant exactement les fenêtres V255.
- La précipitation `RAIN/NONE` reste distincte de l'eau retenue sur la piste ; une piste peut rester mouillée après l'arrêt de la pluie.
- Les bandes ambiguës (20–30 et 60–70, intervalles ouverts) sont conservées comme choix multiples à égalité ; les changements de fenêtre candidate sont relevés sans inventer de tour d'arrêt.
- Tests ajoutés : fenêtres sèches/intermédiaires/pluie, ambiguïtés, piste qui sèche après la pluie, absence de prétention physique/stratégique, entrées invalides et discordance GP.
- Workflow GitHub Actions dédié créé : `.github/workflows/v343-wet-tyre-scenario.yml`.

## Limites techniques non masquées
V343 est une couche d'analyse de scénarios, pas encore l'intégration physique des pneus intermédiaires/pluie. Aucun coefficient d'adhérence, plage thermique, usure, aquaplaning, delta chrono ou tour d'arrêt n'est inventé. La physique V40, le moteur V91, les inventaires V94, les fenêtres V255 et les modules V292/V294/V295 restent inchangés.

## Commits
- Module : `6d90dd6e584fc0fb0b55768f87a9f6d172b55c0f`
- Tests : `4a57ad5e43856f6ebdb74b6f679797d97ba7f274`
- Documentation : `59c66ad5c18e81f8a1a941d770f3d840e3f4571b`
- Workflow CI : `2e02d8488f775068f68d6cf2bb7fec2b7efd6711`

## Validation
Les fichiers sont publiés sur la branche de travail. Le workflow V343 doit encore confirmer l'exécution des tests sur GitHub Actions ; aucun test local n'est revendiqué et aucun succès CI post-V343 n'est revendiqué à cette heure.

## Prochaine priorité
Après validation CI V343 : construire le contrat de composés intermédiaires/pluie et les scénarios de changement de pneus, mais uniquement après identification de paramètres physiques traçables et validation explicite des plages thermiques et coefficients. Ensuite intégrer et tester les courses complètes sous conditions mixtes. Les incidents et la Safety Car restent reportés à la fin de ce chantier météo/pneus.

Aucun paramètre sportif gelé, résultat historique, classement, coefficient, calendrier, réglage, chrono, budget ou inventaire n'a été modifié. Aucun merge, déploiement, coût ou changement de facturation.


## Complément de validation et correction V342 — 31 décembre 2026, 12h25 Europe/Paris

- Workflow V343 #1, run GitHub Actions `52955747513` : **success**. Les six tests V343 passent ; les étapes d'installation et de restauration des modules runtime sont vertes.
- Le contrôle complet V86 #2221 (run `52952912004`) a échoué après 717 tests réussis, 1 ignoré et 87 sous-tests réussis : un test V342 attendait l'erreur d'identité, mais l'audit V341 échouait d'abord sur l'incohérence de points créée par le fixture du test.
- Correctif V342 publié : les doublons et identités de championnat sont maintenant contrôlés avant l'audit V341 des totaux. Commit correctif : `539d43d4877a7e5c569d01599689504be0663040`. La version de fichier relue sur la branche porte le blob `823468abfa5e98b29f97aa833e661fb0140f4fcb`.
- Le workflow V86 a été ajusté pour inclure V342 dans les déclencheurs push ; un workflow isolé V342 a aussi été ajouté. La CI V343 a été enrichie pour exécuter le test V342 corrigé lors de la prochaine exécution.
- À cet instant, aucun nouveau run CI n'a été retourné pour le correctif V342 ni pour la mise à jour de la couverture combinée. **V342 reste donc non validé** malgré le correctif publié. Ne pas présenter la suite complète comme verte.
- V343 reste une analyse de scénarios de fenêtres de pneus ; la physique réelle des intermédiaires/pluie, la température, l'usure, l'aquaplaning et les temps au tour restent à développer avec paramètres sourcés. Aucun paramètre gelé ni résultat historique modifié.


# V344 — passerelle de recherche des pneus intermédiaires et pluie

Date : 31 décembre 2026, 12h35 Europe/Paris.

## Vérification de continuité
- Dépôt : `arnorafter/jeu-f1`.
- Branche : `feature/v332-full-season-integrated-simulation`, toujours liée à la PR #194 ouverte et non fusionnée.
- V343 a obtenu un run GitHub Actions vert (#52955747513) : ses six tests sont réussis. Ce run précède V344 et ne valide donc pas V344.
- La correction V342 a été relue sur la branche : les contrôles d'identité s'exécutent désormais avant l'audit des points V341. Le test V342 corrigé n'a pas encore de nouveau run CI confirmé.
- L'archive historique `F1_Race_Physics_V57_research_package.zip` a été inspectée. Elle contient `F1_V52_work/f1_wet_weather_tyre_v46.py`, qui déclare explicitement tous ses coefficients comme exploratoires et non validés.

## Livraison V344
- Nouveau module `V344/wet_weather_research_v344.py`.
- Reprise à l'identique, en mode recherche, des équations du prototype V46 : accumulation/séchage de l'eau, influence de la température et du drainage, classement Soft/Medium/Hard/Intermediate/Wet.
- Les paramètres V46 sont exposés avec leur provenance, sans promotion au statut de règles de jeu.
- Simulation tour par tour : intensité de pluie explicite, séchage du vent explicite ; aucune conversion arbitraire de la vitesse du vent en séchage.
- Comparaison séparée des rangs V46 et des fenêtres approuvées V255 (sec 0–20, intermédiaire 30–60, pluie 70–100). Aucune équivalence entre les deux échelles n'est présumée.
- Détection des changements de composé candidat et prise en compte du fait que la piste peut rester mouillée après l'arrêt de la pluie.
- Matrice de scénarios des 18 GP officiels ajoutée. Les tests emploient 12 tours par GP comme validation logicielle, pas comme distances de course officielles.
- Validation renforcée des plannings pluie, vent et drainage incomplets ou invalides.

## Tests ajoutés
- Préférence slick en sec et pneu pluie en forte eau selon le prototype V46.
- Fenêtre intermédiaire au niveau d'eau moyen.
- Accumulation de pluie et séchage.
- Rejet des intensités invalides et incohérences RAIN/NONE.
- Déterminisme des scénarios.
- Distinction précipitation / eau retenue.
- Matrice complète des 18 GP et rejet d'un calendrier incomplet.
- Rejet des entrées explicites incomplètes pour vent et drainage.

## CI
Le workflow dédié `.github/workflows/v343-wet-tyre-scenario.yml` a été étendu pour lancer V343, V344 et la régression V342 corrigée. Aucun run post-V344 n'est encore retourné par GitHub Actions à l'heure de cette note. Les tests V344 ne sont donc pas déclarés réussis tant que le run n'a pas été observé.

## Garde-fous et limites
- Aucun coefficient V46 n'est figé comme règle.
- Aucun temps au tour, delta de performance, température optimale spécifique aux composés, usure ou fenêtre d'arrêt n'est calculé comme vérité de production.
- Aucun code V40/V91/V101 de production n'est modifié.
- Aucun paramètre sportif gelé, note pilote, chrono, classement, inventaire de pneus, calendrier, réglage, budget ou résultat historique n'est modifié.
- Incidents et Safety Car restent reportés.

## Prochaine étape
Comparer systématiquement les sorties V46 et les fenêtres V255 sur les scénarios représentatifs (sec vers pluie, pluie persistante, forte pluie, piste qui sèche), identifier les divergences, puis définir les essais de calibration nécessaires avant de proposer des coefficients de production. Ensuite seulement, développer les stratégies de changement de pneus et l'intégration course.


## Compléments V344 — validation finale de la branche, 31 décembre 2026

- La suite V344 compte maintenant **14 tests** couvrant aussi la matrice des 18 GP, les calendriers incomplets, les entrées vent/drainage incomplètes et les valeurs numériques extrêmes.
- Le workflow dédié a été corrigé : V344 est inclus dans les filtres `push` et `pull_request`, le test V342 corrigé n'est exécuté qu'une seule fois et avec le chemin runtime requis.
- Commits de durcissement récents : module V344 `4e941f7230c7dc404aea4614dc2a9d07e63c0994`, tests V344 `0e2b6ec71aa7b8ec756c24349eeaf633201155e0`, workflow `6e4fac07161aa6a17c0ce13cd419c1974d4f3f14`.
- Comparaison GitHub : branche de travail en avance de 69 commits sur `main`, 0 commit en retard. PR #194 toujours ouverte.
- Aucun run CI postérieur aux dernières modifications V344 n'a été retourné par GitHub Actions. Le run V343 #52955747513 reste vert pour les six tests V343 seulement. Les 14 tests V344 et la correction V342 restent à confirmer par un nouveau run.
- Le modèle V46 réutilisé reste strictement exploratoire. La matrice des 18 GP est un scénario de recherche de 12 tours par GP dans les tests, pas une simulation de course aux distances officielles. Aucun résultat de performance n'est promu en règle de jeu.


## Diagnostic croisé V344 ajouté — 31 décembre 2026

- Ajout d'un indicateur tour par tour comparant la famille recommandée par le prototype V46 aux fenêtres candidates V255, plus un pourcentage d'alignement par scénario.
- Cet indicateur est explicitement un diagnostic de divergence entre deux couches de modèle, pas un score de précision ni une validation physique.
- Test dédié ajouté ; la suite V344 compte désormais **15 tests**.
- Commits : moteur diagnostic `8287b3b6ccff4428e9e1235c66ce80f066fdda91`, test `3eb2f3f211155e557ea6cc2a6068358035a56cb9`, documentation `cde1ebbebb2539510b45d423d9349283b5d2ddc5`.
- Aucun run CI postérieur à ces changements n'est encore disponible ; validation en attente.


## Déclenchement CI sur la dernière tête — 31 décembre 2026

Après la dernière mise à jour V344, GitHub Actions a bien créé les exécutions suivantes ; elles sont toutes encore en file d'attente au dernier contrôle :
- V343 / V344 wet-tyre scenarios : run `52956578742` (queued).
- V342 championship identity audit : run `52956578784` (queued).
- V86 dependency regression : run `52956578798` (queued).
- V294 rain physics regression : run `52956578688` (queued).
- V295/V296 full-season rain integration : run `52956578698` (queued).
Aucun résultat vert/rouge n'est encore revendiqué pour ces exécutions. La validation attend leur achèvement.


## Relevé de continuation — 31 décembre 2026

**Chantier : météo, pluie et composés intermédiaires/pluie (V343–V344).**

- Vérification des cinq exécutions GitHub Actions précédentes : V343/V344, V342, V86, V294 et V295/V296 étaient encore en file d'attente ; aucun résultat vert ou rouge n'est revendiqué.
- Audit du module V344 : détection d'un fragment `__all__` dupliqué et isolé en fin de fichier, incompatible avec une exécution Python valide.
- Correctif publié : suppression du fragment parasite, conservation de l'export `__all__` complet. Commit : [8f5fcb4](https://github.com/arnorafter/jeu-f1/commit/8f5fcb420c766fc9c0028a2fef379516184d6d5d).
- Aucun coefficient V46 n'est validé ou promu ; les fenêtres V255, les règles de pneus, les résultats historiques et les modules de production restent inchangés.
- Les incidents et la Safety Car ne sont pas commencés dans ce cycle, conformément à l'ordre demandé.

**Validation à obtenir :** exécution des tests V344 et des régressions dépendantes sur le commit correctif. Tant que les jobs ne sont pas terminés, la correction est publiée mais non certifiée par CI.


## Relevé de continuation — 31 décembre 2026 — V344 calendrier de pluie

- CI du correctif syntaxique V344 : V343 passe (6 tests), mais V344 échoue sur 3 tests. Cause identifiée dans les logs : les scénarios de test fournissaient une intensité de pluie explicite, mais le module rejetait celle-ci lorsqu'elle ne correspondait pas au drapeau pluie aléatoire produit par V292. Le générateur V292 est bien déterministe, mais son calendrier ne doit pas écraser un scénario explicite fourni par l'appelant.
- Correction fonctionnelle : le calendrier d'intensité fourni est désormais la source de vérité pour `rainfall` ; le drapeau de pluie généré par V292 est conservé séparément sous `v292_generated_rainfall` à titre de diagnostic. Les températures V292 restent utilisées. Aucun coefficient météo, seuil V255, règle de pneus ou moteur de production n'est modifié.
- Tests : remplacement du test de conflit erroné par un test de priorité du scénario explicite. Commit module [40e33fe](https://github.com/arnorafter/jeu-f1/commit/40e33feff312adc4f09ff7ae9290064c941e5523), tests [9666d8a](https://github.com/arnorafter/jeu-f1/commit/9666d8aa18f5ed170bcfe5377ffef71da6f6e3b9), documentation [7c27b76](https://github.com/arnorafter/jeu-f1/commit/7c27b764d1f504cda49e5726a9cc9c4f70c687ad).
- Validation du correctif : trois exécutions workflow ont été déclenchées par les trois commits ; la dernière (run 52957259451) était encore en file d'attente au moment du relevé. Aucun résultat de réussite n'est revendiqué.
- Contrôles précédents : V342 identité, V86 régression complète, V294 physique pluie et V295/V296 saison pluie sont terminés avec succès. Les runs V343/V344 antérieurs échouent uniquement à l'étape V344 après 6 tests V343 réussis.

**Prochaine tâche :** vérifier la CI V344 sur le dernier commit, puis bâtir une comparaison structurée des profils de pluie (averse brève, pluie persistante, forte pluie, séchage) sans transformer les coefficients V46 exploratoires en règles validées.


## Relevé de continuation — 31 décembre 2026 — matrice météo V346

- Confirmation CI V344 : workflow run [52957259451](https://github.com/arnorafter/jeu-f1/actions/runs/52957259451) terminé avec succès : 6 tests V343, 15 tests V344 et 3 tests V342, soit 24 tests réussis.
- Extension ajoutée : quatre profils contrôlés (averse brève, pluie persistante, forte pluie, piste en séchage) sur les 18 GP, soit 72 cas déterministes de recherche.
- Contrôle de versionnage : le dépôt possède déjà un relevé V345 consacré à l'équilibre entre écuries. Pour éviter tout doublon de numéro, la nouvelle matrice météo a été renommée V346. Les fichiers provisoires V345 de cette matrice ont été retirés ; le V345 historique n'a pas été modifié.
- V346 : module, cinq tests et documentation publiés ; le workflow de pluie inclut maintenant V346. Le run le plus récent sur la définition V346 est [52957639707](https://github.com/arnorafter/jeu-f1/actions/runs/52957639707), encore en file d'attente au dernier contrôle. Des runs déclenchés sur des commits antérieurs à ce renommage testent encore la version provisoire V345 et ne certifient pas V346.
- Aucun coefficient V46, seuil V255, paramètre gelé, résultat historique ou moteur de production modifié. Aucun travail sur incidents/Safety Car.

**Validation à terminer :** obtenir un résultat vert du workflow V343/V344/V346/V342 sur le commit contenant le renommage, puis vérifier les autres régressions déclenchées par le push. Aucun statut de réussite ne sera attribué à V346 avant la fin de ce run.


## Complément de validation — 31 décembre 2026 — V346

- Workflow [52957864634](https://github.com/arnorafter/jeu-f1/actions/runs/52957864634) terminé avec succès sur le commit qui contient le sixième test V346.
- Détail confirmé dans les logs : V343 6/6, V344 15/15, V346 6/6 (dont accumulation de pluie et séchage de piste), V342 3/3. **30 tests réussis** dans ce workflow.
- Contrôles adjacents : V294 run [52957864560](https://github.com/arnorafter/jeu-f1/actions/runs/52957864560) réussi ; V318 run [52957864599](https://github.com/arnorafter/jeu-f1/actions/runs/52957864599) réussi ; V342 run [52957864612](https://github.com/arnorafter/jeu-f1/actions/runs/52957864612) réussi.
- À la dernière vérification, les régressions V86 [52957864677](https://github.com/arnorafter/jeu-f1/actions/runs/52957864677) et V295/V296 [52957864567](https://github.com/arnorafter/jeu-f1/actions/runs/52957864567) étaient encore en cours. Leur succès n'est donc pas revendiqué ici.
- La PR #194 reste ouverte et non fusionnée. Comparaison de branche : 104 commits en avance, 0 en retard au relevé précédent. Aucun merge n'a été effectué.


## Relevé de continuation — 31 décembre 2026 — validation V86 et audit météo V347

- **V86 régression complète : succès confirmé.** Run [52957864677](https://github.com/arnorafter/jeu-f1/actions/runs/52957864677), job `regression`, conclusion `success`. Toutes les étapes ont terminé : régression moteur/Safety Car/V92-V93, audit identité V342, simulation V332 des 18 GP, réconciliation des classements et points, audit V342, publication de l'artefact V332, régénération des diagnostics V310/V312 et audit GPS V198.
- Résultat V332 extrait des logs : 18 GP, 18 pilotes uniques, 6 équipes, 324 départs pilotes, 468 points distribués, 540 arrêts aux stands ; identité du championnat validée. Les victoires sont réparties entre six pilotes (Prost 4, Räikkönen 2, Hamilton 5, Norris 5, Hill 1, Schumacher 1) et quatre équipes dans ce baseline (Ferrari 5, McLaren 7, Red Bull 5, Williams 1). Aucun rééquilibrage automatique n'est entrepris : les paramètres sportifs restent gelés.
- Audit GPS V198 : 48 événements candidats, 35 comparaisons position-GPS point par point, 23 accords et 12 désaccords inter-sources, 0 dépassement confirmé. Ce résultat est conservé comme diagnostic et non présenté comme preuve de dépassements validés.
- Régression saison pluie V295/V296 : run [52957864567](https://github.com/arnorafter/jeu-f1/actions/runs/52957864567) terminé avec succès, y compris les tests complets V295/V296.
- **Nouvelle avancée météo V347 :** ajout d'un audit structuré des 72 cas V346. Il expose par GP/profil les tours de pluie, pic et eau finale retenue, transitions exploratoires de gommes et alignement diagnostique V46/V255 ; il agrège les résultats par profil sans qualifier l'alignement de score de précision.
- V347 ajoute cinq tests et est intégré au workflow météo. Run CI déclenché : [52958374819](https://github.com/arnorafter/jeu-f1/actions/runs/52958374819), encore en cours au moment de ce relevé. **V347 n'est pas encore déclaré validé** avant le résultat final.
- Garde-fous inchangés : V46 reste exploratoire ; aucun coefficient n'est promu ; fenêtres V255 et règles pneus gelées ; aucun delta chrono, usure, arrêt, choix stratégique ou effet de performance de production calculé ; moteur de production inchangé. Incidents et Safety Car restent hors périmètre de ce chantier météo.


## Complément de validation — 31 décembre 2026 — V347 météo

- Run [52958374819](https://github.com/arnorafter/jeu-f1/actions/runs/52958374819) terminé avec succès ; job météo complet vert.
- Détail CI : V343 **6/6**, V344 **15/15**, V346 **6/6**, V347 **5/5**, V342 **3/3** — **35 tests réussis**.
- V347 confirme l'audit structurel des 72 cas, la complétude des 18 GP et quatre profils, les bornes des métriques, l'absence de pluie dans le scénario de séchage et le maintien des garde-fous de recherche.
- Le chantier météo dispose maintenant d'une matrice de scénarios et d'un audit descriptif reproductible. Les sorties d'alignement V46/V255 restent des diagnostics, pas une mesure de précision.
- Comparaison GitHub relevée après livraison : branche en avance de **113 commits**, **0 en retard** sur main. PR #194 toujours ouverte et non fusionnée.
- Prochaine priorité : améliorer le réalisme des calendriers de scénarios (distances réelles des GP plutôt que les 12 tours de test), puis étudier les sensibilités et divergences par profil sans promouvoir les coefficients exploratoires. Les règles pneus et paramètres gelés restent inchangés.


## Relevé de continuation — 31 décembre 2026 — météo V348 aux distances officielles

- Après validation V347 (35/35 tests météo + identité), constat confirmé : les 72 scénarios V346 utilisaient 12 tours par GP dans la matrice de test. Ce format court valide la logique, mais ne permet pas de comparer les profils sur des durées de course réalistes.
- Nouvelle version V348 : les quatre profils météo sont désormais exécutés avec les nombres de tours officiels de référence propres à chaque GP, issus de V272. Le résultat conserve aussi les distances de course et années de référence V272.
- Couverture : 18 GP × quatre profils = 72 scénarios, avec une durée propre à chaque circuit (au lieu de 12 tours uniformes).
- Ajout des tests de concordance exacte des tours V272, couverture des 72 cas, acceptation par l'audit V347, déterminisme et garde-fous de recherche.
- Fichiers V348 : module, cinq tests et README ; workflow météo étendu à V348.
- CI V348 : déclenchement attendu sur le commit du workflow ; résultat à confirmer avant de déclarer la version validée.
- Garde-fous inchangés : V46 reste exploratoire, V255 inchangé, pas de chronos/usure/stratégie de production, pas de changement moteur.


## Point de contrôle CI — V348 — 31 décembre 2026

- Le workflow météo V348 a été créé : run [52958560845](https://github.com/arnorafter/jeu-f1/actions/runs/52958560845), état observé : en cours à l'étape d'installation des dépendances. Les étapes V343/V344/V346/V347/V348/V342 ne sont pas encore toutes terminées ; aucun succès V348 n'est revendiqué.
- Comparaison de branche actualisée après les livraisons : **121 commits en avance sur main, 0 en retard**. PR #194 reste ouverte et non fusionnée.


## Complément de validation — 31 décembre 2026 — V348

- Workflow [52958560845](https://github.com/arnorafter/jeu-f1/actions/runs/52958560845) terminé avec succès.
- Détail : V343 6/6, V344 15/15, V346 6/6, V347 5/5, V348 5/5, V342 3/3 — **40 tests réussis**.
- V348 utilise bien les nombres de tours officiels V272 pour les 18 GP et les quatre profils météo, et son résultat est accepté par l'audit V347.
- La matrice passe donc de 12 tours uniformes de test à des distances de course propres à chaque GP. Les coefficients météo et les fenêtres pneus ne changent pas.

## Relevé de continuation — 31 décembre 2026 — V349 sensibilité drainage

- V349 étudie l'effet de trois valeurs de drainage de test (0,25 / 0,50 / 0,75) sur les classements exploratoires V46, sur les distances officielles V272.
- 144 comparaisons sont construites : 18 GP × quatre profils × deux niveaux comparés à la référence 0,50.
- Mesures : variation de l'eau effective, tours où le meilleur composé change, tours où l'ordre complet des cinq composés change. Le code contrôle aussi que l'état d'eau retenue par tour reste identique entre niveaux de drainage.
- Ces valeurs sont des hypothèses de sensibilité, pas des mesures de circuits ou coefficients validés. Aucun paramètre de production, fenêtre V255, règle pneu, chronométrie ou usure n'est modifié.
- V349 : module, cinq tests, README et étape CI ajoutés. Run CI en attente de confirmation ; aucun statut vert n'est revendiqué à ce stade.


## Point de contrôle CI — V349 — 31 décembre 2026

- Workflow V349 : run [52958729876](https://github.com/arnorafter/jeu-f1/actions/runs/52958729876), état queued au dernier relevé. La suite doit confirmer V343/V344/V346/V347/V348/V349/V342 avant toute validation finale.


## Point de contrôle de branche — 31 décembre 2026

- Comparaison actualisée après les livraisons V348/V349 : branche de travail **132 commits en avance**, **0 en retard** sur main.
- Le run V349 [52958729876](https://github.com/arnorafter/jeu-f1/actions/runs/52958729876) est en cours ; au dernier contrôle, installation des dépendances en cours. Les tests V349 et les contrôles précédents restent à attendre dans ce run.


## Vérification détaillée — V198 — 31 décembre 2026

- Analyse de l'artefact V198 et récupération des données sources V190/V192. Les 12 désaccords sont 12 comparaisons réparties sur 12 événements ; tous ont un snapshot de classement à l'horodatage exact de l'événement.
- Les échantillons GPS des deux pilotes ont le même horodatage dans chaque comparaison : aucun décalage entre les deux flux GPS. Le décalage du GPS par rapport au classement varie de 24 à 161 ms, car V198 sélectionne le point enregistré le plus proche sans interpolation.
- Quatre cas prioritaires ont un écart longitudinal GPS supérieur à la somme des distances de projection au tracé : Australie 44/14, Espagne 55/44, Pays-Bas 16/11, Mexique 14/30. Cette somme est un repère de prudence, pas une borne statistique formelle.
- Abu Dhabi contient deux événements réciproques de la même paire, séparés de 47 ms ; ils sont traités comme un seul épisode potentiel.
- **Verdict : cause des 12 contradictions non établie individuellement.** Aucun correctif moteur, classement ou règle sportive n'est appliqué. Un audit temporel avec interpolation entre échantillons GPS encadrants et contrôle de stabilité géométrique est nécessaire avant clôture.
- Rapport détaillé : [V198 — vérification des 12 désaccords](EXECUTIONS/V198-VERIFICATION-12-DESACCORDS-2026-12-31.md) — commit [634e204](https://github.com/arnorafter/jeu-f1/commit/634e20464414e818c666c797f28d29f7389dee7d).

## Validation météo — V349 — 31 décembre 2026

- Workflow [52958729876](https://github.com/arnorafter/jeu-f1/actions/runs/52958729876) terminé avec succès : V343 6/6, V344 15/15, V346 6/6, V347 5/5, V348 5/5, V349 5/5, V342 3/3 — **45 tests réussis**.
- V349 valide la matrice de sensibilité drainage bas/référence/haut sur 18 GP et quatre profils, aux distances de référence V272. Les entrées de drainage restent hypothétiques ; V46 reste exploratoire.
- La chaîne de scénarios météo V343–V349 est maintenant verte sur ce workflow. Cela valide les calculs et les garde-fous de recherche, pas encore les coefficients météo comme règles de production.


## Clôture diagnostic GPS — V198/V199 — 31 décembre 2026

- V199 [run 51934553362](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362) terminé avec succès ; artefact [17905844256](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362/artifacts/17905844256).
- Sur 35 snapshots encadrés par GPS commun : 23 soutiennent le classement, 11 montrent le même ordre GPS contradictoire avant et après, 1 traverse un changement d'ordre (Espagne 55/44).
- Conclusion : 11 contradictions persistantes entre sources, 1 cas temporellement ambigu. Aucune source fautive ne peut être désignée sans référence indépendante ; zéro dépassement confirmé.
- Diagnostic V198/V199 clôturé. Aucun changement de classement, de règle sportive ou de moteur n'est appliqué. Rapport mis à jour dans `SUIVI/EXECUTIONS/V198-VERIFICATION-12-DESACCORDS-2026-12-31.md`.


## Relevé horaire — 31 décembre 2026 — V350 intensité de pluie

- V198/V199 clôturé au niveau diagnostic après analyse des 35 brackets GPS : 23 accords, 11 contradictions GPS persistantes, 1 bracket traversant un changement d'ordre. Zéro dépassement confirmé ; aucun correctif moteur/classement justifié.
- V349 météo est vert : run [52958729876](https://github.com/arnorafter/jeu-f1/actions/runs/52958729876), **45 tests réussis** sur V343/V344/V346/V347/V348/V349/V342.
- Nouvelle avancée météo V350 : sensibilité à l'intensité de pluie 0,80× / 1,00× / 1,10×, quatre profils × 18 GP aux distances V272. Les températures V292, le calendrier des tours pluvieux, le vent, l'eau initiale et le drainage sont tenus constants ; le profil sans pluie sert de contrôle.
- Tests et publication de l'artefact intégrés au workflow météo. CI [52959724525](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525) déclenchée ; état initial queued. Aucun résultat V350 n'est revendiqué avant achèvement.
- Rapport d'exécution : [V350 — intensité de pluie](EXECUTIONS/V350-INTENSITE-PLUIE-2026-12-31.md).


## Complément de validation — V350 intensité de pluie — 31 décembre 2026

- Workflow [52959724525](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525) terminé avec succès ; chaîne complète V343/V344/V346/V347/V348/V349/V350/V342 : **50 tests réussis**.
- Artefact [18328410065](https://github.com/arnorafter/jeu-f1/actions/runs/52959724525/artifacts/18328410065) : 144 comparaisons (18 GP × quatre profils × deux niveaux) et 4 392 tours par niveau.
- Intensité 0,80× vs 1,00× : variation moyenne absolue de l'eau retenue 0,047694 ; 525 tours avec meilleur composé différent ; 1 249 avec ordre complet différent ; 490 avec fenêtres V255 différentes.
- Intensité 1,10× vs 1,00× : variation 0,017913 ; 179 tours avec meilleur composé différent ; 712 avec ordre complet différent ; 155 avec fenêtres V255 différentes.
- Contrôle piste en séchage : aucune différence de composé ou de fenêtre. Le modèle V46 exploratoire réagit bien à l'intensité ; ces perturbations synthétiques ne constituent pas une calibration réelle.
- Rapport de résultats : [V350 — résultats](EXECUTIONS/V350-RESULTATS-2026-12-31.md). V255, règles de pneus, chronos, usure et moteur de production restent inchangés.

## Prochaine étape météo
Confronter les profils synthétiques à des observations météo historiques de course réellement disponibles et sourcées, puis déterminer quelles valeurs peuvent être calibrées. Les références historiques manquantes ne doivent pas être remplacées par des valeurs inventées.


## Collecte météo historique V290 — 31 décembre 2026

- Artefact du run [52349918564](https://github.com/arnorafter/jeu-f1/actions/runs/52349918564) analysé : 15/18 GP avaient une météo Race OpenF1 exploitable ; trois échecs : Canada (404 du filtre lieu), Hockenheim et Nürburgring (FastF1 DataNotLoadedError).
- Correction du mapping canadien « Montréal » et test unitaire ajouté ; provenance du collecteur clarifiée OpenF1/FastF1.
- Collecte des 18 GP réactivée dans le workflow, avec artefact conservé même si une session manque. Run [52960284377](https://github.com/arnorafter/jeu-f1/actions/runs/52960284377) en cours à l'installation des dépendances ; couverture après correctif non encore confirmée.
- Rapport d'exécution : [V290 — collecte historique](EXECUTIONS/V290-COLLECTE-HISTORIQUE-2026-12-31.md).


## Résultat collecte historique V290 — 31 décembre 2026

- Run [52960442646](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646) : tests V290 réussis, collecte terminée, artefact [18326833925](https://github.com/arnorafter/jeu-f1/actions/runs/52960442646/artifacts/18326833925).
- Couverture réelle **16/18 GP**. Le mapping « Montréal » corrige le Canada ; le contrôle de débit évite le 429 sur la Chine.
- Hockenheim 2019 et Nürburgring 2020 restent indisponibles via le repli FastF1 (DataNotLoadedError). Le workflow reste rouge pour signaler honnêtement la couverture incomplète ; l'artefact est préservé.
- Aucun remplissage artificiel des deux sessions manquantes. La météo réelle peut servir à une analyse partielle 16/18, pas à une calibration finale complète.


## Relevé horaire — 31 décembre 2026, 13h04 — V351

- **Cumul global : 82 % conservé** ; delta revendiqué : **+0 point**. La correction concerne la CI de collecte historique, pas une fonctionnalité météo de production.
- Branche de travail : `feature/v332-full-season-integrated-simulation`, PR #194 vers `main`.
- V86 sur le commit V332 : run 52960894183, success.
- V290 : les tests de contrat ont réussi (8/8), mais la collecte externe obligatoire a échoué à 16/18 (Hockenheim et Nürburgring : données FastF1 non chargées). Cette collecte avait été rendue obligatoire à tort, contrairement au contrat déjà présent sur `main`.
- Correctif V351 publié : retrait de la collecte réseau obligatoire ; météo de jeu procédurale V292/V293 inchangée. Commit code : `fafdb31029ef2b9f38fd943420d86d94c3c219d2`. Journal : [V351](EXECUTIONS/V351-2026-12-31.md).
- CI post-correctif encore à confirmer ; aucun succès post-correctif revendiqué. Aucun test local exécuté faute de worktree.
- Aucun merge, déploiement, paiement, activation de facturation ou moyen de paiement ajouté.


## Références météo allemandes — V351 — 31 décembre 2026

- Qualification sourcée des deux sessions manquantes : Hockenheim 2019 = course humide et changeante avec assèchement final ; Nürburgring 2020 = course principalement nuageuse et fraîche (8 °C air / 17 °C piste selon Haas), mais week-end très humide et risque de pluie annoncé à 60 % le dimanche.
- Distinction adoptée : prior climatique sec possible avec risque humide non nul pour les simulations génériques ; pour le rejeu historique, conserver les conditions réelles documentées de chaque édition. Les deux ne doivent pas être confondus.
- Les sources climatiques ne justifient pas un soleil systématique : Hockenheim juillet autour de 32 % de jours humides ; Nürburgring environ 13 jours pluvieux en juillet. Ces taux mensuels ne sont pas des probabilités directes de pluie le jour de course.
- Dossier sourcé : [V351 — météo allemande](../V351/german_weather_evidence_v351.md), commit [f603585](https://github.com/arnorafter/jeu-f1/commit/f6035853513ddbe127baa1cd3292a90384437fa8).
- V290 reste à 16/18 pour les observations numériques. Les deux résumés historiques qualitatifs ne sont pas convertis en fausses séries de températures ni en valeurs V290.
- Aucun coefficient, règle de pneus, fenêtre V255, chrono, usure ou moteur de production modifié.


## Calibration climatologique allemande — V352 — 31 décembre 2026

- Nouveau module versionné V352 : probabilités de pluie de session 32 % Hockenheim (juillet) / 27 % Nürburgring (proxy automne-octobre), donc 68 % / 73 % sec. Sources WeatherSpark et limites documentées.
- Tirage pluie/sec déterministe par seed, puis génération de la météo de course via V292. V292 reste inchangé ; les probabilités restent en recherche et ne sont pas promues en production.
- CI [52961728928](https://github.com/arnorafter/jeu-f1/actions/runs/52961728928) verte : V292 7/7, V352 5/5, **12 tests réussis**.
- Rapport : [V352 — calibration allemande](EXECUTIONS/V352-CALIBRATION-ALLEMANDE-2026-12-31.md).
- Non travaillé : aucun autre circuit ni réglage météo de production, aucun changement V46/V255, pneus, chronos, usure ou moteur.


## Mise en application des probabilités allemandes dans V292 — 31 décembre 2026

- V292 utilise maintenant Hockenheim 32 % humide / 68 % sec (juillet) et Nürburgring 27 % humide / 73 % sec (proxy saison automnale). Les 16 autres profils sont inchangés.
- V352 conserve la provenance, la méthode, les incertitudes et le tirage reproductible par seed. La calibration est explicitement une approximation quotidienne vers session de course ; elle ne prétend pas mesurer la pluie à l'heure exacte du GP.
- Premier contrôle après promotion : V292 **8/8 tests verts**, mais V352 a détecté une incohérence de nom de métadonnée (1 échec / 5 tests). Le garde-fou a été corrigé ; nouvelle CI PR [52962224413](https://github.com/arnorafter/jeu-f1/actions/runs/52962224413) en attente au moment de ce relevé. Ne pas annoncer la chaîne entièrement verte avant sa fin.
- Rapport V352 : [calibration allemande](EXECUTIONS/V352-CALIBRATION-ALLEMANDE-2026-12-31.md). Aucun coefficient V46, fenêtre V255, règle de pneus, chrono, usure ou moteur course modifié.


## Validation après application dans le moteur météo — V352/V292 — 31 décembre 2026

- Régression météo [52962224413](https://github.com/arnorafter/jeu-f1/actions/runs/52962224413) verte : V292 **8/8 tests**, V352 **5/5 tests** (13 tests cumulés).
- Régression intégration saison [52962224459](https://github.com/arnorafter/jeu-f1/actions/runs/52962224459) verte : **162 tests et 65 sous-tests réussis**, incluant V295/V296/V298 et les audits de pluie V300/V301.
- Les deux probabilités calibrées sont donc reprises par le générateur V292 utilisé par les adapters de course/saison qui importent V292. Les deux probabilités sont déterministes par seed.
- Régression complète V86 [52962224471](https://github.com/arnorafter/jeu-f1/actions/runs/52962224471) encore en cours ; ne pas annoncer sa validation avant la fin.


## Fusion V352 et contrôle de synchronisation — 31 décembre 2026, 12h20 UTC

- PR #194 fusionnée dans `main` par merge commit `ee34874a5cf11cef16848028d0d0df98c29a1a1e`. La tête de `main` correspond au commit de fusion. Les validations pré-fusion V86, météo V292/V352 et intégration saison sont vertes.
- Workflows déclenchés sur le commit de fusion : V292/V352 vert ; V318/V342 verts ; V86, V290 et V295/V296 encore en cours au relevé.
- Auto-déploiement Render déclenché sur `main`. Build réussi, mais le premier démarrage s'est terminé en échec car V111 ne trouvait pas les modules historiques importés par nom depuis `V91/` et `V215/`. Une instance de retry a ensuite démarré et répondu aux checks `/api/health`, mais l'état de déploiement est resté failed : ne pas considérer Render validé.
- Correctif isolé ouvert en PR #195 : ajout explicite de `V91/` et `V215/` au `sys.path` avant les imports applicatifs. Aucun changement de règle, moteur, coefficient ou donnée sportive. PR #195 attend la régression V86 avant fusion.
- Déploiement Render : plan Free, aucun achat ni changement de facturation effectué.

## Suite fonctionnelle après météo

La prochaine priorité fonctionnelle retenue est la chaîne incidents / Safety Car, en commençant par l'audit des règles déjà approuvées pour les erreurs graduées, sorties, tête-à-queue et abandons. V126/V127 fournissent déjà les interfaces d'observation et de contexte physique, mais pas de générateur de production ni de politique validée. V217–V220 ne font que stocker/valider des incidents externes. Ne créer aucune probabilité, gravité, pénalité ou durée non retrouvée dans les règles sources. Après validation de la source, intégrer le producteur d'incidents puis la politique Safety Car dans la boucle physique, sans VSC.


## Exécution V354 — 31 décembre 2026, 12h35 UTC

- PR #194 fusionnée : V352 et simulation complète V332 dans `main`.
- PR #195 fusionnée après régression V86 réussie. Le déploiement Render a révélé un import top-level V98 manquant.
- PR #196 fusionnée après régression V86 réussie. Le test Render a ensuite montré que le motif de découverte ne couvrait pas les dossiers à deux chiffres (V91/V98) ; le service ne démarre donc pas encore.
- PR #198 corrige le chargement des dossiers V## et V###. La première régression a validé le chargement applicatif mais échoué sur le test qui exigeait à tort les dossiers V40/V41 (ces modules sont extraits dans runtime depuis l'archive). PR #199 a corrigé cette assertion et a été fusionnée dans la branche de #198. Nouvelle régression V86 en cours ; ne pas fusionner #198 avant son succès.
- PR #197 / V354 : readiness gate incidents/Safety Car créé, 5 tests unitaires exécutés localement avec succès. PR en attente d'intégration après stabilisation Render.
- V354 distingue le périmètre qualitatif approuvé (tâches 59/60), les interfaces existantes V87/V126/V127, les observations historiques V124 et les scénarios QA V125.
- Aucun modèle de production d'incidents activé : fréquences, gravités/conséquences, déclenchement SC, durée/rentrée et relance physique restent non spécifiés. Aucun seuil ni coefficient inventé ; VSC reste exclue.
- Aucun changement des règles sportives, coefficients, roster, résultats ou données historiques. Aucune dépense Render.

## Travail lancé dans cette exécution
- Infrastructure : correction successive de la résolution d'import Render, avec PR #195/#196 fusionnées et PR #198 en validation.
- Course : V354, contrat machine-readable de readiness incidents/Safety Car, README et 5 tests.
- Non travaillé : aucun nouveau paramètre de course ou règle d'incident ; aucune mécanique de production non validée.


## Synchronisation après PR #198 et #197 — 31 décembre 2026, 12h42 UTC

- PR #198 fusionnée dans `main` (merge commit `cc4c99eebf820caee12ac13a46532a61e25f2bfd`). Les régressions V86, V295/V296, V322, V235, V284, V318 et V236 sont toutes vertes. Le correctif ajoute les chemins des dossiers versionnés à deux et trois chiffres ; aucune règle sportive ne change.
- PR #197 fusionnée dans `main` (merge commit `bf49e0b36ffe3b4f77636b8e0ea47ace647c1edb`). Le workflow V354 readiness gate est vert sur le commit de PR : aucune politique d'incident n'est activée tant que les paramètres manquants ne sont pas validés.
- Render a démarré le déploiement du commit #198 : build réussi, phase de mise à jour encore en cours au relevé (12h42 UTC). Le service n'est pas encore déclaré opérationnel ; attendre la fin du déploiement et vérifier le health endpoint.
- Aucun achat, changement de plan ou dépense supplémentaire. Aucun coefficient, chronométrage, résultat historique ou règle de course modifié.

## Travail lancé dans cette exécution
- Infrastructure : validation de six suites CI et fusion du correctif Render #198 ; suivi du redéploiement réel.
- Règles incidents / Safety Car : validation CI et fusion de V354 (#197), qui formalise les blocages avant toute production.
- Suite : terminer la validation Render, puis auditer les contrats V126/V127/V87/V91 pour préparer le raccord physique sans créer de probabilités, durées ou conséquences arbitraires.
- Non travaillé : aucun nouveau réglage, aucune modification du moteur de pneus/pluie, aucune règle d'incident ou de Safety Car non validée.


## Validation finale Render — 31 décembre 2026, 12h43 UTC

- Déploiement du correctif #198 : `dep-dcr4r2rncjis73e47ne0` terminé en `live`; déploiement V354 #197 puis synchronisation documentaire main également terminés avec succès (`dep-dcr4r84aluas738viai0`, puis `dep-dcr4rdq6phbs73bklt90`).
- Logs Render : démarrage `python V111/f1_web_service_v111.py`, message `F1 Manager V111 listening on 0.0.0.0:10000`, message `Your service is live`, réponses répétées aux checks `GET /api/health` et chargement de `/index.html`. Service non suspendu, plan Free.
- Conclusion : déploiement et contrôles de santé Render confirmés par les événements et logs du fournisseur. URL : https://jeu-f1-manager-j9um.onrender.com
- Le prochain travail fonctionnel reste l'intégration physique SC. L'audit des contrats confirme que V126/V127 exigent une source d'incidents et une politique SC fournies par appelant ; V98 est post-simulation ; V102 pilote un drapeau SC lap-by-lap mais ne réalise ni compression physique du peloton ni relance physique. Aucun comportement de jeu n'est donc activé sans validation des règles manquantes.


## V355 — projection contrôlée de la file Safety Car — 31 décembre 2026, 12h48 UTC

- Livraison additive : `V355/safety_car_queue_projection_v355.py`. Elle reçoit un snapshot V91 complet à 18 voitures, valide le tour et les identifiants, transmet progression fractionnaire et temps écoulé au contrôleur V87 et restitue l'ordre de file logique.
- Six tests unitaires V355 réussis dans GitHub Actions (6/6). Deux exécutions du workflow dédié ont terminé avec succès ; le test chronométrie gelée lancé en parallèle est également vert.
- Limite volontaire : il s'agit d'une projection d'ordre de contrôle, pas d'une simulation physique. Aucune distance spatiale, vitesse Safety Car, compression, mouvement de rattrapage ou relance physique n'est calculé.
- PR #200 ouverte : https://github.com/arnorafter/jeu-f1/pull/200. Fusion après validation de l'ensemble des contrôles.
- Aucun coefficient, chronométrage, règlement, score, comportement de pneu ou résultat historique modifié ; aucune VSC.

### Travail lancé dans cette exécution
- Bloc Safety Car : adaptation contrôlée des 18 lignes V91 vers V87 ; validation des entrées et ordre stable ; tests et workflow dédiés.
- Livrable attendu : PR #200 avec projection et garde-fous vérifiables.
- Non travaillé : modèle de vitesse SC, compression spatiale, règles de relance et politique d'incidents, toujours bloqués par les paramètres non validés de V354.


## Synchronisation V355 / lancement V356 — 31 décembre 2026

- PR #200 V355 fusionnée dans `main` : `042ec590e68c5ff0f7769acb53e82c59df673774`.
- Tous les contrôles du commit final V355 sont verts : projection Safety Car, chronométrie gelée V318, physique pluie V294 et intégration saison V295/V296.
- Audit des interfaces réelles : `RaceStandingV91` contient `progress_laps` et `elapsed_s`, mais aucune position spatiale en mètres, aucun horodatage de position, aucune position/vitesse Safety Car, ni géométrie circuit dans le contrat examiné.
- V356 livré sur branche `feature/v356-spatial-safety-car-readiness` : audit fail-closed et 5 tests pour garder le raccord spatial bloqué tant que les vraies données manquent. PR #201 en cours de préparation.
- Aucun changement des paramètres sportifs, coefficients, chronos, résultats, pneus ou règles ; aucune VSC. Aucun achat ni changement de facturation.

### Travail lancé dans cette exécution
- Bloc Safety Car : clôture et fusion V355 après validation complète CI ; inspection des contrats V91/V101/V272 ; création de l'audit V356 et de ses tests.
- Livrable attendu : validation CI de V356 et PR #201.
- Non travaillé : aucun modèle de vitesse SC, aucune compression spatiale, aucune règle de rattrapage ou relance, aucun producteur d'incidents. Ces comportements restent bloqués par l'absence de données et de paramètres approuvés.
- Rapport : [V356 — audit spatial Safety Car](EXECUTIONS/V356-AUDIT-SPATIAL-SAFETY-CAR-2026-12-31.md).


## Synchronisation V356 — 31 décembre 2026, 13h56 UTC

- PR #201 V356 fusionnée dans `main` : merge commit `2aea7a729f71b262fd3a0be5db503a6663654e24`.
- Les quatre workflows du commit final `53e32acbbeae1429118aa4b9cb94c5465687af45` sont verts : audit spatial V356, chronométrie gelée V318, physique pluie V294 et intégration saison V295/V296.
- Le premier test V356 avait échoué uniquement parce qu'il importait le moteur V91 complet sans restaurer ses modules historiques. Le test a été corrigé pour auditer les champs documentés du dataclass V91 sans dépendance d'exécution ; la CI finale confirme le succès.
- Inspection complémentaire des sources : V141 contient 12 lignes centrales TUMFTM en coordonnées métriques ; V115 contient 18 profils simplifiés de longueur et de catégories ; V162 peut dériver des enveloppes de vitesse modélisées à partir de V141, mais seulement avec des hypothèses explicites (accélération latérale et vitesse maximale). V160/V161 attendent un solveur et des paramètres dynamiques fournis ; V91 n'a toujours pas de positions spatiales de course.
- Aucune géométrie, vitesse SC, accélération, friction ou règle de course n'est créée ou validée par cette inspection. Les profils V162 restent modélisés, non empiriques.
- Aucun changement des paramètres sportifs, coefficients, chronos, résultats, pneus ou règles ; aucune VSC. Aucune dépense ni facturation.

### Travail lancé dans cette exécution
- Bloc Safety Car / données piste : fusion V356 après validation CI ; audit documentaire des sources V141/V115/V160/V161/V162 et de leurs limites.
- Suite : vérifier la couverture et l'intégrité des 12 géométries V141, sans les confondre avec les 18 profils simplifiés V115 ni les traiter comme télémétrie SC.
- Non travaillé : aucun modèle physique Safety Car, aucune compression, aucune politique d'incident, aucune procédure de relance ou coefficient non validé.


## V357 — audit d'intégrité des géométries V141 — 31 décembre 2026, 13h56 UTC

- PR #201 / V356 fusionnée dans `main` : `2aea7a729f71b262fd3a0be5db503a6663654e24`. Les quatre workflows du commit final sont verts.
- Audit des sources V115/V141/V160/V161/V162 : les 12 lignes centrales V141 sont des données de géométrie source ; les 18 profils V115 sont des données simplifiées distinctes ; V162 produit des enveloppes modélisées seulement avec des hypothèses explicites ; V160/V161 attendent des entrées dynamiques calibrées.
- V357 ajouté sur `feature/v357-track-geometry-integrity-audit` : validation structurelle du dataset V141, coordonnées finies, identifiants uniques, compteurs et segments non nuls ; longueur de polyligne exposée uniquement comme diagnostic. Six tests sur le dataset réel.
- PR #202 en attente de CI. Aucun modèle de mouvement ou Safety Car, aucun coefficient, aucune règle, aucune donnée historique modifiés. Aucune dépense.

### Travail lancé dans cette exécution
- Bloc géométrie / préparation du raccord physique : audit des sources existantes et création V357.
- Livrable attendu : six tests verts sur le dataset V141 et fusion après validation.
- Non travaillé : aucun profil de vitesse nouveau, aucune calibration de voiture, aucun mouvement spatial SC, aucune règle d'incident/restart.
- Rapport : [V357 — audit d'intégrité des géométries](EXECUTIONS/V357-AUDIT-INTEGRITE-GEOMETRIES-2026-12-31.md).


## Relevé horaire — 31 décembre 2026, 15hxx UTC — V358/V359

- **Cumul conservé : 82 % ; delta fonctionnel revendiqué : +0 point.** V359 corrige un statut de readiness devenu obsolète ; il ne livre pas une nouvelle mécanique de course et ne justifie aucun gain artificiel.
- V358 est fusionnée dans main (merge commit `4aa5a020f5e96ec578c4a8c067f8431c518560de`). Workflow dédié post-fusion [run 52978150865](https://github.com/arnorafter/jeu-f1/actions/runs/52978150865) : success, 5/5 tests.
- V359 ajoute un audit fail-closed de la calibration V318 et du pont V319. V118 classe désormais `driver_pace` comme disponible : 18 pilotes × 18 GP = 324 couples, calibration figée, parcours V103 et V261.
- PR #205 ouverte vers main : https://github.com/arnorafter/jeu-f1/pull/205.
- GitHub Actions V86 [run 52978404202](https://github.com/arnorafter/jeu-f1/actions/runs/52978404202) : en cours au relevé. Aucun test vert revendiqué pour V359 et aucune fusion.
- `incident_policy` reste manquant ; le readiness global reste fermé. Géométrie, réglages, pneus humides et météo/Safety Car conservent leurs statuts partiels.
- Aucun coefficient, profil, chrono, règle sportive, barème, calendrier ou historique modifié. Aucun déploiement manuel, achat, paiement ou changement de facturation.
- Rapport : [V359 — réconciliation readiness pilote](EXECUTIONS/V359-2026-12-31.md).

### Travail lancé dans cette exécution
- Bloc : readiness et chronométrie pilote.
- Livrable : V359, raccord du statut V118 à la preuve V318/V319, tests V359 et mise à jour CI.
- Non travaillé : moteur physique Safety Car, génération d'incidents, pneus humides, réglages, géométrie physique et équilibrage sportif.
- Suite : attendre la CI V86, examiner les logs si elle échoue, puis décider de la fusion uniquement après validation.


## Relevé horaire — 31 décembre 2026 — V360/V361

- V360 / PR #206 fusionnée dans `main` : commit `b7c8a94c361945a65cca29108c35dce3182374ae`. La CI PR V86 est verte ; le contrôle post-fusion est encore en cours au relevé.
- V361 ajoute des données source pour les six circuits manquants : Silverstone (1 178 points), Imola (84), Hockenheim (914), Nürburgring (1 029), Belgique/Spa (1 401), Bahreïn/Sakhir (1 082).
- Cinq tracés viennent de TUMFTM/racetrack-database, commit `e59595d1f3573b30d1ded6a08984935b957688e0`, licence LGPL-3.0 et attribution OpenStreetMap indiquée par la source. Imola vient de often-called-pk/all-f1-tracks-gps, commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6`, licence MIT ; largeur non fournie et provenance amont non auditée.
- Données additives uniquement : V141/V115, chronos, coefficients, physique et règles sportives inchangés. Aucun modèle Safety Car ou télémétrie de course n'est déduit.
- PR #207 V361 en préparation de validation CI. Avancement global maintenu à 87 % ; pas de hausse avant validation de la livraison et de sa régression.
- Aucune dépense, activation de facturation ou déploiement payant.

### Travail lancé dans cette exécution
- Bloc géométries : fusion V360 ; acquisition, normalisation et audit de six jeux de coordonnées sources ; conservation des limites de licence et de provenance ; tests V361 et workflow dédié.
- Livrable attendu : PR #207 avec six tracés contrôlés et CI verte.
- Non travaillé : calibration topographique, largeur Imola, raccord télémétrie course, vitesses Safety Car, dynamique véhicule, chronométrie et règles sportives.


## Relevé horaire — 31 décembre 2026 — V361/V362

- V361 / PR #207 fusionnée après réussite des quatre contrôles CI. Commit de fusion : `2bb90269e41a7e950c1026f6e95b559e658f93b8`.
- Régression V86 post-fusion de V360 : succès (run 52984094316).
- V362 ajoute un contrôle croisé des 12 géométries V141 et des six ajouts V361 contre le calendrier V114 de 18 GP. Le contrôle vérifie couverture univoque, provenance, coordonnées finies, comptes et disponibilité explicite des largeurs.
- Aucun profil V115, chrono, coefficient, règle, modèle Safety Car ou paramètre de physique modifié.
- Avancement global maintenu à 87 % en attendant validation du nouveau contrôle de fermeture.

### Travail lancé dans cette exécution
- Bloc géométries : fusion V361 puis audit de fermeture de la couverture 18/18 (V362), avec tests et workflow dédiés.
- Livrable attendu : rapport prouvant la présence de 18 lignes centrales sources, sans assimiler présence de données à certification topographique.
- Non travaillé : recalibration V115, largeurs absentes d'Imola, télémétrie course, vitesse Safety Car, chronos et règles sportives.


### Complément V362 — correction du cas Imola

- Première CI V362 [run 52985287329](https://github.com/arnorafter/jeu-f1/actions/runs/52985287329) : 4 tests verts, 3 erreurs sur la géométrie Imola. Le journal a révélé que la ligne GeoJSON est explicitement fermée (premier point répété en dernier) ; l'audit ajoutait à tort un segment de fermeture supplémentaire de longueur nulle.
- Correctif V362 : détection des lignes déjà fermées ; le segment de fermeture n'est ajouté que si la source ne l'est pas. La précision des coordonnées projetées Imola a également été portée à six décimales pour conserver les détails métriques.
- Correctifs publiés : fb80c5eab2017d02272e1ff1d7fb59b81b6cda89 (gestion d'une ligne déjà fermée) et 2264c91843ab056f5b91acd74c6ecbe4474f2245 (précision Imola). Les nouveaux workflows sont en attente/en cours ; aucun succès n'est revendiqué à ce stade.
- La PR #208 reste ouverte et non fusionnée. Cumul global maintenu à 87 %.

## 31/12/2026 — V363 audit de densité des géométries V361
- V362 fusionnée sur main : PR #208, merge commit `869f8c37568851890a01596002c25c215ba96b56`. Les contrôles post-merge initiaux sont verts.
- V363 : audit des espacements inter-points des six géométries ajoutées. Les cinq tracés TUMFTM ont une médiane proche de 5 m et un P95 proche de 5 m. Imola (84 points) présente une médiane de 23,85 m, un P95 de 213,71 m et un maximum de 427,28 m : revue qualité nécessaire avant usage géométrique détaillé.
- Ajout d'un module de contrôle générique, six tests et un rapport ; aucun tracé source ni paramètre de simulation n'est modifié.
- Avancement global maintenu à **87 %** : diagnostic de qualité, pas correction ni livraison d'une géométrie validée.
- Branche : `feature/v363-centerline-density-quality-audit`.

## 31/12/2026 — V363 fusionnée et V364 contrôle de référence Imola
- PR #209 / V363 fusionnée dans main : merge commit `b5dbbb21a5fa7a643ffb8d7c58219402b7dd3156`. Les cinq contrôles CI de la tête V363 ont terminé success ; les contrôles post-fusion étaient encore en cours au relevé.
- V364 compare la longueur de la polyligne Imola (4 907,09 m) à la longueur de ligne centrale FIA 2025 (4 909 m) : écart −1,91 m, soit −0,039 %, dans le garde-fou de 0,1 %.
- Cette cohérence de longueur globale ne résout pas la faible densité locale : maximum 427,28 m. Le P95 nearest-rank correct est 241,52 m ; la première note V363 indiquait 213,71 m avec une autre convention d'index. Correction explicitement documentée en V364, sans réécriture de l'historique.
- Ajout du module V364, six tests, rapport et workflow CI. Aucun tracé, largeur, chrono, coefficient, physique ou règle sportive modifié.
- Avancement global maintenu à **87 %**.

- CI V364 première exécution run 52987343308 : cinq tests sur six verts ; le test nearest-rank a échoué parce que le fixture était une ligne ouverte et que le segment de fermeture (100 m) était correctement ajouté. Fixture corrigé pour refléter explicitement cette règle ; correctif commit `e4b44a20eeeeb2f6c8da9d83e67d2d0a699b5aee`. Nouvelle CI run 52987444517 en attente au relevé ; ne pas annoncer V364 verte avant son résultat.


## Relevé horaire — 31 décembre 2026, 16h08 Europe/Paris — V364/V365
- V364 / PR #210 fusionnée dans `main` : commit `29b179056f5f6449127f2cef2d371e224b54766b`. Les quatre workflows du commit de correction V364 sont terminés en succès : audit Imola, V318, V294 et V295/V296.
- V365 ajoute un diagnostic contextuel du segment Imola de 427,28 m : index 54, segment précédent 12,63 m, suivant 5,98 m, écarts de cap 7,96° à l'entrée et 23,35° à la sortie.
- Interprétation prudente : compatible avec une longue ligne droite ou une portion faiblement courbe ; les extrémités ne prouvent pas l'absence de courbure au milieu. Une longue ligne droite n'est pas un défaut en soi.
- Les dépôts often-called-pk et bacinger contiennent exactement le même GeoJSON Imola (SHA blob `90aebe557a9f37960c612ea341beb143ee30198d`). Le catalogue TUMFTM ne liste pas Imola : aucune seconde source indépendante plus dense trouvée à ce stade.
- Branche V365 : `feature/v365-imola-long-segment-context-audit`. Module, cinq tests, workflow CI, rapport ajoutés. CI en attente de vérification ; aucune réussite annoncée.
- Géométrie V361, V115, largeurs, chronos, coefficients, physique et règles inchangés. Avancement global maintenu à 87 %. Aucune dépense ni activation de facturation.


## Complément horaire — 31 décembre 2026 — localisation du segment Imola

- Travail complémentaire V365 : chaînage du segment 54 calculé depuis les coordonnées V361 : 2 923,66–3 350,94 m, soit 59,58–68,29 % du tour ; extrémités GPS [11.711708, 44.340724] → [11.717065, 44.340749].
- Rapprochement avec la carte FIA : localisation la plus probable sur la portion d'accélération après Acque Minerali, en direction de Variante Alta. Le segment n'est donc pas le Tamburello après la ligne de départ.
- Limite maintenue : carte FIA non géoréférencée comme couche SIG ; identification cartographique probable, non certification de la courbure au milieu du segment. Aucune coordonnée ni règle modifiée ; aucune interpolation.
- Avancement global maintenu à 87 %. PR #211 reste à valider selon CI avant fusion. Aucun coût ni facturation.


## Relevé horaire — 31 décembre 2026 — V365 fusionnée

- Contrôle initial : `main` était au commit `29b179056f5f6449127f2cef2d371e224b54766b` ; PR #211 / V365 ouverte sur la branche `feature/v365-imola-long-segment-context-audit`.
- La PR #211 a été fusionnée après succès des quatre workflows sur la tête exacte `9b94bb6ba77a8bd29ad9f9ce9d57808ff19d601f` : V365 audit (run 52994900673), V318 chronométrie gelée (52994900689), V294 pluie (52994900671) et V295/V296 intégration saison/pluie (52994900745). Les étapes de tests/audit de ces quatre runs sont toutes success.
- Commit de fusion confirmé : `6f2b02349e08a8c9d06b035a2bec83242ad34315` ; la branche `main` pointe maintenant sur ce commit.
- V365 conserve son statut de diagnostic : le segment Imola index 54 mesure 427,28 m ; son chaînage est 2 923,66–3 350,94 m (59,58–68,29 %). La correspondance avec la portion après Acque Minerali vers Variante Alta est probable mais non certifiée par SIG ; aucune coordonnée n'a été modifiée.
- Les contrôles post-fusion déclenchés sur le commit merge n'étaient pas visibles dans la liste des runs au relevé ; ne pas revendiquer une validation post-merge supplémentaire. Les quatre checks de la tête PR sont, eux, verts.
- Avancement global maintenu à 87 %. Aucune règle sportive, donnée V115, chrono, coefficient, physique, pneus ou Safety Car modifié. Aucune dépense, facturation ou moyen de paiement.

### Travail lancé dans cette exécution
- Fermeture V365 après validation des quatre workflows, documentation de la localisation du segment et fusion de PR #211.
- Suite prioritaire : rechercher une source géospatiale indépendante et plus dense pour Imola ; à défaut, conserver la géométrie V361 comme diagnostic non certifié. Aucun resampling ni correction sans données traçables.


## Relevé horaire — 31 décembre 2026 — V366 audit des sources OSM Imola

- Branche de référence vérifiée avant travail : main, commit 7743b896060739e9b52e06ad72f7c2657bff764c.
- V366 identifie une erreur de provenance : le way OSM 59374219 cité comme source cartographique par RaceTrack Atlas est en réalité « Tribuna A » (building=grandstand, leisure=bleachers), et non une géométrie de piste. Le way 196368195 est la pit lane (rôle pit_lane dans la relation du circuit).
- La relation OSM 9291096 est bien identifiée comme circuit, version 6, avec 37 membres ; leur extraction ordonnée reste à faire avant d'en tirer une géométrie de centreline.
- Ajout additif : module d'audit, cinq tests unitaires, workflow GitHub Actions, README et relevé d'exécution dans SUIVI/EXECUTIONS/V366-2026-12-31.md.
- V361 et les versions antérieures sont conservées. Aucune coordonnée, largeur, chrono, coefficient, physique, règle sportive ou donnée V115 modifiée.
- Avancement global maintenu à 87 % : V366 est une correction de provenance et un garde-fou, pas une géométrie indépendante validée.
- CI/PR à vérifier ; aucun succès n'est annoncé avant le résultat réel.
- Aucune dépense, activation de facturation ou ajout de moyen de paiement.


## Relevé horaire — 31 décembre 2026 — V367 extraction OSM et comparaison Imola

- V366 / PR #212 fusionnée dans main : commit fc3c943046125d5d02707e9fd56f2ab1cb90d95f ; les quatre workflows de la PR ont terminé success.
- Extraction Overpass live de la relation OSM 9291096 réussie : run 53001786917, artefact v367-imola-osm-relation-audit. La relation comporte 37 membres : 1 nœud start et 36 ways.
- 32 ways highway=raceway forment la boucle principale fermée, une seule composante, 232 positions géométriques. Trois ways Variante Bassa constituent une composante séparée non raccordée à la boucle principale ; le way Pit Lane 196368195 (rôle pit_lane) est exclu.
- Longueur de la boucle principale OSM, assemblée par les jonctions de nœuds et projetée en UTM 32N : 4 913,46 m. La source officielle FIA donne 4 909 m ; écart OSM +4,46 m (+0,091 %). V361 mesure 4 907,09 m ; écart V361 −1,91 m (−0,039 %).
- Contrôle croisé du segment V361 de 427,28 m : OSM contient au même emplacement une corde de 402,66 m entre les nœuds 58725903 et 2077556183. Les extrémités OSM sont à 3,21 m et 0,57 m des extrémités V361 ; variations de cap aux raccords OSM : 0,59° et 4,82°. Cela confirme fortement une longue portion droite/faiblement courbe, sans prouver mathématiquement l'absence de courbure au milieu.
- Décision : ne pas interpoler ni corriger V361. Garder la géométrie telle quelle ; V368 poursuivra la comparaison formelle et le contrôle de l'assemblage/direction sur les données sources.
- Correctif de requête V367 conservant version/timestamp via out meta ; la PR #214 repart de main après fusion V366. CI de cette nouvelle tête à vérifier.
- Aucun changement V361/V365/V115, règles, chronos, largeurs, coefficients ou physique. Avancement global maintenu à 87 % jusqu'à validation géométrique formelle.
- Aucune dépense ni facturation.


## Relevé horaire — 31 décembre 2026 — V368 comparaison croisée OSM/V361

- V368 ajoute un contrôle formel de la boucle OSM dirigée depuis le nœud start : suivi des 32 ways oneway=yes, vérification de la fermeture et de l'utilisation de chaque way, calcul des longueurs UTM 32N et rapprochement avec V361/FIA.
- Analyse préparatoire de l'artefact V367 : OSM 4 913,461 m ; V361 4 907,09 m ; référence FIA 4 909 m. Écarts respectifs +0,091 % et −0,039 %.
- Le segment OSM maximal est 402,663 m entre les nœuds 58725903 et 2077556183 ; les extrémités V361 correspondantes sont à 3,21 m et 0,57 m des nœuds OSM. Les changements de cap aux raccords sont 0,594° et 4,816°.
- Localisation : liaison après Acque Minerali vers Gresini / l'approche de Variante Alta, et non le Tamburello. Interprétation prudente : forte corroboration d'une longue portion droite ou faiblement courbe ; aucune preuve de la courbure au milieu du segment.
- Décision inchangée : conserver V361, aucune interpolation ni déplacement de point. V368 ajoute tests, workflow live et artefact de comparaison.
- CI V367/V368 de la tête mise à jour à vérifier avant fusion. Avancement global maintenu à 87 %.
- Aucune règle sportive, coefficient, chrono, largeur, physique ou donnée V115 modifiée. Aucune dépense.


## Relevé horaire — 31 décembre 2026 — V369 classification Variante Bassa

- PR #215 : V369 — qualifier la composante Variante Bassa d'Imola ; branche `feature/v369-imola-variante-bassa-classification`.
- Commit testé : `5695601d53e9317d532600a53721ef50508bf202`.
- GitHub Actions [run 53004834792](https://github.com/arnorafter/jeu-f1/actions/runs/53004834792) : **success**. Les tests de fixture, l'extraction Overpass live, la classification et l'upload de l'artefact sont tous réussis.
- Trois ways OSM séparés de la boucle principale : 176764793 (114,26 m), 1025616646 (34,11 m), 1025616647 (20,50 m), total 168,87 m.
- Artefact `v369-imola-variante-bassa-audit`, ID 18346955674 ; SHA-256 `7fcdfb5147e2a56e22c89e4c8fabae706d570ebf9a3fe76b8de9a3d1fafdffe6`.
- Décision : conserver comme géométrie alternative, sans insertion dans V361 ni dans le tour GP courant. La datation historique précise reste à établir par superposition géoréférencée de plans datés.
- Avancement global maintenu à **87 %** : cette qualification et son garde-fou ne justifient pas de recalculer le cumul de pilotage.
- Aucun paramètre sportif, chrono, largeur, coefficient ou élément de physique modifié. Aucune dépense ni activation de facturation.


## Relevé horaire — 31 décembre 2026 — V370 clôture géométrique Imola

- V369 a été fusionnée dans `main` via PR #215 après vérification des jobs V369, V294, V318 et V295/V296 : tous les quatre sont `success` sur le commit testé `4a51a607428dd603feaec71033d38955eb50b8d8`. Commit de fusion : `fad1fe89f2085e04f4efd2feba87bbf659c6e528`.
- V370 ajoute une consolidation additive : le segment V361 de 427,28 m est localisé après Acque Minerali vers Variante Alta ; la boucle OSM donne une corde correspondante de 402,663 m, extrémités à 3,21 m et 0,57 m, écarts de cap 0,594° et 4,816°. Conclusion : ligne droite ou courbe douce fortement soutenue, courbure intérieure non certifiée ; aucune interpolation.
- Nouvelle preuve historique : fiche de la photo d'archive de l'été 1973 décrivant la Variante Bassa comme la dernière chicane avant la ligne départ-arrivée, en cours d'achèvement ; source citée : Autosprint, 3–10 septembre 1973. Le point géoréférencé de la catégorie Wikimedia tombe dans l'emprise de la composante OSM de 168,87 m. Cela confirme le site historique, sans certifier un appariement exact point par point.
- La Nuova Variante Bassa de 2009 reste une intervention distincte. Les trois ways OSM sont conservés hors de la boucle GP active.
- Branche V370 : `feature/v370-imola-geometry-closure`. Tests et CI en cours au moment de ce relevé initial ; voir `SUIVI/EXECUTIONS/V370-2026-12-31.md` pour l'append-only de validation.
- Avancement global maintenu à **87 %**, sans delta artificiel. V361, règles, chronos, largeurs, coefficients et physique inchangés. Aucune dépense.


## Validation finale — 31 décembre 2026 — V370 Imola

- V369 fusionnée via PR #215 ; V370 fusionnée via PR #216. Dernier commit de livraison Imola : `4ae86e8843a4cb5ee5a7414e1d2275e8769de1ed`.
- V370 GitHub Actions push run `53008997106` et PR run `53009004738` : **success**. Le run PR avait d'abord rencontré une indisponibilité Overpass (réseau/504) ; relance réussie. Le pipeline a ensuite réutilisé le même audit V367 pour éviter un second appel réseau inutile dans V368.
- Tests unitaires V367/V368/V369/V370 : **17/17 réussis** (5 + 3 + 4 + 5). Étapes live OSM, comparaison géométrique, classification Variante Bassa, clôture et artefact toutes réussies.
- CI PR complémentaire sur le même SHA : V294 physique pluie, V295/V296 intégration saison/pluie, V318 chronométrie gelée et compare : tous verts.
- Artefact de clôture `v370-imola-geometry-closure`, ID `18348246690`.
- Imola : ligne V361 4 907,091 m ; boucle OSM 4 913,461 m ; référence FIA 4 909 m. Le segment V361 de 427,282 m se situe après Acque Minerali vers Variante Alta ; corde OSM correspondante 402,663 m, extrémités proches et directions raccordées. Conclusion : longue portion droite ou légèrement courbe soutenue, courbure au milieu non certifiée. Ne pas interpoler.
- Variante Bassa : trois ways OSM détachés, 168,87 m ; la photographie d'archive de l'été 1973 et le point géoréférencé confirment le site historique. L'appariement exact de la géométrie complète n'est pas certifié. La Nuova Variante Bassa de 2009 reste distincte. La variante historique reste hors de la boucle GP active.
- **Audit géométrique Imola clos avec limites explicites.** Aucune modification V361, règle sportive, chronométrie, largeur, coefficient ou physique. Avancement global maintenu à 87 %, sans delta artificiel. Aucune dépense ni activation de facturation.
- Relevé détaillé : `SUIVI/EXECUTIONS/V370-2026-12-31.md`.


## Relevé horaire — 31 décembre 2026 — V372 règlement incidents et Safety Car

- Référence vérifiée : `main` à `9b76083d44c821dcfd2dfcd0484b6ebe25be3a47`. Branche additive : `feature/v372-approved-incident-safety-car-policy`.
- Traduction du règlement validé dans `V372/REGLEMENT_SPORTIF_INCIDENTS_V372.md`, `V372/incident_safety_car_rules_v372.py` et `V372/incident_operations_v372.py`.
- Couverture : drapeaux jaune/double jaune/rouge, Safety Car, relance et extension unique, responsabilité simple/partagée/incident de course, barème des sanctions, avertissements, cumul, délais, pannes, réparations, notifications et historique.
- CI GitHub Actions run [53023531004](https://github.com/arnorafter/jeu-f1/actions/runs/53023531004) : success ; V354 5/5, compilation V372 success, V372 38/38.
- PR #219 ouverte en brouillon vers `main` : https://github.com/arnorafter/jeu-f1/pull/219. Aucune fusion automatique.
- Seuils physiques et télémétriques non validés non inventés. Le cas d'une nouvelle Safety Car à l'intérieur de l'unique prolongation reste bloquant, car « pas d'arrivée sous Safety Car » et « pas de deuxième prolongation » doivent être conciliés.
- V354 et l'historique antérieur conservés. Aucun déploiement, aucune dépense, aucune activation de facturation, aucun moyen de paiement.
- Détail : `SUIVI/EXECUTIONS/V372-2026-12-31.md`.


### Complément de validation V372 — 31 décembre 2026

- Après la première CI V372 réussie (38 tests), le moteur a été durci : enquêtes immédiates / 1 tour / 2 tours, espace en virage sans cession de position, détection du zigzag et du retour dangereux, calcul du cumul excluant le Stop & Go, et abandon si aucune réparation n'est possible.
- La suite V372 comporte désormais 42 tests. La CI existante run [53023531004](https://github.com/arnorafter/jeu-f1/actions/runs/53023531004) valide la révision précédente à 38 tests ; aucun run confirmé n'est disponible pour la tête la plus récente. La revalidation des 42 tests reste en attente.
- PR #219 conservée en brouillon et non fusionnée. Le readiness V354 reste bloqué.


### V373 — intégration client incidents / pénalités / Safety Car — 31 décembre 2026

- Branche additive : `feature/v372-approved-incident-safety-car-policy`. PR #219 ouverte en brouillon vers `main`, non fusionnée.
- Création du moteur `V373/incident_enabled_race_engine_v373.py` et raccord à la session live V261 : pertes immédiates, dommages persistants, DNF/DSQ effectifs, drapeau rouge avec pause du tour et reprise sur grille.
- Safety Car : double jaune visible, neutralisation, compression des écarts (35 % conservé par tour), extension unique de trois tours verts, interdiction d'arrivée sous Safety Car.
- Sanctions : avertissements et cumul, 5/10 s, Drive-through 20 s, Stop & Go 10 s, service dans les trois tours verts, disqualification si non purgé.
- UI : bandeaux temporaires, état des drapeaux et Safety Car, historique incidents, pénalités actives et historique permanent des sanctions.
- Seuils et règles gelés dans `V373/REGLEMENT_SPORTIF_INCIDENTS_V373.md`. Détail : `SUIVI/EXECUTIONS/V373-2026-12-31.md`.
- CI de bout en bout V373 + V261 + V111 ajoutée. Dernier run observé [53026749623](https://github.com/arnorafter/jeu-f1/actions/runs/53026749623) : queued au moment de la vérification ; aucune réussite finale revendiquée.
- Limite restante explicitée : pas de télémétrie latérale intra-tour dans la boucle live, donc aucun verdict de faute d'espace intérieur/extérieur fondé sur le seul écart 0,65 s. Le raccord V157/V164 reste séparé.
- Aucun déploiement, aucune dépense, aucune activation de facturation, aucun moyen de paiement.


## Relevé append-only — V385 — 31 décembre 2026, 22h56 Europe/Paris

- V385 ajoute un exécuteur de bout en bout pour les quatre scénarios V384 : intérieur, extérieur, duel côte à côte prolongé et tentative avortée.
- Chaîne exercée : V384 → V381 → V380 → V383, avec contrôle longitudinal V382.
- Résultats des fixtures QA : intérieur et extérieur satisfont les critères longitudinaux ; le duel prolongé ne valide pas l'avance de sortie ; la tentative avortée échoue aux critères d'écart côte à côte et d'avance. Les quatre scénarios concordent avec leur attente QA.
- Les tests vérifient également le retour latéral à l'offset initial, les 18 flux et les 153 paires par horodatage.
- CI GitHub Actions run 53044760863 : success sur le commit code/workflow 277d658179793e78279fe3b79a0e391d815c1572. Tests V385, régressions V384 à V380 et compilation terminés avec succès.
- PR #234 ouverte en brouillon vers la branche V384 ; aucune fusion.
- Les paramètres des fixtures sont synthétiques et explicitement fournis. Aucun coefficient, barème, règle sportive, dimension de voiture ou calibration validée n'a été modifié.
- Limite : les enveloppes circulaires V383 et le contrôleur latéral 1D V380 ne valident pas encore la position latérale physique réelle en virage. La priorité reste l'amélioration de la représentation géométrique et de l'espace disponible avant tout chantier incidents/pénalités. Cumul global inchangé ; aucun gain de pourcentage revendiqué.


## Relevé append-only — V386.1 — 31 décembre 2026, 23hxx Europe/Paris

- Correction ciblée : propagation cumulative de la perte de graining V44 dans les temps cumulés des tours suivants ; le temps au tour n'est modifié que sur le tour de l'événement.
- Test de régression ajouté sur trois tours : persistance du cumul, aucun ajout aux tours antérieurs, aucune répétition dans le temps au tour après l'événement.
- GitHub Actions push run [53052086820](https://github.com/arnorafter/jeu-f1/actions/runs/53052086820) : success ; 6 tests V386, régression V385 et compilation réussis.
- Branche `feature/v386-integrated-overtake-tyre-engines`, PR #235 ouverte en brouillon et non fusionnée. Le commit de test est `a1df6f64b981341e08428dca0bd91394239f719d`. Documentation et rapport append-only ajoutés ensuite ; le run PR sur le commit final doit être confirmé.
- V386 demeure hors des chemins actifs V103/V261/V318/V319. Les opportunités et gains de duel restent des entrées externes. Le verrou de géométrie latérale physique en virage demeure prioritaire.
- Aucun paramètre sportif modifié ; cumul global conservé à 87 %, delta +0 pt. Aucun déploiement, aucune dépense, aucune activation de facturation.



### Confirmation CI PR V386.1 — 31 décembre 2026

Le run GitHub Actions PR [53052125585](https://github.com/arnorafter/jeu-f1/actions/runs/53052125585) est confirmé `success`. Il a validé le code V386 du commit `a1df6f64b981341e08428dca0bd91394239f719d`, les tests V385 et la compilation. Les commits de suivi ajoutés après sont documentaires. PR #235 reste en brouillon, non fusionnée. Cumul global 87 %, delta +0 pt.


## Relevé append-only — V387 — 1 janvier 2027

- Ajout d'un audit SAT de rectangles orientés dans le plan Frenet, limité à la paire attaquant/défenseur explicitement désignée.
- Orientation issue des positions synchronisées par différences finies ; dimensions explicites, aucune valeur physique inventée.
- Tests V387 : parallèles côte à côte, centres confondus, sélection de paire et dimensions manquantes.
- CI run 53059409686 sur le commit code/test/doc/CI 0b009a207eae4cb4f522107e5eb511198b7490c0 : success ; tests V387, régression V385 et compilation V377–V387 réussis.
- PR #236 ouverte en brouillon vers V386, non fusionnée. Rapport : SUIVI/EXECUTIONS/V387-2027-01-01.md.
- Limite : audit Frenet plan, pas de courbure géoréférencée, télémétrie de lacet ni limites de piste ; aucun solveur de contact complet. La validation physique en virage reste à poursuivre.
- Aucun changement des règles sportives, coefficients, dimensions de référence ou résultats antérieurs. Aucun déploiement, paiement ou activation de facturation.


## Relevé append-only — V388 — 1 janvier 2027

- Garde-fou V387 : rejet explicite d'une direction de déplacement dégénérée au lieu de supposer arbitrairement un cap droit.
- Rejet des timestamps non finis.
- Deux tests négatifs ajoutés ; workflow dédié exécute la suite V387, la régression V385 et la compilation V377–V387.
- Rapport initial : SUIVI/EXECUTIONS/V388-2027-01-01.md. CI à confirmer après exécution.
- Aucun changement des paramètres sportifs, dimensions, seuils SAT ou résultats historiques. Aucun déploiement ni dépense.


### Confirmation V388 — 1 janvier 2027

- GitHub Actions push run 53065994694 : success ; 6 tests V387, 6 tests V385 et compilation V377–V387 réussis.
- Deux nouveaux garde-fous validés : rejet du déplacement dégénéré et des timestamps non finis.
- HEAD de branche documentaire f23835de3db907c6f92521ecbb58907587b63bd4 ; PR #237 en brouillon, non fusionnée. Pas de run PR distinct confirmé sur ce HEAD.
- Aucun changement des paramètres sportifs ou historiques.


## Relevé append-only — V389 — 1 janvier 2027

- Garde d'observabilité ajoutée : V389 rejette les flux attaquant/défenseur ne contenant qu'une position, car aucun cap ne peut être estimé.
- V387 et V388 restent inchangées ; aucun paramètre sportif ou dimension physique modifié.
- CI push run 53072552582 sur le commit 838ae7fd772e8d172f7347a252f16e758a518b34 : success. V389 3 tests, V387 6 tests, V385 6 tests et compilation réussis.
- PR #238 ouverte en brouillon vers V388, non fusionnée. Rapport : SUIVI/EXECUTIONS/V389-2027-01-01.md.
- Limite : plan Frenet, pas de courbure géoréférencée, lacet télémétrique ni limites de piste. La prochaine priorité reste la crédibilité géométrique des duels à deux voitures en virage.
- Aucun pourcentage global supplémentaire revendiqué ; aucun déploiement, paiement ou activation de facturation.


## Relevé append-only — V390 — 1 janvier 2027

- V390 ajoute un point médian linéaire entre chaque paire de positions synchronisées des 18 voitures, puis délègue le contrôle SAT orienté de la paire attaquant/défenseur à V389/V387.
- Cas visé : deux voitures séparées aux deux horodatages source mais en collision au milieu de l'intervalle. Tests supplémentaires : trajectoires parallèles, timestamps désynchronisés et intervalle insuffisant.
- Le workflow push 53079736502 était queued lors du premier relevé ; aucun succès n'est revendiqué à ce stade. Rapport append-only : SUIVI/EXECUTIONS/V390-2027-01-01.md.
- Limite : dépistage au point médian, non détection continue certifiée ; l'interpolation linéaire est une hypothèse. Aucun coefficient, dimension, règle sportive ni résultat antérieur modifié.
- PR #239 ouverte en brouillon vers V389, non fusionnée. Cumul global maintenu à 87 %, delta +0 pt. Aucun déploiement, paiement ou activation de facturation.


## Relevé append-only — 1 janvier 2027 — V391 balayage adaptatif des duels

- Branche de référence `main` vérifiée au commit `cf90bb089abe0effa76bb0ecacbba9eeeda72c59`. Les travaux V387–V390 restent sur des branches PR non fusionnées ; ne pas les présenter comme présents dans main.
- PR #240 / `feature/v391-adaptive-duel-sweep` créée en brouillon vers V390, HEAD documentaire `1a9de20a5130c47b9c1e9af3c3025d5826a3485b`.
- V391 adapte le nombre de sous-intervalles au déplacement relatif attaquant/défenseur et à la moitié de la plus petite largeur explicite. Tous les 18 flux sont interpolés sur une grille temporelle commune ; V389/V387 effectuent toujours l'audit SAT.
- CI GitHub Actions run `53091518045` : success sur le commit code/workflow `e877b2b060cbad99edecb972203525248945311d`. Quatre tests V391, régressions V390/V389/V387, V385 et compilation réussis.
- Dépistage seulement : interpolation linéaire, pas de détection continue certifiée, yaw réel ni limites de piste. Aucun paramètre sportif, dimension de référence, chrono ou résultat historique modifié.
- Cumul global maintenu à 87 %, delta +0 point. Aucune fusion, aucun déploiement, aucune dépense ni facturation.


## Relevé append-only — V403 — 1 janvier 2027

- Poursuite de la priorité géométrie des duels : intégration du balayage conservatif V402 à la géométrie réelle Hockenheim validée en recherche par V401.
- Nouveau test d'intégration `V403/test_hockenheim_swept_integration_v403.py` : scénario intérieur avec marge, scénario intérieur trop serré, cohérence des intervalles certifiés dégagés / non résolus. Aucun intervalle non résolu n'est transformé en collision certaine.
- Correction de l'assertion du test V402 : la distance du segment (8,8) → (12,8) à l'origine vaut √128 m, pas 8 m. Le calcul du moteur n'était pas en cause.
- CI V403 PR run [53110572430](https://github.com/arnorafter/jeu-f1/actions/runs/53110572430) : success ; test V403, tests V402/V401/V393/V394/V395 et compilation V393–V403 réussis.
- CI V396 PR run [53110572383](https://github.com/arnorafter/jeu-f1/actions/runs/53110572383) : success. CI V401 push run [53110551047](https://github.com/arnorafter/jeu-f1/actions/runs/53110551047) : success.
- Hockenheim reste `candidate_duel_geometry_passed_pending_runtime_validation` ; le chargeur production continue de le refuser par défaut. Le modèle V402 est conservatif sous hypothèse de centres interpolés linéairement et cercles circonscrits ; les intervalles non résolus ne constituent pas une preuve de collision.
- Aucun paramètre sportif, dimension de référence, chrono, règlement, résultat historique ni statut de production modifié. Aucun merge ou déploiement. Cumul de pilotage maintenu à 87 %, delta +0 point.


## Relevé append-only — V413 — 1 janvier 2027

- Ajout du gate V413 qui refuse l'acceptation d'un duel si le balayage des rectangles V404 comporte un intervalle non certifié libre, même lorsque l'audit discret V395 ne voit aucun overlap.
- Test négatif sur Nürburgring à 899,44 m : chevauchement au point milieu confirmé, candidat bloqué. Test positif à 404,94 m : quatre intervalles certifiés libres, candidat accepté sous le modèle interpolé.
- Nouveau workflow GitHub Actions dédié : tests V413 puis compilation des modules géométriques concernés. CI à confirmer.
- Les scénarios restent synthétiques ; pas de validation production ni raccordement au moteur actif. Aucune modification des règles sportives ou résultats historiques.
- Cumul global maintenu à 87 %, delta +0 point. PR #243 reste draft, non fusionnée. Aucun déploiement, paiement ou activation de facturation.


### Confirmation CI V413 — 1 janvier 2027

- GitHub Actions push run [53116014552](https://github.com/arnorafter/jeu-f1/actions/runs/53116014552) : `success`.
- Job `continuous-duel-gate` : tests d'intégration V413 réussis et compilation `V393 V394 V395 V401 V404 V413` réussie.
- Cette confirmation porte sur le commit code/workflow `32963aa3e577cf1172184624e8b4971954ff72bf`. Les deux commits de suivi append-only suivants ne modifient pas le code testé.


## Relevé append-only — V414 — 1 janvier 2027

- Le test V405 du probe Nürburgring à 404,94 m appelle maintenant directement le gate d'acceptation V413, au lieu de s'arrêter à l'audit swept isolé.
- Assertion explicite : poses échantillonnées sans contact et 4/4 intervalles certifiés libres ne suffisent pas à accepter le dépassement si le résultat longitudinal V385/V383 est refusé. Le gate doit alors rester refusé.
- Le probe de 899,44 m et son chevauchement intermédiaire restent inchangés.
- Commit code : `ba60b35dd3ea737c62c72e6f3e87bdc05fd7dc42`. Commit du rapport append-only : `280126bdd279ca6cd1e18a4edb575820acbe7ec1`.
- Le workflow V403 sur le parent `b19cf43` est confirmé success. Aucun run Actions associé au nouveau commit V414 n'était encore retourné lors du relevé ; CI V414 en attente, aucun succès revendiqué.
- Aucun paramètre sportif, dimension, géométrie, résultat antérieur, seuil ou règle modifié. Cumul global maintenu à 87 %, delta +0 point. Aucun merge, déploiement, paiement ou facturation.


### Confirmation CI V414 — 1 janvier 2027

- V405 push run [53122486913](https://github.com/arnorafter/jeu-f1/actions/runs/53122486913) : success ; le probe Nürburgring appelle V413 et confirme qu'un balayage libre ne transforme pas un candidat longitudinalement refusé en dépassement accepté.
- V403 push run [53122486815](https://github.com/arnorafter/jeu-f1/actions/runs/53122486815) : success ; intégration V403, test V405, régressions V404/V402/V401/V393/V394/V395 et compilation réussis.
- Commit code testé : `ba60b35dd3ea737c62c72e6f3e87bdc05fd7dc42`. Suivi V414 append-only : `280126bdd279ca6cd1e18a4edb575820acbe7ec1`, `1f2fa8b6f7d7127117713c357ccab9590d2aee3f`, `4aec362a768e234ddd0ebda7ad69f3186963cf2e`.
- PR #243 toujours en brouillon, non fusionnée. Cumul global maintenu à 87 %, delta +0 point ; aucune règle sportive, dimension, géométrie ou résultat historique modifié. Aucun déploiement, paiement ou activation de facturation.



## Relevé append-only — V415 — 1 janvier 2027 — duels sur trois tracés récupérés

- V406 est raccordé à V393 par le nouvel adaptateur V415 : conversion lon/lat en plan métrique local, reconstruction de la distance curviligne, largeurs explicitement absentes.
- Six probes synthétiques intérieur/extérieur exécutés sur Abu Dhabi, Zandvoort et Imola, avec la même chaîne V393 → V404 → V413.
- Résultats : Abu Dhabi intérieur/extérieur 4/4 intervalles certifiés libres ; Zandvoort intérieur 4/4 libres ; Zandvoort extérieur 3/4 libres et 1 non résolu, donc refusé par V413 ; Imola intérieur/extérieur 4/4 libres.
- Zéro overlap échantillonné sur les six scénarios. Les cinq passages acceptés le sont uniquement pour le contrôle de contact continu, sous le modèle interpolé V404 et des mouvements synthétiques. Aucun n'est une preuve de limites de piste ou une validation de course réelle.
- Les largeurs V406 restent des références globales, pas des profils station par station. Les marges de bord demeurent inconnues ; aucun circuit n'est promu production.
- V415 CI [run 53129211425](https://github.com/arnorafter/jeu-f1/actions/runs/53129211425) : success. V403 intégration/régression [run 53129211378](https://github.com/arnorafter/jeu-f1/actions/runs/53129211378) : success, incluant V415, V405, V404/V402/V401/V393/V394/V395 et compilation.
- Rapport : [V415 — duels intérieur/extérieur sur trois circuits](EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md).
- Suite : raffiner l'intervalle Zandvoort extérieur non résolu, puis obtenir des profils de largeur locaux fiables pour les trois circuits et étendre les tests à plusieurs secteurs. Pas de raccordement production ni de travail incidents/pénalités/Safety Car.
- Cumul global maintenu à **87 %**, delta fonctionnel global +0 point : validation de recherche supplémentaire, sans clôture de la latéralité générale.


## Relevé append-only — V415 — 1 janvier 2027

- V415 branche les centrelines candidates Abu Dhabi, Zandvoort et Imola au calcul commun V393/V404/V413 et exécute six probes synthétiques (intérieur/extérieur).
- Résultats : Abu Dhabi 2/2 acceptés ; Imola 2/2 acceptés ; Zandvoort intérieur accepté, extérieur refusé avec 1 intervalle non résolu. Aucun refus n'a été contourné.
- CI V415 run [53129211425](https://github.com/arnorafter/jeu-f1/actions/runs/53129211425) : success ; 2 tests V415, 6 régressions V413/V404 et compilation V393/V404/V413/V415 réussis.
- Les trois profils de largeur locaux manquent toujours : les résultats sont des probes géométriques synthétiques, pas une validation des limites de piste ni une promotion production. Rapport : `SUIVI/EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md`.
- Aucun paramètre sportif, dimension, règle ou résultat historique modifié ; aucun merge, déploiement, paiement ou activation de facturation. Cumul global maintenu à 87 %, delta +0 point.


## Relevé append-only — V416 — 1 janvier 2027 — raffinement temporel Zandvoort extérieur

- Le probe Zandvoort extérieur grossier à 2,0 s reste rejeté par V413 : 3/4 intervalles libres, 1 non résolu.
- Ajout d'un test de raffinement à 0,5 s (17 poses sur 8 secondes) à partir des mêmes keyframes synthétiques. Aucun seuil, dimension de voiture, modèle V404 ou gate V413 n'a été relâché.
- Résultat CI : le probe raffiné a zéro overlap aux poses, 16/16 intervalles certifiés libres, 0 unresolved ; V413 l'accepte. Le scénario grossier demeure explicitement refusé dans la matrice de référence.
- V415 CI [run 53129775180](https://github.com/arnorafter/jeu-f1/actions/runs/53129775180) : success, tests V415 + régressions V413/V404 + compilation.
- Le raffinement résout le verrou d'échantillonnage temporel de ce probe synthétique ; il ne valide pas les bords de piste ni la trajectoire réelle, car les largeurs locales et la télémétrie réelle ne sont pas disponibles.
- Rapport complété : EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md. Le cumul global reste à 87 %, delta global +0 point : preuve de recherche renforcée, aucune promotion production.


## Relevé append-only — V417 — 1 janvier 2027 — couverture de fenêtres de virage séparées

- Ajout de probes supplémentaires sur les fenêtres de virage stables séparées disponibles dans les trois centrelines, sans fabriquer de fenêtres absentes.
- Fenêtres trouvées : Abu Dhabi 1 ; Zandvoort 2 (884,0 m et 2325,5 m) ; Imola 1. Huit scénarios intérieur/extérieur au total.
- Chaque scénario utilise 9 poses (pas 1,0 s), zéro overlap échantillonné, 8/8 intervalles certifiés libres, zéro unresolved ; gate V413 accepté pour le contrôle de contact synthétique.
- La recherche actuelle ne trouve pas deux fenêtres séparées admissibles sur Abu Dhabi ni Imola ; cette limite est conservée explicitement.
- V415 CI [run 53129899793](https://github.com/arnorafter/jeu-f1/actions/runs/53129899793) : success. V403 régression [run 53129899804](https://github.com/arnorafter/jeu-f1/actions/runs/53129899804) : success, tests V403/V405/V415, V404/V402/V401/V393/V394/V395 et compilation.
- Rapport complété : EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md. Aucun profil de largeur locale ni validation de limites de piste ; aucun circuit promu production.
- Avancement global maintenu à 87 %, delta global +0 point : validation de recherche plus étendue, pas de clôture de la latéralité générale.


## Relevé append-only — V418 — 1 janvier 2027 — audit des profils de largeur externes

- Source TUMFTM `racetrack-database` repérée : profils `w_tr_right_m` / `w_tr_left_m` extraits d'images satellite ; Yas Marina (1110 points) et Zandvoort (864 points) présents. Le dépôt classe Zandvoort comme tracé DTM. Le README avertit que la qualité varie fortement selon les lieux.
- Premier recalage exploratoire contre V406 (300 points uniformément rééchantillonnés, meilleur décalage circulaire/sens/rotation/translation/échelle) : Yas Marina RMS 24,08 m, échelle 0,96996 ; Zandvoort RMS 11,99 m, échelle 0,99424. Résidus trop élevés pour transférer les largeurs ; ce n'est pas un ICP complet ni une preuve de différence de configuration.
- Imola : les documents FIA WEC/ELMS ne donnent qu'une largeur globale de 9 m, pas un profil local gauche/droite. Cette valeur ne sera pas extrapolée en largeur constante.
- Aucun profil importé, aucune marge de bord calculée, aucune modification V393 ; les marges restent inconnues. Note : `V418/AUDIT_PROFILS_LARGEUR_EXTERNES_V418.md` et manifeste JSON associé.
- Licence : dépôt TUM LGPL-3.0 ; centrelines dérivées d'OSM. Examiner attribution ODbL et obligations avant redistribution de dérivés.
- Aucun circuit promu production, PR #243 toujours draft, aucun merge/déploiement. Avancement global maintenu à 87 %, delta fonctionnel +0 point.

## Relevé append-only — V419 — 1 janvier 2027 — contradiction des largeurs publiées pour Imola

- Contrôle croisé : le guide presse ELMS/FIA WEC publie « Track width: 9 m » sans profil stationnaire ; Visitare Imola indique une plage de 10 à 15 m. Ces données ne peuvent pas être converties en largeur constante ni en profil gauche/droite.
- Décision : 9 m conservé uniquement comme scénario synthétique uniforme de sensibilité QA, marqué ASSUMED_TEST_WIDTH_NOT_TRACK_PROFILE. Interdit de l'utiliser pour calculer des marges de bord ou certifier la piste.
- Source Visitare Imola : https://visitareimola.it/eng/enzo-e-dino-ferrari-racetrack/racetrack/?print=print ; source ELMS/FIA : https://press.fiawec.com/assets/fileuploads/64/2a/642a9e394534c.pdf#page=19.
- Rapport V418 complété par addendum V419 et manifeste JSON actualisé. Aucun profil importé, aucune modification de code moteur ou des règles sportives.
- Imola reste bloqué pour la certification des limites ; V393 doit conserver les marges inconnues. PR #243 draft, aucun merge/déploiement. Avancement global maintenu à 87 %, delta +0 point.


## Relevé append-only — V420 — 1 janvier 2027 — métadonnées officielles des 21 virages d'Imola

- Exploitation du document officiel Autodromo « Presentazione MICE Autodromo 2021 », section THE RACETRACK : longueur auto 4 909 m, sens antihoraire, 21 virages, largeurs extrêmes publiées 10–15 m et tableau de hauteur/longueur/rayon par virage.
- Création de `V420/imola_official_turn_metadata_v420.json` : les 21 entrées T1–T21 sont structurées ; les rayons T9 et T16 restent explicitement « variables » (null), sans valeur inventée.
- Extension du test V406 pour contrôler l'exhaustivité des 21 virages, les unités/valeurs positives, le sens de parcours, les extrêmes de largeur et surtout l'absence de profil local gauche/droite.
- CI V396 push run [53131209254](https://github.com/arnorafter/jeu-f1/actions/runs/53131209254) : success. Le workflow exécute le test V406 complété et les régressions V396/V393/V394/V395/V362/V375.
- Cette donnée améliore le contrôle de cohérence et le futur repérage des secteurs, mais ne donne pas les abscisses curvilignes de chaque virage sur la polyline V361/V406 ni les bords gauche/droite. Aucune largeur locale générée ; marges de bord restent inconnues ; Imola n'est pas promu production.
- Aucun changement des règles sportives, du modèle de collision ou des décisions de responsabilité. Avancement global maintenu à 87 %, delta production +0 point.
- Source : https://www.autodromoimola.it/downloads/Presentazione_MICE_Autodromo_2021_EN.pdf#page=4.


## Relevé append-only — V421 — 1 janvier 2027 — orientation des 21 virages d'Imola

- Croisement de V420 avec la carte officielle du circuit publiée dans le Bilancio Sociale 2023 de l'Autodromo : ajout de l'orientation droite/gauche individuelle de T1 à T21.
- Mapping ajouté dans `V420/imola_official_turn_metadata_v420.json` et test unitaire correspondant dans V406. Cela donne maintenant une base structurée pour repérer les zones de changement de courbure et segmenter les futurs probes intérieur/extérieur.
- Attention : les totaux agrégés de virages droite/gauche publiés dans les documents officiels sont incohérents entre eux ; seule la direction indiquée pour chaque numéro de virage est reprise. Aucun contrôle ne déduit les directions individuelles des totaux.
- Source : https://www.autodromoimola.it/downloads/sostenibilita/WEB_BilancioSociale2023%20.pdf#page=18.
- CI du commit V421 en attente de remontée GitHub au moment de ce relevé ; ne pas annoncer de validation CI avant résultat.
- Les abscisses curvilignes de début/fin des virages et les bords gauche/droite locaux restent inconnus. Aucun profil de largeur fabriqué ; aucune certification de limites de piste ; Imola non promu production. Avancement global maintenu à 87 %.


**V422 — audit de localisation des virages Imola (1 janvier 2027)**
- Polyline V361 actuelle : 84 points, fermée, longueur recalculée 4 907,091 m contre 4 909 m officiel (écart -1,91 m / -0,039 %). Le contrôle de longueur passe.
- Les 82 signes de courbure des triplets adjacents se regroupent en 17 séquences de signe, ce qui ne permet pas une correspondance défendable un-à-un avec les 21 virages officiels. Moyenne brute : 4 points par virage, sans stationnement officiel commun.
- Le tracé V361 ne contient aucun profil de largeur gauche/droite. Le résultat est strictement `LENGTH_SANITY_PASS_ONLY_TURN_LOCALIZATION_NOT_CERTIFIED` : aucun début/fin de virage, bord piste, espace latéral ou dépassement n'est certifié.
- Ajout de `V422/imola_turn_localization_audit_v422.json` et tests fail-closed `V422/test_imola_turn_localization_audit_v422.py`.
- Pas de changement moteur ni de règle sportive. Avancement global maintenu à 87 % ; PR #243 reste draft, aucun merge/déploiement.


**V423 — correction du référentiel virages Imola pour la F1 actuelle (1 janvier 2027)**
- La carte FIA du GP 2025 indique explicitement 19 virages numérotés et une longueur centreline de 4,909 km. Source : https://www.fia.com/system/files/decision-document/2025_imola_event_-_circuit_map_-_imola_2025_0.pdf#page=2.
- Le tableau Autodromo 2021 V420 compte 21 virages : il est conservé comme métadonnée historique de cette présentation, mais ne doit pas être assimilé à la numérotation des 19 virages FIA F1 2025.
- Correction appliquée aux métadonnées V420, à l'audit V422 et aux tests V406/V422. Aucune correspondance individuelle entre les 21 fiches 2021 et les 19 virages FIA n'est inventée.
- La polyline V361 reste uniquement validée sur sa longueur globale ; les abscisses des 19 virages FIA et les profils de bords gauche/droite ne sont toujours pas localisés. Aucun espace latéral ni dépassement n'est certifié.
- Aucun changement moteur ou règle sportive. Avancement global maintenu à 87 %, PR #243 draft, aucun merge/déploiement.


**V424 — repères officiels de la carte FIA Imola 2025 (1 janvier 2027)**
- Extraction des repères FIA de la carte 2025 : 19 virages, longueur 4 909 m, S1 à 115 m avant T7, S2 à 190 m avant T14, speed trap à 120 m avant T17, détection DRS à 385 m avant T17 et activation DRS à 40 m après T19 ; ligne départ/arrivée entre T19 et T1.
- Ajout de `V424/imola_fia_2025_reference_anchors_v424.json` et de tests qui verrouillent les valeurs officielles.
- Les abscisses absolues des virages restent nulles : la carte n'est pas géoréférencée sur la polyline V361. Aucun offset n'est converti arbitrairement en station de piste. Pas de profil local gauche/droite, donc aucune certification de marge latérale.
- Aucun changement moteur ou règle sportive. Avancement global 87 %, PR #243 draft, aucun merge/déploiement.
- Source FIA : https://www.fia.com/system/files/decision-document/2025_imola_event_-_circuit_map_-_imola_2025_0.pdf#page=2.


**V425 — branchement CI des audits Imola (1 janvier 2027)**
- Le workflow `.github/workflows/v396-full-calendar-track-geometry.yml` inclut désormais V422 et V424 dans les déclencheurs push et pull_request, dans la suite unittest et dans compileall.
- Cela rend les nouveaux audits réellement exécutables par la CI lors des prochains commits/PR correspondants. Aucun résultat CI n'est revendiqué à ce stade : les recherches de runs sur les commits de workflow n'ont pas encore retourné de run.
- La localisation absolue des 19 virages FIA et les profils de largeur restent non résolus ; aucun changement moteur, aucune promotion production. Avancement global 87 %, PR #243 draft.


## Relevé append-only — V426 — 1 janvier 2027 — couverture compileall des audits Imola

- Correction ciblée du workflow `.github/workflows/v396-full-calendar-track-geometry.yml` : ajout de `V422` et `V424` à la commande `compileall`. Les deux suites unittest étaient déjà exécutées, mais la compilation ne couvrait pas ces packages malgré la formulation V425.
- Commit code : `bd6355cd8f319d85d5052ba840244defcae97c94`.
- Rapport : `SUIVI/EXECUTIONS/V426-CI-COMPILE-IMOLA-2027-01-01.md`.
- La CI déclenchée par le changement doit encore confirmer cette compilation étendue ; aucun résultat post-V426 n'est annoncé avant le retour du run.
- Aucun changement moteur, aucune donnée de largeur créée, aucune station de virage Imola inventée, aucune promotion production. Abu Dhabi, Zandvoort et Imola restent soumis à leurs limites de données respectives.
- PR #243 reste draft ; aucun merge/déploiement. Avancement global maintenu à 87 %.


**V427 — correction effective compileall Imola (1 janvier 2027)**
- Une nouvelle lecture du YAML a montré que la note V426 ne correspondait pas au workflow publié : la commande compileall s'arrêtait encore à V406.
- Correction réellement publiée : ajout de V422 et V424 à compileall. Commit `04401b04ad8af8f2fa6652badabcda5ca1f7a1f0`.
- Rapport : `SUIVI/EXECUTIONS/V427-CI-COMPILE-IMOLA-2027-01-01.md`.
- Aucun run push ou pull_request n'était encore visible au relevé. La correction est publiée mais pas encore validée par CI.
- Aucun changement moteur ou règle sportive, aucune certification géométrique supplémentaire. Avancement global maintenu à 87 %.


## Relevé horaire — 1 janvier 2027, V428/V429 Abu Dhabi

- **Avancement global : 87 % — delta fonctionnel +0 point.** La progression porte sur un garde-fou QA de latéralité, pas sur une intégration production.
- V428 a révélé qu'un probe Abu Dhabi accepté à 2,0 s change de classification intérieur/extérieur lorsqu'il est échantillonné à 1,0 s, alors que le contrôle contact V413 reste accepté. V413 ne doit donc pas être interprété comme une certification de latéralité.
- V429 ajoute un audit fail-closed : direction de virage et voiture intérieure doivent rester constantes sur toutes les frames de chevauchement longitudinal. Le test accepte le cas grossier stable et rejette le cas raffiné ambigu.
- CI V428 : [run 53137015181](https://github.com/arnorafter/jeu-f1/actions/runs/53137015181) — success ; tests V428, V429, régressions V415/V413/V404 et compileall V393/V404/V413/V415/V428/V429 réussis.
- Rapport : `SUIVI/EXECUTIONS/V428-V429-ABU-DHABI-LATERALITE-2027-01-01.md`.
- Aucun profil de largeur locale ajouté ; aucune limite de piste certifiée ; seconde fenêtre de virage Abu Dhabi toujours refusée ; aucun changement moteur ou règle sportive. PR #243 reste draft, aucun merge/déploiement.


**V428 — candidat géométrique externe Imola, configuration voiture (1 janvier 2027)**
- Source indépendante trouvée : RaceTrack Atlas, dataset de géométries OSM ODbL 1.0, layout `imola-gp` explicitement automobile (Variante Bassa moto exclue, pit lane séparée).
- Relation OSM 9291096 ; way course connu 1025616648 ; pit lane 196368195 ; bypass moto exclus 176764793, 1025616646 et 1025616647.
- Longueur géométrie candidate 4 904,5 m vs FIA 4 909 m (-4,5 m / -0,0917 %). V361 reste 4 907,091 m (-1,909 m / -0,0389 %). Les deux passent seulement un contrôle global ; aucun recalage de forme n'est encore calculé.
- Ajout audit JSON et tests fail-closed dans V428 ; workflow V396 inclut V428 en unittest/compileall. Rapport : `SUIVI/EXECUTIONS/V428-CANDIDAT-GEOMETRIE-IMOLA-2027-01-01.md`.
- CI post-V428 encore en attente au relevé. Aucune station T1–T19 ni largeur locale n'est certifiée ; aucun changement moteur/règle. Avancement 87 %.


**V429 — correction de numérotation et candidat géométrique Imola (1 janvier 2027)**
- Le numéro V428 étant déjà attribué à l'audit Abu Dhabi multi-fenêtres, l'audit Imola a été déplacé dans son propre package V429. Les fichiers Imola ont été retirés du dossier V428 sans toucher au test Abu Dhabi existant.
- V429 : `V429/imola_external_car_layout_candidate_v429.json` et test dédié ; workflow V396 corrigé pour appeler V429 en unittest/compileall.
- Rapport corrigé : `SUIVI/EXECUTIONS/V429-CANDIDAT-GEOMETRIE-IMOLA-2027-01-01.md`.
- Le workflow post-correction n'a pas encore retourné de run au relevé. La source candidate OSM est un référentiel automobile distinct ; recalage V361/V406, localisation des virages et profils de bords restent à faire. Avancement 87 %.


## Relevé horaire — 1 janvier 2027, V430 Abu Dhabi

- **Avancement global : 87 % — delta fonctionnel +0 point.** V430 est une correction de provenance et de qualité des sources, pas une intégration moteur.
- Audit direct du CSV TUM YasMarina (1 110 points) : longueur fermée recalculée 5 546,57 m, soit +265,57 m / +5,029 % face à la longueur FIA actuelle de 5 281 m. Meilleur recalage circulaire de similarité avec V406 : RMS 23,83 m, échelle 1,02844.
- Conclusion : la géométrie TUM correspond à l'ancienne configuration Yas Marina 2009–2020 (5,554 km / 21 virages), pas à la configuration F1 2021-onward (5,281 km / 16 virages). Ses largeurs gauche/droite sont donc rejetées et ne seront pas transférées sur V406.
- V406 conserve une longueur calculée de 5 292,75 m (+0,223 % vs FIA) mais reste une centreline candidate sans profil local de largeur. Marges de bord inconnues.
- Ajout V430 JSON + tests ; CI [run 53137471382](https://github.com/arnorafter/jeu-f1/actions/runs/53137471382) — success : V428/V429/V430, régressions V415/V413/V404 et compileall V393/V404/V413/V415/V428/V429/V430.
- Rapport : `SUIVI/EXECUTIONS/V430-ABU-DHABI-REJET-SOURCE-TUM-2027-01-01.md`.
- Aucun profil de largeur importé, aucune nouvelle fenêtre de virage certifiée, aucun changement moteur ou règle sportive. PR #243 reste draft, aucun merge/déploiement.


**V430 — correspondance WGS84 locale Imola V361 ↔ Atlas (1 janvier 2027)**
- Le GeoJSON source V361 `it-1953.geojson` (84 points) et le tracé Atlas `imola-gp` ont été comparés sur huit points successifs du premier segment, dans le même ordre de parcours.
- Écart Haversine point-à-point : 1,03 à 8,91 m ; moyenne 4,62 m. Premier point V361 à 1,43 m du marqueur Finish OSM Atlas.
- C'est une correspondance locale uniquement : pas de recalage global, pas de test sur toute la boucle, pas de stations T1–T19 ni de largeurs locales. Aucun duel ou bord de piste certifié.
- Ajout JSON/test V430 ; workflow V396 inclut V430 en unittest/compileall. V429 a été corrigé : seuls relation OSM 9291096 (v6) et pit lane way 196368195 sont maintenant attribués, les identifiants de membres erronés du brouillon supprimés.
- CI après V430 encore en attente au relevé. Avancement global 87 %.

- Validation finale V430 : [CI V396 run 53137678022](https://github.com/arnorafter/jeu-f1/actions/runs/53137678022) — success ; tests V406/V422/V424/V429/V430/V396/V393/V394/V395, régressions V362/V375 et compileall jusqu'à V430 tous verts.


**V431 — Imola, chaîne OSM officielle du tracé auto**
- Audit de la relation OSM 9291096 v6 du layout Atlas `imola-gp` : 32 ways ordonnés ; 31 jonctions consécutives contrôlées par égalité exacte des nœuds OSM ; fermeture du dernier segment vers le premier nœud confirmée.
- Bypass moto (176764793, 1025616646, 1025616647) et pit lane (196368195) maintenus hors du tour auto. Le nœud de départ 5106325593 est un marqueur, mais intervient aussi comme jonction du parcours.
- Portée limitée à la topologie/provenance OSM : pas encore de comparaison de forme complète avec V361, stations FIA, ni largeur locale. Tests V431 ajoutés au workflow V396. Avancement 87 %.

- CI V431 : [run 53138569454](https://github.com/arnorafter/jeu-f1/actions/runs/53138569454) — success ; tous les tests V431 et régressions géométriques ciblées, plus compileall jusqu'à V431, réussis.


## Relevé horaire — 1 janvier 2027, V432 Abu Dhabi

- **Avancement global : 87 % — delta fonctionnel global +0.** V432 améliore la preuve de géométrie latérale, sans promotion production.
- Nouvelle extraction du centreline GP actuel depuis la relation OSM 11378665 via Track Atlas : 351 points fermés, 5 296,915 m (+0,301 % vs FIA 5 281 m / 16 virages). V406 : 5 292,744 m (+0,222 %). Recalage cyclique 400 points : RMS 3,044 m, échelle 1,000317, même sens de parcours.
- Deux fenêtres séparées (stations 2 730 m et 5 150 m, séparation 2 420 m) passent le contrôle de stabilité à 1 s. Quatre probes synthétiques intérieur/extérieur : 0 chevauchement, 0 intervalle V413 non résolu, gate V413 accepté et garde-fou V429 stable sur toutes les frames de chevauchement.
- CI V432 : [run 53138886725](https://github.com/arnorafter/jeu-f1/actions/runs/53138886725) — success ; 52 tests, 15 régressions et compileall incluant V432 réussis.
- Largeurs locales toujours inconnues : zéro champ width dans les 38 éléments OSM inspectés, aucune géométrie des bords ni profil gauche/droite. Aucune largeur générale de 12 m injectée. Aucune marge de bord ou sortie de piste certifiée.
- Rapport : `SUIVI/EXECUTIONS/V432-ABU-DHABI-OSM-CENTRELINE-DUELS-2027-01-01.md`. PR #243 reste draft ; aucun merge/déploiement, aucune modification moteur/règles. Abu Dhabi est validé pour deux fenêtres de classification intérieur/extérieur en test, mais pas intégralement certifié pour les limites de piste.


**V434 — alignement complet des centrelines Imola (1 janvier 2027)**
- Source Track Atlas `tobi/track-atlas` commit `2d396b7b67c3195f4bf2c663615e3b134e0d651a`, géométrie OSM GP 325 points ; V361 source `it-1953.geojson` commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6`, 84 points.
- Distances point-vers-segment, sans recalage : Atlas→V361 moyenne 1,893 m, RMS 2,289 m, P95 4,077 m, max 5,287 m ; V361→Atlas moyenne 1,913 m, RMS 2,271 m, P95 3,675 m, max 5,014 m. 407/407 sommets sous 10 m.
- Longueurs WGS84 projetées localement : 4 904,629 m Atlas et 4 898,212 m V361, différence 6,417 m.
- Les 19 marqueurs Track Atlas sont des candidats seulement : 8 virages nommés, 7/19 nom-match OSM, 12/19 positionnés par fraction de tour. Pas d'assimilation aux stations FIA sans rapprochement cartographique.
- Snapshots, test reproductible et rapport V434 ; workflow V396 étendu. Aucune largeur locale ni certification latérale ; avancement global 87 %.


**V435 — Imola, inventaire des obstacles et dégagements OSM (1 janvier 2027)**
- Couche Track Atlas surroundings, source OSM API 0.6, snapshot 2026-10-05 : 1 886 features au total ; extraction limitée aux 150 objets `barrier` et 14 polygones `runoff` (164 géométries conservées avec IDs OSM).
- Proximité au centreline GP : 10/150 barrières sous 10 m, 78/150 sous 20 m ; 12/14 zones sable sous 10 m, 14/14 sous 20 m. Plus proche barrière 6,840 m ; plus proche sable 6,718 m.
- Ces objets ne sont PAS les bords de chaussée : obstacles en arrière de zones de dégagement possibles, couverture OSM incomplète, multipolygones non assemblés. Aucun kerb dans cette couche. Aucune largeur gauche/droite ou espace de dépassement déductible.
- JSON filtré et test V435 ajoutés ; workflow V396 étendu. Avancement 87 %, aucun changement moteur/règles.


**V436 — source orthophoto régionale prioritaire identifiée pour Imola**
- Région Emilia-Romagna : campagne photogrammétrique 2022/23 couvrant les centres urbains d'Imola/Faenza (vol Imola mars 2022), orthophoto RGB/NIR WMS à 20 cm au sol, précision planimétrique attendue ±30 cm (1σ), DTM LiDAR 0,5 m, licence CC BY 4.0.
- Source officielle : https://geoportale.regione.emilia-romagna.it/approfondimenti/prodotti-lidar-e-ortofoto ; WMS RGB https://servizigis.regione.emilia-romagna.it/wms/rer2022_rgb ; NIR https://servizigis.regione.emilia-romagna.it/wms/rer2022_nir.
- Les endpoints WMS n'ont pas pu être récupérés dans cette exécution ; aucun raster inspecté, aucun bord tracé. V436 consigne le meilleur chemin source identifié, pas une géométrie certifiée.
- V435 CI : [run 53141559055](https://github.com/arnorafter/jeu-f1/actions/runs/53141559055) — success (tests V434/V435, régressions géométriques et compileall).
- Avancement global 87 % ; moteur/règles inchangés.


**V437 — Abu Dhabi : corridor provisoire pour débloquer les tests de duels (1 janvier 2027)**
- Décision pragmatique : ne plus bloquer les tests sur une acquisition de frontières au centimètre près. V437 utilise un corridor nominal provisoire de 12 m (6 m gauche + 6 m droite) autour de la centreline V432 actuelle.
- 530 stations à 10 m sur la boucle OSM de 5 296,915 m. La géométrie centreline n'est pas modifiée.
- Les quatre probes V432 sont rejouées sur TrackGeometryV393 avec les largeurs provisoires : deux fenêtres, côté intérieur et extérieur. Vérification des rectangles, V413 continu, stabilité V429 et marges latérales positives pour les deux voitures.
- Important : profil QA approximatif, pas une mesure FIA des limites 2021+, ni une base pour pénalités réelles. Il débloque la validation technique des duels et pourra être remplacé par un relevé plus précis.
- Artefacts : `V437/abu_dhabi_provisional_corridor_v437.json`, `V437/test_abu_dhabi_provisional_corridor_v437.py`, rapport `SUIVI/EXECUTIONS/V437-ABU-DHABI-CORRIDOR-PROVISOIRE-DUELS-2027-01-01.md`. Workflow V396 étendu. CI en cours, pas encore déclaré vert.
- PR #243 toujours draft, aucun merge/déploiement. Avancement global maintenu à 87 % en attendant CI.


### V439 — Imola raccordé au pipeline de duels avec corridor provisoire (1 janvier 2027)
- Pour ne plus bloquer l'avancement sur l'acquisition raster indisponible, un mode QA/jeu explicitement provisoire est ajouté dans V394 : largeur uniforme 9,0 m (4,5 m de chaque côté), choisie comme enveloppe conservatrice parmi les valeurs publiques contradictoires (guide Autodromo 10–15 m ; fiches ELMS/WEC 9 m).
- Le chargement Imola par défaut reste refusé ; seul `allow_unvalidated=True` permet le corridor `provisional_9m_uniform_corridor`. La note qualité précise que ce n'est pas un profil topographique station-wise ni une certification de limites FIA.
- V395 peut désormais faire passer Imola dans le pipeline de dépassement 2D V393 + balayage continu rectangles V404 avec opt-in explicite. Tests V394/V395 étendus pour charger Imola et exécuter un scénario complet.
- V396 conserve la centreline Imola sans largeur factice. Orthophoto non acquise ; pas de promotion production stricte.
- Rapport : `SUIVI/EXECUTIONS/V439-INTEGRATION-PROVISOIRE-DUELS-IMOLA-2027-01-01.md`.
- Avancement global maintenu à 87 % en attendant validation CI et branchement de cette option dans les scénarios actifs.


**V437 — Abu Dhabi : tests de duels débloqués par corridor provisoire (1 janvier 2027)**
- Résultat des tests V437 dans le run CI 53143627194 : **3/3 tests V437 PASS**. Les quatre probes (2 fenêtres × intérieur/extérieur) passent V393, V413 et V429 ; aucune collision de rectangles, zéro intervalle balayé non résolu, côté intérieur stable.
- Marges minimales calculées dans le corridor QA provisoire de 12 m : W1 intérieur 1,09 m ; W1 extérieur 1,19 m ; W2 intérieur 1,32 m ; W2 extérieur 1,31 m. Les deux voitures restent dans le corridor sur les frames de chevauchement.
- V437 fournit 530 stations à 10 m sur la centreline V432, demi-largeur provisoire 6 m de chaque côté. C'est suffisant pour les tests de géométrie des duels ; ce n'est pas une mesure FIA des limites réelles.
- Le run complet 53143627194 a échoué sur deux assertions étrangères à V437 : V436 testait encore l'ancien statut UNKNOWN après adoption du corridor provisoire ; V438 comparait des flottants WMS par égalité exacte. Les deux tests ont été corrigés (V436 attendu mis à jour ; V438 utilise une tolérance numérique). Nouveau run complet déclenché, en attente.
- Avancement global maintenu à 87 % jusqu'à CI verte ; aucun changement moteur/règles, aucun merge/déploiement.


**V440 — Abu Dhabi : couverture des 16 virages et du tour complet (1 janvier 2027)**
- Ajout d'une matrice de 32 probes synthétiques : intérieur + extérieur sur chacun des 16 virages, à partir des marqueurs de localisation Track Atlas (indications de zone, pas apex FIA exacts).
- Chaque probe utilise la centreline V432 et le corridor QA provisoire V437 (12 m nominal, 6 m de chaque côté), avec échantillonnage temporel de 0,5 s.
- Critères : zéro overlap de rectangles, zéro intervalle V413 non résolu, côté intérieur stable V429, marges positives des deux voitures dans le corridor QA pendant le chevauchement.
- Nouveau test : `V440/test_abu_dhabi_full_lap_duels_v440.py`. Rapport : `SUIVI/EXECUTIONS/V440-ABU-DHABI-VALIDATION-16-VIRAGES-2027-01-01.md`. Workflow V396 étendu pour lancer V440 et compileall.
- Correction V436 : l'assertion de contrat utilisait les clés `wallLeft/wallRight` alors que le manifeste normalise les noms `wall_left/wall_right`. Assertion corrigée selon le schéma réel.
- CI V440 à confirmer ; aucun résultat vert annoncé avant retour du workflow. Abu Dhabi ne sera marqué terminé qu'après réussite des 32 probes et de la suite CI complète. Aucun changement moteur/règles, aucun merge/déploiement.


**V442–V443 — profils de jeu provisoires Abu Dhabi et Imola (1 janvier 2027)**
- Abu Dhabi : ajout d'un profil chargeable V442 combinant mouvement V223 et centreline OSM Yas Marina 2021+ (530 stations à 10 m), corridor QA uniforme 12 m (6 m par côté), métadonnées FIA 5 281 m / 16 virages / antihoraire / 58 tours.
- Imola : profil V440 combinant mouvement V223 et géométrie V394, corridor gameplay QA uniforme 9 m (4,5 m par côté), métadonnées FIA 4 909 m / 19 virages / antihoraire / 63 tours.
- Correction du test Imola : source V396 = 83 points, et non 84 ; aucune coordonnée modifiée.
- V440 garde la couverture Abu Dhabi 32 probes (intérieur/extérieur sur les 16 virages), zéro overlap et zéro intervalle unresolved lors du run précédent.
- Workflow V396 étendu à V442 pour unittest et compileall. Rapport : `SUIVI/EXECUTIONS/V442-V443-PROFILS-JOUABLES-ABU-DHABI-IMOLA-2027-01-01.md`.
- Les profils sont chargeables par code pour QA/gameplay provisoire ; le branchement dans un menu graphique de sélection de GP n'est pas revendiqué. Corridors 12 m et 9 m non mesurés localement, jamais certifiés comme limites FIA.
- CI déclenchée après ces ajouts ; attendre le run vert avant de clôturer la validation. Avancement global maintenu à 87 %, aucun changement moteur/règles, aucun merge/déploiement.


## Relevé horaire — 1er janvier 2027, 20h02 (Europe/Paris)

**Cumul global conservé : 87 %** · **Delta global : +0 point**. Aucun dénominateur de tâches n'a été recalculé ; les corrections de cohérence et les contrôles de duel ne justifient pas un pourcentage global supplémentaire.

### Travail livré dans ce cycle
- V446 expose désormais `gameplay_corridor_locked`, indicateur distinct de `production_track_limits_certified`. Les couloirs sont verrouillés pour la simulation, mais ne sont pas déclarés comme relevés FIA.
- Les tests V446 vérifient explicitement cette séparation.
- Les tests de readiness V445 ont été alignés sur les statuts `gameplay_locked_*` ; ils vérifient toujours les dimensions de chaque couloir et n'ouvrent pas la certification de production.
- V447 reçoit un additif append-only qui acte les trois hypothèses de jeu : Abu Dhabi 12 m, Imola 9 m, Zandvoort 10 m. L'absence de relevés métriques officiels reste documentée séparément.

### Commits publiés
- [8bec11c](https://github.com/arnorafter/jeu-f1/commit/8bec11c3c626a5008115c4c2c4c7c919b253a719) — décision de jeu ajoutée à V447.
- [7d30eb5](https://github.com/arnorafter/jeu-f1/commit/7d30eb5fb729b5640e1aa10c0f7b0248322b6fcb) — statut explicite et documentation V446.
- Les changements V446/V445 précédents de ce même cycle sont conservés dans l'historique GitHub ; aucune version historique n'a été supprimée.

### CI / suite
Les workflows relancés sur la branche sont encore en file d'attente au dernier contrôle. Les runs antérieurs avaient révélé des assertions héritées qui attendaient le libellé `provisional_*` alors que les modules fournissent maintenant `gameplay_locked_*`. Les tests V445 ont été corrigés dans ce cycle ; les résultats des nouveaux runs restent à confirmer. Aucun succès global n'est revendiqué à ce stade.

### Prochaine tâche prioritaire
Brancher le contrat V446 dans les scénarios de duel à deux voitures et faire consommer les trois profils verrouillés par le pipeline V395 / V401 / V403, tout en conservant les gardes de géométrie certifiée séparées. Les scénarios doivent rester fondés sur des positions géométriques synchronisées, jamais sur les écarts de temps au tour.


### Complément de livraison — 1er janvier 2027, 20h04

- V395 reçoit un test d'intégration dédié qui fait passer chacun des trois couloirs verrouillés (Abu Dhabi, Imola, Zandvoort) dans le pipeline de duel à deux voitures V385 → V393 → V404, via le point d'entrée V446.
- Commit : [5261c56](https://github.com/arnorafter/jeu-f1/commit/5261c560d5c976452d416c44efb9826cb5a5f446).
- Les workflows V393, V396, V385, V401 et V413 sont relancés mais encore en file d'attente au dernier contrôle ; les tests de ce complément ne sont donc pas encore déclarés réussis.


### Relevé complémentaire V449 — 1er janvier 2027, 20h57

- Analyse des échecs CI sur `25a4229` : V395 confondait absence de contact entre voitures et validation des limites de piste.
- Correction additive : `contact_free` ne mesure désormais que les contacts/chevauchements voiture-à-voiture et les intervalles continus non résolus. L'acceptation du dépassement conserve un gate séparé et strict sur le comptage des roues.
- V393 conserve la marge de carrosserie à titre de diagnostic ; le nombre de roues hors piste reste inconnu si empattement et voie ne sont pas fournis. Aucune dimension physique n'a été inventée.
- Commits : `52cfeda`, `24fd20a`, `21ba721`, `e5cd3b9`, `e073d7a`, `987c473`.
- Rapport détaillé : `SUIVI/EXECUTIONS/V449-SEPARATION-CONTACT-ROUES-ET-ACCEPTATION-DUEL-2027-01-01.md`.
- CI des commits récents encore en file d'attente au dernier contrôle ; aucune validation verte revendiquée.
- Avancement global maintenu à 87 %, delta 0 point. Le prochain verrou est l'intégration de dimensions de roues validées pour les 18 voitures, puis la preuve de franchissement entre échantillons.


## Relevé automatisé — 2 janvier 2027, 04h57 Europe/Paris — V450 manifeste des dimensions de roues

- Source de vérité relue sur `main` : continuité et tableau de bord. Le dernier relevé de main confirme HEAD `0870efd5c679d5ed47a48c285c7a5e9910db7a19`, branche par défaut `main`, et succès V86 #2741. La branche de travail de la PR #242 est `feature/v393-track-frame-duel-geometry` ; la branche nommée `feature/v448-four-wheel-track-limit-audit` ne contient pas les fichiers V448 attendus.
- V449 identifie le verrou concret : aucun empattement/voie traçable pour les 18 voitures n'est raccordé ; les dimensions des fixtures V395 sont synthétiques et ne peuvent pas devenir des données de production.
- Livraison additive V450 sur la branche de la PR #242 : contrat de manifeste exigeant 18 voitures distinctes, un enregistrement par voiture, deux dimensions positives/finies, provenance, licence et SHA-256 ; six tests QA synthétiques ; workflow CI dédié ; rapport d'exécution.
- Commits : `01bc0fe` (module), `30bfb33` (tests), `741824d` (workflow), `0511dfb` (rapport), puis ce relevé append-only.
- Relecture après publication : module, tests et rapport présents sur la branche. Aucun workflow associé aux trois commits de code/tests/workflow n'était encore retourné par l'API au contrôle ; aucune exécution locale n'est disponible ici. Tests V450 non confirmés verts à ce stade.
- V450 n'invente aucune dimension réelle et ne lève pas le verrou de latéralité. Étape suivante : obtenir des sources documentées pour les 18 empattements/voies, puis raccorder le manifeste à V393/V395 et exécuter les tests d'intégration.
- Aucune règle sportive, largeur de circuit, calibration, dimension réelle ni version antérieure modifiée. Aucun merge, aucun déploiement, aucun pourcentage supplémentaire revendiqué ; cumul global conservé à 87 %.
- Aucune dépense, facturation ou moyen de paiement ajouté.


## Relevé automatisé — 2 janvier 2027, 08h40 Europe/Paris — V452 pont manifeste roues / V393

- V451 vérifiée sur GitHub Actions : run 53263915056, succès ; 12/12 tests V451/V450 et compilation réussis.
- V452 ajoute un pont typé qui vérifie la correspondance exacte du roster 18 voitures, valide le manifeste V450/V451, puis transmet les empattements et voies à V393. Six tests d'intégration QA synthétiques et un workflow dédié sont ajoutés.
- Commits V452 : `d08c22c` (pont), `49c1fb4` (tests), `da7367d` (workflow), `55b22e1` (correctif d'ordre de validation).
- Première CI V452 : run 53267383099, 22/23 tests réussis ; un test attendait une erreur de correspondance de roster alors que la validation du manifeste rejetait plus tôt les enregistrements. Correctif ciblé committé dans `55b22e1`.
- Nouvelle CI du correctif : run 53267406994, en file d'attente au dernier contrôle. Aucun succès revendiqué.
- Limite : les dimensions réelles et sourcées des 18 voitures manquent toujours. V452 prouve le raccordement technique de données fournies à V393 avec fixtures QA uniquement ; aucun raccordement de production V395, aucune certification réelle de dépassement.
- Cumul conservé à 87 %, delta 0 point. Aucune règle sportive, version antérieure ou calibration modifiée. PR #242 laissée ouverte en brouillon ; aucun merge, aucun déploiement.
- Aucun paiement, facturation ou moyen de paiement ajouté.


## Confirmation CI — 2 janvier 2027, 08h41 Europe/Paris — V452

- Le run corrigé V452 [53267406994](https://github.com/arnorafter/jeu-f1/actions/runs/53267406994) est terminé avec succès sur le commit `55b22e1`.
- Résultat : **23/23 tests réussis** (V452 6, V451 6, V450 6, V393 5) et compilation V377/V393/V450/V451/V452 réussie.
- Le premier échec V452 #53267383099 a été corrigé ; la seconde exécution est verte.
- Confirmation archivée dans `SUIVI/EXECUTIONS/V452-CONFIRMATION-CI-2027-01-02.md`.
- Portée inchangée : intégration validée avec fixtures QA synthétiques uniquement. Dimensions réelles des 18 voitures absentes ; V395 non raccordée à V452 en production ; latéralité toujours verrouillée.
- Avancement global maintenu à 87 %, delta 0 point. Aucune règle sportive, version antérieure ou calibration modifiée. Aucun merge ni déploiement.


## Relevé automatisé — 2 janvier 2027, 09:02 — V395 dimensions de roues explicites

- Branche de travail : `feature/v393-track-frame-duel-geometry`. Modifications V395 publiées sur cette branche ; historique antérieur conservé.
- V395 accepte maintenant les cartes explicites d'empattement et de voie et les transmet à V393. En l'absence de ces deux entrées, le nombre de roues hors limites reste inconnu ; aucune dimension n'est inférée de la carrosserie.
- Les tests V395 utilisent uniquement des valeurs synthétiques QA explicites (2,8 m / 1,6 m), jamais des dimensions réelles de course.
- CI sur le commit `85348387ad9a86cf8ded405e882d64d9c4a99cc6` : V393 Track-Frame Duel Geometry réussi (17 tests V393/V394/V395, 21 tests V394/V395 et 6 tests V385), V386 réussi, V413 Continuous Duel Acceptance Gate réussi. V396 était encore en cours au moment du relevé.
- Le manifeste source-backed V450/V451/V452 n'est pas encore raccordé à V395 ; les dimensions réelles et sourcées des 18 voitures manquent encore au pipeline de course. Verrou de latéralité non levé.
- Avancement fonctionnel maintenu à 87 %, delta 0 point. Aucune règle sportive, donnée de circuit, dimension réelle, coefficient, pondération ou résultat historique modifié.
- Prochaine tâche : connecter V395 à V452 et exiger un manifeste sourcé complet pour les 18 voitures avant validation de limites. Aucun travail incidents/pénalités/Safety Car avant clôture de la latéralité.
- Aucune fusion, aucun déploiement, aucune dépense, activation de facturation ou ajout de moyen de paiement.


## Confirmation CI — 2 janvier 2027, 09:06 — V396

- Le workflow V396 Full Calendar Track Geometry #53269881285 a terminé avec succès sur le commit `85348387ad9a86cf8ded405e882d64d9c4a99cc6`.
- V393 Track-Frame Duel Geometry, V386 Integrated Overtake and Tyre Engines et V413 Continuous Duel Acceptance Gate sont également verts sur ce commit.
- Le résultat valide les tests ciblés après correction des fixtures QA de roues. Il ne valide pas encore l'intégration du manifeste réel V450/V451/V452 dans V395. Latéralité non clôturée ; progression fonctionnelle maintenue à 87 %, delta 0.


## Relevé automatisé — 2 janvier 2027, 09h50 — V454 reprise et régression géométrie

- Vérification main : HEAD 123e3fcf6a6c266747da5ced9c3583d0ebda3df5. PR #242 ouverte en brouillon sur feature/v393-track-frame-duel-geometry, HEAD 3dcbd098959fe1089b7b075aa8690896b5d6af0f. PR #244 ouverte en brouillon sur feature/v453-production-wheel-manifest-v395, HEAD 35ca91028825ff2f3f83718f2c51b1c66e05e673, base PR #242. Branches divergentes (7 commits ahead, 4 behind) ; aucune fusion/rebase.
- V453 a une CI verte sur sa propre branche : run 53274121682, 28/28 tests et compilation réussis. Les fixtures de roues sont synthétiques QA ; V228 sur main laisse les champs physiques réels manquants.
- V401 : correction de deux attentes de test qui classaient les instants sans séparation latérale et assimilaient une donnée inconnue à une preuve suffisante. Run 53274405308 success ; 9 + 17 tests et compilation réussis.
- V405 : les cinq appels V395 des probes Nürburgring reçoivent désormais des dimensions de roues explicitement synthétiques QA (2,8 m empattement, 1,6 m voie), jamais des données de production. Run V403 53274470139 success : V403 5/5, V405 8/8, V415 4/4, régression 31/31, compileall réussi.
- V413 run 53274410685 success ; V452 run 53274410538 success.
- Le run V453 53274410741 échoue sur PR #242 car le module V453 est dans la branche enfant PR #244 et absent de la branche PR #242. La CI V453 verte sur PR #244 reste la preuve de cette version ; réconciliation des branches nécessaire avant fusion.
- V86 53274410720 et V295/V296 53274410702 encore en cours au dernier contrôle. Les échecs précédents (variable gap_before_by_id non définie et assertion d'écran « STOP et RELEASE ») restent à vérifier ; non modifiés dans ce cycle.
- Le code de géométrie des duels à deux voitures est vert sur les tests ciblés. Le verrou production reste ouvert tant que les dimensions réelles sourcées des 18 voitures et la réconciliation des PR ne sont pas obtenues.
- Avancement conservé à 87 %, delta 0. Règles sportives inchangées ; aucun merge, déploiement ou travail Safety Car/pénalités.
- Rapport : SUIVI/EXECUTIONS/V454-REPRISE-CI-GEOMETRIE-2027-01-02.md.


## Relevé automatisé — 2 janvier 2027 — V453 pont fail-closed de géométrie des roues

- Branche `feature/v393-track-frame-duel-geometry`, PR #242 toujours brouillon et non fusionnée.
- Correction du workflow V453 qui appelait un module de test absent : création du module d'intégration `V453/production_wheel_manifest_overtake_v453.py` et de quatre tests.
- Le module exige exactement 18 identifiants correspondant au roster V377 et 18 preuves V450/V451 valides ; il transmet les dimensions wheelbase et track exactes au pipeline V395. Aucun fallback.
- CI V453 run `53295564595` : success, 27 tests réussis et compilation V377–V453 réussie.
- Les fixtures sont synthétiques QA uniquement. Aucune source réelle de dimensions de roues des 18 voitures n'est fournie par le dépôt ; la disponibilité des données physiques reste un blocage distinct.
- Aucun changement des règles de priorité, responsabilité, pénalités, Safety Car ou des réglages. Aucun merge ni déploiement.


## Relevé automatisé — 2 janvier 2027, 14h00 — V455 animation des trajectoires de duel

- V261 affiche maintenant les trajectoires synchronisées des deux voitures sur un canvas et anime les marqueurs à partir des échantillons V377 réellement publiés. Aucun écart de temps ou classement n'est converti en géométrie.
- En absence de trajectoire synchronisée, l'écran indique l'attente et n'invente pas de mouvement. Le fournisseur V377 n'est pas encore automatiquement raccordé à la simulation active : cette livraison couvre le rendu des trajectoires reçues.
- Commits : `72360d3` (rendu/animation), `7c41444` (régression UI), `8821cd2` (workflow UI).
- Rapport append-only : `SUIVI/EXECUTIONS/V455-ANIMATION-TRAJECTOIRES-DUEL-2027-01-02.md`.
- Au contrôle initial, V261 run `53300949688` est en cours, V86 run `53300950373` en attente ; V403 run `53300949772` est réussi. Les validations de la tête finale restent à confirmer.
- Aucune règle sportive, dimension, calibration ou calcul de duel modifié. Aucun merge ni déploiement. Avancement global inchangé à 87 %, delta 0 point.


## Relevé append-only — V457 — 2 janvier 2027, 16h34 Europe/Paris

- V261 refuse désormais tout échantillon de trajectoire dont le champ `lap` n'est pas un entier égal au tour live qui a déclenché l'appel du provider. La conversion implicite par `int(...)` est supprimée pour empêcher l'étiquetage d'un flux physique par un autre tour.
- Test de régression ajouté : un échantillon fourni pour le tour 1 lors de l'appel du tour 2 est refusé avant publication ; aucune trajectoire n'est publiée et la source n'est pas marquée active.
- Commits : `4ef53b5988d1107dd8127555322099622bcdc446` (garde) et `b72c19b8bd5fdc146dc63bcdbbef175716a5cddb` (test).
- Workflow V261 Live Duel Trajectory Bridge run [53318491635](https://github.com/arnorafter/jeu-f1/actions/runs/53318491635) : queued au relevé ; résultat post-modification non encore disponible. Rapport : `SUIVI/EXECUTIONS/V457-COHERENCE-TOUR-PROVIDER-2027-01-02.md`.
- Portée limitée : ce garde-fou ne crée pas de provider de mouvement et ne raccorde pas automatiquement V161/V377 à la simulation V101. Sans provider explicite, aucune trajectoire de duel n'est inventée. Aucun classement, chrono, paramètre sportif, dimension ou résultat historique modifié.
- Avancement global conservé à 87 %, delta +0 point : correction de robustesse du pont, pas encore livraison d'une géométrie latérale active en course.
- Aucun merge, rebase, déploiement, paiement ou activation de facturation.


### Confirmation CI V457 — 2 janvier 2027

- GitHub Actions V261 Live Duel Trajectory Bridge run [53318491635](https://github.com/arnorafter/jeu-f1/actions/runs/53318491635) : **success** sur le commit code/test `b72c19b8bd5fdc146dc63bcdbbef175716a5cddb`.
- Tests de publication du pont V161→V377→V261, régression de l'écran live et compilation : réussis.
- Confirmation append-only : `SUIVI/EXECUTIONS/V457-CI-CONFIRMATION-2027-01-02.md`.
- La validation ciblée ne démontre pas qu'un provider réel est enregistré dans la configuration du serveur ; le flux automatique V101→V161→V377 demeure la prochaine tâche fonctionnelle.
- PR #242 reste ouverte et non fusionnée. Aucun déploiement.


## Relevé append-only — V458 — 2 janvier 2027

- Audit du raccordement V101 → V160 → V161 → V377 → V261 : le provider V261 est optionnel et aucun provider automatique n'est enregistré par défaut. La boucle V101 ne fournit actuellement que les états et temps de fin de tour, pas les frames intra-tour synchronisées nécessaires.
- V160 n'est qu'un pont d'intégration et n'invente pas les vitesses. V161 exige des profils locaux de vitesse et des paramètres dynamiques par voiture contrôlés. V377 exige des timelines latérales explicites. Les modules V393/V404/V452/V453 valident des trajectoires déjà produites, ils ne sont pas un solveur.
- Les entrées nécessaires et le plan de raccordement sont consignés dans `SUIVI/EXECUTIONS/V458-AUDIT-RACCORDEMENT-CINEMATIQUE-REEL-2027-01-02.md`.
- Décision : ne pas transformer les chronos de fin de tour ou les écarts en fausse télémétrie ; ne pas promouvoir les fixtures synthétiques en preuve runtime. V457 reste un garde-fou CI réussi, pas une activation du moteur.
- Aucun paramètre sportif ou dimension validée n'est modifié. Aucun duel réel n'est déclaré opérationnel ; aucun déploiement.
