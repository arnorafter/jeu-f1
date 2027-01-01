# Continuité entre les discussions — projet de jeu F1

Ce fichier est le point d'entrée commun lorsqu'un travail sur le jeu F1 reprend
dans une nouvelle conversation ChatGPT.

## Source de vérité

1. Dépôt : `arnorafter/jeu-f1`.
2. Branche de travail de référence : `main`.
3. Le code et les spécifications réellement présents sur `main` priment sur
   tout résumé de conversation ou annonce non committée.
4. Le tableau de bord `SUIVI/AVANCEMENT_HORAIRE.md` est le registre central
   des livraisons, preuves CI, progression et prochaines étapes.
5. Les anciennes conversations ne sont pas fusionnées techniquement ; elles
   doivent toutes reprendre ces mêmes références avant de modifier le projet.

## Règles de gouvernance non négociables

- Ne pas modifier une règle sportive, un coefficient, une pondération ou une
  calibration validée sans autorisation explicite.
- Ne pas écraser une version antérieure : livrer dans une version additive.
- Ne pas gonfler les pourcentages. Un gain de progression exige une livraison
  fonctionnelle et une preuve vérifiable ; sinon le delta reste à zéro.
- Ne pas prendre la certification détaillée des 18 circuits comme préalable
  au développement du moteur jouable.
- Ne pas réintroduire des références FIA ou des changements de réglementation
  réelle comme règles du jeu.
- Le jeu doit produire des événements pendant sa propre simulation ; les
  données historiques ne doivent jamais être rejouées telles quelles.

## État technique de référence — 20 décembre 2026

- V124 : extraction d'observations Safety Car historiques ; données réservées
  aux contrôles et comparaisons agrégées.
- V125 : scénarios synthétiques seedés pour QA uniquement ; aucun replay
  historique dans une partie et aucune probabilité de production.
- V101 : point d'injection événementiel à chaque frontière de tour ; le
  fournisseur externe reçoit le classement du tour précédent.
- V102 : adaptateur de plan explicite V98 vers V101 ; ne prétend pas simuler
  la compression spatiale, la vitesse de Safety Car ou la géométrie de relance.
- V126 : contrat additif entre observations d'incidents en direct, politique
  Safety Car explicitement fournie et boucle physique V101. Aucun seuil,
  taux de probabilité, durée ou politique de jeu par défaut n'est inventé.
- V126 comprend aussi un sous-ensemble séparé d'inventaire historique :
  20 lignes de qualifications Hockenheim 2019, 20 Nürburgring 2020 et deux
  vues Monaco 2024 provenant d'un même fonds source. Monaco reste hors du
  calendrier approuvé de 18 GP ; aucune donnée ne permet d'inférer des secteurs
  ou une télémétrie continue. Ces données ne peuvent calibrer la physique ni
  modifier les règles/coefficients.
- L'API V111 expose maintenant `/api/new-game/legacy-reference` en lecture seule ; l'écran V113 affiche 40 résultats de qualification, 39 temps mesurés et 1 temps manquant conservé sans reconstruction. Les fiches Hockenheim/Nürburgring affichent les chronos mesurés par rapport aux lignes de qualification.
- La mise à jour UI du commit 91f6a293c6e683084c95e77b62c57e399e65f778 a passé la régression V86 dependency regression (run 50671668584, success) et a été déployée sur Render.
- Le workflow V126 le plus récent a confirmé 13/13 tests réussis, run
  https://github.com/arnorafter/jeu-f1/actions/runs/50671507570 ; le job a
  testé le checkout main 525c0179c2307f095bab193f71f8a13dad6317e4. Le test
  complémentaire vérifie que les temps historiques manquants restent nuls.
- Le générateur réel d'incidents et les critères de décision Safety Car de
  production restent à concevoir et à valider avant activation.

## Procédure obligatoire à chaque reprise dans une discussion

1. Lire ce fichier et le tableau de bord sur `main`.
2. Vérifier la tête de branche et les derniers commits ; ne jamais supposer
   qu'un ancien SHA est encore la tête.
3. Vérifier les fichiers et les résultats GitHub Actions concernés avant
   d'annoncer qu'une livraison est terminée.
4. Reprendre le chantier à partir du code actuel, pas d'un ancien extrait de
   conversation.
5. Après chaque livraison, inscrire le commit, les tests et le statut CI dans
   le tableau de bord. Garder les anciennes entrées et ajouter un relevé.
6. Si deux discussions proposent des changements concurrents, comparer les
   commits et réconcilier le code avant toute écriture ; ne jamais écraser
   silencieusement le travail de l'autre.

## État CI V126

La validation du contrat et de l'inventaire V126 a réussi : 13/13 tests,
GitHub Actions run 50671507570, conclusion `success`, checkout main
525c0179c2307f095bab193f71f8a13dad6317e4. À chaque reprise,
vérifier de nouveau la tête actuelle de `main` et la CI des changements
ultérieurs ; cette preuve ne valide pas les futures modifications.


## État technique complémentaire — V127 (20 décembre 2026)

- V127 ajoute un contexte complet de tour précédent à l'entrée d'incidents :
  classement, 18 lignes de journal physique et événements de stands, avec
  l'état Safety Car précédent. Le premier tour reçoit des instantanés vides.
- La source d'incidents et la politique Safety Car restent obligatoires et
  fournies par l'appelant. Aucun seuil, taux, durée, incident automatique ou
  règle sportive de production n'est activé.
- Le pont V127 saison (V92 préparation voiture → V94 validation pneus →
  V126 décision Safety Car → V95 classement → V96 championnats) est ajouté
  de manière additive dans `V127/f1_season_incident_bridge_v127.py`.
- Tests V127 saison + contexte physique : **26/26 réussis** dans GitHub Actions
  [run 50672085483](https://github.com/arnorafter/jeu-f1/actions/runs/50672085483),
  checkout `a52551596fd00b8b9bf314f44dde974653949ce1`.
- Le workflow dédié au contexte complet avait échoué à cause d'un PYTHONPATH
  incomplet pour V93/V92/V94/V95/V96. Le chemin a été corrigé dans le commit
  `347812c3f5c1319264768224591945fcfed79772`; son nouveau run est à vérifier.
- Une validation supplémentaire des instantanés physiques a été ajoutée dans
  `e3e45eb2cdb50f1cba74a9b23ad7f321b4576f58`; son run CI est en attente.
- Prochaine étape : confirmer les workflows V127 sur la tête actuelle de
  `main`, puis concevoir séparément les critères de production pour le
  générateur d'incidents et la décision Safety Car, sans les activer sans
  validation explicite.


## Vérification finale du raccordement V127 — 20 décembre 2026, 20h53

La reprise des tests V127 a révélé puis corrigé l'écart entre l'ancien contrat d'observations V126 et le contexte physique complet V127. Le pont de saison utilise maintenant le module canonique `f1_incident_physical_context_v127.py`, avec les objets d'observation et de décision V127 correspondants.

- Le pont de saison conserve la chaîne V92 → V94 → V127 → V95 → V96.
- Le test de saison vérifie la classification, le barème existant, les deux championnats et les validations de roster.
- Le test de contexte vérifie les snapshots de classement, physique et stands du tour précédent.
- GitHub Actions : [run 50672254362](https://github.com/arnorafter/jeu-f1/actions/runs/50672254362), **26/26 tests réussis**, commit testé `fee6afb49311128afa9828c843422a82ce6613cb`.
- Les échecs précédents (référence au module transitoire `f1_incident_live_context_v127.py`) sont historiques ; le module canonique physique est maintenant utilisé.
- Aucun générateur d'incidents de production, seuil ou politique sportive par défaut n'est activé. La définition de ces règles reste un chantier séparé soumis à validation.

À la prochaine reprise, vérifier de nouveau la tête de `main` et les exécutions déclenchées après ce commit. Ne pas repartir d'un ancien SHA.


## Confirmation de livraison — 20 décembre 2026, 20h54

- Le workflow V127 saison et contexte physique a réussi : **26/26 tests**, run
  https://github.com/arnorafter/jeu-f1/actions/runs/50672254362.
- La régression globale V86 a réussi : run
  https://github.com/arnorafter/jeu-f1/actions/runs/50672254405.
- Render a confirmé le déploiement **live** du commit
  `d58a78feff1f67cb667c66d319fd01d25002eb87`.
- Le tableau de bord a été actualisé à 20h54. Le cumul reste 71 % et le delta
  reste +0 point : le contexte incidentiel est raccordé, mais les critères
  de production pour générer et qualifier les incidents ne sont pas définis
  ni validés.


## Test de saison sur les 18 manches — 20 décembre 2026, 20h55

Un test QA supplémentaire a été ajouté au pont de saison V127 pour exécuter
les 18 manches du calendrier V92 avec des profils synthétiques réservés aux
tests. Il vérifie les 18 classements, les 18 pilotes, les 6 équipes et l'égalité
des totaux de points. Il ne certifie pas les géométries réelles des circuits.

La première exécution a détecté une différence de libellé dans la liste de
test. Le test utilise maintenant directement GP_NAMES, sans changer le
calendrier approuvé. Correctif committé : `6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413`.

- V127 : run 50672438426, en attente au dernier contrôle.
- Régression V86 : run 50672438443, en attente au dernier contrôle.
- Dernière preuve V127 précédente : 26/26 tests réussis, run 50672254362.

Ne pas considérer le test 18 GP comme validé tant que les nouveaux workflows
n'ont pas terminé avec succès.


## Validation des 18 manches V127 — 20 décembre 2026, 20h56

Le test de saison sur les 18 noms canoniques de GP V92 est maintenant vert :
run GitHub Actions 50672438426, conclusion success, commit testé
`6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413`. Les profils de 5 km sont des
fixtures synthétiques de QA uniquement. Ce test prouve le raccordement des
18 manches au pipeline V127/V95/V96 ; il ne certifie pas les géométries réelles.

La régression générale V86 du même commit (run 50672438443) était encore en
cours au dernier contrôle. Le cumul reste à 71 %, delta +0 point.


La régression globale V86 du même commit est également verte :
run GitHub Actions 50672438443, conclusion success, commit testé
`6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413`. Le test de saison 18 GP V127
et la régression globale sont tous deux validés.


Détail de la dernière exécution V127 : run 50672438426, **27 tests réussis en
0,40 s**. La régression globale V86 du même commit est également verte
(run 50672438443). Le commit de code et test validé est
`6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413`.



## Confirmation finale du cycle QA 18 GP — 20 décembre 2026, 20h56

- Le test V127 des 18 manches canoniques du calendrier V92 est vert : GitHub Actions run 50672438426, **27 tests réussis**, 0,40 s, commit testé `6ff5b92cc63ac8af4b8148d9b03cd7f262c2f413`.
- La régression générale V86 est également verte : run 50672438443, **186 tests réussis**, 15,81 s, même commit.
- Le test 18 GP utilise des profils synthétiques QA de 5 tours par manche. Il vérifie l'orchestration, les classements, les 18 pilotes, les 6 équipes et l'égalité des totaux de points. Il ne constitue pas encore une simulation de 18 courses aux distances réelles et ne certifie pas les géométries réelles.
- La version de code V127 (contexte physique + pont saison) est déjà déployée live sur Render au commit `d58a78feff1f67cb667c66d319fd01d25002eb87`. Les commits ultérieurs du cycle sont des tests et des mises à jour de suivi ; le déploiement automatique correspondant est encore en file d'attente au dernier contrôle.
- Avancement global maintenu à **71 %**, delta **+0 point** : les interfaces de contexte et l'orchestration 18 manches sont validées, mais le générateur d'incidents et les critères de décision Safety Car de production ne sont pas définis/validés.

À toute reprise dans une autre discussion, commencer par ce fichier et le tableau de bord, vérifier la tête actuelle de `main`, puis les derniers statuts CI et Render. La prochaine étape de fond est le raccordement des entrées Nouvelle partie aux plans GP V127, puis la conception séparée des règles de production avec validation explicite. Les scénarios historiques et QA ne doivent jamais être rejoués dans une partie.


## Synchronisation horaire — 20 décembre 2026, 21h18 (Europe/Paris)

- Tête de référence avant ce relevé : `95de315d3f62892e10fe94af9cdbcfee7774aabd`, confirmée identique à `main`.
- Le tableau de bord horaire conserve l'intégralité de son historique et ajoute le relevé de 21h18 : cumul 71 %, delta +0 point.
- Les régressions V92/V93 et V124/V126/V127 associées au raccordement V120 sont terminées avec succès : runs 50673232361 et 50673232333.
- Précision de version : le contrat d'injection d'incidents/Safety Car actuellement présent est **V126** ; il ne s'agit pas de V128. Il impose toujours une source d'incidents et une politique fournies explicitement par l'appelant.
- Aucun critère de déclenchement, seuil, taux, durée ou règle de production Safety Car n'est activé. Les scénarios historiques et synthétiques restent limités à la QA.
- Aucun code ni règle sportive n'a été modifié dans ce relevé. La prochaine livraison de fond doit traiter une entrée chronométrage/week-end déjà spécifiée et testable, sans inventer les paramètres manquants.


## Synchronisation horaire — 20 décembre 2026, 21h35 (Europe/Paris)

- Tête de départ vérifiée : `6b332bf27be461a2ba47feb8c2a1ab6fe75287e8`. Trois commits de ce cycle ont ensuite été ajoutés sur `main`, sans divergence.
- V113 : retrait du panneau doublon « Potentiel statique moteur / châssis » et du chargeur API devenu inutilisé. Un seul panneau de potentiel V120 reste affiché dans l'écran Nouvelle partie.
- V111 : le test de route vérifie maintenant l'unicité de la section et de l'appel API, ainsi que l'absence des anciens identifiants DOM.
- Commits : `3a96a989011cefa19779dacf4476b72d41212499` (UI), `5a77fa38593d98f7343eafc4a71d75513acd2615` (test), `d54d96f5da14681cbaa7c3cb740658599801f0a7` (note V113).
- Les fichiers ont été relus après commit. Le workflow GitHub Actions n'a pas encore retourné de run associé au commit de test ; ne pas annoncer la CI comme verte tant que le résultat n'est pas disponible.
- Aucun calcul ni règle sportive n'a changé. Avancement global maintenu à 71 %, delta +0 point.
- Prochaine action : confirmer la régression V86 V111/V113, puis raccorder les entrées de création de saison aux plans GP V127 sans inventer les paramètres de course absents.


## Complément CI V113 — 20 décembre 2026, 21h37 (Europe/Paris)

- Le premier workflow après retrait du panneau doublon a échoué sur un test historique V111 qui attendait l'ancien titre « Potentiel statique moteur / châssis » et l'ancien champ `data.cell_count`. Run 50676795804 : 187 tests réussis, 1 échec.
- Le test a été aligné avec l'interface actuelle dans le commit `ac4bcceda669c9524773e7cebd2eecc0fe62b410` : panneau unique, API existante, rendu de la liste de résultats et absence des anciens identifiants DOM.
- Nouveau run 50676870483 (workflow V86 dependency regression, run 191) en cours au dernier contrôle. Ne pas qualifier la livraison de verte avant sa conclusion.
- Le tableau de bord a reçu un complément horodaté 21h37 et conserve l'historique précédent.
- Le cumul reste 71 %, delta +0 point ; aucune règle sportive n'a changé.


## Validation CI finale V113 — 20 décembre 2026, 21h39 (Europe/Paris)

- La correction du test historique V111 a été validée par GitHub Actions : [run 50676870483](https://github.com/arnorafter/jeu-f1/actions/runs/50676870483), workflow V86 dependency regression n°191, **188 tests réussis en 15,84 s**, commit testé `ac4bcceda669c9524773e7cebd2eecc0fe62b410`.
- Le premier run 50676795804 avait échoué sur une assertion obsolète du panneau V120 ; cette assertion a été alignée sur le nouveau panneau unique. Ne pas confondre cet échec initial avec le run final vert.
- Le code UI V113 retire le doublon et son ancien chargeur ; aucune règle sportive, donnée V120 ou valeur de calcul n'a été modifiée.
- Le tableau de bord a été complété avec le résultat CI à 21h39 ; l'historique reste append-only.
- Cumul global 71 %, delta +0 point. Prochaine étape de fond : raccorder les entrées Nouvelle partie aux plans GP V127 sans inventer les paramètres de course encore absents.



## Raccordement strict Nouvelle partie → V127 dynamique — 20 décembre 2026, 21h51 (Europe/Paris)

### Livraison V128
- Nouveau module `V128/f1_dynamic_season_bridge_v128.py` : prend les 18 plans explicites V117, les prépare pour V127, refuse tout `safety_car_plan` ou `safety_car_laps` préprogrammé, et exige deux factories explicites par GP : source d'incidents et politique Safety Car.
- `run_dynamic_season_v128` exécute ensuite le pipeline V127 uniquement avec ces dépendances fournies par l'appelant. Aucun callback par défaut, aucune probabilité, aucun seuil, aucune durée et aucune règle de panne ne sont créés.
- Nouvelle route `POST /api/new-game/validate-dynamic-season-inputs` : précontrôle les 18 plans sans démarrer la simulation ; retourne que la liaison des politiques de production reste nécessaire.
- L'audit V118 expose désormais explicitement `incident_policy` comme manquant. L'écran Nouvelle partie affiche cette information via son panneau de préparation existant. Il ne demande pas à l'utilisateur de saisir à la main des chronos, carburants ou distances sans source approuvée.
- V113, V111 et V118 documentent le nouveau chemin et ses limites.

### Validation
- Premier run V86 n°198 : 194 réussis, 1 échec lié à deux identités Python distinctes de la classe V127 chargée par chemins de modules différents. Le code et les tests V128 utilisent maintenant le module V127 canonique importé par le moteur.
- Run final V86 n°202 : [50678735979](https://github.com/arnorafter/jeu-f1/actions/runs/50678735979), conclusion **success**, **195 tests réussis en 16,21 s**, commit testé `6edceee1cd562193714d751b69aebcca73de81f2`.
- Render : déploiement `dep-dck416ui81ms73fs5mcg` du commit `6edceee` confirmé **live**.
- Le test V128 traverse 18 GP QA, 18 pilotes et 6 équipes avec une politique déterministe réservée aux tests. Il vérifie aussi qu'un événement Safety Car fixe est rejeté. Ce test n'active pas ces callbacks en production.

### État et suite
- Cumul global maintenu à **71 %**, delta **+0 point** : l'architecture et le précontrôle sont raccordés, mais les sources approuvées pour les chronos de base, les distances/tours, le carburant, les réglages et la politique d'incidents de production manquent encore.
- Ne pas activer le lancement saison via V119/V103 comme substitut au chemin dynamique V128/V127.
- Prochaine étape : poursuivre l'audit des sources approuvées permettant de générer automatiquement les entrées de course, sans demander de saisie technique manuelle et sans reprendre les valeurs synthétiques des fixtures. Les décisions sportives absentes restent à soumettre à validation explicite.


## Audit des sources de données — V129 (20 décembre 2026, 21h03, Europe/Paris)

### Livraison
- Nouveau module `V129/f1_source_evidence_audit_v129.py` : inventaire en lecture seule des sources approuvées et des références historiques, ventilé par catégorie et par GP.
- Nouvelle API `GET /api/new-game/source-audit` et panneau visible sur l'écran Nouvelle partie.
- Le référentiel V120 fournit bien **108 cellules moteur/châssis approuvées** (18 GP × 6 équipes).
- V115 fournit 18 profils géométriques simplifiés, mais aucune distance/nombre de tours de course approuvé.
- V123 expose des références descriptives OpenF1 2024 sur **16/18 GP**, avec Hockenheim et Nürburgring explicitement sans référence 2024. Les chronos, tours observés, relais, pneus, arrêts et météo restent des données de contexte historique, jamais des valeurs de simulation.
- Le code V129 distingue désormais les données disponibles, partielles, « référence uniquement » et manquantes. Il ne génère aucun chrono de base, distance, carburant, réglage, stratégie, météo, incident ou calendrier Safety Car.

### Résultats de l'audit
- Disponibles : roster/calendrier, potentiel statique moteur/châssis.
- Partiels : géométrie simplifiée, stratégie slick.
- Référence uniquement : chronos historiques, durées d'arrêt et météo OpenF1.
- Toujours manquants pour le lancement complet : chronos de base du jeu, conversion pilote/voiture en secondes, distances/tours de jeu, carburant, optima des huit réglages, politique de production incidents/Safety Car.
- Les tours observés en 2024 ne sont pas promus en distances de course du jeu ; les médianes de stand et météo ne sont pas utilisées comme défauts.
- Aucun paramètre, coefficient, pondération ou règle sportive figée n'a été modifié.

### Validation et déploiement
- GitHub Actions V86 run [50679407104](https://github.com/arnorafter/jeu-f1/actions/runs/50679407104) : **199 tests réussis en 18,55 s**, conclusion success, commit testé `4103e0f0904e35fcc8b08e7db6fa2c8a513dbba7`.
- Un premier run V86 (50679308698) avait 198/199 tests verts : seule une assertion du nouveau test V129 lisait l'année source au mauvais niveau de la réponse. Assertion corrigée dans le commit suivant ; le run final 199/199 est vert.
- Render : commit `4103e0f0904e35fcc8b08e7db6fa2c8a513dbba7` déployé **live** ; le build compile désormais aussi V128 et V129.
- L'API est déployée avec l'écran Nouvelle partie ; aucun lancement de saison n'a été déclenché.

### Avancement et prochaine étape
- Cumul global conservé à **71 %**, delta **+0 point** : l'audit des sources et sa visibilité dans l'interface sont livrés, mais les dépendances de génération de course ne sont pas encore validées.
- Prochaine étape de fond : examiner les sources de calibration de chronos pilote/voiture et les tables d'optima des huit réglages, puis définir les règles de distance/carburant manquantes uniquement à partir des décisions déjà validées ou d'une validation explicite. Aucun défaut ne doit être inventé.


## Architecture des chronos — V129 (20 décembre 2026)

Le fichier `SPECIFICATIONS/ARCHITECTURE_GENERATEUR_CHRONOS_V129.md` est désormais la référence de continuité pour le générateur de chronos. Chaîne obligatoire : (1) chrono de base calculé par portions du circuit ; (2) correction moteur/châssis V120, sans changement des coefficients figés 0,04 s/point moteur et 0,02 s/point châssis ; (3) correction séparée des huit réglages ; (4) correction séparée du pilote ; (5) chrono final. Les gains doivent diminuer le temps, les pertes l'augmenter. Pas de double comptage.

La cible est une cohérence avec les références 2024 sur les 16 circuits exploitables, à démontrer par comparaison et non à prétendre déjà acquise. Les deux autres circuits du calendrier ne doivent pas bloquer le développement et aucune donnée manquante ne doit être inventée. Les coefficients exploratoires historiques du modèle par portions doivent être retrouvés et vérifiés avant réutilisation ; ils ne remplacent jamais V120. Cette architecture doit être reprise dans toutes les discussions F1 sans redemander à l'utilisateur de la reformuler.


## Mise à jour V130/V131 — générateur de chronos

- V130 livré : chrono de base neutre pour 16 circuits, ancré au meilleur tour de qualification 2024 moins exactement 1,000 s.
- Les temps sont ventilés en quatre portions physiques exclusives (ligne droite, virages rapides, moyens, lents). Les vitesses de ventilation sont provisoires, issues du prototype GPS V0 Australie/Zandvoort et normalisées pour que les quatre portions totalisent exactement le chrono de base. Freinage et traction sont des expositions superposées, non des portions supplémentaires.
- La correction moteur/châssis V120 est appliquée séparément : chrono après voiture = base − gain V120. Coefficients figés inchangés : 0,04 s/point moteur et 0,02 s/point châssis.
- 16 ancres présentes ; Hockenheim et Nürburgring restent explicitement sans chrono de base, sans invention.
- V131 expose le résultat en lecture seule via `GET /api/new-game/base-chrono`, filtrable par GP et écurie. Aucun lancement de simulation.
- Les couches réglages et pilote restent à raccorder ; la ventilation des portions est provisoire et doit être améliorée/contrôlée avec les données GPS disponibles. Les coefficients exploratoires s/point V0/V1 ne sont pas réutilisés car redondants avec V120 et non validés.
- V130 tests : 5 tests dédiés intégrés à la régression, GitHub Actions [run 50682849144](https://github.com/arnorafter/jeu-f1/actions/runs/50682849144), succès.
- V131 API et tests en cours de validation CI sur le commit `babaaeea453458c467be74ae8c4923b22b212716`.
- Avancement global maintenu à 71 %, delta +0 : la chaîne réglages/pilote et la validation complète des chronos ne sont pas encore terminées.


## Synchronisation — 20 décembre 2026, 22h35 (Europe/Paris) — affichage des chronos V130 dans Nouvelle partie

La tête de `main` a été revérifiée après intégration des changements parallèles : `895bb1afcd39f82e2f57b8701aaca7ad351291e9` (dernier commit observé). Les commits V130/V131 et l'évolution UI sont conservés ; aucune branche ni version historique n'a été réécrite.

- `1075e2c16df7f0b54529d6f59a94c18d768d8808` : l'API V131 expose le tableau des 16 chronos pour une écurie choisie.
- `b75049d46fbe293e00a16995d47a4dd70869c1d4` : tests du filtrage équipe, 16 lignes et endpoint HTTP.
- `895bb1afcd39f82e2f57b8701aaca7ad351291e9` : l'écran Nouvelle partie affiche maintenant le chrono de base et le chrono après correction moteur/châssis V120 pour les 16 GP couverts, avec Hockenheim et Nürburgring conservés comme absences explicites.
- GitHub Actions V86 run [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127), déclenché sur le commit UI : **queued** au relevé ; aucune réussite n'est revendiquée avant la fin du workflow.
- Le modèle V130 garde la base « meilleur tour qualification 2024 − 1,000 s », la ventilation provisoire en quatre portions, et les coefficients V120 inchangés (0,04 s/point moteur ; 0,02 s/point châssis). Aucun effet pilote/réglages n'est prétendu dans l'affichage.

Le cumul global reste **71 %**, delta **+0 point** : l'interface expose désormais le premier étage de chronométrage mais la chaîne réglages/pilote, les paramètres de course manquants et les validations de production ne sont pas achevés. Les blocs ne sont pas chiffrés séparément faute de registre pondéré de tâches et critères d'acceptation exhaustifs ; aucun pourcentage de bloc n'est inventé.

Prochaine action : vérifier le run 50683152127, puis poursuivre le raccordement des couches réglages et pilote uniquement à partir des modèles/coefficient déjà validés et des données disponibles, sans créer de conversion en secondes non approuvée.


## Complément de synchronisation — 20 décembre 2026, 22h39 (Europe/Paris)

La relecture des commits récents a identifié deux livraisons supplémentaires, intégrées sur `main` après l'affichage V130 :
- [8e5ecd0](https://github.com/arnorafter/jeu-f1/commit/8e5ecd05fdf5aea7c48da021fb8112df9f706285) : l'audit V129 et l'état de préparation V118 signalent maintenant correctement les chronos de base comme **partiels** (16 circuits) et maintiennent le lancement de simulation verrouillé.
- [29b3b1c](https://github.com/arnorafter/jeu-f1/commit/29b3b1c1cf6a445297b348c0552a9bb6791567bf) : tests de la route Nouvelle partie, de l'audit des sources et de l'état de préparation partiel V130.

Trois exécutions V86 sont en cours sur les commits de l'affichage, de l'audit et des tests : [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127), [50683166356](https://github.com/arnorafter/jeu-f1/actions/runs/50683166356), [50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846). Au dernier contrôle, les trois jobs étaient encore en cours ; aucun résultat final n'est revendiqué.

Les commits de suivi de ce cycle sont [565c739](https://github.com/arnorafter/jeu-f1/commit/565c73984d9d42c5013c4a9d04a0e6534cc68a2e) (continuité) et [8c64d68](https://github.com/arnorafter/jeu-f1/commit/8c64d68e4f45fe471a9ea1f43f7ff15c441babfe) (tableau horaire). Le cumul reste à 71 %, delta +0 point, en attente de preuves CI et d'intégration des couches réglages/pilote.


## Validation CI V130/V131 — 20 décembre 2026, 22h42 (Europe/Paris)

Le cycle de régression a terminé :
- [Run 50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127) : **success**.
- [Run 50683166356](https://github.com/arnorafter/jeu-f1/actions/runs/50683166356) : **failure historique sur 1 assertion obsolète** du test V111, qui attendait encore `base_pace = missing` alors que le code V130 la classe correctement `partial`.
- [Run 50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846) : **success, 211 tests passés en 19,32 s**, incluant les nouveaux tests V111 de l'affichage, de l'audit partiel et du verrouillage de simulation.

Le run final valide le correctif de l'assertion obsolète. La tête `main` reste la série de commits de suivi et de livraison observée précédemment ; aucun coefficient ni aucune règle sportive n'a changé. Cumul maintenu à 71 %, delta +0 point.


## Validation finale V130/V131/V113 — 20 décembre 2026, 22h37 (Europe/Paris)

- Le run GitHub Actions [50683183846](https://github.com/arnorafter/jeu-f1/actions/runs/50683183846) est **success** : **211 tests passés** en 19,32 s, commit testé `29b3b1c1cf6a445297b348c0552a9bb6791567bf`.
- Le run UI [50683152127](https://github.com/arnorafter/jeu-f1/actions/runs/50683152127) est également **success**.
- Une assertion de l'ancien test V111 attendait encore `base_pace=missing`. Elle a été mise à jour pour refléter le statut réel `partial`; le run final de 211 tests confirme la correction.
- Render : déploiement `dep-dck4kgct0k6s73ebjh30` observé **live**, avec V130/V131 et l'écran Nouvelle partie enrichi.
- La page Nouvelle partie affiche les 16 lignes de chronos pour l'écurie choisie : chrono de base, gains moteur/châssis V120 et chrono après voiture, plus la répartition des quatre portions.
- Le readiness reste verrouillé : réglages, pilote et paramètres de course manquants ne sont pas simulés ni inventés.
- Cumul global conservé à **71 %**, delta **+0** ; le générateur et l'affichage constituent une étape technique, mais la chaîne complète jusqu'au chrono final n'est pas achevée.


## Correction de classification des circuits et du chronométrage — 20 décembre 2026, 22h45 (Europe/Paris)

La classification V129 précédente était erronée : elle ne consultait que les profils simplifiés V115 et présentait la géométrie comme partielle. Les sources du projet contiennent une géométrie détaillée des 18 circuits et 1 350 portions successives (catégorie, longueur, rayon estimé, points début/fin). Réserves qualité à conserver : Abu Dhabi +5,03 % sur la longueur de référence, Zandvoort +1,35 %, Imola en GeoJSON grossier de 84 points. La géométrie est disponible ; l'intégration complète au générateur de temps est en cours.

La méthode utilisateur est récupérée : meilleur tour de qualification 2024, voiture parfaite = ce chrono moins 1,000 s ; répartir le temps entre quatre portions physiques (lente, moyenne, rapide, ligne droite), puis sommer. Freinage et traction sont des expositions superposées, jamais des portions supplémentaires.

V130 est livré : 16 chronos de base ancrés sur les références de qualification 2024 ; Hockenheim et Nürburgring restent sans ancre de qualification 2024, sans temps historique inventé. La ventilation utilise des vitesses provisoires issues des deux profils GPS exploratoires Australie/Zandvoort. La correction moteur/châssis V120 est appliquée séparément et respecte les coefficients figés 0,04 s/point moteur et 0,02 s/point châssis. V131 expose l'API de consultation et l'écran Nouvelle partie affiche les chronos de base et après correction voiture pour l'écurie choisie. Les réglages et le pilote ne sont pas encore appliqués.

Le format autour de 70 tours, le carburant avec marge d'un ou deux tours, les huit réglages, la stratégie pneus, les pertes stands, la météo et les incidents ne sont pas des données « manquantes » : ce sont des chantiers en développement. Météo, incidents et Safety Cars doivent être dynamiques et aléatoires ; aucun événement historique ou tour prédéfini ne doit être rejoué.

V86 run 50683130557 : 210/210 tests réussis, 18,62 s, commit b75049d46fbe293e00a16995d47a4dd70869c1d4. Les runs déclenchés ensuite par les changements UI/readiness sont à revérifier sur leur dernier état.

**Avancement global maintenu à 71 %, delta +0** : le prototype chrono et son affichage sont livrés, mais la ventilation détaillée des portions, les couches réglages/pilote et les autres modules de course restent en développement. Aucun gain global n'est revendiqué avant validation fonctionnelle des étapes suivantes.


## Validation finale de la correction de l'audit — 20 décembre 2026, 21h40 (Europe/Paris)

Le nouvel audit distingue désormais correctement les ressources disponibles et les modules en développement : géométrie des 18 circuits et 1 350 portions disponible ; V130 avec 16 chronos de base ancrés et correction voiture V120 ; autres modules marqués en développement ; météo, incidents et Safety Cars marqués dynamiques/aléatoires. La simulation reste verrouillée tant que la chaîne complète n'est pas intégrée.

Le panneau Nouvelle partie affiche maintenant le volume de géométrie et les 16 chronos de base. Hockenheim et Nürburgring sont libellés comme circuits sans ancre de qualification 2024, et non comme circuits sans géométrie. Les couleurs UI distinguent l'état en développement.

GitHub Actions V86 [run 50683454172](https://github.com/arnorafter/jeu-f1/actions/runs/50683454172) : **214/214 tests réussis en 20,40 s**, commit testé ce212a8fd43a9353ed48a90359c274a8e5976b7c. Render : déploiement dep-dck4m0e7bikc73foa0c0 du même commit confirmé **live** ; build compile V130 et V131.

**Avancement global : 71 % · delta +0 point.** La correction de classification et de readiness est livrée et validée ; l'intégration des 1 350 portions détaillées au modèle de répartition et les couches réglages/pilote restent en développement.


## Intégration de la géométrie détaillée V132/V133 — 20 décembre 2026, 22h53 (Europe/Paris)

La source `Geometrie_portions_F1_v2_audit_et_segments.xlsx` est maintenant réellement importée dans le moteur, et non plus seulement recensée dans l'audit :

- **18 circuits et 1 350 portions successives** chargés depuis le classeur source, avec catégorie géométrique, longueur, rayon estimé et indices de points source.
- V132 calcule les temps bruts de chaque portion à partir de sa longueur et de la vitesse moyenne provisoire de sa catégorie issue du prototype GPS V0 Australie/Zandvoort. Les quatre catégories exclusives restent : lente, moyenne, rapide, ligne droite.
- Les temps sont normalisés pour totaliser exactement l'ancre de voiture parfaite : meilleur tour qualification 2024 − 1,000 s.
- Les rayons sont conservés mais aucune loi rayon→vitesse n'a été inventée. Freinage et traction restent des expositions superposées, pas des portions supplémentaires.
- La correction moteur/châssis V120 est appliquée séparément et n'a pas été modifiée : 0,04 s/point moteur et 0,02 s/point châssis.
- V133 expose `GET /api/new-game/base-chrono-detailed`. L'écran Nouvelle partie affiche, pour l'écurie choisie et les 16 GP avec ancre, le chrono de base, les gains moteur/châssis, le chrono après voiture, les distances, nombres et temps des quatre catégories.
- Les réserves géométriques sont visibles : Abu Dhabi +5,029 % vs GeoJSON, Zandvoort +1,350 %, Imola en géométrie grossière de 84 points. Hockenheim et Nürburgring ont une géométrie mais restent sans ancre qualification 2024.
- Les couches réglages et pilote ne sont toujours pas intégrées. Aucun chrono final complet ni lancement de saison n'est prétendu.

**Validation :** GitHub Actions [run 50684801729](https://github.com/arnorafter/jeu-f1/actions/runs/50684801729), **227 tests réussis en 21,01 s**, commit testé `10fd646816cca9e274e90a5dca8441ba3b80de57`. Render déploiement `dep-dck4s35t4t2c738tf160` confirmé **live** sur ce commit.

**Avancement global maintenu à 71 %, delta +0 point.** La géométrie détaillée et la première ventilation basée sur les distances sont désormais raccordées ; les vitesses de catégorie restent provisoires, et la chaîne réglages/pilote/stratégies doit encore être raccordée et validée.


## Audit de calibration télémétrique V134 — 20 décembre 2026, 22h56 (Europe/Paris)

Après le raccordement des 1 350 portions, la calibration des vitesses a été auditée avant toute modification du modèle.

- Le classeur `Calibration_empirique_F1_donnees_reelles_v2.xlsx` recense 16 circuits avec indicateurs télémétriques : 13 avec car_data brut, 3 avec mesures agrégées seulement (Bahreïn, Silverstone, Spa). Hockenheim et Nürburgring n'ont pas de télémétrie continue.
- Les corrélations géométrie/mesure sont trop faibles pour transformer directement la géométrie en freinage/traction : freinage distance r=0,111 (13 circuits), frein actif temps r=-0,028 (16), pleine charge distance r=-0,385 (13).
- Un ajustement exploratoire à quatre vitesses constantes sur les 16 ancres qualification, avec cible meilleur tour 2024 −1,000 s, produit RMSE 5,602 s, MAE 5,086 s et erreur maximale 11,019 s. Il est **rejeté**, non injecté dans le jeu.
- Les vitesses V132 restent donc provisoires et inchangées. Aucun coefficient moteur/châssis, aucune règle de course et aucun seuil de rayon n'ont été modifiés.
- V134 expose cet audit dans l'API `GET /api/new-game/calibration-evidence` et dans Nouvelle partie. Le readiness reste verrouillé et aucune simulation n'a été lancée.

**Validation :** GitHub Actions [run 50685150475](https://github.com/arnorafter/jeu-f1/actions/runs/50685150475), **232 tests réussis en 19,44 s**. Render déploiement `dep-dck4tdsamepc73815cb0` confirmé **live** sur le commit `c6e294871a5f24f56107869b91a03d1c1b6a8525`.

**Avancement global : 71 %, delta +0.** La prochaine étape est l'alignement des positions/vitesses GPS réelles avec les portions géométriques, puis la validation sur plusieurs circuits indépendants. Aucun coefficient ne sera remplacé sur la base d'un ajustement global qui échoue.


## V139 — association des horodatages GPS aux portions — 20 décembre 2026, 23h35 (Europe/Paris)

- V139 ajoute un utilitaire de recherche/calibration qui associe les horodatages aux projections V138 et calcule le temps écoulé par portion.
- Les intervalles restent conservés : affectation entière si les deux échantillons restent dans la même portion, partage moitié/moitié si une frontière est franchie. Le contrôle vérifie que la somme des temps attribués égale exactement le temps total observé (à la tolérance numérique près).
- Entrées acceptées : secondes Unix ou horodatages ISO-8601 avec fuseau explicite. Les séries de longueur incohérente, non monotones, non finies ou sans fuseau sont rejetées.
- 4 tests dédiés couvrent conservation du temps, partage à la frontière, ISO-8601 et rejets.
- Le workflow V86 inclut V139. Le run déclenché par le commit `390c96c60f477b500c3cb61dcf1990902db5055c` est en file d'attente au relevé ; aucun succès CI V139 n'est revendiqué avant son achèvement.
- V138 a été confirmé par GitHub Actions [run 50689027890](https://github.com/arnorafter/jeu-f1/actions/runs/50689027890), conclusion success, sur le commit `b686e1c5c64bbfbd1a43c101a1495419638a27ec`.
- Aucun chrono de production, coefficient, réglage, stratégie ou règle sportive n'est modifié. Les résultats restent hors production et ne suffisent pas à calibrer les vitesses de portions.

**Avancement global : 71 %, delta +0 point.** La mesure du temps par portion est désormais implémentée, mais la validation sur des tours GPS réels de plusieurs circuits et l'évaluation de la qualité des données restent à faire.


## V140/V141/V142 — inventaire télémétrique et contrôle géométrique multi-circuit — 21 décembre 2026, 07h36 (Europe/Paris)

- L'état de main a été resynchronisé : V140 inclut l'inventaire des tours de qualification secs 2024. Celui-ci documente 13 circuits, 78 tours sélectionnés (six pilotes distincts par circuit), 2 124 tours secs valides et 246 tours humides exclus. Les 78 tours retenus disposent chacun d'au moins 200 échantillons Location et 200 échantillons car_data.
- L'alias d'archive « austin » pointant en réalité sur Miami est explicitement exclu ; le COTA est rattaché à la vraie session Austin 2024. Les statuts géométriques restent différenciés : Abu Dhabi rejeté, Imola sans centerline TUMFTM, Zandvoort en avertissement ; les autres géométries restent candidates, non certifiées.
- V141 ajoute les 12 centerlines TUMFTM au dépôt (source commit e59595d1f3573b30d1ded6a08984935b957688e0, licence LGPL-3.0). Le total vérifié est 11 935 points sur les 12 tracés.
- V142 ajoute un audit structurel : cohérence point_count, unicité des circuits, coordonnées finies, fermeture du tracé, segments non nuls et métriques de longueur. Il ne valide ni alignement GPS ni vitesses de portions.
- V142 ajouté à la régression V86 et à la compilation Render. Commits : module d022b924, tests f64be480 puis correction du total attendu c9595a45 ; workflow e547ad75 ; Render config 3054d4ab.
- Régressions V86 sur les commits d'inventaire V140 : [50743735381](https://github.com/arnorafter/jeu-f1/actions/runs/50743735381) et [50743740706](https://github.com/arnorafter/jeu-f1/actions/runs/50743740706), toutes deux success.
- Régression incluant V142 : run [50744135388](https://github.com/arnorafter/jeu-f1/actions/runs/50744135388), en cours au relevé ; aucun succès V142 revendiqué. Render : déploiement V142 déclenché, statut à confirmer ; le dernier déploiement confirmé live est le commit 9cc6f9d5.
- L'automatisation horaire est active, prochaine occurrence annoncée à 08h00 Europe/Paris. Son dernier cycle enregistré reste celui de 23h35 la veille et est marqué failed ; ne pas compter les heures manquées comme du travail effectué.

**Avancement global maintenu à 71 %, delta +0 point.** Les outils d'inventaire et de contrôle géométrique sont une étape de qualité des données, pas une calibration multi-circuit ni une chaîne de jeu terminée. Aucun chrono, coefficient, réglage ou règle sportive n'a changé.

**Prochaine action :** terminer la régression V142, puis exploiter les tours GPS réellement disponibles sur les circuits disposant à la fois de données Location/car_data et d'une géométrie exploitable. Mesurer l'alignement et la couverture par portion avant toute comparaison de vitesses ; ne pas promouvoir les vitesses mesurées sans validation croisée.


## Correctif V142 — chemin de ressource et relance CI — 21 décembre 2026, 07h37 (Europe/Paris)

- Le premier workflow V86 intégrant V142, run 50744135388, a échoué sur 2 tests : le module cherchait le JSON des centerlines dans `V142/` alors que le fichier source immuable est conservé dans `V141/`. Les 266 autres tests ont réussi.
- Le chemin par défaut du module V142 a été corrigé pour résoudre explicitement `../V141/tumftm_track_centerlines_v141.json`. Le chemin personnalisé fourni à la fonction reste prioritaire.
- Deux commits correctifs successifs sont visibles sur `main` : `09cde231be7ec7465926304b56a115e91c9fb7a5` puis `8196c100ad786639207d23ac2b7b67c211a760dd`. Le second est la tête vérifiée au moment du relevé.
- Le workflow V86 relancé après le premier correctif est le run [50744266223](https://github.com/arnorafter/jeu-f1/actions/runs/50744266223), encore en cours au dernier contrôle. Ne pas annoncer V142 validé tant que le run final n'est pas vert sur le code corrigé.
- Aucun fichier de données, chrono, coefficient, réglage ou règle sportive n'a été modifié. Le dataset V141 reste inchangé.
- Render continue de compiler V142 via `render.yaml`; le déploiement du correctif et son état live restent à confirmer.

**Progression globale : 71 % · delta +0 point.** La correction de chemin répare l'exécution de l'audit, mais ne valide ni l'alignement GPS ni la calibration multi-circuit.

**Prochaine action :** confirmer le résultat CI sur la tête courante, puis lancer l'alignement des tours réels sur les géométries candidates, sans promouvoir de vitesse de portion avant validation croisée.


## Validation V142 et correction du sens de parcours GPS — 21 décembre 2026, 07h38 (Europe/Paris)

- Le run V86 [50744266223](https://github.com/arnorafter/jeu-f1/actions/runs/50744266223) est maintenant **success : 268 tests réussis en 22,78 s**. Il valide le correctif de résolution du dataset V141 depuis V142. Le run précédent 50744135388 reste un échec historique (266 réussis, 2 échecs de chemin), corrigé par les commits 09cde231 et 8196c100.
- La tête de code vérifiée avant le présent ajout documentaire est `a714cc53acd487605d7cf6614bc043b8c4fb1068`.
- V138 transmet désormais le sens d'alignement `forward/reverse` dans le résultat de projection GPS (commit `a79b75b3d74ea9ce086d489e2d3818c26f3385b6`).
- V140 répartit désormais les distances/temps le long du centerline dans le sens réel du parcours, y compris lorsque le tracé source est parcouru à l'envers (commit `a714cc53acd487605d7cf6614bc043b8c4fb1068`). Cette correction évite d'affecter les intervalles GPS aux portions dans le mauvais ordre.
- Les workflows V86 associés à ces deux commits restent à confirmer : run [50744370693](https://github.com/arnorafter/jeu-f1/actions/runs/50744370693) en cours sur V138 ; run [50744391752](https://github.com/arnorafter/jeu-f1/actions/runs/50744391752) en file d'attente sur V140.
- Render : le déploiement du correctif V142 (`8196c100`) est **live**. Le déploiement du dernier commit GPS `a714cc53` est en cours de build (`dep-dckci2ct0k6s73eg2eu0`).
- Aucun chrono de production, coefficient, réglage ou règle sportive n'a changé. L'audit V142 reste structurel ; les corrections V138/V140 restent des outils hors production.

**Progression globale : 71 % · delta +0 point.** La CI de l'audit V142 est maintenant verte ; le traitement du sens de parcours est une correction de calcul de recherche/calibration, pas une calibration multi-circuit validée.

**Prochaine action :** confirmer les deux nouveaux workflows V86 et le déploiement Render, puis lancer la comparaison des projections/temps par portion sur les tours réels candidats.


## Validation finale des corrections de sens GPS — 21 décembre 2026, 07h39 (Europe/Paris)

- Les deux régressions V86 couvrant les tests ajoutés pour le sens de parcours sont maintenant **success** :
  - V140 allocation inverse : run [50744424303](https://github.com/arnorafter/jeu-f1/actions/runs/50744424303), **269 tests réussis en 22,65 s**.
  - V138 direction projetée : run [50744431601](https://github.com/arnorafter/jeu-f1/actions/runs/50744431601), **269 tests réussis en 22,17 s**.
- Le run V86 initial sur la logique V140 (run 50744391752) est également success, **268 tests en 21,70 s**.
- Les commits de tests dédiés sont `f56e759bfcc48f962f28d97eea12c14a9ae9ea81` (allocation inverse) et `f224b2848cedbc93bccca1146c321e1e62ea3238` (sens projeté).
- Render confirme le déploiement **live** du code V140 au commit `a714cc53acd487605d7cf6614bc043b8c4fb1068`, déploiement `dep-dckci2ct0k6s73eg2eu0`. Les commits documentaires plus récents ont déclenché des déploiements suivants ; ils ne changent pas le code exécuté.
- Aucun chrono de production, coefficient, réglage ou règle sportive n'a changé. Les deux corrections restent dans la chaîne de recherche/calibration hors production.

**Progression globale : 71 % · delta +0 point.** La prise en charge du sens inverse est testée et déployée, mais aucun gain global n'est compté avant validation des mesures GPS sur plusieurs circuits réels.


## V143 — premier calcul réel des temps par portions — 21 décembre 2026, 07h45

- Échantillons réels extraits des archives de qualification 2024 pour **Australie, Austin/COTA et Monza** : six pilotes distincts par circuit, soit 18 tours secs.
- Chaque tour est représenté par 75 positions GPS interpolées dans l'intervalle officiel. Les coordonnées OpenF1 ont été converties des décimètres en mètres.
- La géométrie TUMFTM versionnée V141 est alignée sur le premier tour de chaque circuit ; la transformation est réutilisée sur les cinq autres tours.
- Les positions sont projetées sur les portions détaillées V132 ; V140 répartit le temps entre toutes les portions traversées au prorata de la distance parcourue. Les temps sont remis à l'échelle de la durée officielle de chaque tour et réconciliés.
- Le test vérifie les 18 tours, la conservation du temps et un résidu d'alignement inférieur à 20 m pour les trois circuits.
- La ventilation à 75 échantillons par tour reste une première mesure de recherche, pas encore une calibration suffisamment fine pour remplacer les vitesses V132. Les couches freinage/traction, réglages et pilote ne sont pas encore raccordées.

**Validation :** GitHub Actions [run 50745373370](https://github.com/arnorafter/jeu-f1/actions/runs/50745373370), **272 tests réussis en 22,95 s**. Render déploiement `dep-dckclk8m7kps73ajum60` confirmé **live** sur le commit `c26d447e78194a9cded2a4e95869d61c2357c210`.

**Avancement global maintenu à 71 %, delta +0.** Prochaine étape : densifier l'échantillonnage et étendre le traitement aux sept autres circuits éligibles, puis ajouter les expositions freinage/traction. Aucun coefficient de production n'est changé.


## V144 — Australie : densification GPS et premiers temps par portions — 21 décembre 2026

- Travail réalisé sur le premier circuit uniquement : Australie / Albert Park.
- Sources : archives réelles OpenF1 de qualification 2024 ; six tours secs de six pilotes distincts (numéros 1, 55, 11, 16, 4, 81).
- Les tours retenus comportent respectivement 302, 304, 303, 290, 303 et 307 enregistrements Location originaux. Pour le pilote, 150 positions originales régulièrement espacées ont été conservées par tour (aucune interpolation synthétique) ; les archives associées contiennent 284 à 295 mesures car_data par tour.
- Coordonnées OpenF1 converties des décimètres en mètres ; temps relatifs en millisecondes ; centerline TUMFTM V141 ; portions successives détaillées V132 ; projection V138 ; allocation distance/temps V140.
- Alignement du premier tour : sens forward, sans miroir, RMSE **10,955 m**, échelle 0,993991. La transformation est réutilisée sur les cinq autres tours.
- Projection moyenne par tour : 5,717 m ; 5,838 m ; 5,776 m ; 5,707 m ; 5,814 m ; 5,752 m. Erreur maximale observée par tour : de 21,879 m à 28,133 m.
- 88 portions reçoivent du temps par tour. Chaque ventilation est recalée sur la durée officielle, avec conservation du temps vérifiée.
- Temps moyen par catégorie sur les six tours : ligne droite 40,866127 s ; virages rapides 17,323882 s ; virages moyens 10,236072 s ; virages lents 7,834752 s. Somme 76,260834 s, égale à la durée officielle moyenne des six tours.
- Code : `V144/f1_australia_dense_gps_timing_pilot_v144.py`; tests : `V144/test_f1_australia_dense_gps_timing_pilot_v144.py`; données : `V144/australia_dense_samples.part1.txt` à `part4.txt`.
- Le workflow `.github/workflows/v86-dependency-regression.yml` inclut V144 dans les déclencheurs, le PYTHONPATH et la liste des tests.
- GitHub Actions [run 50750138693](https://github.com/arnorafter/jeu-f1/actions/runs/50750138693) : **275 tests réussis en 24,94 s**. La précédente exécution [run 50749040600](https://github.com/arnorafter/jeu-f1/actions/runs/50749040600) a détecté un transfert de données corrompu ; les quatre fragments ont ensuite été recréés et leurs empreintes Git contrôlées avant le run vert.
- PR [#4](https://github.com/arnorafter/jeu-f1/pull/4) fusionnée ; commit de fusion `c655d3927e73a4143e21721e9ab8a4266bbd4e78`.
- Aucune vitesse provisoire V132, coefficient moteur/châssis, poids 10/45/45, réglage, règle sportive ou donnée de simulation n'a été remplacé. Aucun chrono final de jeu n'est promu sur cette seule base.

### Suite immédiate
1. Ajouter une couche d'exposition freinage/accélérateur à partir des 284–295 échantillons car_data par tour.
2. Associer les mesures aux mêmes portions géométriques en respectant les horodatages et les limites entre portions.
3. Vérifier la cohérence des expositions sur les six tours ; documenter les limites d'alignement et les portions sous-échantillonnées.
4. Ne pas modifier les vitesses V132 ni les coefficients avant validation croisée sur plusieurs circuits indépendants.


## V145 — couche d'exposition freinage/accélérateur par portion — 21 décembre 2026, 08h27+ (Europe/Paris)

- Travail limité à l'Australie / Albert Park ; aucun passage au circuit suivant.
- Ajout de `V145/f1_brake_throttle_portion_analysis_v145.py` : rapprochement temporel des mesures GPS et car_data, projection sur la centerline existante, puis ventilation de chaque intervalle télémétrique sur les portions physiques V132 traversées, au prorata de la distance parcourue.
- La ventilation attribue chaque intervalle une seule fois ; un intervalle franchissant une frontière est partagé entre les portions concernées, sans créer de portion ni dupliquer le temps.
- Indicateurs exposés par portion : durée couverte, fraction freinée, accélérateur moyen, fraction à faible accélérateur et vitesse moyenne. Comparateur prévu pour les six pilotes : écart de temps à la référence la plus rapide et signature dominante freinage / remise des gaz / passage en courbe.
- Tests dédiés ajoutés dans `V145/test_f1_brake_throttle_portion_analysis_v145.py` : conservation du temps, absence de double comptage, rejet des horodatages non monotones et comparaison à six pilotes.
- V145 est ajouté au workflow V86 : PYTHONPATH, liste de tests et filtres de déclenchement push/pull_request. Commits de la livraison : `1b04cff5f6c4eafbec1ca23de21cfc096e412a75` (module), `57b5ca9ac5185ccea8b0f1085ba00683628f8ee3` (tests), `91a153678aade04c360ff1c62ab77b2b4ec40eeb` (fixture), `36ed5114b68b5a4a01f805a07c1308f942e6b2c1` et `9ba12ce7216ae178a7f7c43c799dfbf52ba35a1a` (workflow).
- **Réserve importante :** V144 calcule les temps GPS et conserve le nombre de mesures car_data par tour, mais son rapport ne décode pas encore les séries brutes frein/accélérateur. Le module V145 est donc la couche de raccordement/test, pas encore le résultat empirique des six pilotes. La récupération et l'association des valeurs car_data brutes à une base de temps commune restent à effectuer avant de publier des portions gagnantes/perdantes.
- La recherche de runs CI pour les commits V145 ne retourne pas encore de preuve de workflow ; ne pas annoncer les tests verts. Aucun déploiement Render n'est requis pour cet utilitaire hors production.
- Aucun coefficient, chrono de production, vitesse provisoire V132, pondération 10/45/45, réglage ou règle sportive n'a changé. Aucune progression globale n'est comptabilisée.

### Suite immédiate
1. Récupérer/décoder les séries car_data brutes des six tours australiens déjà sélectionnés et normaliser leurs horodatages avec les positions GPS.
2. Alimenter V145 avec les six séries réelles ; vérifier la couverture temporelle et la conservation des intervalles.
3. Produire le tableau unique des 88 portions, avec temps par portion et indicateurs freinage/traction/vitesse pour les six pilotes.
4. Ne qualifier les causes que comme signatures relatives aux six tours, sans prétendre à une causalité physique certaine ; garder les résultats hors production jusqu'à validation.


## RECTIFICATION — V145 car_data réelles décodées et validées — 21 décembre 2026

La note précédente indiquant que les séries car_data brutes restaient à récupérer est dépassée. L'archive originale `TELEMETRIE_F1_RESULTATS_2.zip` a été retrouvée dans la bibliothèque et extraite ; les mesures réelles ont été intégrées aux six tours V144.

- Source : `TELEMETRIE_F1_RESULTATS/qualifications_2024/australia/car_data.csv.gz`.
- Six tours strictement appariés par numéro de pilote et numéro de tour : (1,20), (55,17), (11,21), (16,14), (4,18), (81,17).
- Échantillons originaux par tour : 284, 289, 287, 287, 295, 293.
- Champs conservés : date relative, vitesse, frein, accélérateur, rapport engagé.
- Intégration trapézoïdale entre échantillons ; canaux bruts non interpolés.
- Intervalles supérieurs à 0,75 s exclus au lieu d'inventer une valeur. Couverture réellement intégrée : 98,162 %, 97,763 %, 98,592 %, 97,349 %, 98,224 %, 97,895 %.
- Moyenne des six tours : frein actif 8,920833 s/tour ; accélérateur >=95 53,896750 s/tour ; proxy traction (accélérateur >=95 et vitesse <200 km/h) 3,870250 s/tour.
- Les expositions sont superposées aux catégories physiques et ne s'ajoutent pas au temps au tour.
- V145 module `V145/f1_australia_brake_throttle_overlay_v145.py`, données `V145/australia_car_data.part1.txt` à `part4.txt`, tests `V145/test_f1_australia_brake_throttle_overlay_v145.py`.
- GitHub Actions [run 50752499231](https://github.com/arnorafter/jeu-f1/actions/runs/50752499231) : **281 tests réussis** ; PR [#5](https://github.com/arnorafter/jeu-f1/pull/5) fusionnée, commit `40e877b8e5558593167bb50813b35292fe99b976`.

## V146 — toutes les positions GPS originales — 21 décembre 2026

- Source : `TELEMETRIE_F1_RESULTATS/qualifications_2024/australia/location.csv.gz`.
- Les 1 809 positions GPS originales des six tours sont désormais utilisées : 302, 304, 303, 290, 303 et 307 points, contre 150 points retenus dans V144.
- Alignement recalculé sur 300 points ; RMSE 10,957709 m, sens forward, sans miroir. Projection moyenne par tour : 5,710 à 5,959 m ; maximum par tour : 24,375 à 30,311 m.
- Le RMSE est quasiment identique au pilote V144 (10,955266 m) : la densification ne résout pas l'erreur géométrique globale. Elle améliore toutefois la résolution temporelle pour associer les car_data aux portions.
- Expositions globales (inchangées, mêmes car_data) : 8,920833 s de frein actif/tour ; 53,896750 s à accélérateur >=95 ; 3,870250 s de proxy traction.
- Répartition du frein actif par catégorie : virages lents 36,78 % du temps de catégorie, moyens 14,73 %, rapides 5,79 %, lignes droites 9,27 %. Plein accélérateur >=95 : 9,16 %, 47,31 %, 79,88 %, 86,77 % respectivement.
- Les pourcentages utilisent seulement les intervalles car_data intégrés après exclusion des pertes de télémétrie. Le mapping actuel choisit la position GPS la plus proche dans le temps ; la prochaine amélioration doit interpoler la progression sur la centerline entre deux positions GPS et comparer l'effet sur les résultats.
- Code : `V146/f1_australia_full_location_overlay_v146.py`; données : `V146/australia_location.part1.txt` à `part6.txt`; tests : `V146/test_f1_australia_full_location_overlay_v146.py`.
- GitHub Actions [run 50753302367](https://github.com/arnorafter/jeu-f1/actions/runs/50753302367) : **284 tests réussis en 31,06 s** ; PR [#6](https://github.com/arnorafter/jeu-f1/pull/6) fusionnée, commit `04e9aec89f0b45c2a6f9167031a91456d4450d16`.

### Suite immédiate — toujours Australie
1. Améliorer le rattachement temporel car_data → portions par interpolation de la position le long de la centerline entre les échantillons GPS encadrants, sans interpolation des canaux car_data.
2. Comparer les résultats V145 (150 GPS) et V146 (GPS complet) à l'échelle de chaque portion pour repérer les zones sensibles à la résolution.
3. Vérifier la stabilité des expositions sur les six pilotes et identifier les portions sous-échantillonnées.
4. Garder les chronos et coefficients hors production tant que les résultats ne sont pas validés sur plusieurs circuits indépendants.

**Aucun changement** des vitesses provisoires V132, coefficients moteur/châssis, pondérations 10/45/45, réglages, règles de course ou simulation.


## V147 — allocation exacte des expositions aux portions physiques — 21 décembre 2026

**Rectification de la méthode :** l'implémentation V147 déjà présente sur `main` est plus complète que le premier prototype d'interpolation de centerline envisagé ensuite. La PR #7 qui proposait un module concurrent sous le même numéro a été fermée sans fusion ; aucune duplication V147 n'a été ajoutée. La méthode retenue est celle de `V147/f1_australia_exact_portion_telemetry_v147.py`.

- L'intégralité des positions Location OpenF1 originales des six tours est utilisée (302, 304, 303, 290, 303, 307 points).
- Les mesures car_data réelles sont converties en points XY via interpolation temporelle des coordonnées GPS transformées, puis projetées sur les segments de centerline.
- Chaque intervalle car_data valide est réparti entre les portions V132 traversées, au prorata de la distance parcourue. Les intervalles supérieurs à 0,75 s sont exclus ; aucun temps n'est inventé. Conservation vérifiée et absence de double comptage.
- Les 88 portions physiques du circuit sont conservées. Six pilotes sont comparés sur 80 portions communes.
- Couverture télémétrique : 98,162 % (pilote 1), 97,763 % (55), 98,592 % (11), 97,349 % (16), 98,224 % (4), 97,895 % (81).
- RMSE centerline : 10,957709 m ; erreurs moyennes de projection par tour 5,710 à 5,959 m.
- Expositions par catégorie, agrégées sur les six tours et rapportées au temps effectivement couvert :
  - Ligne droite : frein actif 9,50 %, accélérateur faible (<50 %) 7,71 %, accélérateur moyen 90,13 %, vitesse moyenne 264,19 km/h.
  - Virages rapides : frein actif 6,15 %, accélérateur faible 8,90 %, accélérateur moyen 88,72 %, vitesse moyenne 261,66 km/h.
  - Virages moyens : frein actif 12,27 %, accélérateur faible 20,70 %, accélérateur moyen 73,86 %, vitesse moyenne 214,31 km/h.
  - Virages lents : frein actif 37,72 %, accélérateur faible 72,89 %, accélérateur moyen 29,47 %, vitesse moyenne 166,88 km/h.
- Plus grands écarts de temps entre les six pilotes sur une portion commune : index 0 = 0,359 s ; 72 = 0,326 s ; 22 = 0,278 s ; 87 = 0,247 s ; 85 = 0,239 s. Le diagnostic associé est le plus souvent « passage en courbe », puis plus ponctuellement « freinage » ou « remise des gaz ». Ce sont des associations descriptives, pas des causalités.
- Test V147 activé dans le workflow V86 ; le rapport CI expose maintenant les douze plus grands écarts par portion.
- GitHub Actions [run 50754267693](https://github.com/arnorafter/jeu-f1/actions/runs/50754267693) : **288 tests réussis en 32,73 s**. PR [#8](https://github.com/arnorafter/jeu-f1/pull/8) fusionnée ; commit `7ff68d0207a7239a49960cfb591408a0e34ad267`.

### Suite immédiate — toujours Australie
Étendre l'analyse au-delà d'un seul tour par pilote : inventorier les tours secs 2024 disponibles pour chaque pilote, appliquer les mêmes filtres de qualité GPS/car_data, puis comparer la stabilité des temps et expositions par portion entre plusieurs tours d'un même pilote. Ne pas modifier les coefficients ou chronos de production avant cette validation.

**Aucun changement** des vitesses V132, coefficients moteur/châssis, pondérations 10/45/45, réglages, règles de course ou simulation.


## Sources brutes F1 retrouvées — 21 décembre 2026

Rectification du relevé précédent : les deux archives brutes sont bien présentes dans la bibliothèque de fichiers du projet et ont été matérialisées pour analyse. Elles ne sont donc pas absentes.

- `DONNEES_F1_COMPLETES_RESULTATS.zip` : 47 146 705 octets, SHA-256 `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10`, 1 665 entrées, 18 circuits, 78 séances inventoriées, 15 qualifications 2024 listées.
- `TELEMETRIE_F1_RESULTATS.zip` : 50 778 196 octets, SHA-256 `75838d7300ce70f2d9df8c7f91f81635db43925b489dc131535e4e2acfff94de`, 63 entrées, 12 qualifications 2024 avec drivers/laps/car_data/location exploitables.
- L'inventaire exact, les couvertures et la politique de dédoublonnage sont versionnés dans `data/source_archives/manifest.json` et `data/source_archives/README.md`.
- `.gitattributes` prépare Git LFS pour les ZIP sous `data/source_archives/`.

**Limite de transfert à ne pas masquer :** les deux ZIP binaires ne sont pas encore stockés dans GitHub. Le connecteur GitHub disponible dans cet environnement sait créer/remplacer des fichiers UTF-8 mais ne fournit pas de transfert binaire ni de push Git LFS. Le manifeste et les checksums sont versionnés; les originaux restent accessibles dans la bibliothèque et doivent être utilisés comme sources brutes pour les travaux tant que le transport LFS n'est pas disponible. Ne jamais prétendre que les ZIP eux-mêmes sont déjà dans le dépôt.

### Règle de travail désormais permanente
À chaque reprise F1, consulter ces deux archives depuis la bibliothèque lorsque les travaux utilisent les données 2024; ne pas se limiter aux six tours déjà extraits dans V144–V147. Priorité au ZIP dédié des 12 qualifications pour les flux GPS/car_data/laps; compléter avec le ZIP global pour les autres séances et événements valides. Fusionner sans doublon par circuit/session/pilote/horodatage, appliquer les filtres météo et qualité, conserver les absences/erreurs, et versionner dans GitHub les scripts, inventaires et résultats dérivés avec leur provenance. Les archives historiques restent des références de calibration, jamais des événements figés de partie.

**Prochaine étape technique :** poursuivre V148 sur l'inventaire multi-tours par pilote en lisant les deux ZIP originaux, puis élargir l'analyse aux autres circuits quand les contrôles d'alignement géométrique sont satisfaits. Ne pas changer les chronos ou coefficients de production avant validation multi-circuits.


## V153 — comparaison chronométrique contrôlée des 18 pilotes — 21 décembre 2026

- Le module `V153/f1_full_grid_driver_chrono_experiment_v153.py` étend le protocole V152 à toute la grille officielle de 18 pilotes.
- Les 18 pilotes reçoivent le même chrono de base voiture (74,9546706093293 s), 40 kg de carburant, pneus Medium au départ, arrêt au tour 5 vers Hard, équipe 70 et variation de rythme nulle. Simulation de 10 tours avec graine fixe.
- Le résultat conserve, par pilote, les dix chronos de tour, le temps cumulé, le classement et l'écart au pilote le plus rapide.
- Le protocole est strictement exploratoire : les interactions de course du moteur sont incluses ; il ne constitue pas encore une conversion isolée des notes pilote en secondes.
- Aucune règle sportive, aucun coefficient validé et aucune valeur de production ne sont modifiés.
- Tests ajoutés dans `V153/test_f1_full_grid_driver_chrono_experiment_v153.py`; V86 inclut V153 dans son PYTHONPATH et sa liste de tests.
- Commits : `99d533478aadccb082af64abb0363de2aa59132e`, `89ef65ff975bd6b8871f98bf37d536ae664c154e`, `c8cbd6af1ccf5558b1463c216885bf3d2cd1a66d`, `a3f2807e8e5a6d795b83fe8eddbc73414f819bb6`.
- GitHub Actions V86 run `50886384825` déclenché ; statut queued au dernier contrôle. Ne pas considérer V153 validé avant la conclusion verte et le contrôle du commit testé.
- Progression globale maintenue à 71 %, delta +0 point jusqu'à la preuve CI.

Prochaine étape : contrôler le run V86 50886384825, puis analyser les écarts cumulés par pilote et identifier les contributions du moteur sans inventer ni figer de coefficient.


## Synchronisation horaire — 21 décembre 2026, 21h01 (Europe/Paris)

### Vérification V153
- La CI annoncée en attente dans le relevé précédent est terminée : GitHub Actions [run 50886384825](https://github.com/arnorafter/jeu-f1/actions/runs/50886384825), workflow V86, conclusion `success`; le job complet de régression a réussi.
- V153 reste une expérience exploratoire de pleine grille, sans conversion validée note-pilote→secondes et sans modification de production.

### Livraison additive V154
- Nouveau module `V154/f1_driver_response_decomposition_v154.py` : rejoue exactement le scénario seedé V153 et expose les mesures observées par pilote : chronos des dix tours, modes de conduite, position moyenne avant tour, cumul des deltas physiques intégrés, variation d'usure et santé moteur finale.
- Nouveau test `V154/test_f1_driver_response_decomposition_v154.py` : quatre tests vérifient la couverture des 18 pilotes/180 tours, la cohérence des chronos, les modes et mesures physiques, le classement et le statut strictement diagnostique.
- Les interactions de trafic et de position restent couplées ; aucune causalité isolée ni aucun coefficient n'est déduit.
- Aucun paramètre de production, règle sportive, coefficient, pondération 10/45/45 ou réglage gelé n'a changé.
- Commits : `56bca71129ad2cf20daeb824aa23909fc564fefb` (module), `7a4c5b5f716879c80ac3989fdcdcb9e623e3448f` (tests), `a369a9f17c2838b657384e1939c987d5aafac832` (workflow).
- Le workflow V86 inclut V154 dans les chemins surveillés, PYTHONPATH et tests. La CI déclenchée par le commit workflow doit être vérifiée avant de considérer V154 comme validé.

### Suivi
- Tableau de bord canonique mis à jour dans `SUIVI/AVANCEMENT_HORAIRE.md`, historique conservé.
- Progression globale maintenue à 71 %, delta +0 point : V154 est un diagnostic de recherche, pas une livraison de fonctionnalité jouable.
- Prochaine action : vérifier la CI V154, exploiter ses résultats si verts, puis reprendre le raccordement des stratégies/week-ends et de l'interface de gestion jouable.


## Confirmation CI V154 — 21 décembre 2026, 21h02 (Europe/Paris)

- GitHub Actions [run 50886811682](https://github.com/arnorafter/jeu-f1/actions/runs/50886811682), workflow V86 : conclusion `success`.
- **313 tests réussis en 37,13 s** dans le job de régression complet ; les quatre tests V154 sont inclus.
- Commit d'intégration workflow testé : `a369a9f17c2838b657384e1939c987d5aafac832`.
- Les modules et tests V154 sont présents sur `main`, ainsi que leur intégration au workflow. Le tableau de bord a été complété avec la preuve CI.
- V154 reste un diagnostic exploratoire de la réponse observée des pilotes en pleine grille. Les interactions de trafic et de position sont encore couplées ; aucune conversion note→secondes n'est validée.
- Progression globale maintenue à 71 %, delta +0 point. Aucune règle sportive, aucun coefficient, aucune pondération 10/45/45, aucun réglage ou paramètre de production n'a été modifié.

**Prochaine action de fond :** reprendre les stratégies et le déroulement du week-end dans leur orchestration jouable, puis leur raccordement à l'interface de gestion. Les règles Safety Car et les entrées de production non définies restent fail-closed ; aucune politique par défaut ne doit être inventée.


## Synchronisation inter-discussions — 24 décembre 2026, 13h28 (Europe/Paris)

- Tableau de bord horaire actualisé dans `SUIVI/AVANCEMENT_HORAIRE.md`, relevé daté du 24/12/2026 13h28, commit `f049c4021022faf4b7f21582c4f707c2de6a3492`.
- La tête de main observée avant ce relevé était `40874512fc00c4c3ad04ec139da8f2f5fe1f7a03`. La comparaison depuis `b5e2d416e2288ce1e5f915f0697da837c6b84595` montrait 26 commits d'avance sur main et aucun commit en retard ; tous les changements récents sont conservés.
- Le tableau de bord historique n'avait pas été actualisé depuis V154 (21/12). Son 71 % est historique et ne doit pas être repris comme avancement courant : le référentiel central du 22/12 ne publie pas de pourcentage global faute de dénominateur commun vérifié.
- Le référentiel central `SUIVI/ETAT_CENTRAL_CHRONOMETRIE_18_PILOTES.md` décrit les travaux V183–V186 et leurs réserves. Les PR #40–#44 restent non fusionnées ; ne pas promouvoir leurs résultats exploratoires.
- Le workflow V186 spatial présent sur main déclenche sur la branche `v186-reconstructed-six-feature-engine` et checkout cette branche. Il ne valide pas, à lui seul, l'état de main.
- Aucun changement de règle sportive, coefficient, pondération ou paramètre de course n'a été effectué.
- Le tableau maître des tâches 54–67 n'a pas été retrouvé dans les documents synchronisés consultés pendant cette reprise. Ne pas inventer son contenu ni reclasser ces tâches. Avant la prochaine modification du moteur de course, retrouver le véritable tableau maître et les spécifications correspondantes sur main.
- Prochaine action : localiser le tableau maître 54–67 dans le dépôt, puis reprendre la première tâche de course ouverte à partir du code réellement présent. Le moteur graphique reste interdit jusqu'à validation complète du moteur de course.


## Livraison additive V187 — grille de départ (24 décembre 2026, 14h04 Europe/Paris)

- La tête de `main` a été contrôlée avant travail : `b36215295a10147e484a44ebec6d2564856e5447`. Les commits synchronisés à 12h30 UTC et les recherches V186 déjà présents ont été conservés.
- Le tableau maître a été retrouvé : `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx`, onglet « Suivi global ». La tâche 54 est « Départ de course et grille » ; la tâche 55 est le moteur tour par tour ; les mécaniques suivantes sont définies mais leur calcul/implémentation reste à réaliser. Le moteur graphique reste hors périmètre.
- V187 ajoute `build_starting_grid_v187`, qui transfère strictement l'ordre de qualification aux positions 1–18, contrôle l'identité complète du roster et refuse doublons, absences, extras, positions invalides et sources non qualificatives.
- Fichiers : `V187/f1_starting_grid_v187.py`, `V187/test_f1_starting_grid_v187.py`, `V187/README_V187.md`.
- Le workflow `.github/workflows/v86-dependency-regression.yml` inclut désormais V187 dans les filtres push/PR, PYTHONPATH et la commande pytest.
- Commits V187 : `7a9b377434ec8903278a5fe9feeff812a528119f`, `1b5ba5107058dabe35acccb74571295bf5983c85`, `6613659f868acba6f056fbcd908b5a6ad8ca5df2`, puis commits CI `bff9828be6a5bd75580cbe9ff50d5a2b7bfe69c2`, `943daa244317bf4ecf983f7fb74cd488be9eda9e`, `6646eb352609b2904408310a0b80c674b7da9456`.
- CI V86 run `51591357585` était `queued` au contrôle ; ne pas annoncer V187 validé avant conclusion verte.
- La livraison ne traite que la construction de grille. Le tour de formation, les feux, la réaction, l'envol et les incidents de départ ne sont pas détaillés dans le classeur consulté ; aucune règle, séquence, probabilité ou pénalité n'est inventée. Tâche 54 reste partiellement en cours.
- Aucun pourcentage global/par bloc n'est recalculé : absence de dénominateur pondéré vérifié. Delta global `+0 pt` tant qu'une tâche complète n'est pas clôturée. Le 71 % des relevés anciens reste historique.
- Prochaine action : contrôler le run V86 V187, puis reprendre la procédure d'envol si sa spécification est retrouvée ; poursuivre le moteur tour par tour V91/V101/V127 selon les dépendances. Aucun graphisme.


### Complément validation V187 — 24 décembre 2026, 14h09 Europe/Paris

- Run V86 initial `51591357585` : conclusion failure. Les logs et les étapes ne sont pas disponibles via l'API GitHub (réponse BlobNotFound ; liste des jobs sans steps), donc aucune cause n'est inventée.
- Relance de la tentative 2 demandée avec succès ; job `159457973868` en attente au dernier contrôle.
- Test ciblé local V187 : **8/8 tests réussis** (0,07 s). La CI globale reste nécessaire pour la validation de livraison.
- Tâche 54 reste partiellement en cours : grille construite, envol/formation/incidents non implémentés faute de détails dans la spécification disponible.


### État final CI V187 — 24 décembre 2026, 14h10 Europe/Paris

- La deuxième tentative du run V86 `51591357585` est aussi en échec. Aucun détail d'étape/log n'est fourni par l'API GitHub ; la cause reste inconnue et n'est pas imputée au code V187.
- Les 8 tests ciblés V187 passent localement. La régression globale reste non validée ; la tâche 54 demeure partiellement en cours, sans statut « Fait ».


## Synchronisation du moteur de course et du registre commun — 24 décembre 2026, 15h43 Europe/Paris

- La tête de main au début de cette exécution était `387429046a923a4c68cb3934d02b3829e7b9204b`. Les commits déjà intégrés par les autres conversations ont été conservés.
- Le classeur source `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx`, onglet « Suivi global », a été retrouvé dans la bibliothèque et relu. Il confirme les tâches 54 à 67 et distingue les mécaniques définies du travail logiciel restant.
- Nouveau registre GitHub : `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md`. Il détaille pour chaque tâche le statut du classeur, les preuves logicielles réellement trouvées sur main et la prochaine preuve de sortie. Il ne remplace pas le classeur source.
- README mis à jour avec un lien vers ce registre et conserve le lien au tableau de bord.
- Correction CI : `fb2b71816a0692f6fe1df07543453a245a8ef37b` ajoute `V187/**` au filtre push et retire son doublon du filtre pull_request. Le module et test V187 restent dans PYTHONPATH/pytest.
- Le registre confirme que V187 ne couvre que la construction de grille ; la tâche 54 reste partielle. V86/V91 constituent le socle de simulation ; V101 ajoute une source d'événements par tour ; V127 expose le contexte physique incident. L'intégration en direct reste incomplète. V98/V102 documentent une orchestration Safety Car post-simulation, pas encore une neutralisation physique pilotée en direct.
- V95 implémente la classification et les points d'un GP ; la validation bout en bout avec abandons et pénalités reste à effectuer. La cible de durée 70 tours / 10–15 minutes n'est pas prouvée par les tests courts. Le rapport final reste à livrer.
- Le run V86 `51591357585` a échoué sur deux tentatives ; logs indisponibles (BlobNotFound). Les 8 tests ciblés V187 sont consignés comme réussis. Après correction du filtre push, aucun nouveau run n'était encore visible au contrôle ; ne pas revendiquer de CI verte.
- Tableau de bord horaire mis à jour à 15h43, commit `5f1bab1dafd39d6d81190c5eebe922eb97f2b834`. Aucun pourcentage logiciel artificiel ; delta certifié +0 point, aucune tâche 54–67 déclarée terminée de bout en bout.
- Aucune règle sportive, aucun coefficient, aucune valeur gelée, aucune pondération et aucun module historique n'a été modifié. Aucun travail graphique commencé.
- Prochaine action : reprendre la tâche 55 sur le moteur V86/V91/V101/V127, implémenter la première intégration manquante sans modifier les règles, et établir une régression bout en bout. Ensuite poursuivre 54 et les systèmes 56–67 dans l'ordre des dépendances.



### Complément — automatisation horaire réactivée et CI, 24 décembre 2026 15h45 Europe/Paris

- L'automatisation « Suivi progression jeu F1 » a été réactivée avec sa cadence horaire Europe/Paris. Son prompt a été synchronisé pour lire aussi `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md` avant tout travail. Une exécution immédiate a été demandée.
- Le correctif CI `fb2b71816a0692f6fe1df07543453a245a8ef37b` a déclenché GitHub Actions run `51607116687`, qui a échoué. Job `159509908808` terminé en échec ; téléchargement des logs renvoie BlobNotFound. Ne pas supposer la cause ni annoncer une CI verte.
- Tableau de bord horaire mis à jour avec ce résultat et l'état de l'automatisation.
- Tête de main observée avant ce complément : `046708d6c87395efa1169a722387304d587e97d9`. Aucun changement de règle sportive, coefficient, valeur gelée ou moteur graphique.
- Prochaine action : récupérer un diagnostic CI accessible, puis poursuivre la tâche 55 avec une intégration réelle et des tests de bout en bout.



### Complément tâche 55 — test longue durée en validation, 24 décembre 2026 15h48 Europe/Paris

- Vérification de reprise : la tête de `main` était `2e5ca7c706ede6d6c22c1794579056a5b20c9126` ; les trois documents communs ont été relus avant action.
- Le code V101 accepte déjà une source d'événements par frontière de tour ; V127 lui raccorde explicitement le producteur d'incidents et la politique Safety Car en leur transmettant les 18 snapshots physiques précédents. Les deux dépendances restent externes et obligatoires : aucune règle de déclenchement n'est inventée.
- Pour fermer une lacune de preuve de la tâche 55, un test candidat de 70 tours × 18 voitures a été ajouté dans la branche `work/v127-70-lap-integration-qa`, commit `837c1bbb20fedb64e83a3f022d08e9b4b5f510f5`, PR brouillon #47.
- Le test vérifie la continuité des 70 appels, 18 snapshots par tour après le premier, 1 260 lignes physiques et décisions, ainsi que 18 arrêts planifiés. Fixture synthétique QA uniquement ; elle ne prouve pas la cible de durée réelle 10–15 minutes.
- La régression V86 du PR (#47) a échoué (run 51607907627) ; l'API GitHub ne fournit pas les étapes ni les logs du job. Un second run lié au même commit a également échoué sans diagnostic. La cause n'est pas attribuée au test sans preuve.
- PR laissée ouverte en brouillon, non fusionnée. Aucun changement sur `main` au code du moteur. Delta certifié +0 pt ; tâche 55 reste en cours.
- Aucun paramètre sportif, coefficient, règle, pondération ou module graphique modifié.

**Étape suivante :** obtenir un diagnostic CI accessible ou reproduire le workflow dans un environnement contrôlé, corriger la cause constatée, puis relancer le test long. Ne pas fusionner tant que la validation n'est pas verte.

 
### Reprise diagnostic V127 — 24 décembre 2026 15h53 Europe/Paris

- Relecture des trois documents de synchronisation avant action ; tête initiale `33b03c0edc6f4c3ae4e79d280a8946d4a02177f9`.
- Contrats relus : V127 fournit à V101 un contexte complet du tour précédent ; V101 transmet l'état Safety Car à la boucle physique. Le nouveau test 70 tours est conforme aux interfaces et garde les décisions externes explicites.
- Relance de la tentative échouée du workflow PR #47 : tentative 2 également en échec, sans étapes disponibles et sans logs (BlobNotFound). Cause non démontrée ; ne pas corriger le moteur sur une supposition.
- PR #47 toujours ouverte en brouillon, non fusionnée. Aucun changement de code moteur sur main ; delta certifié +0 pt.
- Automatisation horaire vérifiée active, prochain passage 16h00 Europe/Paris. Dernier résultat consulté non synchronisé à la tête actuelle ; ne pas le considérer comme preuve de travail sur ce checkpoint.
- Prochaine action : rétablir un chemin de diagnostic/exécution CI exploitable, puis valider le test long avant toute fusion.


### Diagnostic runner GitHub Actions — 24 décembre 2026 16h00 Europe/Paris

- Synchronisation de reprise : tête de `main` vérifiée à `e886a55d618badcdabfe1e78c90c4c1963402a20`. Les trois documents communs ont été relus avant cette action.
- PR #47 est toujours ouverte en brouillon, tête `837c1bbb20fedb64e83a3f022d08e9b4b5f510f5`, base déclarée `2e5ca7c706ede6d6c22c1794579056a5b20c9126` (donc en retard de commits documentaires sur main).
- Diagnostic nouveau des deux tentatives du run Actions `51607907627` : tentative 1, job `159512566058`, lancé 14:47:11Z et terminé 14:47:18Z ; tentative 2, job `159515426285`, lancé 14:52:18Z et terminé 14:52:26Z. Pour les deux, GitHub expose `steps: []`, `runner_id: 0`, `runner_name: ""`, aucun log exploitable. Le workflow `460309599` est actif.
- Cette preuve localise le blocage avant l'exécution des étapes sur un runner. Elle ne permet pas de conclure à une erreur du test Python, ni d'identifier la cause racine côté service GitHub (quota, capacité ou autre). Aucun changement du code moteur ne sera fait sur cette seule base.
- Le workflow YAML a été relu sur main : job `regression`, runner `ubuntu-latest`, checkout/setup Python, restauration de l'archive runtime, puis pytest. Aucun défaut syntaxique évident n'a été établi par cette lecture.
- PR #47 reste non fusionnée ; aucune validation logicielle créditée. Delta fonctionnel certifié : +0 pt. Aucun paramètre sportif, coefficient, pondération ou règle modifié.
- Tête de main contrôlée après les relevés précédents : `e886a55d618badcdabfe1e78c90c4c1963402a20`.

**Suite :** faire exécuter le workflow sur un runner disponible (ou obtenir le diagnostic de l'onglet Actions côté GitHub), puis corriger uniquement une cause observée. Le test 70 tours ne sera promu qu'après exécution réelle et verte.


### Renforcement du test long V127 et nouvelle preuve Actions — 24 décembre 2026 16h02 Europe/Paris

- Synchronisation de reprise effectuée : les trois documents ont été relus sur `main`, tête avant cette livraison `7b4390cff37f31027c46ff374dc6dfff5490a0fb`.
- PR #47 réalignée sur `main` (base SHA `7b4390cff37f31027c46ff374dc6dfff5490a0fb`) ; toujours brouillon et non fusionnée. Le contrôle GitHub indique `mergeable=true`.
- Test 70 tours renforcé dans `V127/test_f1_incident_physical_context_v127.py`, commit `c940b91695c965e7fc4ec0e3cd6355fe5bbe9c6d`. Ajout de vérifications à chaque tour : snapshots standings/physique complets et sans doublons, données du tour précédent uniquement, Safety Car inactive selon la politique injectée, 18 arrêts bien au tour 35 et passage à Soft, carburant physique non négatif, 18 voitures classées avec 70 tours et un arrêt chacune.
- Deux nouveaux runs ont bien été créés automatiquement sur le commit candidat : push `51610596801` et pull_request `51610604311`. Les deux terminent en échec après environ 5–6 secondes. L'API détaillée montre pour les deux `steps=[]`, `runner_id=0`, `runner_name=""`, `runner_group_id=0`, aucun runner attribué. Ce résultat répété sur push et PR confirme que les étapes pytest ne démarrent pas ; il ne valide ni n'invalide les assertions Python.
- Le workflow est déclenché, le commit est bien sur la tête de la PR, mais le runner GitHub ne prend pas le job. Cause racine côté service GitHub non exposée par les API disponibles. Ne pas modifier le moteur pour contourner ce problème, ne pas multiplier les retries identiques.
- Delta moteur certifié : +0 pt tant que le test n'a pas été exécuté. PR #47 reste non fusionnée. Aucun changement de règle, coefficient, pondération ou graphisme.
- Automatisation horaire `Suivi progression jeu F1` confirmée active ; son dernier résultat reste ancien et ne couvre pas ce commit.

**Suite immédiate :** conserver le test renforcé, obtenir un runner effectif (ou exécuter le même environnement de test localement avec l'archive runtime complète), puis traiter toute vraie erreur révélée. Ne fusionner qu'après validation verte.


### Contrôle complémentaire — 24 décembre 2026 16h04 Europe/Paris

- Tête de `main` après le relevé horaire : `589856917b6283b6e40dd4fa7a1ac1e0f6740d52`.
- Contrôle frais de PR #47 : tête candidate `c940b91695c965e7fc4ec0e3cd6355fe5bbe9c6d`, PR ouverte/brouillon/non fusionnée. La base SHA exposée par la PR (`7b4390cff37f31027c46ff374dc6dfff5490a0fb`) est derrière `main` ; aucun rebase ou changement de base n'a été effectué ici.
- Le run PR `51610604311` et le run push `51610596801` sont tous deux en échec avant étapes. Le job PR `159521629232` expose `runner_id=0`, `steps=null`, sans logs. Aucun échec Python n'est disponible à diagnostiquer.
- Le contrat V127/V101/V91 et le test long candidat ont été relus. Aucun défaut de code n'est démontré ; pas de modification moteur ni de retry identique supplémentaire.
- Progression fonctionnelle certifiée : +0 pt. Tâche 55 en cours ; PR non fusionnée. Prochaine étape : obtenir un runner effectif ou une reproduction complète avec l'archive runtime.


## Reprise des tests V127 — 24 décembre 2026, 16h15 (Europe/Paris)

- `main` vérifié : `36df78a4a8621cf5428f9eb15a404b3829fc0343`.
- PR #47 : ouverte en brouillon, branche `work/v127-70-lap-integration-qa`, tête `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4`, base `main`.
- Nouvelle tentative du job GitHub Actions `159525763033` acceptée par l'API ; run `51611838980` reparti en file d'attente puis terminé en échec. Le job recréé `159538562478` ne contient toujours aucune étape (`steps=null`, `logs_url=null`). Aucun runner n'a exécuté le workflow ; ce résultat ne constitue donc ni un échec pytest ni une validation du test.
- L'archive runtime historique est bien présente dans le dépôt et récupérable via l'API GitHub (186 092 octets décodés). Elle contient les modules V39–V57 ; le workflow les extrait avant les tests. La récupération de l'archive confirme la disponibilité de la dépendance, mais ne remplace pas son exécution.
- Aucun nouveau changement du moteur et aucun pourcentage gagné. Le test 70 tours × 18 voitures reste non exécuté ; PR #47 non fusionnée.
- Ne plus modifier les étiquettes de runner à l'aveugle. Prochaine voie : obtenir une exécution réelle sur un runner autorisé ou préparer une reproduction locale complète à partir des sources privées ; ne pas activer de service payant.


## Renforcement V127 — 24 décembre 2026

- Sur la branche de travail `work/v127-70-lap-integration-qa`, ajout d'un contrôle d'intégrité des instantanés de course : chaque voiture doit apparaître exactement une fois dans le classement et le registre physique du tour précédent ; les identifiants doivent correspondre ; les arrêts au stand doivent référencer des voitures connues et ne pas être dupliqués sur le même tour.
- Commit de code : `6c0f554b7848668ecd1e4dbda3620473da25d60d` (PR #47 mise à jour, toujours ouverte et en brouillon).
- Le test d'intégration 70 tours × 18 voitures exerce désormais ces contrôles sur toute la durée de course. L'exécution GitHub Actions associée reste sans étape (`steps=null`) : le test n'est pas encore déclaré réussi. Aucun changement de règle, coefficient ou pondération.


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


## Synchronisation horaire — 24 décembre 2026, 22h57 (Europe/Paris)

- Tête de départ de `main` vérifiée avant cette synchronisation : `982a0ba2eccc8fcc493f94e3d7280d1e1f14d29a`. Les derniers commits de `main` sont des mises à jour de suivi V127 ; aucune modification concurrente du moteur n'a été écrasée.
- PR #47 reste ouverte et en brouillon, branche `work/v127-70-lap-integration-qa`, tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. Elle contient le test d'intégration 70 tours × 18 voitures et les validations V127 ajoutées depuis le dernier relevé.
- Le workflow V86 est **actif**. Le commit `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4` avait déjà remplacé le runner générique par `ubuntu-24.04`. Malgré ce correctif, les deux derniers runs [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250) et [51633847516](https://github.com/arnorafter/jeu-f1/actions/runs/51633847516) échouent avant la première étape : `runner_id=0`, `runner_name=""`, `steps=[]`. Aucun test Python n'a démarré ; il n'existe donc ni succès ni échec fonctionnel du test 70 tours à déduire.
- Aucun merge de PR #47, aucun changement de règle sportive, coefficient, pondération ou moteur graphique. Tâche 55 reste **en cours / non validée** ; progression fonctionnelle certifiée : **+0 point**.
- Conclusion vérifiable : le blocage est l'absence d'attribution d'un runner GitHub Actions, même après épinglage sur `ubuntu-24.04`. L'API ne fournit ni étapes ni logs permettant d'établir la cause racine (quota, disponibilité ou configuration ne sont pas démontrés).
- Les trois documents de synchronisation sont actualisés dans ce cycle. Le tableau de bord conserve le cumul de référence à 71 %, sans delta revendiqué.
- Prochaine action : obtenir une exécution réelle sur runner attribué, puis traiter les éventuelles erreurs Python du test long et la régression V86 avant toute fusion. Ne pas modifier le moteur à l'aveugle et ne pas démarrer la tâche 54 tant que la tâche 55 est bloquante.


## Synchronisation horaire — 24 décembre 2026, 23h56 (Europe/Paris)

- Tête de `main` relue : `62d65321d5741810e4a7cde031cb0c74c07b213e`. Les commits récents de `main` sont des synchronisations documentaires ; aucun changement concurrent du moteur n'a été trouvé dans le diff de 27 commits entre la base actuelle de PR #47 et `main`.
- PR #47 reste ouverte, en brouillon, branche `work/v127-70-lap-integration-qa`, tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`.
- Nouveau contrôle du run [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250) : job terminé en échec avant toute étape, `runner_id=0`, `runner_name=""`, `steps=[]`. Aucun test Python n'a été lancé ; ce résultat ne démontre ni réussite ni échec fonctionnel du moteur.
- Le workflow est déjà épinglé sur `ubuntu-24.04`. Les données accessibles ne démontrent pas la cause racine de l'absence de runner. Ne pas modifier les labels à l'aveugle et ne pas activer de service payant.
- Aucun code moteur, aucune règle sportive, aucun coefficient et aucune pondération modifiés. Tâche 55 reste en cours ; progression certifiée 71 %, delta +0 point. Les tâches dépendantes ne sont pas promues.
- Prochaine action : obtenir une exécution réelle sur runner attribué ou reproduire le workflow complet localement avec l'archive runtime, puis traiter les erreurs effectivement observées. Ne pas fusionner PR #47 avant le test long et la régression V86 verts.


## Synchronisation inter-discussions — 25 décembre 2026, 07h53 (Europe/Paris)

- Tête de référence de `main` au début du contrôle : `2982adc4708e5b4182150ac7c88e021e8ec93171` (dernier commit observé dans l'historique récent). Les trois derniers commits de suivi sont `86e2f87`, `4a84bd7` et `2982adc`; ils mettent à jour le tableau horaire, le tableau maître et la continuité.
- Les trois documents canoniques ont été relus sur `main` avant toute écriture.
- Contrôle du workflow `.github/workflows/v86-dependency-regression.yml` présent sur `main` : la valeur réelle de `runs-on` est `ubuntu-latest`, et non `ubuntu-24.04`. La mention antérieure d'un épinglage `ubuntu-24.04` concerne la branche de travail/PR #47 et ne décrit pas le fichier actuellement présent sur `main`. Aucun changement de runner n'est effectué à l'aveugle.
- PR #47 est toujours ouverte et en brouillon. Le run connu `51633851250` est en échec ; son job ne fournit ni étapes ni logs (`steps=null`, `logs_url=null`). Le test 70 tours × 18 voitures n'a donc pas de preuve d'exécution dans ce contrôle. Le second run `51633847516` présente la même absence d'étapes et de logs.
- Tâche 55 reste en cours/non validée ; tâches 54 et 56–67 inchangées. Progression fonctionnelle certifiée : 71 %, delta +0 point. Aucune règle sportive, aucun coefficient, aucune pondération et aucun graphisme modifiés.
- Le blocage reste l'absence de preuve d'exécution CI, sans cause racine démontrée par les métadonnées disponibles. Ne pas fusionner la PR #47 ni promouvoir la tâche 55 sans test long exécuté et régression V86 verte.
- Prochaine action : rétablir une exécution réelle du workflow V86 sur la PR #47 (en commençant par comparer sa configuration effective au workflow de `main`), puis corriger uniquement les erreurs reproduites.


## Synchronisation inter-discussions — 25 décembre 2026, 08h00 (Europe/Paris)

- Tête de main vérifiée au début du cycle : da4e9e6fb30275b168e6363e4701b5f2ffd0fc59. Les trois commits immédiatement précédents publient les mises à jour des documents canoniques ; aucune modification moteur n'est identifiée dans ces commits.
- PR #47 relue : ouverte, en brouillon, tête 78d43ce45cadb4550b95054754eea08514c2a5fd, base enregistrée 7b4390cff37f31027c46ff374dc6dfff5490a0fb, état mergeable annoncé par GitHub. Le diff PR reste limité au workflow V86, au module V127 et à son test.
- Comparaison fraîche : depuis la base de PR, main a avancé de 33 commits portant uniquement sur les trois documents de suivi. La branche PR et main sont divergentes ; la PR est en retard de 39 commits par rapport à la tête actuelle de main. Les modifications documentaires de main ne chevauchent pas les trois fichiers techniques de la PR. Aucun rebase/merge n'est effectué dans ce relevé afin de ne pas réécrire la branche de travail sans nécessité.
- Nouveau run PR 51743104853, commit testé 78d43ce45cadb4550b95054754eea08514c2a5fd, job 159958430193 : échec après environ 2 secondes, runner_id=0, runner_name vide, steps=[], labels ubuntu-24.04. Les logs restent indisponibles (réponse BlobNotFound). Aucun test pytest n'a démarré.
- Distinction confirmée : le workflow de main utilise ubuntu-latest ; le workflow modifié dans la PR utilise ubuntu-24.04. Le nouvel échec pré-runner sur la PR persiste malgré ce changement de label ; aucune cause racine supplémentaire n'est démontrée.
- Tâche 55 reste en cours/non validée ; tâches 54 et 56–67 inchangées. Progression fonctionnelle certifiée : 71 %, delta +0 point. Aucune règle sportive, aucun coefficient, aucune pondération ni aucun visuel modifiés.
- Prochaine action : obtenir un runner réellement attribué ou une reproduction locale complète avec l'archive runtime, puis exécuter le test 70 tours × 18 voitures et la régression V86. Avant fusion, réaligner la branche PR avec la tête courante de main sans écraser ses trois fichiers techniques.

 
## Reprise et nouvelle tentative CI — 25 décembre 2026, 08h18 (Europe/Paris)

- Tête de `main` au début du cycle : `e14b844ac8ffafb85ef79a3d75bcea77a50b8c78`. Les trois commits immédiatement précédents (`3840b2d`, `2722ec1`, `e14b844`) sont les synchronisations documentaires de 08h00 ; aucun code moteur n'y est modifié.
- Branche PR #47 : `work/v127-70-lap-integration-qa`, tête vérifiée dans le relevé précédent `78d43ce45cadb4550b95054754eea08514c2a5fd`. Diff confirmé limité à `.github/workflows/v86-dependency-regression.yml`, `V127/f1_incident_physical_context_v127.py` et son test.
- Le test V127 contient bien le scénario synthétique 70 tours × 18 voitures : 70 contextes, 1 260 lignes physiques et décisions, 18 arrêts planifiés au tour 35, cohérence des snapshots et propagation Safety Car. Ce scénario est présent dans le code ; il n'est pas déclaré exécuté.
- Nouvelle action : relance des jobs échoués du run `51743104853`, acceptée par GitHub. Le nouvel essai a échoué de nouveau avant démarrage : job `159968529378`, `steps=[]`, aucun runner attribué et aucun log téléchargeable (BlobNotFound). Aucun test Python n'a démarré.
- Configuration runner confirmée par lecture des deux fichiers : PR #47 = `ubuntu-24.04`, `main` = `ubuntu-latest`. La relance ne résout pas le défaut d'attribution ; aucune cause racine n'est démontrée. Un clone local a également échoué avant récupération des sources, faute de résolution DNS vers github.com dans l'environnement de travail.
- Aucun changement de code, aucune règle sportive ou valeur validée modifiée. Tâche 55 reste en cours/non validée ; tâches 54 et 56–67 inchangées ; progression fonctionnelle certifiée 71 %, delta +0.
- Prochaine action : rétablir une exécution avec runner attribué ou une reproduction dans un environnement disposant du dépôt et de l'archive runtime. Ne pas modifier le moteur à l'aveugle, ne pas fusionner PR #47, ne pas activer de service payant.


## Reprise et contrôle statique V127 — 25 décembre 2026, 08h28 (Europe/Paris)

- Tête réelle de `main` au début du cycle : `05deb02fbae5e96ac57457ddf075d25663c03303`. Les trois documents canoniques ont été relus avant écriture.
- PR #47 relue : toujours ouverte/en brouillon, non fusionnée, tête `78d43ce45cadb4550b95054754eea08514c2a5fd`. Comparaison avec main : branche divergente, 14 commits propres et 45 commits de retard. Les 45 commits depuis l'ancêtre commun ne touchent qu'aux trois fichiers de suivi ; le diff de la PR reste limité au workflow V86 et aux deux fichiers V127.
- Contrôle du run `51743104853` : job `159968529378`, terminé en échec, `steps=null`, `logs_url=null`. Aucun runner attribué et aucun test pytest lancé. Pas de nouvelle relance identique : le dernier retry a déjà échoué avant exécution.
- Relecture statique du diff V127 : contrôles d'identifiants de voitures, snapshots complets et identités concordantes, références d'incidents/décisions, puis contrôle de propagation Safety Car vers chaque ligne physique. Le test long décrit bien 70 tours × 18 voitures et les 18 arrêts au tour 35. Aucun défaut déterministe supplémentaire n'est démontré par cette lecture ; cela ne vaut ni exécution ni validation.
- Le workflow V86 sur main utilise `ubuntu-latest`, tandis que celui de la PR utilise `ubuntu-24.04`. Le job échoue avant attribution d'un runner ; aucune cause racine n'est démontrée. Le clone local demeure indisponible dans l'environnement de travail (DNS GitHub), et aucun test local n'a été exécuté.
- Tâche 55 reste en cours/non validée ; tâches 54 et 56–67 inchangées. Progression fonctionnelle certifiée : 71 %, delta +0 point. Aucun code moteur, règle sportive, coefficient, pondération ou visuel modifié. PR non fusionnée.
- Prochaine action : rétablir un environnement d'exécution non payant avec runner réellement attribué ou dépôt/runtime disponibles localement ; exécuter le test long puis la régression V86. Ensuite seulement, réaligner la branche PR et statuer sur la fusion.


## Correction du workflow V86 et nouvelle preuve CI — 25 décembre 2026, 08h31 (Europe/Paris)

- La PR #47 utilisait `ubuntu-24.04`, contrairement au workflow V86 de `main` qui utilise `ubuntu-latest`. Le workflow de la branche PR a été réaligné sur le runner de référence, sans toucher au moteur ni aux règles : commit `593879079e35e0ab96623448a052ec929de989f5`.
- Cette modification a déclenché deux exécutions (événements push et pull_request) : runs `51747870651` et `51747875880`. Les deux ont échoué en quelques secondes avant la première étape. Le job `159973692783` / `159973708472` expose `steps=null`, `logs_url=null`, sans runner enregistré ; la récupération des logs renvoie BlobNotFound. Le réalignement du label n'a donc pas résolu le blocage.
- Le workflow est actif sur GitHub. Les paramètres de permission Actions du dépôt ne sont pas lisibles avec les accès disponibles ; ne pas prétendre avoir identifié la cause racine. Aucune nouvelle relance identique.
- Le dernier commit de `main` avant ce relevé reste `9b2b5df78cd06966b00294958c8eec504b3f3ff3`. La branche PR a avancé à `593879079e35e0ab96623448a052ec929de989f5` ; PR #47 toujours ouverte en brouillon.
- Le test 70 tours × 18 voitures n'a toujours pas été exécuté. Tâche 55 en cours/non validée ; progression fonctionnelle 71 %, delta +0. Aucun changement de code moteur, de règle sportive, coefficient, pondération ou visuel. Aucun service payant activé.
- Suite : obtenir un runner effectif ou un environnement local avec dépôt et runtime. Une action sur les paramètres Actions/quotas du dépôt nécessiterait l'accès administrateur GitHub du propriétaire ; ne pas contourner ni modifier les permissions sans autorisation.


## Synchronisation horaire — 25 décembre 2026, 09h04 (Europe/Paris)

- Tête de départ de `main` vérifiée : `5808229b3c8faf04d135d0e8a4ecbc06cef513f2` (commit documentaire de 08h31).
- PR #47 relue : ouverte, en brouillon, tête `593879079e35e0ab96623448a052ec929de989f5`. Son diff courant porte sur `V127/f1_incident_physical_context_v127.py` (+51/-1) et `V127/test_f1_incident_physical_context_v127.py` (+154/0). Ces changements ne sont pas présents sur `main` et ne sont pas fusionnés.
- Contrôle frais des deux runs déclenchés sur la tête PR : push `51747870651`, pull_request `51747875880`. Les jobs `159973692783` et `159973708472` sont en échec avant attribution du runner : `runner_id=0`, `steps=[]`. Aucun test Python n'a démarré.
- Le workflow V86 sur `main` expose `workflow_dispatch`, utilise `ubuntu-latest` et contient déjà le test V127 courant. La connexion GitHub disponible ne fournit pas d'action de dispatch manuel ; aucune exécution n'a donc été simulée ou revendiquée.
- Tâche 55 : toujours en cours/non validée. Tâches 54 et 56–67 inchangées. Progression globale certifiée : 71 %, delta +0 point.
- Aucun code moteur, règle sportive, coefficient, pondération ou visuel modifié. Aucun service payant ni canal e-mail utilisé.
- Prochaine action : obtenir une attribution effective de runner pour exécuter le test d'acceptation 70 tours × 18 voitures puis la régression V86 ; corriger uniquement les échecs effectivement reproduits.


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


## Audit de reprise — tâche 56 dépassements et défense — 26 décembre 2026

- Tête de `main` contrôlée avant cet audit : `88625a0a6302bfcc814a9776389880a539468415`. Aucun changement de code ni PR concurrente de la tâche 56 n'a été ajouté pendant cette vérification.
- Classeur de référence `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx` : choix attaquant « patienter/préparer », « attaquer », « tout donner » et défense « intelligente », « ferme », « maximale » confirmés. La ligne de livraison V55 précise que le gain relatif doit provenir d'une source externe et qu'aucune permutation artificielle n'est autorisée sans ce gain.
- V155 confirme géométriquement un duel par l'ordre de franchissement à l'entrée et à la sortie ; les notes attaque/défense restent contextuelles et ne forcent pas le résultat.
- V163 relie V161→V160→V92→V155, mais sa validation est synthétique. V164 consomme un flux runtime V158 déjà produit ; il ne crée pas les mouvements.
- Le catalogue `V92/V92_pass_windows_18.csv` contient 18 fenêtres, toutes marquées `MODEL_ESTIMATE_NOT_EMPIRICAL`. Elles ne peuvent pas être présentées comme des zones de dépassement empiriquement validées.
- Le README V164 confirme que V86 ne publie pas les états intra-tour nécessaires (distance horodatée, vitesse, accélérateur, frein, erreur latérale). V170 indique que les extraits GPS/car_data haute fréquence disponibles ne couvrent que six tours de qualification en Australie ; ils ne constituent pas une base de validation de dépassements en course sur les 18 circuits.
- Conclusion : la tâche 56 n'est pas terminée. Aucun coefficient tactique, gain de temps, fenêtre réelle ni changement de position n'est inventé. Progression globale inchangée à 76 %, delta +0 point.
- Prochaine action technique : faire produire au moteur de course des snapshots intra-tour causalement liés à son runtime, puis valider les fenêtres et raccorder la résolution V155/V164 au classement sans contourner la règle V55 sur les gains relatifs.



## Livraison V188 — verrou des fenêtres de dépassement — 26 décembre 2026

- PR #48 : https://github.com/arnorafter/jeu-f1/pull/48 — fusionnée par squash sur `main`.
- Commit de fusion : `7e5cceaf9f9c01166c4f13ffe08e690cca186a69`.
- Le consommateur V164 refuse désormais par défaut toute fenêtre dont `calibration_status` n'est pas exactement `EMPIRICALLY_VALIDATED`. Les 18 fenêtres actuelles V92, marquées `MODEL_ESTIMATE_NOT_EMPIRICAL`, sont ainsi bloquées en classification de course.
- Un paramètre explicite `allow_unvalidated_windows=True` demeure réservé aux tests et recherches. Il n'est jamais activé par défaut dans le runtime.
- Tests V164 : **8 passed** sur la tête finale de PR, run push `51920046183` et run pull_request `51920041711`, tous deux verts. Le run push intermédiaire `51920038774` était également vert après la correction des appels de tests. Les runs intermédiaires précédents ont échoué pendant l'itération et ont été corrigés avant la tête finale.
- Aucun gain relatif, seuil, note pilote, géométrie ou règle sportive n'a été modifié. Aucun dépassement réel n'est revendiqué.
- CI après fusion sur `main` : run `51920126270`, statut à contrôler ; la fusion est effective, mais ne pas déclarer la CI post-fusion verte avant sa fin.
- La tâche 56 reste partielle : le producteur natif de snapshots intra-tour dans V86/V101 et la validation empirique des fenêtres restent à réaliser. Avancement global maintenu à **76 %**, delta **+0 point**.


## Vérification de reprise et CI V188 — 26 décembre 2026, 09h15 Europe/Paris

- Tête de `main` vérifiée avant ce relevé : `902eb858a8adeb5027ef5105464d9007183d8838` (commit documentaire après V188). Les cinq commits récents incluent V188 puis ses trois mises à jour de suivi ; aucune branche concurrente n'a été utilisée pour cette vérification.
- CI post-fusion V188 confirmée : [run 51920126270](https://github.com/arnorafter/jeu-f1/actions/runs/51920126270), workflow V164 runtime-to-duel pipeline, conclusion `success`, commit testé `7e5cceaf9f9c01166c4f13ffe08e690cca186a69`. Les deux runs PR finaux `51920046183` et `51920041711` sont également verts.
- Audit du raccordement : V86 et V101 calculent encore la physique par tour via `simulate_integrated_lap`, sans intégration native de mouvement intra-tour. V164 consomme le flux V157 enregistré par V158, mais ne le produit pas depuis la boucle physique V86/V101.
- Le verrou V188 reste actif. Le catalogue V92 demeure non empirique ; aucune source de télémétrie de course synchronisée couvrant les 18 GP n'est actuellement démontrée dans le dépôt. Les scénarios V164 synthétiques prouvent le contrat logiciel, pas une calibration de course.
- Décision : tâche 56 reste partielle, avancement global 76 %, delta +0. La clôture est refusée tant que le producteur natif et la validation empirique des fenêtres ne sont pas prouvés. Aucun coefficient, seuil tactique, gain chronométrique ou règle sportive n'est inventé.


## Reprise tâche 56 — V189 intégré et V190 lancé — 26 décembre 2026, 09h30 Europe/Paris

- Vérification initiale : `main` était à `b05cd76b3c5bc18b85bd86ca167e3ad1ff2f526b`; aucun autre changement concurrent sur la tâche 56 n'a été détecté.
- V189 : inventaire historique OpenF1 des candidats de dépassement, avec contexte pit et Race Control. PR #49 fusionnée par squash sur `main`, commit `c90121d442306bcc9790ebee2d33df237b80c2eb`. Diff vérifié : quatre fichiers dédiés, collecteur, tests, README et workflow.
- Preuve V189 : workflow [51921398734](https://github.com/arnorafter/jeu-f1/actions/runs/51921398734) terminé `success`; 5 tests passés ; collecte 2024 de 16 sessions correspondant aux 18 cibles du jeu. Hockenheim et Nürburgring absents des sessions source 2024 et signalés sans substitution. Artefact généré : [v189-race-overtake-evidence-2024](https://github.com/arnorafter/jeu-f1/actions/runs/51921398734/artifacts/17902250385).
- V190 : nouveau prélèvement borné des trois premiers candidats chronologiques par circuit, avec requêtes synchronisées `position`, `location` et `car_data` pour les deux pilotes, plus contexte pit/Race Control. Fenêtre ±3 s = intervalle d'extraction seulement, pas un seuil sportif. Les coordonnées OpenF1 location ne contiennent pas le placement latéral ; aucune classification automatique n'est autorisée.
- PR #50 ouverte en brouillon : https://github.com/arnorafter/jeu-f1/pull/50 ; branche `work/v190-overtake-telemetry-correlation`, tête `1d088f5e745d8da5836dc784d58471db59031b72`. Les 6 tests unitaires V190 sont verts ; workflow [51921943826](https://github.com/arnorafter/jeu-f1/actions/runs/51921943826) exécute actuellement la collecte réelle 2024. Résultat final et artefact non encore vérifiés à l'heure du présent relevé.
- Aucun coefficient, seuil tactique, gain chronométrique, fenêtre V92 ou règle sportive n'a été modifié. V188 continue de bloquer les fenêtres non validées.
- Travail réalisé : V189 intégré et testé sur main ; V190 implémenté et tests unitaires verts ; collecte télémétrique échantillonnée en cours.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle. Ne pas passer à la tâche 57.
- Étape suivante : vérifier la fin du workflow V190, examiner la couverture réelle des trois flux, puis décider si un échantillon élargi ou un mécanisme de revue géométrique est nécessaire. Aucune trajectoire ou position latérale ne doit être inférée à partir de coordonnées insuffisantes.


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


## Correction post-fusion V198 — 26 décembre 2026, 11h24 Europe/Paris

- PR #59 fusionnée : commit c270f726d00c14ae012e613cbea3133cd099d66e. Main actuel vérifié : 4aa35b4bbe9290b4d7844c2bf3cf26aea4c47d88.
- Régression V86 post-fusion : run 51934165374 terminé avec succès ; **337 tests passés, 1 ignoré en 37,18 s**. Les étapes moteur/Safety Car/V92/V93 et audit V198 ont toutes réussi. Artefact V198 post-fusion : 17906678026.
- Audit V198 : 48/48 snapshots de position communs à l'horodatage candidat ; 35 comparaisons position/GPS possibles, 23 accords, 12 désaccords ; aucun dépassement confirmé.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 partielle ; tâche 57 non démarrée. Aucun coefficient ou règlement sportif modifié.
- Prochaine action : traiter les 12 désaccords comme ambigus et investiguer la précision temporelle et géométrique avant toute utilisation pour le moteur.


## Reprise tâche 56 — V199 fusionné — 26 décembre 2026

- PR #60 fusionnée sur main : commit ed43835e40ef80e617122ea1fa48d2b33db4ba48. CI V199 run 51934553362 réussie, artefact 17905844256 ; la relance après mise à jour documentaire run 51934704299 est également verte.
- 48 candidats conservés ; 31 événements ont une géométrie et deux tours GPS appariés ; 12 restent sans centerline V141 et 5 sans correspondance de tour.
- 35 snapshots de position disposent d'un bracket GPS commun complet : 23 brackets soutiennent le rang enregistré, 11 le contredisent de façon stable de part et d'autre du snapshot, 1 traverse un changement d'ordre longitudinal.
- Ces 11 désaccords stables peuvent refléter un passage très bref entre les échantillons, une limite de projection ou un décalage entre sources. Ils restent non résolus ; aucun dépassement n'est confirmé.
- Aucune interpolation, fenêtre fixe, seuil, règle sportive ou coefficient ajouté. Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine étape : examiner les 11 désaccords stables, comparer les instants GPS aux changements de rang enregistrés et chercher une source indépendante de placement latéral ou des snapshots plus denses. Ne pas promouvoir automatiquement les candidats.


## Reprise tâche 56 — V200 fusionné — 26 décembre 2026

- V200 PR #61 fusionnée par squash sur `main` : commit `87da429f45c740643524bf2233bd13c1410da894`.
- CI V200 pré-fusion : run `51935454018`, conclusion success ; 5 tests unitaires réussis ; artefact V199 téléchargé ; analyse temporelle exécutée ; artefact V200 `17907630182` publié.
- V200 analyse 35 snapshots avec bracket GPS complet parmi 48 candidats conservés. Répartition : 23 brackets qui soutiennent le rang, 11 désaccords stables, 1 bracket traversant un changement d'ordre longitudinal.
- Largeur des brackets : 0,160 s minimum, 0,320 s médiane, 0,440 s P95 nearest-rank et maximum. Désaccords stables : médiane 0,300 s ; accords : médiane 0,360 s. Les distributions se chevauchent ; la largeur temporelle seule ne permet pas de séparer les groupes ni de justifier un seuil.
- Aucun dépassement confirmé ; aucune interpolation GPS ; aucun seuil, règle sportive, coefficient, pondération ou calendrier modifié.
- Le workflow V200 ne possède pas de déclencheur push ; le run cité est la CI de PR avant fusion. Aucun run V200 post-fusion distinct n'est revendiqué.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Prochaine action : rechercher et auditer une preuve indépendante de position latérale ou une source de positions plus dense. Ne pas convertir les distributions V200 en seuils décisionnels.


## Reprise tâche 56 — V201 fusionné — 26 décembre 2026

- V201 PR #62 fusionnée par squash sur `main` : commit `c9f0d48ecc06a7446e844022606f4a00cf7ff2c0`.
- CI pré-fusion sur le commit final de PR : run `51936297270`, conclusion success ; 5 tests unitaires réussis ; téléchargement V192, audit complet et artefact V201 `17906394826` publiés.
- Couverture : 48 candidats sur les 18 circuits ; 31 comparaisons latérales possibles, 12 sans centerline V141 et 5 sans correspondance de tour ; 11 773 timestamps GPS communs exacts.
- À l'échantillon commun le plus proche de l'événement, les 31 paires sont du même côté de la centerline. Différence latérale absolue médiane : 0,490 m ; maximum : 1,996 m. Décalage temporel absolu médian du point retenu : 0,059 s ; maximum : 0,187 s.
- La RMSE combinée des alignements indépendants est supérieure à la différence latérale pour les 31 cas (médiane RMSE combinée 5,478 m). Cette méthode ne résout donc pas le placement latéral ; elle ne permet ni de confirmer ni d'exclure un duel côte à côte.
- Les offsets de signes opposés sur le tour complet (3 012/11 773 timestamps) ne doivent pas être lus comme une présence simultanée côte à côte au moment de l'événement.
- Aucun événement n'est promu ; `pass_confirmed=false` partout. Aucun seuil, interpolation, coefficient, pondération ou règle sportive ajouté/modifié. Les 18 circuits restent conservés.
- Le workflow V201 ne se déclenche pas sur push ; aucun run post-fusion distinct n'est annoncé. La CI PR pré-fusion est la preuve de validation.
- Avancement global : 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Suite recommandée : tester un recalage rigide partagé des deux trajectoires d'une même séance, plutôt qu'un alignement indépendant par pilote, afin de ne pas perdre leur position relative. Ce recalage commun reste à vérifier expérimentalement avant toute conclusion.


## Reprise tâche 56 — V202 fusionné — 26 décembre 2026

- V202 PR #63 fusionnée par squash sur `main` : commit `dbacd4656139770e42864e32f19f6e2c4968e2d1`.
- CI pré-fusion sur la tête finale : run `51936903145`, conclusion success ; 5 tests unitaires ; téléchargements V192/V201 vérifiés ; audit complet ; artefact V202 `17907374853`.
- Couverture : 48 candidats sur les 18 circuits ; 31 comparaisons par alignement partagé, 12 sans centerline V141 et 5 sans tour apparié.
- Différence latérale absolue médiane au timestamp le plus proche : 0,235 m (max 1,779 m), contre 0,490 m avec l'alignement indépendant V201.
- RMSE partagée médiane 3,842 m (max 9,118 m), contre 5,478 m pour la RMSE combinée indépendante médiane. Le recalage partagé est meilleur pour les 31 paires, mais l'erreur reste supérieure à l'écart latéral mesuré pour les 31 cas.
- Les 31 paires restent du même côté de la centerline au point événementiel. Aucun dépassement confirmé ; la preuve latérale reste insuffisante.
- Aucun seuil, interpolation GPS, règle sportive, coefficient, pondération ou calendrier modifié. `pass_confirmed=false` partout.
- Le workflow V202 ne se déclenche pas sur push ; aucun run post-fusion distinct n'est revendiqué. La CI PR pré-fusion est la preuve de validation.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Suite : mesurer la distance GPS brute entre les deux voitures aux timestamps strictement communs, puis confronter cette séparation à l'écart longitudinal et à l'incertitude des flux. Ne pas déduire le chevauchement des voitures sans modèle de largeur/longueur validé.


## Reprise tâche 56 — V203 fusionné — 26 décembre 2026

- V203 PR #64 fusionnée par squash sur `main` : commit `f44b5da19375bdfd3230b4b96b0779b824ce2817`.
- CI pré-fusion sur la tête finale : run `51937252386`, conclusion success ; 5 tests unitaires ; téléchargements V192/V202 vérifiés ; audit complet ; artefact V203 `17907494649`.
- 43 événements sur 48 ont deux tours GPS et des timestamps strictement communs ; 5 n'ont pas de tour apparié. La distance brute est calculable même sans centerline V141, ce qui inclut 12 événements non projetables par V202.
- Distance GPS brute au timestamp commun le plus proche : min 0,141 m ; médiane 7,852 m ; max 41,348 m. Décalage temporel absolu de l'échantillon retenu : médiane 0,065 s ; max 0,194 s.
- Sur les 31 événements projetés par V202, la distance brute concorde avec la distance reconstruite à partir des composantes longitudinales et latérales : différence absolue médiane 0,001 m ; maximum 1,372 m.
- La distance brute est une séparation point-à-point, pas une mesure de chevauchement des carrosseries. Aucun seuil de proximité, dimension de voiture ou règle sportive n'est inféré. Aucun dépassement confirmé.
- Le workflow V203 ne se déclenche pas sur push ; aucun run post-fusion distinct n'est revendiqué.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Suite : recouper ces distances avec les rangs aux timestamps enregistrés et documenter la quantification/incertitude de la source avant toute conclusion sur un dépassement.


## Reprise tâche 56 — V204 fusionné — 26 décembre 2026

- V204 PR #65 fusionnée par squash sur `main` : commit `e6a7e1999045976784f2da768779a3eb6a3e1976`.
- CI pré-fusion sur la tête finale : run `51937685237`, conclusion success ; 5 tests unitaires ; téléchargements V190/V192 vérifiés ; audit complet ; artefact V204 `17908451180`.
- 48/48 candidats ont un snapshot de position commun à l'horodatage exact de l'événement. 7/48 ont un snapshot commun suivant : 5 changements d'ordre en faveur du défenseur, 2 ordres inchangés ; 41 n'ont pas de snapshot postérieur.
- Les 5 changements sont : Bahreïn 4/11 (+1,894 s), Japon 44/81 (+0,035 s, GPS absent), Australie 20/23 (+0,388 s), Espagne 55/44 (+2,643 s), Abu Dhabi 63/10 (+0,047 s).
- 43 événements disposent d'un bracket GPS autour du snapshot candidat (86 distances : médiane 6,903 m, min 0, max 41,348 m). Six des sept événements avec snapshot suivant ont un bracket GPS (12 distances : médiane 6,700 m, min 0, max 29,611 m).
- Ces changements de rang et distances point-à-point restent des indices séparés, non une preuve de dépassement en piste. Aucun seuil, interpolation ou paramètre sportif modifié.
- Le workflow V204 ne se déclenche pas sur push ; aucun run post-fusion distinct n'est revendiqué. La CI PR pré-fusion est la preuve de validation.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle ; tâche 57 non démarrée.
- Suite : examiner individuellement les cinq changements de rang avec la chronologie GPS/position et les sources de contexte, sans automatiser leur confirmation.


## Reprise tâche 56 — V205 fusionné — 26 décembre 2026

- Dépôt de référence confirmé : `arnorafter/jeu-f1`, branche `main`.
- V205 PR #66 fusionnée par squash : commit `120a7c8e9aff0b1e8593e6e25ba1b37d295a51dd`.
- CI dédiée PR : run `51938641379`, conclusion success ; 5 tests unitaires ; artefact source V204 téléchargé ; audit V205 exécuté ; artefact `17908296737` publié.
- V205 cible uniquement les inversions V204 vers `DEFENDER_AHEAD`, contrôle le délai jusqu'au snapshot commun suivant et distingue la disponibilité des brackets GPS autour des deux snapshots.
- Aucun seuil, interpolation, calcul GPS supplémentaire, dimension physique ou règle sportive n'est introduit. Le statut `pass_confirmed=false` reste imposé.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle. La livraison ne remplace pas le producteur natif intra-tour, toujours prioritaire à terme.
- À la prochaine reprise : consulter l'artefact V205, examiner les cinq cas et leur chronologie source ; ne promouvoir aucun dépassement sur ces seuls diagnostics.


## Reprise V205 phase de départ — 26 décembre 2026

- La PR #68 est fusionnée sur `main` : commit `c03da0216ca88856464f21fa45645f15fcc40dba`. Le dernier commit de suivi du tableau horaire est `5b057f9922c70134560b6cbba20cb41d9978e5f6`.
- V205 conserve les cinq inversions V204 et ajoute une expertise de contexte : message SESSION STARTED, chronologie des positions, échantillons voiture, Race Control, arrêts aux stands et correspondances GPS.
- Résultat : 5 cas, 5 timestamps SESSION STARTED ; décalages min 6,919 s, médiane 8,250 s, max 10,483 s ; 4 correspondances de tours GPS ; aucun dépassement confirmé.
- Robustesse ajoutée : tri chronologique explicite des lignes source ; test de flux désordonnés. Le README V205 initial a été conservé et le complément ajouté à sa suite.
- Corrections CI : artefact V204 téléchargé dans un répertoire isolé pour éviter la collision avec le résultat V204 recalculé ; groupe de concurrence du workflow V205 de phase de départ rendu unique.
- Preuves CI pré-fusion sur le commit de code `e8321527fc06684bd7211c23e077eaa598f9ef99` : V205 phase de départ run 51939204845 (6 tests, audit et artefact réussis) ; V205 forensics run 51939204883 (5 tests, audit et artefact réussis) ; workflow combiné V204/V205 run 51939204804 (tests et artefacts réussis). Les commits suivants jusqu'à la fusion ont uniquement modifié documentation et suivi.
- Aucune règle sportive, pénalité, coefficient, pondération, calibration ou calendrier n'a été modifié. Avancement global maintenu à 76 %, delta +0 point.
- État de la tâche 54 selon `SUIVI/TABLEAU_MAITRE_COURSE_54_67.md` : grille de 18 voitures livrée par V187 ; tour de formation, séquence des feux, réaction, envol et incidents restent partiels. Les paramètres numériques et seuils historiques doivent être retrouvés avant tout codage ; aucune valeur ne doit être inventée.
- La recherche dans les fichiers de spécification actuellement recensés n'a pas fait ressortir les paramètres validés de départ. Le contexte des conversations antérieures consulté pour ces règles n'a pas retourné de décision exploitable.
- Ordre de reprise : compléter la tâche 54 uniquement à partir des paramètres validés retrouvés ; ne pas créer de timing, seuil de faux départ, pénalité ou aléa par défaut. Ensuite reprendre le producteur natif intra-tour de la tâche 56, sans interpolation ni coefficient non approuvé. Le tableau maître reste la référence pour les dépendances.


## Reprise après V205 — V206 fusionné — 26 décembre 2026

- Main vérifiée : 4b3ff2ad6a7b145857828e917c9e085820c3d7c1. V205 phase de départ PR #68 est fusionnée (commit c03da0216ca88856464f21fa45645f15fcc40dba).
- V206 PR #69 fusionnée par squash : commit 4b3ff2ad6a7b145857828e917c9e085820c3d7c1.
- V206 corrige de façon additive l'affectation du carburant dans les frames à pas de temps : un timestamp commun porte désormais un numéro de tour par voiture, et le carburant est lu depuis la ligne exacte (car_id, lap) du ledger V86. V168 n'est pas modifié.
- Garde-fous V206 : exactement 18 voitures, affectation et commandes complètes, tours entiers dans la course, tours par voiture monotones, ligne de ledger présente, horloge strictement croissante et pas de temps constant.
- CI PR V206 : run 51939709094, conclusion success ; 22 tests réussis (6 V206, 4 V168, 12 V86). C'est la preuve pré-fusion ; aucun run post-fusion distinct n'est revendiqué.
- Les équations de force V168 sont conservées. Masse sèche, forces, aérodynamique, commandes et paramètres restent externes ; aucun couple, grip ou freinage n'est inféré depuis V40/V41. Aucune règle sportive, note, coefficient, pondération, calibration ou calendrier modifié.
- Cette correction fiabilise une liaison carburant/tour mais ne livre pas le producteur natif intra-tour de V86 ; la tâche 56 reste partielle. Avancement global maintenu à 76 %, delta +0 point.
- Ordre de reprise faisant foi sur main : traiter d'abord la tâche 54 selon le dernier relevé de continuité ; retrouver les paramètres validés de départ avant codage, sans inventer timing, seuil de faux départ, pénalité ou aléa. Reprendre ensuite le producteur natif intra-tour de la tâche 56. La tâche 57 reste non démarrée.


## Contrôle tâche 54 — régression globale V187 vérifiée — 26 décembre 2026

- Le workflow V86 dependency regression sur main a été retrouvé et vérifié : run 51934165374, commit testé c270f726d00c14ae012e613cbea3133cd099d66e, conclusion success.
- Les logs montrent que la commande pytest inclut explicitement V187/test_f1_starting_grid_v187.py. Résultat global : 337 tests passés, 1 ignoré, 37,18 s. La grille de 18 voitures bénéficie donc d'une régression globale verte ; cela ne valide pas les sous-étapes de départ encore absentes.
- Audit des sources de spécification : le classeur de suivi V69 ne décrit la tâche 54 que comme « formation de grille, envol et incidents possibles » ; aucun temps chiffré de feux, seuil de réaction, seuil de faux départ ou pénalité détaillée n'y est consigné. Les recherches dans le classeur source V25_2 n'ont pas fait apparaître de règle numérique supplémentaire.
- Les seules règles qualitatives conservées dans la continuité restent : cinq feux, extinction après un délai variable, réaction du joueur, faux départ en cas d'anticipation, envol dégradé si retard. Ne pas ajouter de valeurs par défaut.
- État tâche 54 : grille V187 testée dans la régression globale ; séquence de départ, tour de formation, réaction, envol et incidents restent partiels. Aucun statut « terminé » et aucun gain de pourcentage.
- Prochaine action : poursuivre la recherche de la spécification historique des timings/thresholds. Tant qu'elle n'est pas retrouvée, limiter le code à des contrats sans seuils ni pénalités inventés ou attendre validation explicite.


## Tâche 54 — V207 fusionné — 26 décembre 2026

- V207 PR #71 fusionnée par squash sur main : commit c52f01a5caa8101b073b82c094ea79b44acf822a.
- CI PR V207 run 51940241954 : success ; 16 tests réussis en 0,04 s, incluant la régression V187 de grille et les tests V207.
- V207 ajoute un enregistreur des événements de départ : cinq horodatages de feux, extinction réellement observée, délai variable observé, statut déclaré du tour de formation et timestamps de mouvement des 18 voitures.
- Un mouvement strictement antérieur à l'extinction est enregistré comme anticipation. Les réactions positives sont mesurées mais non classées bonnes/tardives ; les mesures manquantes restent manquantes.
- Aucun délai minimal/maximal, seuil de réaction, seuil d'envol tardif, bonus, pénalité ou probabilité d'incident n'est inventé. Aucune procédure de tour de formation n'est simulée. Fixtures synthétiques uniquement.
- Tâche 54 progresse techniquement mais reste partielle : V187 grille et V207 journal d'événements livrés ; la simulation de formation, l'interprétation de la réaction, l'envol tardif et les incidents attendent la spécification validée. Avancement global maintenu à 76 %, delta +0 point.
- Suite : retrouver ou faire valider les valeurs de timing/réaction/pénalité avant de coder la classification. Ensuite poursuivre les sous-étapes de départ, puis reprendre la tâche 56. La tâche 57 reste non démarrée.


## Reprise V207 — 26 décembre 2026

- Relecture de la continuité, du tableau maître 54–67, du suivi horaire, de la tête de main et des derniers commits avant toute écriture.
- État réel de main à la reprise : `7da4e0ab8c2fa1ef505887b42c887957219b940d`, puis commits de suivi concurrents apparus pendant la reprise ; tête vérifiée avant le relevé V207 : `bc2365cf913d2ec8ac48e521c374bc406a28caca`.
- La dernière consigne de continuité et la dernière livraison V206 priorisent la tâche 54. La recherche dans le dépôt et les contextes conversationnels n'a pas retrouvé les valeurs numériques validées de la séquence de départ ; ne pas coder de seuil ni de durée supposés.
- PR #70 propose V207, un validateur strict de la frontière d'entrée de grille V187. Il ne modifie pas V187 et ne simule pas encore le tour de formation, les cinq feux, la réaction, l'envol ou les incidents.
- Les premiers runs CI ont révélé puis permis de corriger : import de module erroné, import du type de slot absent, puis assertion de message trop stricte. Les trois échecs sont documentés dans le tableau de bord. Le dernier commit de branche est `66e7a634e2627a5d1d87923d473500c668e2a64b` ; aucun résultat vert sur cette tête n'est encore disponible.
- PR #70 reste ouverte/non fusionnée. Main n'a pas reçu le code V207. Avancement fonctionnel certifié inchangé : 76 %, delta +0 point.
- Prochaine étape : obtenir et vérifier une exécution verte des 23 tests V207+V187 sur la tête courante de la PR ; si elle réussit, fusionner. Ensuite reprendre la recherche des paramètres historiques de départ. Ne pas inventer timing, réaction, seuil, pénalité ni aléa.


### Rectificatif append-only — synchronisation V207 — 26 décembre 2026

- Le dépôt contenait déjà V207 sur main au commit `c52f01a5caa8101b073b82c094ea79b44acf822a`, PR #71 fusionnée, CI run `51940241954` success (16 tests). Cette livraison est l'enregistreur d'événements de départ, et non le validateur de grille dupliqué.
- La PR #70 créée lors de cette reprise a été fermée sans fusion après détection du doublon. Aucun code de cette PR n'est dans main.
- La dernière entrée provisoire « Reprise V207 » et son relevé V207 candidat doivent être lus avec ce rectificatif ; ils ne décrivent pas l'état final du dépôt.
- La prochaine version libre est V208. Cible technique proposée : durcir la validation des horodatages fournis à l'enregistreur V207 (types numériques stricts, booléens/chaînes/valeurs non finies refusés), sans ajouter de seuils, délais par défaut, pénalités ou règles sportives.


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


## Livraison candidate V210 — procédure de départ — 26 décembre 2026

- Paramètres expressément validés par l'utilisateur : un tour de formation ; ordre de grille conservé et poleman en tête ; dépassement interdit sauf rétablissement de l'ordre après retard ; pré-départ bleu 5 s ; cinq feux rouges espacés d'une seconde ; extinction aléatoire 1–3 s ; catégories de réaction 0–0,20 / 0,21–0,30 / 0,31–0,40 / 0,41–0,50 / 0,51–0,65 / >0,65 s ; faux départ sanctionné de 5 s ; réaction lente sans pénalité.
- PR [#74](https://github.com/arnorafter/jeu-f1/pull/74), branche `feature/v210-start-procedure`, tête `69d33139668804cfbe44bf8816070f5eaf3daf87`, base main `3a77df7755f8d3726a747088a804f862c71c413e). État au relevé : ouverte, non fusionnée.
- V210 est additif et réutilise V187/V207/V208/V209. La génération du délai est déterministe à seed donnée ; les mouvements sont mesurés à partir des timestamps fournis. Aucun attribut pilote supplémentaire ni inférence de places gagnées.
- CI dédiée : run [51942191139](https://github.com/arnorafter/jeu-f1/actions/runs/51942191139), success, **35 tests passés** (grille V187, ordre V209, procédure V210).
- Réserve explicite : V210 construit un plan d'un tour de formation mais ne simule pas encore sa trajectoire physique dans la boucle moteur (`physical_lap_simulated=false`). Les incidents aléatoires de départ ne sont pas activés faute de probabilités/conséquences approuvées. Ne pas déclarer la tâche 54 terminée ni augmenter le cumul de progression sur cette seule livraison.
- À la reprise : vérifier l'état réel de main et de la PR #74, les derniers commits et le run CI ; ne fusionner qu'après vérification du diff final. Ensuite traiter l'intégration physique du tour de formation et les incidents selon des règles validées, sans modifier les seuils approuvés.


### Rectificatif — intégration finale V210 — 26 décembre 2026

- PR [#74](https://github.com/arnorafter/jeu-f1/pull/74) fusionnée par squash sur `main`, commit `af0b516038481a7ee6cb0d3437e510e35600a23d`.
- La CI post-fusion sur main est verte : run [51942308619](https://github.com/arnorafter/jeu-f1/actions/runs/51942308619), **35 tests réussis** en 0,08 s. Les 35 tests incluent V187, V209 et V210.
- Les fichiers `V210/f1_start_procedure_v210.py`, `V210/test_f1_start_procedure_v210.py` et `.github/workflows/v210-start-procedure.yml` sont confirmés présents sur main.
- La PR est donc intégrée ; les mentions « PR ouverte/non fusionnée » dans l'entrée candidate ci-dessus sont historiques et rectifiées ici.
- Tâche 54 toujours partielle : V210 encode le plan de formation mais ne simule pas encore sa trajectoire physique dans la boucle moteur ; incidents aléatoires non activés. Avancement global maintenu à 76 %, delta +0 point.
- Prochaine étape dans l'ordre : intégrer le tour de formation à la boucle physique sans modifier les règles gelées, puis traiter les incidents de départ sans inventer de probabilités/conséquences. La tâche 56 reste après clôture de la tâche 54.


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



## Livraison V216 — intégration formation et course — 26 décembre 2026

- PR #81 fusionnée sur main : `8ec307b953c7cb85a125a695acce3150569c4090`.
- V216 relie la formation physique V91, la formation cinématique V214/V212, le départ V210, les snapshots V215, puis la course V91 et le classement V211/V95.
- Contrôle strict des 18 durées V91/V212 (tolérance 1e-6 s) ; toute divergence empêche le départ. La course reprend les états pneus/carburant/moteur capturés au terme de la formation. Le chrono officiel commence après la formation et le temps physique cumulé est gardé à part.
- CI après fusion : V86 347 passed / 1 skipped (run 51948804180) ; V211 47 passed (run 51948804209) ; V127 35 passed (run 51948804167) ; V125/V126 success (runs 51948804264/51948804232).
- Limite : la cinématique V161/V212 n'est pas couplée pas-à-pas à la physique V91. La synchronisation est contrôlée à la frontière du tour seulement. Ne pas déclarer la tâche 54 terminée.
- Progression globale 76 %, delta +0 pt. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.



## Livraison V217 — registre d'incidents de départ — 26 décembre 2026

- PR #82 fusionnée sur main : `39b143c018414ada730fd172ed88d46b70ff7dc0`.
- V217 enregistre uniquement les incidents explicitement transmis par une source externe. Le registre valide les IDs d'événement, les timestamps, les voitures concernées et la provenance ; il ne crée aucun incident et n'applique aucune conséquence.
- CI V86 post-fusion main : run 51949499367, **360 passed, 1 skipped**.
- V216 reste la dernière orchestration complète formation → départ → course : formation physique V91, vérification cinématique V212/V214, transfert des snapshots V215, départ V210, pénalité V211 et classification V95.
- Limite : V91 et V161/V212 ne sont pas synchronisés causalement à chaque pas de temps à l'intérieur du tour. V216 contrôle les temps à la frontière du tour et restaure le snapshot physique réel. Ne pas prétendre à un couplage instantané.
- Les incidents de départ ne disposent toujours pas de taxonomie exhaustive, de probabilités ni de conséquences validées. Le mauvais envol ne doit pas recevoir de distance perdue inventée.
- Tâche 54 partielle ; tâche 56 à ne pas démarrer avant sa clôture. Progression globale 76 %, delta +0 pt.
- Prochaine étape : raccorder V217 à l'orchestration complète en conservant l'absence d'effet sportif automatique, puis réexaminer les dernières lacunes de la tâche 54.



## Livraison V218 — orchestration avec incidents — 26 décembre 2026

- PR #83 fusionnée sur main : `5dd97b7c1d507883e14721dc828089eebe027392`.
- V218 compose V216 et V217 : après la course complète, les observations externes sont attachées au résultat et reliées à la procédure V210 de la même simulation.
- Les observations n'altèrent ni la physique, ni les pénalités, ni le classement. Le test compare les résultats V218 à V216 seul.
- CI PR #83 : run 51949798107, **363 passed, 1 skipped**. CI post-fusion main run 51950005502 encore en cours lors du relevé documentaire ; confirmer son résultat à la prochaine reprise.
- Tâche 54 partielle ; aucune probabilité ni conséquence d'incident n'est inventée. Progression globale 76 %, delta +0 pt. Ne pas démarrer tâche 56.



## Vérification post-fusion V218 — 26 décembre 2026

- Le run post-fusion main [51950005502](https://github.com/arnorafter/jeu-f1/actions/runs/51950005502), sur le commit de fusion V218 `5dd97b7c1d507883e14721dc828089eebe027392`, est terminé avec succès.
- Résultat : **363 tests réussis, 1 ignoré** en 35,12 s.
- La régression V86 exécute désormais les tests V216, V217 et V218 dans le même ensemble. Les tests de V218 confirment que le registre d'incidents est attaché au résultat de course sans altérer la classification ni les pénalités.
- Tâche 54 reste partielle ; progression globale 76 %, delta +0 pt.


## Livraison V219 — prévalidation des observations avant simulation — 26 décembre 2026

- Branche de travail : `feature/v219-incident-preflight-validation`, créée depuis `main` au commit `847e5a9af4b1227af9e7380d28b9946b03f0b36b`.
- V219 ajoute un contrôle d'entrée des observations d'incidents avant d'appeler l'orchestration V218 : grille de 18 IDs, unicité des événements, codes, horodatages finis et non négatifs, provenance, détails et voitures affectées.
- Les observations valides sont normalisées dans l'ordre officiel de grille ; les observations invalides sont rejetées avant le lancement de la simulation complète. V218/V217 conservent leur validation finale.
- Aucun incident n'est généré ; aucun effet sportif, règle de départ, pénalité, classement, coefficient ou paramètre validé n'est modifié.
- Tests ajoutés : normalisation, doublons, voiture inconnue, NaN, booléen utilisé comme timestamp, et preuve que l'orchestration ne démarre pas sur entrée invalide.
- Workflow V86 étendu à V219. Résultat CI à confirmer après exécution sur la branche.
- Tâche 54 toujours partielle ; synchronisation causale intra-tour V91/V161/V212 et politique d'incidents validée restent hors de portée de cette livraison. Progression globale inchangée à 76 %, delta +0 pt. Tâche 56 non démarrée.


## Vérification finale V219 — 26 décembre 2026 — 14h08 Europe/Paris

- PR [#84](https://github.com/arnorafter/jeu-f1/pull/84) fusionnée par squash ; commit main : `d4e08ea297ba75c56f727668966b923974b7d33d`.
- GitHub Actions post-fusion main [run 51951937233](https://github.com/arnorafter/jeu-f1/actions/runs/51951937233) : **success**. Les étapes de régression intégrée, téléchargement des références V190/V192, audit V198 et publication de l'artifact sont toutes vertes.
- Les tests V219 sont inclus dans la régression V86 du commit de fusion. Aucun résultat sportif ou règle validée n'a été changé.
- Tâche 54 toujours partielle ; synchronisation causale intra-tour et politique d'incidents non validée restent à traiter. Progression globale inchangée à 76 %, delta +0 pt ; tâche 56 non démarrée.


## État complémentaire — V261 session web de Grand Prix — 26 décembre 2026, 23h06

- `main` vérifiée au SHA `649122ab92da9a5e7a655247854c0cee4fe48b42` au début du cycle.
- Branche additive `feature/v261-live-grand-prix-session`, PR [#124](https://github.com/arnorafter/jeu-f1/pull/124), tête `a231b88ab8d416847231da18bf4492d279fe3f33` avant mise à jour documentaire. PR non fusionnée.
- V261 raccorde une page `/race` au moteur V101 pour une course réelle à 18 voitures, avec état publié à chaque fin de tour, commandes moteur et composé slick et radio ingénieur factuelle. Le détail des limites est dans `V261/README_V261.md`.
- Une régression initiale a révélé que le test radio quittait une session encore active. Les tests attendent maintenant la fin de chaque session avant de passer au suivant.
- Régression générale PR [run 52015500669](https://github.com/arnorafter/jeu-f1/actions/runs/52015500669) : **500 réussis, 1 ignoré, 5 sous-tests réussis**, audit GPS/V198 et artefact réussis. Workflows V235/V236 sur la même tête : success, runs 52015500575 et 52015500572.
- Ne pas considérer V261 comme intégrée à `main` tant que la PR #124 n'est pas fusionnée et vérifiée post-fusion.
- Limites restantes : sessions mémoire non persistantes, course sèche uniquement, animation de stand STOP/RELEASE et caméras/animation continue non raccordées. Aucun optimum, coefficient ou paramètre sportif n'a été changé.
- Le tableau `SUIVI/AVANCEMENT_HORAIRE.md` porte le relevé détaillé. Avancement global maintenu à 81 %, delta +0 pt.



## Reprise V264 — manifeste d'entrées V117 raccordé au serveur — 27 décembre 2026 — 15h00 Europe/Paris

- Source de référence vérifiée : `main` au SHA `90867b6674c1961d0760bb534453da2de09f61d9`. Le dépôt est public ; aucun paiement ni changement de facturation n'a été effectué.
- La PR #124 V261 est fusionnée sur main ; la course interactive existe. Le point bloquant explicite du parcours reste la production du payload V117 complet depuis le formulaire Nouvelle partie.
- Une branche séparée depuis main porte le manifeste V264, le endpoint GET `/api/new-game/input-manifest`, son test HTTP et l'ajout du test V264 au workflow V86. PR #151 ouverte en brouillon, non fusionnée.
- Le manifeste expose 198 instances de champs encore non résolus sur 18 pilotes et 18 GP. Les données manquantes restent bloquantes ; la simulation n'est pas démarrée.
- CI V86 de tête : run 52119446054 en cours à l'heure du relevé. Ne pas fusionner avant résultat complet vert et revue de la PR.
- Prochaine étape : intégrer l'affichage du manifeste dans `V113/new_game.html`, puis traiter les champs par source approuvée, sans créer de valeurs par défaut. Ne pas confondre carburant d'essais libres et carburant de course.
- Avancement certifié inchangé : 76 %, delta +0 pt.


## Reprise suivante — V264 interface Nouvelle partie — 27 décembre 2026 — 16h00 Europe/Paris

La tête de travail V264 est la PR #151 sur `feature/v264-v117-input-manifest-main-integration`, base `main`. Le manifeste V117 est maintenant affiché dans `V113/new_game.html` via l'API V111 : compteurs de statut, 18 pilotes et 18 GP détaillés dans des sections dépliables. Il s'agit d'un inventaire, pas d'un formulaire de saisie ; aucune valeur manquante n'est inventée et la simulation reste verrouillée. Le test HTTP de la page vérifie le panneau et le fetch du manifeste. Contrôles antérieurs sur la tête initiale : V86/V235/V236 verts. Attendre les nouveaux runs CI déclenchés par les commits UI avant de déclarer cette intégration validée. Ne pas fusionner #151 avant CI complète verte. Prochaine priorité après validation : raccorder un seul champ à une source déjà approuvée, avec test runtime de bout en bout ; ne pas inventer chronos, carburant de course, nombre de tours, météo, pertes pitlane, stratégie ou politique Safety Car. Qualifications : Q1 et Q2 uniquement ; essais libres : EL1, EL2 et EL3.


## Continuité — 27 décembre 2026 — reprise explicite du Grand Prix live

Sur `main`, V261 dispose désormais d'un bouton « Valider et continuer » pendant la fenêtre de commande. Il appelle la commande existante `continue: true` du moteur de session, désactivé hors attente de décision. Le délai de reprise automatique reste en place. Commits : `a32a2defc129a0ebeccb477696d3f0676881158c` (UI), `1ee05a399d3ed0a15369ade3a8bea15e08c8ed46` (test HTTP), `ae8ab0ba1b444f0e2eeae0d5e08ebef53b6ae0c5` (README). Vérifier la CI sur la dernière tête. Ne pas confondre cette reprise de tour avec la procédure STOP/RELEASE physique, qui reste à développer et raccorder au moteur de stand. Aucun pourcentage global ajouté.


## Continuité — 27 décembre 2026 — durcissement reprise V261

`queue_player_command_v261` exige désormais `continue is True` et une fenêtre de décision effectivement ouverte. Le test de session attend cette fenêtre, vérifie le rejet des commandes prématurées et de `false`, puis confirme le passage au tour suivant après reprise. Commits : `22933af8725c3ca6c6f96d9d1c88941bb0f664d1` et `48e2149a0900935145845397e4d77ad8d96ced7c`. CI V86 run `52133666511` à contrôler. La procédure STOP/RELEASE physique n'est pas encore implémentée ; ne pas la présenter comme acquise.

## Continuité — 27 décembre 2026 — raccordement des longueurs V115 au manifeste Nouvelle partie

V264 consomme maintenant les 18 profils géométriques V115 et ajoute à chaque manche la valeur sourcée `lap_length_km`, avec unité et périmètre explicites `geometry_only_not_race_calibration`. L'écran `V113/new_game.html` l'affiche comme valeur géométrique et précise qu'elle n'est pas une distance de course. Les autres champs restent sans valeur si aucune source approuvée ne les fournit. Le payload V117, les nombres de tours, les chronos et les carburants ne changent pas. Tests V264 renforcés pour les 18 valeurs et pour l'absence de valeurs non sourcées.

Commits : code `cd6a0b05e9a3fe2bb9914e61983d763ed86e634e`, test `7f6c00cc20ca943b3e11e2aa085ae9d6f3599763`, UI `becb864ef13f90ec0b74765153a116bf607f847b`, README `f9b3826ba058052945a0bc922e4de37818b72c4f`. CI V235 et V236 vertes sur le commit UI. Le run V86 sur ce commit est encore en cours ; ne pas annoncer la validation complète avant son résultat.

Une régression de test V261 avait été détectée par V86 : la nouvelle assertion supposait à tort que la session n'avait pas déjà ouvert sa fenêtre joueur au retour de `start_live_race_v261`. Le test a été rendu déterministe en ouvrant réellement la fenêtre, puis en contrôlant les deux états sous verrou. Correction du test `4e6bedc035c82984f9b10c6008ad79c83d50796c` ; run V86 `52133929470` en attente/en cours.

Aucun changement aux règles sportives ou à la physique. Avancement global certifié inchangé : 76 %, delta +0 pt.

## État de reprise V272 — 27 décembre 2026

- Branche de référence : `main`. Tête vérifiée : `4f024de2d65ea005225f64c624745fce27c318a4`.
- Les 18 GP disposent maintenant d'un chrono de base détaillé à quatre catégories. Hockenheim est ancré sur le meilleur Q2 officiel 2018 (1:12.152, Bottas) et Nürburgring sur le meilleur Q2 officiel 2020 (1:25.390, Hamilton). Les sources et années sont présentes dans les résultats. Les 16 références 2024 antérieures sont conservées.
- Les matrices de base couvrent 18 circuits ; les matrices équipe/circuit couvrent 108 cellules. V131/V133 et l'écran Nouvelle partie exposent les deux circuits allemands.
- Aucun Q3 n'est utilisé pour les deux ancres allemandes. L'offset de -1,000 s, V120, les notes pilotes et les règles sportives restent inchangés.
- CI finale : run 52164517416 SUCCESS ; 506 tests réussis, 1 ignoré, 5 sous-tests réussis. L'audit V198 et son artefact ont également terminé avec succès.
- Réserve : les deux ancres allemandes sont des références de qualification historiques, pas des données de course 2024. Les vitesses par catégorie restent provisoires et la calibration physique n'est pas certifiée. La génération complète de saison reste bloquée par les autres champs V117 non résolus.
- Prochaine reprise : poursuivre le raccordement des entrées V117 non résolues sans retoucher les ancres validées ni commencer une calibration pilote/réglages non approuvée.


## Mise à jour documentaire finale — 27 décembre 2026

- Le README V272 et les présents fichiers de suivi ont été ajoutés dans le commit documentaire `736a6d40adedf0770893c5e3b78ae51c4c66c958`.
- Ce commit ne modifie pas le moteur ; les 506 tests réussis couvrent le commit de code précédent `4f024de2d65ea005225f64c624745fce27c318a4`.
- Tête actuelle de `main` : `736a6d40adedf0770893c5e3b78ae51c4c66c958`.


## V273 — graines techniques reproductibles — 27 décembre 2026

- La tête de référence `main` vérifiée au début du cycle était `d53c6e888dae0607e511dceca3906942f0514c39`. Le registre horaire conserve le détail des commits V273, de la PR brouillon #155 et des runs CI ; V235/V236 sont verts et V86 reste en cours au dernier relevé.
- V273 implémente réellement la génération déterministe des 18 graines annoncée auparavant dans le manifeste V264, avec conservation des graines explicitement fournies. L'API est `POST /api/new-game/seeds`.
- La graine reste une métadonnée technique ; elle ne remplit aucun autre champ V117 et ne modifie aucune règle sportive. Le lancement saison reste verrouillé tant que les autres entrées obligatoires et la politique Safety Car dynamique ne sont pas raccordées.
- À la prochaine reprise : vérifier la CI de la branche V273, ouvrir/mettre à jour la PR vers `main`, puis choisir le prochain champ V117 uniquement lorsqu'une source ou règle approuvée permet un raccordement réel. Ne pas inventer tours, carburant course, chronos pilote, météo, stratégie, pit loss, compétence stand ou politique d'incident.


## Validation CI V273 — complément — 27 décembre 2026

- Régression V86 validée sur le commit code `9c33fb6b30715cc18f7d042fcd6abab12a033a5a` : run 52165299411, **512 passed, 1 skipped, 11 subtests passed**. Les contrôles V235 et V236 sont également verts.
- La PR #155 reste en brouillon et n'est pas fusionnée ; le run V86 pull_request sur la tête documentaire ultérieure était encore en cours lors du dernier relevé. La preuve V86 verte correspond au commit qui contient tous les changements de code V273 ; les commits postérieurs n'ajoutent que le compte rendu et la continuité.
- La tête de `main` n'a pas été modifiée. À la prochaine reprise, vérifier le statut final de la PR #155 avant toute fusion, puis poursuivre le raccordement des autres entrées V117 uniquement à partir de sources/règles approuvées.


## V273 fusionnée — 27 décembre 2026

- PR #155 fusionnée par squash sur `main`, commit `f22e8975863b78036ddd93f1431baa39aa7f29e2`. V273, l'API /seeds, les tests et la correction V264 sont maintenant intégrés à la branche de référence.
- Preuve pré-fusion : V86 run 52165299411 success, 512 tests passés, 1 ignoré, 11 sous-tests. Les workflows post-fusion V86/V235/V236 ont été déclenchés sur le commit de merge ; vérifier leurs conclusions avant de qualifier le contrôle post-fusion.
- Aucun déploiement Render n'est revendiqué. La génération de graines ne débloque pas les autres champs du contrat V117.


## V119 — activation du raccord IA à partir des réglages explicites — 28 décembre 2026

- Reprise depuis `main` vérifiée au commit `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431`. Le dépôt est accessible en lecture/écriture via GitHub. Branche additive créée : `fix/v119-auto-bind-player-setups`.
- Défaut constaté : V119 n'appelait V257 que si le booléen `opponent_ai_enabled` était strictement vrai. Un payload Nouvelle partie contenant pourtant les réglages explicites des 18 GP pouvait donc passer dans le constructeur standard et ne pas consommer les choix du joueur.
- Correction additive : la présence de `player_setups_by_gp` active maintenant V257 automatiquement. Le drapeau historique vrai reste compatible. V257 continue d'exiger les trois pilotes de l'écurie choisie, les huit paramètres explicites et les 18 GP ; aucune valeur n'est créée.
- Test ajouté : suppression du drapeau, fourniture des réglages explicites, lancement de la fixture complète et vérification des cinq équipes adverses / quinze pilotes rivaux sur les 18 GP.
- Commits code : `3141936d488a2cbb9235db1e90ecd9f24c5ab5ee`; test : `1f7ddb7617cbf395a8fab073ee399674b3d9c2b5`. README V119 mis à jour. PR brouillon vers main à ouvrir ; CI V86 à confirmer après publication.
- Aucun paramètre sportif, chrono, note, coefficient, calendrier, règle Q1/Q2 ou comportement de physique n'est modifié. Aucun déploiement, paiement ou lancement de saison réelle.


## V119 — test de refus des configurations de réglages incomplètes — 28 décembre 2026

- Après la correction du déclenchement automatique de V257, ajout d'un scénario négatif ciblé : présence de `player_setups_by_gp` avec un objet vide.
- Résultat attendu par le test : V257 refuse explicitement l'absence des huit réglages sur les 18 GP et V119 ne crée aucun fichier de saison. Cela protège contre un retour silencieux au constructeur V117 standard.
- Commit test publié : `3846b5f39c218e920a98a07126339293c1b36607`. CI V86 à confirmer après cette extension ; aucun résultat vert n'est revendiqué.
- Audit interface : `V113/new_game.html` ne contient pas encore `player_setups_by_gp`. La saisie et la transmission utilisateur des huit paramètres ne sont donc pas terminées. Priorité suivante : raccorder les huit commandes à la validation API existante sans inventer d'optima ni de valeurs par défaut.
- PR #165 ouverte en brouillon, aucun merge ni déploiement.


## Relevé automatisé — 28 décembre 2026 — garde de payload V119

- Contrôle initial du dépôt : `main` pointe sur `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; la branche `fix/v119-auto-bind-player-setups` est issue de cette tête, en avance de 9 commits et sans retard avant ce relevé. PR #165 reste ouverte en brouillon.
- Audit V118/V117/V264 : le lancement complet demeure verrouillé tant que les entrées obligatoires sans source approuvée ne sont pas fournies. Aucune valeur par défaut ni donnée sportive n'est ajoutée.
- V119 : garde de frontière ajoutée. Les payloads de premier niveau qui ne sont pas des objets JSON sont rejetés par `ValueError` avant inspection de la destination ou lancement du constructeur. Les destinations existantes restent protégées par le contrôle antérieur.
- Test ajouté pour `None`, liste et chaîne ; chaque cas vérifie qu'aucun fichier de saison n'est créé. Documentation V119 complétée.
- Commits : code `54639b3ee379daaab3c020fe62b31a72a85a8d3d`, tests `fb41654c04b78c204a71528cb0f155a34a89fada`, documentation `7bc60d5cb52ef5da910dc25d7d5e544a42cb0d8f`.
- Les workflows GitHub Actions déclenchés par la PR doivent encore valider la tête après ces commits ; aucun résultat vert n'est revendiqué à ce stade. Le connecteur GitHub permet les écritures distantes mais pas l'exécution locale des tests dans ce contexte.
- Aucun paramètre, coefficient, chrono, classement, calendrier, règle de pneus ou qualification n'est modifié. Aucun merge, déploiement, achat ou activation de facturation.
- Avancement global : inchangé ; correction de robustesse, pas clôture du parcours Nouvelle partie ni du lancement de championnat.


## Reprise suivante — éditeur de réglages joueur V113/V119 — 28 décembre 2026

- L'éditeur de réglages est ajouté dans `V113/new_game.html` sur la branche `fix/v119-auto-bind-player-setups`. Il sélectionne un des 18 GP V114 et un des trois pilotes de l'écurie choisie, puis expose les huit paramètres V257.
- Les champs sont volontairement vides au départ ; aucune valeur n'est présumée. Les valeurs partielles sont conservées sous `player_setup_draft`; seules les fiches complètes (8 entiers 0–100) alimentent `player_setups_by_gp`.
- La forme sérialisée est `GP -> pilote -> 8 paramètres`. Le compteur mesure les 54 fiches attendues. La validation stricte V257 reste l'autorité finale et doit rejeter tout payload incomplet.
- La sauvegarde locale inclut les deux structures, mais ne déclenche pas la simulation. Ne pas annoncer le raccordement bout en bout tant que le payload V117 complet, l'appel V119 et la course sur 18 GP ne sont pas testés.
- Contrôler le workflow V86 sur la tête de branche après les commits UI, tests et suivi. Si échec, corriger la régression et relancer. Aucune fusion automatique ; PR #165 reste en brouillon. Aucun déploiement, dépense ou changement de facturation.


### Correctifs de finition — éditeur V113 — 28 décembre 2026

- Le test HTTP vérifie désormais le préfixe d'identifiant dynamique `playerSetup_` au lieu d'attendre un identifiant HTML statique. Commit `7521e261a464f9d631a5c9875cf328cadfe3af35`.
- L'effacement du brouillon vide les saisies et reconstruit l'état des sélecteurs après la remise à zéro du formulaire. Commit `87bac557e3d503297fc43af7ce2478a478eb9fa5`.
- Les workflows V86/V235/V236 correspondants sont déclenchés et encore en cours au dernier contrôle. Vérifier leurs conclusions sur cette tête avant de déclarer la livraison validée.


### Complément de continuité — contrat joueur V257 — 28 décembre 2026

- Le formulaire transmet désormais explicitement `player_team` en plus de `team`, car V257 lit `player_team` pour identifier l'écurie humaine. Le champ historique `team` est conservé.
- Le test V111 vérifie ce nom de contrat. La route de lancement demeure verrouillée par V118 jusqu'à la disponibilité de tous les champs de course ; aucun lancement artificiel ni valeur manquante n'est ajouté.
- Commits : UI `86a2814d8a8ca5c685859de7fa8d4be19e432131`, test `779e03136f4e39b403aadd668a4659d07fae8dca`.


### Cohérence de l'équipe sélectionnée — 28 décembre 2026

- Le changement d'écurie recalcule le payload complet à partir des trois pilotes actuellement sélectionnés. Les entrées partielles de l'ancienne écurie restent conservées dans le brouillon et ne sont pas réaffectées aux pilotes de la nouvelle équipe.
- Test HTTP V111 ajouté pour verrouiller cette synchronisation. Commits : UI `c67fd42f3a397c7950d44e13bb72d7c651124375`, test `2a0ae6a9faba86ddc607af7056e867ec7f4cb26a`.


### Continuité — test de conformité éditeur / V257 — 28 décembre 2026

- Un test HTTP V111 compare maintenant les 18 identifiants de GP du panneau avec `OFFICIAL_GPS` et les huit clés avec `PARAMETER_ORDER`, vérifie la clé locale commune aux deux scripts, `player_team` et la sérialisation.
- Le motif d'extraction est ancré au second script de l'éditeur (et non au calendrier historique du premier script). Les expressions régulières ont été corrigées et contrôlées dans le contenu publié.
- V86 run 1327 est réussi sur l'état antérieur. Aucun nouveau run Actions n'a été trouvé pour les commits de test ultérieurs : ne pas annoncer la validation CI de ce test tant qu'un run sur la tête courante n'est pas disponible.
- Contrôle statique : 18 GP exacts, huit paramètres exacts, clé de brouillon identique, transmission `player_team` et `player_setups_by_gp` confirmées.
- Le parcours de simulation reste soumis à V117/V118 ; les 198 entrées manquantes ne sont pas inventées. PR #165 reste ouverte en brouillon.


### Reprise suivante — V224 / V229 / V292 et ancrages allemands — 28 décembre 2026

- Le moteur de saison par tours utilise V91/V92/V103 et la référence statique figée V120. Le solveur V161 de mouvement intra-tour est distinct et optionnel pour ce chemin. V224 le précise désormais explicitement ; les trois données physiques manquantes restent requises seulement pour appeler V161, jamais fabriquées pour le moteur par tours.
- V229 : recommandations de réglage et enveloppes de vitesse déjà présentes pour les 18 GP, avec statut de cibles de conception provisoires.
- V292 : aucun dossier/module identifié dans les arbres de main, branche courante ou branche historique V276 ; à ne pas supposer ni créer sans référence réelle.
- Les 18 ancres V130/V132 incluent les 16 références 2024, Hockenheim Q2 2018 et Nürburgring Q2 2020. Q3 absent. Les noms des tests de matrices ont été corrigés de 96 à 108 cellules (18 × 6), assertions inchangées.
- Les nouveaux tests V111/V224 n'ont pas encore de résultat CI sur la tête courante ; attendre un runner. V86 run 1327 reste une validation antérieure seulement.


### Dernier relevé CI — PR #165 — 28 décembre 2026

- Tête contrôlée : `c36d088c69d7933c6826d1e267a31590dc54c1f6`. V235 run `52245543389` SUCCESS ; V236 run `52245543278` SUCCESS ; V225 run `52245543354` toujours en cours sur validation du raccord grille V91.
- Aucun V86 nouveau associé à cette tête. Le succès V86 run 1327 couvre un SHA antérieur uniquement. Les nouveaux tests V224/V111 et renommages V130/V132 ne sont pas déclarés exécutés tant qu'un run couvrant leur SHA n'est pas disponible.


### Clôture du workflow V225 — 28 décembre 2026

- V225 run `52245543354` SUCCESS ; le pont de grille V91 est validé. V235 run `52245543389` SUCCESS et V236 run `52245543278` SUCCESS sur la même tête PR.
- Le run V86 complet demeure antérieur. Les modifications de test V224/V111 et les renommages V130/V132 restent à confirmer par une exécution couvrant leur SHA exact.


## Vérification automatisée — 28 décembre 2026 — 09h04 Europe/Paris

- Dépôt réel `arnorafter/jeu-f1`, branche de référence `main` au SHA `b4e3e0d61b21e15f3ce459d62f4f9628f7d4b431` ; branche de travail PR #165 `fix/v119-auto-bind-player-setups` au SHA `f71a5da4beac6ed954e25b421337022d92405f8e` avant ce relevé.
- Comparaison Git directe : branche de travail en avance de 51 commits, en retard de 0 sur `main`. PR #165 ouverte, brouillon, déclarée mergeable ; aucun merge effectué.
- Huit checks GitHub Actions sur la tête contrôlée : V86 régression, V224 contrat véhicule, V223 adaptateur 18 circuits, V234 mouvement multi-circuit, V225 pont grille/course, V227 session physique, V235 recommandations de réglage et V236 essais libres — tous terminés `success`.
- Le périmètre V119/V113 contrôlé inclut la saisie explicite des huit réglages par GP et pilote, la conservation des brouillons partiels, la sérialisation des seules fiches complètes, le transfert de `player_team`, l'activation du raccord V257 et les gardes fail-closed. Les 18 GP et les deux ancres allemandes sont conservés.
- Le succès CI ne vaut pas validation d'un championnat complet : le manifeste V117 comporte encore des entrées obligatoires non résolues. Tâche 54 toujours partielle ; ne pas inventer les entrées absentes et ne pas modifier les règles, notes, chronos ou coefficients gelés.
- Aucun test local n'est revendiqué ; aucune dépense, facturation, paiement, fusion ou mise en production n'a été effectuée. Les résultats CI et la comparaison ont été consignés dans le commentaire de la PR #165.


## Continuité — 28 décembre 2026 — intégration V117/V273

Le manifeste V264 et son endpoint de consultation sont déjà intégrés à `main` ; V273 et son endpoint de génération de graines le sont également. L'audit a révélé que V117 exigeait encore les 18 graines dans chaque `rounds[]` et ne consommait pas directement V273.

La branche de travail PR #165 relie maintenant les deux : `season_name` permet à V117 de générer uniquement les graines absentes par GP via V273. Les graines explicites sont conservées ; une graine manquante sans `season_name` reste une erreur. Les autres entrées obligatoires (chronos, carburant course, nombre de tours, températures, pit lane, stratégie pneus, incidents et politique Safety Car dynamique) ne sont pas inventées ni débloquées par ce changement.

Tests unitaires ajoutés pour la génération reproductible, la préservation d'une graine explicitement fournie et le refus fail-closed sans nom de saison. CI GitHub Actions sur la tête `126d3be68d8581a483373ed627a5c02311b6886c` : V86 run `52256233699` queued, V224 `52256233673` queued, V223 `52256233714` queued, V225 `52256233722` queued, V234 `52256233725` queued, V235 `52256233729` queued, V236 `52256233756` queued et V227 `52256233701` in progress ; V86 push run `52256226580` in progress. Attendre les conclusions avant validation.

Aucune règle sportive, aucun coefficient, aucune note, aucun chrono ou aucune règle Q1/Q2 n'est modifié. Aucune Q3. Pas de merge, pas de déploiement, pas de simulation réelle et aucune dépense.



## Continuité — 28 décembre 2026 — validation V119/V117/V273 de bout en bout

Les huit workflows GitHub déclenchés sur la tête précédente `b275d13` ont terminé en succès : V86, V223, V224, V225, V227, V234, V235 et V236. Cette CI confirme la livraison précédente du raccord de graines V117/V273.

Nouvelle couverture ajoutée dans V119 : le test `test_launches_all_18_rounds_with_v273_generated_seeds` enlève les graines des 18 manches, fournit `season_name`, appelle le lanceur de production V119 puis vérifie la publication effective des 18 GP avec 18 pilotes classés par manche. Le test suit V119 → V117 → V273 → V103/V110 et ne remplace aucun composant par un mock. Documentation ajoutée à `V119/README_V119.md`.

Commits : test `353d901805581433ebd83e2f2cb3e8052b49c8e1`, README `b16a9a0b6077c8a64ba4457f6e0e6dc2bd901a9a`. La suite V86 exécute explicitement le test V119 et inclut V273 dans son PYTHONPATH ; attendre le résultat de la CI déclenchée par ce changement avant de valider la livraison. Aucun test local, merge ou déploiement revendiqué. Règles sportives et les 18 circuits intacts ; qualifications Q1/Q2 uniquement.


## Continuité — 28 décembre 2026 — garde API V111

La route `POST /api/new-game/run-season` valide désormais le type du payload JSON immédiatement après décodage et avant le calcul de readiness. Seuls les objets peuvent atteindre cette étape ; les payloads `null`, tableaux et chaînes sont refusés avec HTTP 400. Le test HTTP associé vérifie aussi que le readiness builder n'est pas appelé et qu'aucun fichier n'est créé. Les commits code/test/documentation et l'état CI doivent être relus sur la tête courante avant toute affirmation de validation. Aucun changement de règles sportives ou de paramètres gelés.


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


## Reprise du 28 décembre 2026 — état confirmé après V86 run 52283002077

- Branche PR #165 : `fix/v119-auto-bind-player-setups`, tête `e116dfb6488ad60a980b865bb56dd4bb141eef52`. `main` : `20e4bea032460cbec406626485384d8cc1ffd01d`. PR #165 reste draft/open, non mergée.
- CI V86 run 52283002077 : conclusion `success` sur la tête ci-dessus. La régression V264/V272 et le déclenchement du workflow sur ces dossiers sont validés.
- Manifeste V264 : 126 occurrences non résolues, dont 18 carburants initiaux. Ne pas diminuer ce nombre avant raccord réel et tests.
- V279/V280 carburant sont disponibles sur la branche parallèle `feature/v276-race-fuel-season-launcher`, pas sur la branche PR #165. Leur calcul de base prévoit deux tours de réserve en mode Performance, mais l'application de la règle tactique validée (±1 % de consommation par point d'écart à 75) doit être démontrée dans le calcul initial ET dans la consommation réelle par tour avant intégration. Le code V91 actuel utilise le même `PhysicsConfig` pour chaque voiture ; il faut identifier la source runtime autoritaire de la note tactique et créer un raccord par voiture sans modifier les règles gelées.
- Aucun test local n'est revendiqué. La CI verte ci-dessus ne valide pas le chantier carburant non encore intégré.
- Prochaine action : inspecter les dépendances runtime V39–V53 et le modèle de profil pilote, puis concevoir le raccord tactique par voiture avec tests de consommation et réserve. Ne pas inventer de valeur ni supprimer les champs bloquants V264.
- Aucun merge/rebase/déploiement/paiement. 18 GP, Q1/Q2 uniquement, aucune Q3.


## V282 — audit du champ tactique des profils (28 décembre 2026)

- Le code V91 partage actuellement le même `PhysicsConfig` entre les voitures. L'application de la règle tactique nécessite un réglage de consommation propre à chaque pilote.
- Avant d'injecter ce facteur, V282 inspecte le dataclass V51 et les 18 profils V53 réellement restaurés depuis l'archive runtime du workflow. Le champ n'est pas supposé à l'avance : les candidats et valeurs sont publiés dans les logs CI.
- Après confirmation, appliquer le multiplicateur validé `1 + (75 - tactique) / 100` à la charge de départ et au burn réel de chaque tour. La réserve de course reste de deux tours. Les 18 champs carburant restent bloquants jusque-là.
- Test local non revendiqué ; le workflow V86 doit confirmer l'audit. Pas de modification des règles gelées, pas de fusion/rebase/déploiement/dépense.



### V282 — formule tactique carburant testée, intégration encore à faire

- Helper pur ajouté pour la formule validée `1 + (75 - note_tactique) / 100`, avec validations strictes et tests aux bornes 60/75/100.
- La formule n'est pas encore branchée au moteur V91 ni au calcul de charge initiale V117/V280. Il faut d'abord confirmer le nom exact du champ tactique du profil V51 par l'audit CI, puis appliquer le même facteur à chaque pilote dans la planification et dans le burn de chaque tour.


## Continuité V282 — carburant par pilote et validation API (28 décembre 2026)

- Le champ tactique autoritaire est `DriverProfileV51.tactics`, confirmé sur les 18 profils V53 par l'audit CI. Le multiplicateur validé est `1 + (75 - tactics) / 100`.
- V91 applique la correction au burn réel V40 par voiture, et au calcul de marge de tours. Seul le taux de consommation carburant du PhysicsConfig copié est modifié ; aucune autre caractéristique physique ou sportive ne bouge.
- V282 calcule les charges manquantes par pilote/GP en mode Performance, avec deux tours de réserve et le nombre de tours V272. V119 conserve les charges explicitement fournies et ne mute pas le payload original. Le marqueur 0,1 kg est strictement transitoire en mémoire et remplacé avant V110.
- `prepare_season_plans_v119` est partagé avec l'API V111 `validate-engine-inputs`. Le scénario V257 avec cinq équipes IA est testé avec les 18 charges absentes ; l'API valide sans simuler.
- V264 passe à 108 occurrences non résolues. V118 marque les tours et le carburant disponibles. Le readiness global reste fermé par les chronos de base et la politique d'incidents/Safety Car dynamique ; aucun championnat complet n'est déclaré prêt.
- CI V86 run 52288045999 et run 52288543836 : success, 539 tests, 1 skipped, 17 subtests ; audit GPS V198 success. V235 et V236 success sur la tête fb9b5d9.
- Aucun merge/rebase/déploiement/dépense ; 18 GP, Q1/Q2 uniquement, aucune Q3.


## Continuité V275 — chronos neutres par circuit (28 décembre 2026)

- Source existante : V132 calcule les chronos neutres des 18 circuits depuis les 1 350 portions et les ancres de qualification documentées. Les ancres Hockenheim 2018 Q2 et Nürburgring 2020 Q2 sont conservées distinctement.
- V275 valide l'ordre exact des 18 GP, le statut neutre et la positivité/validité des chronos. V117 attribue à chaque voiture le chrono neutre du GP correspondant ; les anciennes valeurs pilote `base_lap_time_s` ne sont plus utilisées.
- V92 reste l'unique couche qui applique le potentiel moteur/châssis V120. V261 utilise maintenant V92 sur la grille avant la simulation interactive V101.
- V264 passe à 90 champs non résolus : le chrono est disponible au niveau GP. Les notes pilote ne sont pas converties en secondes ; la catégorie rythme individuel reste manquante dans V118.
- Tests ajoutés : V275, V117, V261, V264 et assertion API V111. Le workflow V86 surveille V275/** et exécute le test V275.
- La PR #171 source reste ouverte et en brouillon ; aucun merge/rebase. Aucun Q3, aucun déploiement ou frais.


### Continuité V275 — résultat de régression complet

- V86 run 52291172075 terminé `success` : 546 tests réussis, 1 ignoré, 17 sous-tests réussis ; audit GPS V198 terminé avec succès.
- Le run précédent 52290870476 avait 545 réussis et un seul échec : l'assertion de non-résolus dans le test Safety Car V264 était encore à 108. L'attendu a été corrigé à 90, puis la suite entière est verte.
- La tête de code validée est `36a6ebc175d8f25babb92f6b2171018c3b41f134`; la tête actuelle `4c8018925d1b4b679bd590ffd49d9b1def7ef47d` ajoute uniquement des corrections/clarifications documentaires.
- Le chrono neutre par GP est intégré dans V117 et V261 ; le gain V120 est appliqué une fois via V92. Le rythme individuel pilote reste bloqué par l'absence de calibration traçable note→secondes. V264 : 90 champs non résolus.


## Continuité V283 — expérience pilote isolée

- V283 exécute 18 simulations V86 distinctes, chacune avec un pilote cible en tête et 17 voitures témoins à +10 s/tour. Les entrées de course sont identiques et la graine reste fixe.
- Les 18 chronos isolés sont comparés aux observations V153 en grille complète. Le delta isolé/grille est une mesure de sensibilité aux interactions, pas une causalité de talent.
- Tests CI V86 run 52292088865 : success, 549 passed, 1 skipped, 17 subtests passed ; V198 GPS audit success.
- Code testé : `2812415838bb5d17eab901e6ac82197abeb66821`. Aucun coefficient V4, note pilote, conversion note→secondes ou règle sportive n'a changé. V118 reste bloqué sur le rythme individuel.
- Ne pas confondre l'expérimentation V283 avec une calibration validée ou un chrono officiel des pilotes.


## Continuité V94 — inventaire pneus complet du week-end — 28 décembre 2026

- Le validateur V94 publie maintenant les stocks disponibles par pilote : 6 trains slicks, 3 intermédiaires, 3 pluie. Deux trains slicks restent réservés aux essais, donc quatre slicks au plus sont affectables à la course.
- Les validations de stratégie sèche conservent la règle gelée d'au moins deux composés slicks. Les stocks intermédiaires/pluie sont documentés comme inventaire, pas comme autorisation de les utiliser dans le moteur.
- V91 n'intègre toujours pas la physique intermédiaire/pluie et refuse les conditions humides. Aucune stratégie humide, fenêtre météo ou durée d'arrêt n'a été inventée.
- Le test V94 est déjà exécuté par le workflow V86 ; le résultat doit être vérifié sur le nouveau commit avant de déclarer la livraison validée.
- Aucun merge/rebase/déploiement/dépense ; Q1/Q2 uniquement, aucune Q3.


## Continuité V264 — exposition de l'inventaire pneus V94

- Le manifeste API V264 reprend les stocks V94 par pilote (6 slicks / 3 intermédiaires / 3 pluie, avec 2 slicks réservés aux essais et 4 slicks course).
- Cette intégration rend la règle visible dans les données de nouvelle partie sans la transformer en stratégie d'arrêt. Les pneus intermédiaires/pluie restent non utilisables dans V91 tant que leur physique n'est pas raccordée.
- Le test V264 contrôle désormais les 18 inventaires. Les 90 champs bloquants restent 90 : aucun champ météo, composé de départ, perte pit lane ou stratégie n'a été artificiellement résolu.


## V285 — stratégie pneus joueur, continuité au 28 décembre 2026 14h36

- La branche de travail demeure `fix/v119-auto-bind-player-setups`, PR #165 ouverte et en brouillon. Ne pas fusionner, déployer ou rebaser sans instruction explicite.
- V284 reste un adaptateur de stratégies par GP : il sait valider 18 décisions explicites et construire les plans V117 à partir d'un fournisseur IA injecté. Il ne contient pas encore de politique IA de stratégie d'arrêt en production et V119 ne l'appelle pas encore.
- V285 fournit le validateur public d'une décision individuelle dans V284 et le validateur des 54 fiches de l'écurie joueur : 18 GP × 3 pilotes, avec distance de course V272 et règles slick V94.
- V113 contient maintenant l'éditeur de stratégie pneus : composé de départ, 1 à 3 arrêts, tour et composé après chaque arrêt. Les brouillons incomplets restent locaux ; les choix complets sont sauvegardés dans `player_tyre_strategies_by_gp`. L'API `POST /api/new-game/validate-tyre-strategies` vérifie sans lancer de simulation.
- V264 décrit précisément le périmètre : les trois pilotes joueur sont saisissables/validables ; les 15 adversaires restent sans politique de stratégie pneus. Le manifeste conserve 90 occurrences non résolues.
- CI dédiée V284/V285 [run 52306061371](https://github.com/arnorafter/jeu-f1/actions/runs/52306061371) : 31 tests de stratégie/régression + 4 tests API/UI réussis. Une nouvelle exécution intégrant aussi le test du manifeste V264 est en attente : [run 52306247397](https://github.com/arnorafter/jeu-f1/actions/runs/52306247397).
- Les règles de stock restent inchangées : 6 slicks, 2 réservés aux essais, 4 au maximum en course, 3 intermédiaires et 3 pluie. Aucune valeur de météo, dégradation, tour d'arrêt ou perte voie des stands n'est inventée.
- **Prochaine tâche obligatoire :** établir un véritable fournisseur IA de stratégie course, sans accès aux optima cachés, avec seulement des entrées autorisées. Tant que les critères de choix des composés et tours d'arrêt ne sont pas validés, ne pas inventer d'heuristique de production. Ensuite raccorder les stratégies joueur/IA au lanceur V119 ; météo et perte de voie des stands restent des entrées séparées.
- Aucun pourcentage global ou par bloc n'est recalculé faute de dénominateur validé. Aucun changement de règle sportive, coefficient, pondération, note, calibration ou circuit. Aucun merge, déploiement, paiement ou facturation.


### Confirmation CI finale V285/V264 — 28 décembre 2026, 14h37

- Workflow dédié [run 52306247397](https://github.com/arnorafter/jeu-f1/actions/runs/52306247397), commit testé `fe24a4556193f208ad12e984dea793636099e855` : conclusion `success`.
- **40 tests réussis** couvrant V284, V285, V117, V94 et le manifeste V264 ; **4 tests API/UI réussis** couvrant l'éditeur de stratégie et l'endpoint de validation.
- Le test V264 confirme que les 90 occurrences non résolues sont conservées.
- Les documents de suivi ont été actualisés après le commit testé ; aucun code ni test du périmètre CI n'a changé après cette preuve.
- Prochaine étape inchangée : définir une politique IA de stratégie pneus fondée sur des entrées autorisées et une règle de décision validée, puis raccorder V285 à V119. Ne pas inventer les tours d'arrêt, la météo, la dégradation ou la perte de voie des stands.


## V286 — composition finale préparée des stratégies pneus (28 décembre 2026, 14h42)

- V286 applique les décisions de stratégie pneus sur les plans V103 préparés par V257, sans reconstruire ces plans et sans perdre les pénalités de réglages V253.
- V119 expose désormais l'argument d'injection `opponent_tyre_strategy_provider`. Lorsque `player_tyre_strategies_by_gp` est présent, V119 exige le parcours V257 et un fournisseur IA explicite, puis appelle V286.
- Le fournisseur IA est appelé 90 fois, une fois par écurie adverse et GP ; il reçoit GP, équipe, ses trois pilotes, tours sourcés V272 et graine technique. Les 324 décisions (54 joueur + 270 adverses) sont validées par V284/V94.
- V117 exige un plan slick sec pour construire les plans de course. V119 n'autorise leur remplacement par les décisions complètes joueur/IA qu'après fourniture des stratégies joueur et du fournisseur IA ; V286 refuse le remplacement par défaut.
- CI dédiée [run 52307267514](https://github.com/arnorafter/jeu-f1/actions/runs/52307267514) : **47 tests réussis** (V284/V285/V286/V119/V117/V94/V264) + **4 tests API/UI réussis**.
- Le serveur V111 ne possède pas encore de fournisseur de production : l'injection Python V119 est testée, mais le lancement HTTP reste fail-closed pour les stratégies pneus tant que la vraie politique IA n'est pas branchée. V254 est uniquement une IA d'essais/réglages, pas une IA d'arrêts pneus.
- Le manifeste V264 reste à 90 occurrences non résolues. Météo, dégradation, perte de voie des stands et physique intermédiaire/pluie restent séparément non raccordées. Aucun arrêt ni composé IA n'est inventé.
- Le relevé précédent V285 est complété : V119 consomme maintenant le payload de stratégie lorsque le fournisseur est injecté. Le point restant est l'implémentation et l'intégration de ce fournisseur IA de course.
- Pas de merge, déploiement, rebase, paiement ou facturation. Aucun changement de règle sportive, coefficient, pondération, note, calibration ou circuit.


### Régression complète V86 après V286 — 28 décembre 2026, 14h44

- GitHub Actions [run 52307267513](https://github.com/arnorafter/jeu-f1/actions/runs/52307267513), commit `e5f047e7987b5bcc5b9f772e8aeb8b47b6f7218f) : **553 tests réussis, 1 ignoré, 17 sous-tests réussis**.
- Le job intégré moteur/Safety Car/V92/V93 est vert ; les sources V190/V192, l'audit GPS ponctuel V198 et l'upload de l'artefact ont aussi réussi.
- Cette régression vérifie le socle historique après le raccord V119/V286. Elle ne remplace pas l'absence de politique IA pneus de production dans V111.


## État courant — V264 stratégie pneus raccordée, 54 dépendances externes restantes — 28 décembre 2026

Le manifeste V264 a été corrigé de façon additive après vérification du code réel : V111 injecte V287 dans V119 pour la validation moteur et le lancement ; V285 valide les 54 choix explicites de l'équipe joueur ; V287 génère les 270 décisions adverses ; V286 construit les plans et PitPlanV91 pour les 18 pilotes et les fait revalider par V284/V94. Les deux champs auparavant bloquants `starting_compound` (18 occurrences) et `pit_plans` (18 occurrences) sont maintenant des statuts conditionnels `player_input_and_ai_policy` et `launcher_strategy_binding`, pas des valeurs par défaut. Le manifeste expose 36 occurrences résolues et 54 restantes.

Les 54 dépendances restantes sont 18 températures d'air, 18 températures de piste et 18 pertes de temps dans la voie des stands. Aucune source météo de course ou calibration pit lane approuvée n'a été trouvée dans le périmètre examiné. Ne pas les remplacer par des constantes, ne pas recycler la météo d'essais libres, ne pas déduire la perte pit lane de la géométrie. Le prochain travail est de rechercher un fournisseur météo de course fiable et une source/calibration pit lane distincte, puis de créer des adaptateurs versionnés et testés. Maintenir le verrou de lancement tant que les données obligatoires ne sont pas réellement fournies.

Tests V264 et endpoint V111 mis à jour pour attendre 54 et contrôler 36 raccordements stratégie. Les tests ne sont pas encore déclarés exécutés sur la tête courante : attendre les workflows GitHub Actions. Aucun changement de règle sportive, coefficient, pondération, note, chrono ou calendrier. Q1/Q2 uniquement ; aucun Q3. Pas de merge/rebase/déploiement ni dépense/facturation.


## Mise à jour V287 — CI complète confirmée — 28 décembre 2026, 14h15

La première politique de stratégie pneus des cinq écuries IA est maintenant codée en V287 et injectée dans V111/V119. Elle produit les décisions adverses par GP et par pilote, puis V286 les compose avec les décisions explicites du joueur ; V284/V94 valident les stratégies et les plans d'arrêts. Le test V287 couvre exactement les cinq équipes adverses, sans inclure l'équipe contrôlée par le joueur.

La baseline V287 est déterministe et n'expose pas d'optimum caché au fournisseur. Ses seuils et fractions de relais sont des heuristiques IA provisoires, pas des règles sportives approuvées ou gelées. Le prochain travail devra les calibrer et intégrer la difficulté adaptative sans modifier les règles, les stocks ni les coefficients validés.

V264 a été corrigé après vérification des raccordements : `starting_compound` et `pit_plans` sont désormais classés comme champs raccordés conditionnellement à la saisie joueur et à la politique IA. Le compteur passe de 90 à **54 champs externes non résolus**, et le manifeste expose **36 champs de stratégie raccordés**. Les 54 champs restants sont exactement 18 températures d'air, 18 températures de piste et 18 pertes de temps voie des stands.

V111 distingue maintenant la validation technique des plans de la disponibilité réelle du championnat : `engine_plans_ready=true`, `strategy_binding_complete=true`, mais `ready_for_simulation=false`. Le verrou de lancement global reste donc actif.

Preuves GitHub Actions sur le commit `ad5f9cd8e75228c21c72b835ef8fe39e0776c15b` :
- [CI stratégie V284/V285/V286/V287/V119/V264/V111 — run 52312159237](https://github.com/arnorafter/jeu-f1/actions/runs/52312159237) : **53 tests + 5 tests API/UI réussis**.
- [Régression complète V86 — run 52312159229](https://github.com/arnorafter/jeu-f1/actions/runs/52312159229) : **555 tests réussis, 1 ignoré, 17 sous-tests réussis**, audit GPS V198 et artefact publiés.

Audit des dépendances météo : V239 décrit des optima de réglages en conditions WET/SOAKED, pas les températures météo réelles des 18 GP. V272 contient les distances officielles, pas les températures. Aucune source de météo de course ni calibration pit lane approuvée n'a été identifiée dans les fichiers examinés. Ne pas utiliser de constantes, ne pas recycler les données de pratique et ne pas fabriquer les pertes de temps.

Pas de merge, rebase, déploiement, facturation ou dépense. Aucun changement de règle sportive, coefficient, pondération, note, calibration ou circuit. Q1/Q2 uniquement ; aucun Q3.


## V288 — première difficulté adaptative IA (28 décembre 2026, 15h43)

V288 est une livraison additive au-dessus de V287. Les modes sont `easy`, `normal`, `hard` et `adaptive`. En mode adaptatif, le niveau se base exclusivement sur la moyenne des sept attributs publics V53 des trois pilotes de l'équipe sélectionnée par le joueur : gestion pneus, tactique, risque, sec, dépassement, défense et qualification. Seuils : moins de 75 = easy ; 75 à moins de 85 = normal ; 85 ou plus = hard.

V288 ne change que la fenêtre de décision du tour d'arrêt : easy avance le tour de 2,5 % de la distance officielle, hard le retarde de 2,5 %, normal conserve la décision V287. Les composés, le nombre d'arrêts, l'allocation pneus, les règles V284/V94 et les coefficients physiques sont inchangés. Cette adaptation est une première difficulté basée sur le niveau public du roster, pas encore une adaptation dynamique aux résultats de course.

V111 raccorde V288 au précontrôle `/api/new-game/validate-engine-inputs` et au parcours V119 de lancement. Le champ facultatif `opponent_ai_difficulty` accepte les quatre modes ; défaut `adaptive`. Le résultat expose le niveau demandé, le niveau résolu et la moyenne publique. Aucun réglage joueur, résultat, optimum caché, météo ou usure n'est transmis à l'IA.

Sur le commit `6ecbee129890cca8d05605825a3bab68307b4211`, la CI stratégie V288 [run 52318379952](https://github.com/arnorafter/jeu-f1/actions/runs/52318379952) a passé **58 tests stratégie/régression et 5 tests API/UI**. Une assertion supplémentaire a été ajoutée ensuite afin de prouver que easy et hard changent effectivement les tours d'arrêt tout en gardant les mêmes composés et le même nombre d'arrêts ; sa CI doit être contrôlée. La régression V86 [run 52318356315](https://github.com/arnorafter/jeu-f1/actions/runs/52318356315) était encore en cours lors de la mise à jour précédente.

La suite devra traiter séparément l'adaptation en cours de saison, seulement lorsque le moteur fournit des résultats observés et vérifiables. Ne jamais inventer un classement ou des performances pour ajuster l'IA. Les 54 champs météo/pit lane restent bloquants ; aucun lancement, fusion, rebase, déploiement ou paiement n'est effectué.


### Complément V288 — interface et garde de compatibilité

V113 présente désormais le sélecteur de difficulté des cinq écuries adverses (adaptatif par défaut, facile, normal, difficile), restaure ce choix depuis le brouillon local et l'inclut dans le payload sous `opponent_ai_difficulty`. README V288 décrit ce raccordement.

Un premier raccord V111 avait construit V288 même pour les prévalidations historiques sans stratégie pneus et provoquait trois régressions HTTP. Correction : le fournisseur V288 est créé uniquement si `player_tyre_strategies_by_gp` est explicitement présent ; le rapport n'est renvoyé que lorsque V288 a réellement été appelé. Cela conserve les anciens parcours V119 sans exiger une équipe joueur pour une fonctionnalité qu'ils n'utilisent pas.

CI V284 sur le commit `148b4e407db58acdd500d213215426ad92564828` : [run 52319029941](https://github.com/arnorafter/jeu-f1/actions/runs/52319029941), **58 tests stratégie/régression + 5 tests API/UI réussis**, incluant l'assertion de variation effective des tours d'arrêt et le sélecteur V113. Régression V86 [run 52319029781](https://github.com/arnorafter/jeu-f1/actions/runs/52319029781) encore en cours ; ne pas annoncer sa réussite avant résultat. Une précédente exécution V86 sur le commit df07 a échoué sur la construction V288 inconditionnelle, corrigée ensuite.

Aucun merge, rebase, déploiement, facturation ou dépense. PR #165 reste en brouillon. Aucun paramètre sportif ou physique validé n'a été changé.


### Résultat final des CI V288 — 28 décembre 2026

Les deux workflows requis sont maintenant verts sur le code testé au commit `148b4e407db58acdd500d213215426ad92564828` :
- V284/V288 [run 52319029941](https://github.com/arnorafter/jeu-f1/actions/runs/52319029941) : **58 tests stratégie/régression + 5 tests API/UI réussis**. Le sélecteur V113 est inclus dans les tests de page ; les tours d'arrêt varient effectivement entre facile et difficile sans changer composés ni nombre d'arrêts.
- V86 [run 52319029781](https://github.com/arnorafter/jeu-f1/actions/runs/52319029781) : **555 tests réussis, 1 ignoré, 17 sous-tests réussis** ; audit GPS V198 terminé et artefact publié.

L'échec antérieur de la régression V86 sur df07 provenait de la création inconditionnelle du fournisseur V288 pour des parcours sans stratégie pneus. Le raccord V111 a été corrigé pour n'instancier V288 que lorsque le payload contient les stratégies explicites du joueur ; la nouvelle régression complète est verte. Les commits de suivi et documentation ultérieurs n'ont pas modifié le code testé.

PR #165 reste ouverte, en brouillon, et GitHub la signale en conflit (`mergeable_state=dirty`). Ne pas fusionner ni rebaser automatiquement ; aucun déploiement n'a été effectué. La suite prioritaire reste l'adaptation IA en cours de saison fondée sur les résultats réellement observés, puis les 54 dépendances météo/pit lane, sans inventer de données.


## V289 — adaptation des IA à partir des classements déjà observés

V289 ajoute une adaptation séquentielle entre les Grands Prix. V103 appelle le callback avant chaque GP avec uniquement les objets `ClassifiedRaceV95` des courses précédemment terminées. V110 et V119 transmettent ce callback jusqu'au moteur. V111 le construit pour le lancement de saison lorsque le joueur fournit les stratégies pneus.

Les points V95 observés alimentent un classement des six constructeurs. Les ex aequo conservent le même rang. Les quinze pilotes IA reçoivent une nouvelle stratégie V288 pour le prochain GP ; l'équipe classée 1re ou 2e avance ses arrêts d'un tour, celle classée 5e ou 6e les retarde d'un tour, les autres gardent la fenêtre V288. C'est une heuristique tactique d'IA, pas une règle sportive ou un coefficient physique.

Les trois stratégies du joueur sont conservées exactement. Le nombre d'arrêts et les composés des IA sont préservés ; seuls les tours d'arrêt changent. V94 revalide les 18 stratégies. V103 bloque les modifications de la météo, du circuit, des distances, du Safety Car, du roster et des paramètres physiques. Le premier GP utilise V288 seul, faute de résultats antérieurs.

CI ciblée V284/V288/V289 [run 52324539534](https://github.com/arnorafter/jeu-f1/actions/runs/52324539534), commit `b86e529d9c716c8ba9b3b6aa7c2e0005b7aacbd4` : **62 tests stratégie/régression + 5 API/UI réussis**. Elle vérifie notamment qu'un classement précédent modifie réellement au moins une fenêtre d'arrêt IA, sans changer les choix du joueur ni le nombre d'arrêts.

Régression complète V86 [run 52324317645](https://github.com/arnorafter/jeu-f1/actions/runs/52324317645), commit `c3ae630199676e14e6c0770d38011f9f300692f8` : **561 tests réussis, 1 ignoré, 17 sous-tests réussis**, audit GPS V198 publié. La nouvelle exécution complète incluant le dernier test V289 et le test V110 est encore en cours : [run 52324539463](https://github.com/arnorafter/jeu-f1/actions/runs/52324539463).

Limite connue : le lancement complet reste verrouillé par la readiness V118 ; les 54 champs météo/pit lane ne sont pas encore fournis. Le raccord V289 n'ouvre pas ce verrou. Pas de fusion, rebase, déploiement, facturation ni dépense. Aucun changement de règles sportives gelées.


## Continuité V290 — fournisseur météo de course historique — 28 décembre 2026

- Nouvelle branche additive feature/v290-historical-race-weather depuis la tête de la PR #165 au moment de la reprise ; PR #173 ouverte en brouillon vers fix/v119-auto-bind-player-setups.
- Module V290/race_weather_reference_v290.py : chargement FastF1 de la session R de l'année de référence V272, agrégation médiane des températures AirTemp et TrackTemp appariées, provenance et nombre d'échantillons. Aucune séance d'essais/qualification ni valeur de repli.
- Mapping des 18 GP, y compris Hockenheim 2019 (German Grand Prix) et Nürburgring 2020 (Eifel Grand Prix). Tests dédiés et CI V290 ajoutés.
- Premier run 52325061826 a échoué à la collecte parce que le workflow isolé ne restaurait pas f1_race_physics_v40 requis indirectement par V272. Le workflow restaure désormais les modules runtime depuis F1_Race_Physics_V57_research_package.zip. Run correctif 52325269492 en cours au relevé ; V86 run 52325215933 en cours également.
- Ne pas déclarer les 36 températures résolues avant extraction réelle des 18 sessions et contrôle de complétude. Les 18 pertes pit lane restent distinctes et bloquantes ; ne pas assimiler le temps d'immobilisation au temps de voie des stands.
- Prochaine tâche : obtenir et valider les 18 résultats météo de course, les intégrer à V264/V118 avec provenance ; poursuivre séparément la recherche d'une source de durée de voie des stands couvrant aussi Hockenheim 2019 et Nürburgring 2020.
- Aucun changement des paramètres sportifs/physiques, aucune Q3, aucun merge/rebase/déploiement ni frais. Historique append-only.


## Correctif V290-A — 28 décembre 2026

Le run 52325269492 a révélé une erreur du test mocké : la session FastF1 factice ne fournissait pas la méthode load() que le fournisseur appelle. Le test a été corrigé pour fournir load(**kwargs), commit b49ecf739cba07f78f8e3bf9aff428a330ad81b4. Nouveau run 52325477397 en cours au dernier contrôle, dépendances en installation et tests en attente. Aucun succès de test revendiqué. Les 54 occurrences restent bloquantes tant que l'extraction réelle des 18 sessions météo et la source de 18 durées pit lane ne sont pas validées et intégrées.


## Validation V290 — 28 décembre 2026

Le workflow dédié V290 [run 52325477397](https://github.com/arnorafter/jeu-f1/actions/runs/52325477397) est terminé success : 5 tests réussis en 0,99 s sur le commit b49ecf739cba07f78f8e3bf9aff428a330ad81b4. Les tests sont unitaires avec session FastF1 simulée ; ils ne prouvent pas encore la disponibilité réseau des 18 sessions. La régression V86 [run 52325477246](https://github.com/arnorafter/jeu-f1/actions/runs/52325477246) reste en cours au relevé. Le compteur V264 reste à 54 jusqu'à extraction réelle et intégration des 18 températures air + 18 températures piste ; les 18 pertes pit lane restent séparément bloquantes.


## V290-B — extraction réseau et artefact vérifiable — 28 décembre 2026

La régression globale V86 [run 52325477246](https://github.com/arnorafter/jeu-f1/actions/runs/52325477246) est désormais **success**. La CI V290 [run 52325477397](https://github.com/arnorafter/jeu-f1/actions/runs/52325477397) a validé 5 tests unitaires mockés.

Pour dépasser cette validation simulée, V290/collect_real_race_weather_v290.py tente séparément chacune des 18 sessions de course et écrit artifacts/v290_race_weather_collection.json. Le rapport inclut les succès, erreurs par GP, année, nombre d'échantillons, source et état de complétude. Le workflow téléverse cet artefact même si une extraction partielle échoue.

Commits : script 9dc9686900eb8a6b47450270151d10ae6ff0e300 ; workflow b0be92d6bb50188e6e63805441d878497d0d658a. Attendre la conclusion du run déclenché par ces changements et examiner l'artefact avant toute intégration. Le décompte V264 reste à 54 jusqu'à validation effective et raccordement des 36 champs météo. Les 18 durées pit lane restent bloquantes et ne doivent pas être confondues avec les durées d'immobilisation.

Ne pas fusionner/rebaser la PR #173, ne pas déployer, ne pas activer de facturation. Aucune modification des règles gelées ; 18 GP, qualifications Q1/Q2, jamais Q3.


## V291 — contrat de perte de temps pit lane

V91 ajoute par arrêt le champ pit_lane_loss_s puis tyre_change_s. Il faut donc fournir une perte distincte du changement de pneus. OpenF1 définit lane_duration comme le temps passé dans la voie des stands et stop_duration comme le temps d'immobilisation ; ce dernier n'est disponible qu'à partir du GP des États-Unis 2024. FastF1 fournit PitInTime/PitOutTime mais avertit que les horodatages sont reconstruits et non garantis à la milliseconde. Les rapports FIA/Paddockwise fournissent des temps d'arrêt, de passage ou des cumuls, pas directement la perte nette par rapport à un passage équivalent sur piste.

La décision et les références sont consignées dans V291/README_V291.md (commit 23620dfc3f67aa6207eb99a0b0327eaf4a48da4e). Ne pas assimiler une durée entrée-sortie à pit_lane_loss_s et ne pas double-compter le service pneus. Les 18 valeurs restent non résolues tant que le calcul net et sa couverture historique ne sont pas vérifiés.

La collecte météo réelle des 18 sessions tourne dans GitHub Actions : run 52325994524. Tests V290 terminés avec succès ; extraction réseau toujours en cours au dernier relevé. Artefact à examiner avant intégration.


## V290-C — échec confirmé de la collecte réelle et correction CI — 28 décembre 2026

L'artefact #18062787195 du run 52325994524 a été téléchargé et inspecté. Il contient les 18 GP, mais **0/18 succès et 18 DataNotLoadedError** après `Session.load`. Le premier workflow était vert uniquement parce qu'il tolérait ces erreurs et téléversait le rapport ; il ne prouvait pas que les températures étaient récupérées.

Le contrôle public du 28/12/2026 confirme un problème d'accès à la source FastF1 : issue #978, https://github.com/theOehrly/Fast-F1/issues/978, rapporte des HTTP 401 de l'archive F1 et un miroir incomplet. OpenF1 (https://openf1.org/ et https://openf1.org/docs/) fournit la météo historique à partir de 2023 uniquement ; insuffisant pour les références allemandes Hockenheim 2019 et Nürburgring 2020. Pas de remplacement par température de sol/climatologie.

Le collecteur V290 a été modifié pour échouer si le rapport n'est pas complet (commit 0299ad580234a2c67a17cf45065ebe84ff6a3e8f), tout en gardant l'artefact de diagnostic. V86 du commit antérieur a passé (run 52325967543). Attendre le nouveau run et son artefact avant toute autre intégration. V264 reste à 54.

## V290-C — diagnostic d'extraction et tentative de correction FastF1

L'artefact de collecte du run 52332227472 a été téléchargé et lu : 18/18 erreurs DataNotLoadedError. Les logs complets identifient la cause : FastF1 3.10.0 déclenche un flux d'authentification F1, puis les endpoints échouent à charger les données, dont la météo. Il ne s'agit pas d'une erreur de calendrier ou de médiane.

Le workflow épingle maintenant FastF1 3.8.3 et pandas <3, et l'adaptateur demande uniquement les données météo. Commits : d7092b808b4062be4063428dd357cbc2ca1f5cbc et d6fa648fe298dc1fc7f34da55877c86d8b5279de. Runs à examiner : 52333095558 (V290) et 52333095454 (V86). Attendre les résultats et le nouvel artefact avant de compter une seule température comme résolue. V264 reste à 54.


## V306 — support géométrique complet 18 GP, sans imputation télémétrique — 28 décembre 2026

Le classeur Library `Calcul_geometrie_portions_18_circuits_v1.xlsx` a été retrouvé, matérialisé et vérifié par SHA-256 (`91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`), identique à l'empreinte citée par V178. Il contient les 18 circuits officiels et 1 455 portions géométriques. L'écart de longueur maximal est de 0,393 %.

V306 archive les données de synthèse et de portions et contrôle leur correspondance au calendrier V114. Cette couverture géométrique n'est pas une couverture télémétrique : les zones de freinage de 160 m et drapeaux traction sont des estimations structurelles, pas des événements mesurés par tour. La télémétrie V174 reste 11/18 et les sept circuits manquants ne sont pas imputés. Aucun chrono ni coefficient n'est calculé.

Le test V306 est ajouté à la régression V86. Run `52391573209` sur commit `89532a6d0611261305480c83464ff96665920ca8` encore queued au relevé. Attendre son résultat avant toute déclaration de validation. V2 reste sélectionnée comme base de travail, non gelée définitivement ; aucune intégration production, fusion, rebase ou déploiement.


## V307 — provenance primaire des sept trous télémétriques — 28 décembre 2026

Le registre V178 confirme précisément la raison des sept absences V174 : Mexique, Chine, Zandvoort et Australie n'ont pas de car_data de qualifications dans l'archive ; le Brésil n'a que des flux de sprint ; Hockenheim et Nürburgring n'ont pas de flux GPS/car_data continu de qualifications. V178 valide 7 autres circuits sur 42 tours, tous déjà dans les 11 V174 ; cela n'ajoute aucune couverture. Les exclusions V178 d'Abu Dhabi, Imola, Espagne/Barcelone et du dossier Austin/Miami concernent l'alignement ou le mauvais meeting, pas le manque V174.

V307 relit le JSON V178 et vérifie les motifs et le crosswalk des sept absences. V306 a été corrigé pour accepter le signe négatif normal de l'écart de longueur et rejeter NaN/longueurs physiques négatives. V86 run 52395841317 encore en cours sur la correction V306 ; run 52396007683 queued avec V307. Ne pas annoncer la CI verte avant les résultats.

Aucune exposition imputée, aucune seconde calculée, aucun changement de coefficient ou d'intégration moteur. V2 reste la base de travail ; PR #183 ouverte en brouillon et non fusionnée.


## Reprise V308–V311 — état exact au 28 décembre 2026

Les sept expositions absentes du premier diagnostic V174 ont été récupérées dans deux lots additionnels : V308 couvre Hockenheim 2019 (38 tours retenus / 19 pilotes) et Nürburgring 2020 (40 / 20) ; V309 couvre Mexique (40 / 20), Brésil (34 tours secs / 19, 197 tours humides exclus), Australie (38 / 19), Zandvoort (38 / 19) et Chine (40 / 20). V310 consolide les 18 circuits et six expositions FP/FM/VR/VL/AP/AM, ordre calendrier V114. Sa reconstruction et sa régression sont validées par GitHub Actions run 52399043243 : 616 passed, 1 skipped, 51 subtests passed.

La matrice V310 est une matrice circuit × six caractéristiques ; elle ne suffisait pas à elle seule pour équilibrer les 18 pilotes. V311 produit les 324 résultats pilote × GP à partir des notes directes V304 et des événements par tour V310. Contraintes utilisateur à préserver : ignorer l'affinité pilote-circuit ; appliquer chaque événement à 100 % ; aucune compensation additionnelle ; note >75 = gain (delta négatif), note <75 = perte (delta positif) ; additionner les résultats des 18 GP pour chaque pilote ; minimiser l'écart cumulé meilleur-pire, pas une moyenne ni un écart circuit par circuit ; aucune contrainte de somme des coefficients.

Le calcul candidat V311 sur les coefficients V2 actuels donne Jenson Button −4,322210 s, Kimi Antonelli +3,330188 s, spread cumulé 7,652398 s. Il ne reproduit pas l'ancien résultat 0,199 s/GP. Le classeur Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx n'a pas été retrouvé dans la Library ni dans le dépôt. Le résultat 0,199 provenait d'une optimisation de moyennes saisonnières avec contrainte de somme 0,009, contraire à la consigne utilisateur ultérieure ; il reste un repère historique non validé. V3 (VL=0,001 etc.) était une proposition de l'assistant, pas une validation utilisateur.

V311 est un diagnostic et ne change ni les coefficients V2, ni le moteur, ni les règles sportives. Attendre la CI du commit V311 avant de déclarer ce diagnostic reproductible. PR #183 reste brouillon/non fusionnée.


### Correction de statut V311 — CI confirmée le 28 décembre 2026

V86 run 52400285428 sur le commit 99db397960a0f3dfbbb70631a7faa001ae96b3a4 : succès, 621 passed, 1 skipped, 51 subtests passed. V311 ne vérifie plus une somme cible des coefficients ; il exige seulement les six traits. Les coefficients V2 courants ne sont pas modifiés. Tête documentaire actuelle : af46bec354de7f8f692881a27e5938043a03dc16. PR #183 ouverte en brouillon, non fusionnée.


## Reprise V312 — décomposition explicative de la matrice 18 × 18 — 29 décembre 2026

V312 ajoute `pilot_contribution_audit_v312.py` et son JSON généré à partir de V311. Il agrège les contributions des six traits pour chacun des 18 pilotes, puis par GP, et vérifie les 324 paires uniques. Les totaux par trait, pilote et GP doivent se réconcilier exactement avec la matrice V311. Les plages par trait sont non additives et ne servent pas à reconstruire le spread global.

La livraison ne modifie aucun coefficient V2, note pilote, exposition V310, règle sportive ni paramètre de course. Jenson Button et Kimi Antonelli restent les extrêmes V311 ; le spread demeure 7,65239775 s. Le benchmark 0,199 s/GP n'est toujours pas reproduit. V312 est un audit diagnostic uniquement. Le test V312 est ajouté au workflow V86 ; attendre la CI avant de déclarer la validation terminée. Branche `feature/v312-pilot-contribution-audit`, basée sur `feature/v302-readiness-chrono-audit`, sans fusion ni déploiement.


### V312 — correction du test de total et CI — 29 décembre 2026

Le premier test supposait à tort que la somme des deltas des 18 pilotes devait être nulle. Cette propriété n'est pas une règle validée : les notes ne sont pas neutres trait par trait sur l'ensemble du roster. Le test contrôle maintenant uniquement la réconciliation arithmétique entre les agrégats par trait et par pilote. Correctif commit `290d4f9c5a9efebd783fa4aa15b9cf3646155e84`. Workflow V86 push run `52624342979` queued au dernier relevé ; validation en attente.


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


## Reprise confirmée — 30 décembre 2026, 10h53 Europe/Paris

- Branche de travail vérifiée : `feature/v312-pilot-contribution-audit`. PR #184 reste ouverte, en brouillon, non fusionnée et mergeable. Sa base réelle est `feature/v302-readiness-chrono-audit` ; comparaison : 158 commits en avance, 0 en retard.
- V320 : les 18 valeurs pit lane sont raccordées à V117 ; les entrées explicites restent prioritaires. V264 rapporte 0 champ non résolu dans le contrat V117, sans lever le verrou global V118.
- Correction de provenance : l'URL officielle Nürburgring 2020 pointe maintenant sur l'événement Eifel et un test dédié protège ce lien. Commits `6cce6687` et `a180a387`.
- Validation sur la tête code `a180a387` : V86 run 52724837375 **success** (658 passed, 1 skipped, 60 subtests) ; V235 52724837316, V236 52724837499, V284 52724837252, V294 52724837202, V290 52724837234 et V295/V296 52724837329 **success**.
- Audit GPS V198 : 48 candidats sur 18 circuits ; 35 comparaisons point par point, 23 accords, 12 désaccords ; 12 événements sans centerline et 5 sans tour apparié ; aucun dépassement confirmé. Résultat diagnostique uniquement, aucun calibrage ni promotion de dépassement.
- V118 demeure non prêt : `driver_pace` et `incident_policy` manquants ; géométrie, réglages, stratégie pneus et météo/Safety Car partiels. V113 ne génère pas encore le payload V117 complet.
- Q1/Q2 uniquement : les règles de progression (effectifs retenus/éliminés, durées, traitement des chronos) ne sont pas trouvées dans les spécifications présentes. Ne pas inventer ces règles et ne jamais introduire Q3.
- PR #184 : description actualisée pour inclure V317/V320, les validations et les limites fonctionnelles. Aucun merge, déploiement, paiement ou dépense.

## Dépendances de fusion vérifiées — 30 décembre 2026

La PR #184 ne cible pas directement `main` ; elle est empilée sur une chaîne de branches :
`#175 (V293) → #176 (V294) → #177 (V295) → #182 (V321) → #183 (V302) → #184 (V312–V320)`.
Chaque PR cible la branche de tête de la PR précédente. #175, #176, #177, #182 et #183 sont encore ouvertes en brouillon ; #182 et #183 sont non fusionnables à l'instant du contrôle. Une fusion isolée de #184 ne livrerait pas le travail sur `main`. Ne pas retargeter, rebaser ou fusionner la pile en bloc ; traiter les dépendances dans l'ordre, avec validation CI sur chaque nouvelle tête.

## Correctif amont météo historique — 30 décembre 2026

- Décision utilisateur : l'historique météo réel n'est pas requis pour le jeu. Sur la branche parente #177 `feature/v295-season-rain-integration`, le workflow V290 ne requiert désormais plus la collecte réseau des 18 sessions ; le test V290 reste obligatoire. La météo de jeu reste procédurale V292/V293.
- Commit `3ad8a08a5bd077123461810d3f3d9a182b322bc3`. V290 run 52725764354 **success** ; V235 52725764216, V236 52725764283, V284 52725764388, V294 52725764396 et V295/V296 52725764260 **success**. V86 run 52725764219 encore en cours au dernier contrôle.
- La pile de PR demeure divergée : #182 par rapport à #177 = +27/-14 ; #183 par rapport à #182 = +123/-8 ; #184 par rapport à #183 = +162/-0. Les PR parentes #175/#176/#177/#182/#183 restent ouvertes en brouillon. Ne pas rebaser, retargeter ni fusionner automatiquement.
- Aucun déploiement, paiement ou dépense. Aucune règle sportive, donnée gelée ou calibration de course modifiée.

## Clôture de la validation CI parente #177 — 30 décembre 2026

Sur la tête `3ad8a08a5bd077123461810d3f3d9a182b322bc3` de `feature/v295-season-rain-integration`, les sept workflows sont maintenant tous **success** : V86 run 52725764219 (579 tests réussis, 1 ignoré, 22 sous-tests), V235 52725764216, V236 52725764283, V284 52725764388, V290 52725764354, V294 52725764396 et V295/V296 52725764260. La collecte météo historique réelle est facultative et ne bloque plus la CI ; les tests du contrat V290 restent exécutés.

V198 confirme 48 candidats, 35 comparaisons point par point (23 accords, 12 désaccords), 12 événements sans centerline et 5 sans tour apparié ; aucun dépassement confirmé. Diagnostic seulement, aucune promotion de passage ni modification physique. PR #177 reste en brouillon, empilée sur #176.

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


## Continuité V329 — contrat V272 contrôlé à la frontière V118 — 31 décembre 2026

La PR #188 ajoute des contrôles défensifs au readiness V118 autour des références V272 : ordre exact des 18 GP, nombre de tours entier dans 3..200, distance et longueur finies et positives (les booléens sont refusés), URL de provenance HTTPS. Les données V272 elles-mêmes ne sont pas modifiées. Tests négatifs ajoutés pour ordre inversé et valeurs invalides. Branche `feature/v329-v118-race-distance-contract-guard`, empilée sur la tête V324 `d7f42601b4e947da22515868fde75446ba4f7bce`. Commits code `e22a0fab78b302c7cad503a7462107af13fd4b35`, tests `5137fbf59f14179f2e9760b91b20c305cb25416b`. PR #188 ouverte en brouillon ; CI pas encore disponible au dernier contrôle, aucun test local revendiqué. Ne pas fusionner avant validation CI et réconciliation de la pile. Aucune règle sportive ni donnée historique modifiée ; Q1/Q2 uniquement, aucun Q3.


### Complément CI V329 — 31 décembre 2026, 02h08

GitHub Actions a créé les runs push V86 #52875887189 et V295/V296 #52875886930 sur le commit de code V329 `5137fbf59f14179f2e9760b91b20c305cb25416b`. Les deux étaient encore en cours au dernier contrôle ; les jobs PR V295/V296 #52875930738 et V294 #52875930739 étaient en file d'attente. Ne pas annoncer la validation tant que les conclusions et l'étape pytest V118 du V86 ne sont pas vertes.


## Exécution V333 — validation du port des URL de provenance V272 — 31 décembre 2026, 06h59 Europe/Paris

- Contrôle initial : dépôt arnorafter/jeu-f1, branche de référence main à 925799f8b631d02aad2c64978b6ee7054daabe3b ; PR #188 ouverte en brouillon, branche feature/v329-v118-race-distance-contract-guard à f0f76b91e205bffd022a68e69b3f80838f978aa5, base V324 à d7f42601b4e947da22515868fde75446ba4f7bce. PR #187 reste ouverte en brouillon, tête V324. Worktree local non exposé par le connecteur.
- CI vérifiée sur f0f76b91 : V86 run 52905700599 success, V295/V296 run 52905700634 success et V294 run 52905700630 success. Étapes de tests intégrés et tests pluie toutes terminées avec succès. Ces runs valident le HEAD antérieur, pas le correctif V333.
- Défaut limite constaté dans V118 : urlsplit().hostname accepte une URL dont le port est syntaxiquement invalide (ex. :bad) ou hors plage (99999), car le champ .port n'était jamais lu.
- Correctif ciblé publié dans V118/f1_new_game_readiness_v118.py : lecture contrôlée de parsed_source_url.port ; un ValueError entraîne le rejet fail-closed. Tests négatifs ajoutés dans V118/test_f1_new_game_readiness_v118.py pour :bad et 99999.
- Commits confirmés : code 72b0e710bcb925fb1c021f95351357ec57fcea4f ; tests d5b1b53558c578b996220079dd56ae51137ad2e1. Les workflows de confirmation doivent encore s'exécuter sur ces nouveaux commits ; aucun test local n'a été exécuté faute de worktree.
- Aucun référentiel V272, nombre de tours, longueur, distance, chrono, coefficient, réglage, stratégie, matrice d'affinités ou règle sportive modifié. Q1/Q2 uniquement ; aucun Q3. Aucun merge, déploiement, paiement, activation de facturation ou moyen de paiement ajouté.
- Prochaine action : vérifier les workflows V86/V295/V296/V294 sur la tête V333 et examiner leurs logs avant toute nouvelle modification.


## Exécution V358/V359 — 31 décembre 2026, 15hxx UTC

- PR #204 / V358 fusionnée dans main, merge commit `4aa5a020f5e96ec578c4a8c067f8431c518560de`. Le workflow post-fusion V358 run 52978150865 est terminé success ; job schema-guard et cinq tests verts.
- Contrôle de continuité : V318 est approuvée et figée ; V319 applique la chronométrie pilote au parcours saison V103 et au parcours live V261. V118 affichait encore `driver_pace=missing`, ce qui était devenu obsolète.
- V359 ajoute un audit fail-closed de la preuve V318/V319 et corrige V118 : `driver_pace=available`, 18 pilotes × 18 GP = 324 couples. R reste exclu.
- PR #205 : https://github.com/arnorafter/jeu-f1/pull/205, ouverte vers main, non fusionnée au relevé.
- Run V86 52978404202 sur le commit code/tests/workflow 77303906c922585c171be4f7d9a37b92f172e6d0 encore en cours ; aucun résultat n'est revendiqué. Aucun test local n'a été exécuté dans un worktree.
- Le readiness global reste false : `incident_policy` demeure manquant et les catégories partielles restent inchangées. Aucun défaut de règle sportive ni calibration ne doit être inventé pour lever ce blocage.
- Prochaine action : vérifier le run 52978404202 et les tests V118/V359, corriger seulement une régression démontrée, puis examiner PR #205 avant fusion.
- Aucun profil, coefficient, association V316, résultat V318, chrono, règle sportive, calendrier ou historique modifié. Aucun déploiement manuel, achat, paiement ou activation de facturation.
- Rapport d'exécution : [V359](EXECUTIONS/V359-2026-12-31.md).


## Continuité — 31 décembre 2026, 16h05 Europe/Paris — V363/V364
- Référence main avant V364 : V363 fusionnée, commit `b5dbbb21a5fa7a643ffb8d7c58219402b7dd3156`. La PR #209 est fermée et fusionnée ; les cinq contrôles de la tête PR V363 sont tous terminés success. Les contrôles post-fusion étaient encore en cours lors du relevé initial.
- V363 confirme que les cinq tracés TUMFTM sont densément échantillonnés ; Imola reste un cas de revue (84 points, segment maximal 427,28 m).
- V364 apporte une comparaison avec la référence FIA 2025 : longueur source projetée 4 907,09 m contre 4 909 m (−1,91 m / −0,039 %). Cela valide seulement la cohérence de longueur globale dans la tolérance de 0,1 %, pas la précision locale.
- Rectification méthodologique append-only : le P95 Imola selon nearest-rank est 241,52 m ; 213,71 m dans la première note V363 résultait d'un index percentile arrondi vers le bas. Ne pas effacer l'ancienne note ; citer cette correction V364.
- Branche active V364 : `feature/v364-imola-length-reference-audit`. Code, six tests, rapport, workflow CI et suivi horaire ajoutés. Validation de la PR à faire sur les nouveaux contrôles avant fusion.
- Prochaine priorité : obtenir et qualifier une source Imola plus dense ou des données géométriques fiables permettant un resampling traçable ; ne pas inventer de points, de largeur ni remplacer V361 avant validation indépendante. Si aucune source exploitable n'est trouvée, conserver le statut REVIEW_REQUIRED.
- Aucun changement des règles sportives, de V115, des chronos, des coefficients, de la physique, des pneus ou du Safety Car. Avancement global maintenu à 87 %. Aucun paiement, facturation ou moyen de paiement.

- CI V364 première exécution run 52987343308 : cinq tests sur six verts ; le test nearest-rank a échoué parce que le fixture était une ligne ouverte et que le segment de fermeture (100 m) était correctement ajouté. Fixture corrigé pour refléter explicitement cette règle ; correctif commit `e4b44a20eeeeb2f6c8da9d83e67d2d0a699b5aee`. Nouvelle CI run 52987444517 en attente au relevé ; ne pas annoncer V364 verte avant son résultat.


## Continuité — 31 décembre 2026, 16h08 Europe/Paris — V364/V365
- V364 fusionnée dans `main` via PR #210 ; merge commit `29b179056f5f6449127f2cef2d371e224b54766b`. Quatre workflows associés au commit de correction V364 sont terminés en succès : V364, V318, V294 et V295/V296.
- La question utilisateur sur le segment de 427,28 m est traitée : un segment aussi long n'est pas un défaut si c'est une ligne droite. V365 mesure le contexte adjacent : index 54, segment précédent 12,63 m, segment étudié 427,28 m, segment suivant 5,98 m ; écarts de cap entrée/sortie 7,96° / 23,35°. C'est compatible avec une ligne droite ou faiblement courbe, mais ne certifie pas l'intérieur du segment.
- Contrôle de provenance : le GeoJSON Imola de often-called-pk/all-f1-tracks-gps et bacinger/f1-circuits a exactement le même SHA blob GitHub `90aebe557a9f37960c612ea341beb143ee30198d`, donc pas de corroboration indépendante. Le catalogue README TUMFTM ne liste pas Imola. La carte FIA fournit la longueur et le tracé visuel, pas des coordonnées détaillées.
- V365 sur `feature/v365-imola-long-segment-context-audit` : module, cinq tests, workflow CI et rapport ajoutés. La validation CI doit être contrôlée avant fusion.
- Prochaine priorité : rechercher une source Imola indépendante plus dense ou une source géospatiale précise ; ne pas modifier les coordonnées V361, ne pas interpoler de points, ne pas inférer de largeur. Conserver le statut de réserve pour les usages géométriques fins jusqu'à preuve indépendante.
- Aucun changement des règles sportives, coefficients, chronos, V115, physique, pneus ou Safety Car. Avancement global maintenu à 87 %. Aucune dépense ni facturation.


## Complément de continuité — 31 décembre 2026 — localisation Imola V365

- La question de localisation du segment de 427,28 m est maintenant traitée par chaînage : index 54, début à 2 923,66 m (59,58 %), fin à 3 350,94 m (68,29 %), extrémités GPS [11.711708, 44.340724] et [11.717065, 44.340749].
- Comparaison avec la carte FIA 2024 : il se situe très probablement sur la longue portion après Acque Minerali qui mène vers Variante Alta. Il ne s'agit pas du Tamburello, juste après la ligne de départ.
- L'identification reste cartographique et indicative : aucune carte consultée n'est une couche SIG géoréférencée de points de virage. Ne pas conclure que la courbure intérieure est nulle. Ne pas modifier V361, interpoler ou inventer des points/largeurs sans source indépendante.
- PR #211 / V365 reste ouverte jusqu'à vérification de toutes les CI requises. Avancement global maintenu à 87 %. Aucun changement des paramètres sportifs, V115, chronos, coefficients, physique, pneus ou Safety Car ; aucune dépense ou activation de facturation.


## Continuité — 31 décembre 2026, 17h04 Europe/Paris — fusion V365

- Vérification initiale : `main` à `29b179056f5f6449127f2cef2d371e224b54766b` ; PR #211 ouverte, HEAD `9b94bb6ba77a8bd29ad9f9ce9d57808ff19d601f`.
- CI PR #211 vérifiée sur cette tête exacte : V365 run 52994900673 success (tests unitaires et audit), V318 run 52994900689 success, V294 run 52994900671 success, V295/V296 run 52994900745 success. Tous les jobs et étapes de test rapportés sont terminés success.
- PR #211 fusionnée. Commit de merge : `6f2b02349e08a8c9d06b035a2bec83242ad34315` ; ref `main` vérifiée sur ce SHA. Aucun check post-merge n'était encore exposé par la requête de runs push ; ne pas confondre cette absence avec une validation post-merge.
- V365 : segment Imola 54, 427,28 m ; chaînage 2 923,66–3 350,94 m (59,58–68,29 %), extrémités [11.711708,44.340724] → [11.717065,44.340749]. Identification cartographique probable : portion après Acque Minerali vers Variante Alta ; non certifiée par superposition SIG. Aucun point ou largeur inventé, aucune coordonnée V361 modifiée.
- Suite prioritaire : rechercher une source indépendante exploitable, de préférence des coordonnées géospatiales vérifiables et suffisamment denses. Si aucune source fiable n'est disponible, garder V361 en statut de revue et ne pas extrapoler.
- Avancement global inchangé à 87 %. Règles d'affinité, V115, chronos, coefficients, physique, pneus, Safety Car et règles sportives inchangés. Aucun paiement, activation de facturation ou moyen de paiement.


## Continuité V385 — 31 décembre 2026, 22h56 Europe/Paris

- Référence du dépôt vérifiée : main à cf90bb089abe0effa76bb0ecacbba9eeeda72c59 ; branche de référence main. Le connecteur GitHub permet de vérifier les refs distantes, mais ne fournit pas de worktree local à inspecter.
- La pile de dépassement V376–V384 reste en PRs brouillon non fusionnées. V384 est à eb9521219176c881eeef4c3376c323eade7d274d, basée sur V383.
- V385 ajoute un orchestrateur qui exécute les quatre scénarios V384 via V381 → V380 → V383 et collecte le contrôle longitudinal V382. Les résultats QA correspondent aux attentes : intérieur/extérieur réussis ; duel côte à côte non terminé ; tentative avortée non réussie. Retour latéral final à l'offset initial vérifié pour les deux participants.
- CI run 53044760863 : success ; tests V385 et régressions V384, V383, V382, V381, V380 terminés ; compilation réussie. Commit code/workflow testé : 277d658179793e78279fe3b79a0e391d815c1572. Le relevé détaillé est dans SUIVI/EXECUTIONS/V385-EXECUTION-SCENARIOS-DEPASSEMENT-2026-12-31.md.
- PR #234 : https://github.com/arnorafter/jeu-f1/pull/234, brouillon ouvert, base feature/v384-overtake-scenario-library, HEAD e3466a08a413e77f281926927c3b84ca0cfe0a1c. Ne pas fusionner sans autorisation explicite.
- Limite critique inchangée : V380 reste un contrôleur latéral 1D et V383 une approximation par enveloppes circulaires. Ces tests synthétiques ne démontrent pas la position latérale réelle, l'occupation des espaces en virage, la forme/rotation des voitures ni les limites de piste. Ne pas commencer les incidents/pénalités/Safety Car tant que ce verrou de position latérale n'est pas résolu et validé.
- Aucun seuil sportif, coefficient, dimension, règle FIA, paramètre gelé ou résultat antérieur n'a été modifié. Aucun pourcentage global ajouté. Aucun merge, déploiement, paiement ou activation de facturation.


## V386.1 — correction du graining cumulatif (31 décembre 2026)

- Branche `feature/v386-integrated-overtake-tyre-engines`, PR #235 ouverte en brouillon, non fusionnée.
- V386 raccorde les scénarios physiques V385 au contrôle de duel V55 (moteurs V52/V54 d'origine) et à l'état pneu V44 depuis l'archive V57, sans réécrire les modules historiques.
- Correction V386.1 : la perte de graining reste incluse dans `elapsed_s` à chaque tour suivant le tour de l'événement ; `last_lap_s` n'est augmenté que sur le tour où elle apparaît. Les tours antérieurs restent inchangés.
- Test ajouté sur trois tours pour vérifier la propagation cumulative et l'absence de répétition sur le temps au tour ultérieur.
- Commit moteur `ec2845153c6791e3b552eab397a54745ea3ce092`, test `a1df6f64b981341e08428dca0bd91394239f719d`, documentation `5c5071e6fbb25fbdbc64349b72c2aa75ded2cbee`, rapport append-only `9394109fe56f5b21c99e0fffa82c291ae78ecfc9`.
- GitHub Actions push run [53052086820](https://github.com/arnorafter/jeu-f1/actions/runs/53052086820) : success ; 6 tests V386, tests de régression V385 et compilation V377/V380–V386 réussis. Vérifier séparément le run PR du commit final.
- Limite : V386 reste un pont de recherche non intégré à V103/V261/V318/V319. Les fenêtres et gains de dépassement restent fournis de l'extérieur. La validation des positions latérales physiques réelles en virage reste le verrou prioritaire ; ne pas passer aux incidents/pénalités/Safety Car tant que ce verrou n'est pas résolu.
- Aucun coefficient ou règlement sportif modifié, aucun déploiement, aucune dépense ni activation de facturation.


### Confirmation finale V386.1 — CI PR

Le run PR [53052125585](https://github.com/arnorafter/jeu-f1/actions/runs/53052125585) est terminé avec succès. Il couvre le code V386 du commit `a1df6f64b981341e08428dca0bd91394239f719d`, la régression V385 et la compilation. Les commits postérieurs dans la PR sont documentaires (README, rapport d'exécution, continuité et tableau de bord). PR #235 toujours ouverte en brouillon et non fusionnée.


## V387 — 1 janvier 2027 — audit géométrique orienté du duel à deux voitures

- Branche additive \`feature/v387-oriented-duel-envelopes\`, issue de V386. PR #236 ouverte en brouillon vers V386, non fusionnée.
- V387 ajoute un audit SAT de rectangles orientés dans le plan Frenet pour la seule paire attaquant/défenseur désignée. Orientation estimée par différences finies sur les positions synchronisées ; dimensions explicites pour les 18 voitures.
- Cas de test écrits : deux voitures parallèles côte à côte sans chevauchement, centres confondus, sélection de la seule paire, rejet de dimensions manquantes.
- Workflow push du commit moteur/test/doc/CI \`0b009a207eae4cb4f522107e5eb511198b7490c0\` : run 53059409686 observé \`queued\` au relevé. Aucun test déclaré réussi ; attendre le résultat GitHub Actions et corriger toute régression.
- Limites : géométrie Frenet plane, orientation estimée des trajectoires ; pas de courbure géoréférencée, de télémétrie de lacet ni de limites de piste fiables. Ce n'est pas un solveur de contact complet.
- Priorité conservée : crédibilité et géométrie des duels à deux voitures. Les interactions à trois voitures ou plus restent secondaires. Ne pas commencer incidents/pénalités/Safety Car tant que la position latérale physique réelle en virage n'est pas établie.
- Aucun coefficient ou règlement sportif modifié, aucun résultat antérieur remplacé, aucun déploiement, paiement ou activation de facturation.
- Rapport : \`SUIVI/EXECUTIONS/V387-2027-01-01.md\`.


### Confirmation CI V387 — 1 janvier 2027

- Run push 53059409686 sur le commit code/test/documentation/CI \`0b009a207eae4cb4f522107e5eb511198b7490c0\` : conclusion \`success\`.
- Les étapes V387 oriented duel geometry tests, régression V385 et compilation V377–V387 sont toutes confirmées \`success\`.
- Les commits suivants ajoutent uniquement le relevé d'exécution et cette confirmation de continuité. PR #236 toujours en brouillon, sans fusion.


## V388 — 1 janvier 2027 — rejet des orientations dégénérées

- Branche additive `feature/v388-degenerate-heading-guards`, issue de V387 ; PR #236 reste ouverte en brouillon et non fusionnée.
- V387 utilisait une orientation de repli (1, 0) quand les positions ne permettaient pas d'estimer un cap. V388 remplace cette hypothèse silencieuse par un rejet explicite de l'intervalle de position dégénéré.
- V388 rejette également les horodatages non finis avant le calcul géométrique.
- Deux tests négatifs ajoutés ; les quatre tests V387 et la régression V385 restent dans le workflow.
- Aucun coefficient, dimension, seuil SAT, règle sportive ou résultat antérieur modifié. Pas de courbure, de largeur de piste ou de cap télémétrique inventé.
- Rapport : `SUIVI/EXECUTIONS/V388-2027-01-01.md`. CI en attente de confirmation après déclenchement.
- La validation géométrique reste limitée au plan Frenet et à une paire de voitures. Les duels à deux voitures restent prioritaires ; aucun chantier incidents/pénalités/Safety Car n'est repris.
- Aucun merge, déploiement, paiement ou activation de facturation.


### Confirmation CI V388 — 1 janvier 2027

- Run push 53065994694 : success. Le job a exécuté 6 tests V387 (dont les deux nouveaux garde-fous), 6 tests de régression V385 et la compilation V377–V387.
- Le code/tests V388 étaient inclus dans le commit antérieur 2e8741977359afaa53c7217334af55c238976a89 ; le workflow final a exécuté ces sources. Le HEAD documentaire de la PR est f23835de3db907c6f92521ecbb58907587b63bd4.
- Aucun run pull_request distinct sur le HEAD final n'a été retourné ; ne pas le présenter comme une CI PR confirmée.
- PR #237 reste ouverte en brouillon et non fusionnée. Rapport : SUIVI/EXECUTIONS/V388-2027-01-01.md.


## V389 — 1 janvier 2027 — garde d'observabilité du cap

- Le helper V387 acceptait un flux à un seul échantillon en lui attribuant le cap arbitraire (1, 0). Une position isolée ne permet pas d'estimer une direction.
- Nouveau point d'entrée additif V389 exigeant au moins deux positions pour l'attaquant et le défenseur avant d'appeler V387.
- V387/V388 restent inchangées. Aucun paramètre sportif, dimension, seuil SAT, courbure ou largeur de piste inventé.
- CI push run 53072552582 sur HEAD \`838ae7fd772e8d172f7347a252f16e758a518b34\` : success. V389 3 tests, V387 6 tests, V385 6 tests et compilation V377/V385/V387/V389 réussis.
- PR #238 ouverte en brouillon vers V388, non fusionnée.
- Limite maintenue : géométrie Frenet plane, sans courbure géoréférencée, cap télémétrique ni limites de piste réelles.
- Prochaine priorité : trajectoires géométriques réalistes de deux voitures en virage ; ne pas élargir le chantier aux duels à trois voitures ou aux incidents/pénalités/Safety Car.
- Rapport : \`SUIVI/EXECUTIONS/V389-2027-01-01.md\`.
- Aucun déploiement, paiement ou activation de facturation.


## V390 — 1 janvier 2027 — dépistage temporel médian des duels

- Branche additive : feature/v390-midpoint-duel-sweep ; PR #239 brouillon vers V389, non fusionnée.
- V390 insère un échantillon médian linéaire dans chaque intervalle synchronisé des 18 voitures puis appelle V389/V387 pour l'audit SAT de la paire ciblée.
- Test principal : collision au milieu malgré des extrémités d'intervalle dégagées. Autres tests : trajectoire parallèle, timestamps désynchronisés, une seule observation.
- GitHub Actions push run 53079736502 était queued lors du relevé initial ; vérifier sa conclusion avant toute affirmation de réussite.
- Limite : dépistage discret au point médian, pas de collision continue certifiée ; interpolation linéaire non validée comme dynamique véhicule. Aucun paramètre sportif ou dimension modifié.
- Le chantier reste limité aux duels à deux voitures. La géométrie Frenet et l'absence de courbure/limites de piste certifiées demeurent des limites ouvertes.
- Aucun merge, déploiement, dépense ou activation de facturation.


## Correctif V390 — 1 janvier 2027

- Le premier workflow push 53079736502 a échoué car V390 lisait `speed_kph`, champ absent du contrat V377. Le champ réel est `speed_kmh`.
- Correction additive committée dans V390 par `f0f1b9ca39e065f12d18c33e54bc24f15b8623f1`.
- Rapport append-only : `SUIVI/EXECUTIONS/V390-2027-01-01-CORRECTION.md`.
- Revalidation CI du correctif requise ; ne pas annoncer V390 verte avant confirmation.


## Relevé append-only — V391 — 1 janvier 2027

- Nouvelle branche additive `feature/v391-adaptive-duel-sweep`, PR #240 ouverte en brouillon vers V390 ; aucune fusion.
- V391 subdivise chaque intervalle selon le déplacement relatif du duel, avec un pas maximal algorithmique égal à la moitié de la plus petite largeur explicite fournie. Tous les 18 flux restent synchronisés ; l'audit SAT est délégué à V389/V387.
- GitHub Actions run 53091518045 : success sur le commit code/workflow `e877b2b060cbad99edecb972203525248945311d`. Quatre tests V391, régressions V390/V389/V387, V385 et compilation V377–V391 réussis.
- HEAD documentaire PR : `1a9de20a5130c47b9c1e9af3c3025d5826a3485b` ; le rapport de confirmation CI a été ajouté après le commit testé.
- Limite : interpolation linéaire et échantillonnage adaptatif, non certification continue ; yaw télémétrique, courbure réelle et limites de piste absents. Aucun paramètre sportif, dimension de référence ou résultat antérieur modifié.
- Avancement global maintenu à 87 %, delta +0 point. Aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


## Confirmation et portée V392 — 1 janvier 2027

- V392 est un filtre conservatif de dégagement d'intervalles, pas une fonctionnalité de gameplay ni un solveur de collision complet. Son intérêt est d'écarter certains intervalles certifiés dégagés et de laisser les autres « non résolus », sans les déclarer collisions.
- GitHub Actions run 53097904644 : completed / success sur le HEAD V392 `61d7f4a4e7b1f2311b82ebac0624101e8e44ff7c` ; workflow V392 Conservative Swept Clearance.
- Le workflow couvre les tests V392, les régressions V391/V390/V389/V387/V385 et la compilation V377–V392.
- PR #241 reste ouverte en brouillon, non fusionnée. Rapport append-only : `SUIVI/EXECUTIONS/V392-CONFIRMATION-ET-PORTEE-2027-01-01.md`.
- Limites : centres interpolés linéairement ; aucune géométrie réelle du virage, limite de piste fiable, décision de priorité intérieur/extérieur ou attribution de responsabilité. V392 ne lève donc pas le verrou de latéralité.
- Priorité maintenue : rendre crédibles les duels à deux voitures et établir la latéralité physique en virage. Trois voitures ou plus restent secondaires. Ne pas commencer incidents/pénalités/Safety Car tant que ce verrou n'est pas levé.
- Aucun paramètre sportif, résultat antérieur ou règle validée modifié ; aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


## V393 — 1 janvier 2027 — géométrie des duels dans le repère du circuit

- Correction de l'approximation plane de V387–V392 : V393 convertit distance-sur-tour + décalage latéral V377 en positions XY à partir d'une ligne médiane explicite du circuit.
- Le cap est estimé dans le repère XY ; les rectangles orientés sont comparés par axes séparateurs. Le résultat distingue chevauchement longitudinal, latéral et intersection des rectangles.
- Le côté intérieur/extérieur est calculé à partir du sens de courbure fourni par la ligne médiane, en respectant le contrat V377 : décalage positif = droite du sens de déplacement. Si les deux voitures ne partagent pas le même sens de courbure local, le côté reste non résolu.
- Tests V393 : virage gauche, virage droit, chevauchement rectangulaire et rejet des données incomplètes. GitHub Actions run 53101425980 : success sur le HEAD final c6bc3a322fd093beed1d7698aa3b7feb1948c17a. Tests V393, régressions V392/V391/V390/V389/V387/V385 et compilation V377–V393 tous réussis.
- Limite : V393 est un module d'audit autonome, pas encore connecté au moteur de course ni à l'affichage. Le pack V394 fournit 17 centres de piste TUMFTM épinglés avec largeurs et statuts ; seuls Austin et Monza sont acceptés pour pilote selon V136, 14 sont non audités, Abu Dhabi est rejeté et Imola manque.
- Priorité : intégrer des géométries réelles vérifiées par circuit et valider les duels à deux voitures en virage. Aucun chapitre incidents/pénalités/Safety Car avant validation de cette latéralité.
- Rapport : `SUIVI/EXECUTIONS/V393-GEOMETRIE-REPERE-CIRCUIT-2027-01-01.md`.
- Aucun paramètre sportif, chrono, règlement validé ou résultat historique modifié ; aucune fusion, aucun déploiement ni activation de facturation.


## V394 — 1 janvier 2027 — données réelles de centreline et garde-fous qualité

- Import d'un pack de 17 centreline XY et largeurs droite/gauche issus de TUMFTM/racetrack-database, commit source `e59595d1f3573b30d1ded6a08984935b957688e0`, avec attribution et notice LGPL-3.0.
- Correspondance au calendrier : 17 circuits présents ; Imola absent. Abu Dhabi/Yas Marina reste rejeté selon V136 (+5,029 % de différence de longueur et RMSE 23,27 m).
- Statuts conservés sans extrapolation : Austin et Monza `accepted_for_pilot` ; 14 circuits `not_audited` ; Abu Dhabi `rejected_geometry_mismatch` ; Imola `missing`.
- Chargeur V394 fail-closed : chargement par défaut réservé aux deux circuits acceptés ; opt-in de recherche explicite pour les 14 non audités ; refus systématique des géométries rejetées ou manquantes.
- Test d'intégration réel : centreline Monza chargé et utilisé dans V393 avec 18 flux synchronisés.
- GitHub Actions run 53101635432 : success sur commit code/test cb07422842c424caea6039210d8b0f61e50c9ae9. Tests V393/V394, régressions V392/V391/V390/V389/V387/V385 et compilation V377–V394 réussis.
- Le moteur de course n'est pas encore branché à ce chargeur. La validation générale des 18 circuits reste ouverte ; ne pas annoncer la latéralité comme totalement résolue.
- Rapport : `SUIVI/EXECUTIONS/V393-GEOMETRIE-REPERE-CIRCUIT-2027-01-01.md`.


## V395 — 1 janvier 2027 — scénario de dépassement raccordé à la géométrie réelle

- V395 compose V385 (scénario de dépassement), V394 (chargement fail-closed du circuit) et V393 (géométrie XY des deux voitures).
- Les largeurs droite/gauche TUMFTM sont maintenant attachées aux points du centreline. V393 calcule la marge de carrosserie orientée par rapport aux deux bords ; si les largeurs ne sont pas fournies, l'état de piste est inconnu, jamais présumé valide.
- Test Monza : un décalage latéral artificiel de 20 m est détecté hors piste ; un scénario de dépassement V385 passe dans la chaîne V395 sur le centreline Monza réel.
- CI GitHub Actions run 53101815145 : success sur commit 6004da8c704bda05b22f6a3b1540e8842f0d524f. Tests V393/V394/V395, régressions V392/V391/V390/V389/V387/V385 et compilation V377–V395 réussis.
- Le verrou de latéralité n'est pas encore levé pour le jeu complet : seules Austin et Monza ont le statut pilote accepté ; 14 circuits restent non audités, Abu Dhabi rejeté et Imola absent. Le pipeline n'est pas encore branché au moteur de course actif et ne décide pas de la priorité ou de la faute.
- Pas de chantier incidents/pénalités/Safety Car avant validation générale de la latéralité.


## V396 — 1 janvier 2027 — couverture géométrique des 18 circuits

- Branche additive `feature/v396-full-calendar-track-geometry`, créée depuis V393 ; PR à ouvrir en brouillon vers `feature/v393-track-frame-duel-geometry`. Aucun merge.
- Rapprochement des sources V141 (12 centreline), V361 (6 ajouts, dont Imola) et V394 (17 centreline TUMFTM avec largeurs) : les 17 profils XY et largeurs correspondent point par point aux géométries V141/V361 (erreur maximale calculée 0 m).
- Imola n'est donc pas dépourvu de centreline : V361 apporte un tracé alternatif de 84 points, dont le point de fermeture est retiré pour le calcul (83 points uniques). Longueur source 4 907,1 m vs référence V115 4 898,161 m (+0,182 %), mais aucune largeur n'est fournie. Statut recherche uniquement.
- V375 documente le sens de course et l'ordre des points pour les 18 GP. V396 vérifie la présence de ces éléments avant d'exposer une géométrie.
- V115 comparaison de longueur : Abu Dhabi +4,796 % et Zandvoort +1,434 % ; les deux layouts sont bloqués. Abu Dhabi était déjà rejeté par V136 ; Zandvoort devient une anomalie identifiée, probablement une différence de layout/source à réconcilier.
- 15 circuits ont largeur source et écart de longueur <= 1 % ; seuls Austin et Monza conservent toutefois l'acceptation pilote V136. Les 13 autres (Mexico, Canada, Brazil, Australia, Silverstone, Espagne, Autriche, Hockenheim, Nürburgring, Japon, Belgique, Bahreïn, Chine) restent à aligner sur GPS/télémétrie avant toute utilisation production.
- Nouveau module/test : `V396/full_calendar_track_geometry_v396.py`, `V396/test_full_calendar_track_geometry_v396.py`. Nouveau workflow : `.github/workflows/v396-full-calendar-track-geometry.yml`. Rapport : `SUIVI/EXECUTIONS/V396-COUVERTURE-GEOMETRIE-18-CIRCUITS-2027-01-01.md`.
- Premier workflow run 53102239088 échoué sur la première version du workflow (chemins d'import historiques manquants) ; correctif `PYTHONPATH: V360:V362:V375` committé ensuite. Revalider le run 53102256657 avant de confirmer la CI verte.
- Limites maintenues : aucune géométrie rejetée promue, aucune largeur fabriquée pour Imola, pas de validation télémétrique inventée, aucun raccordement au moteur actif sur les 13 candidats. Aucun travail incidents/pénalités/Safety Car avant résolution générale de la latéralité.
- Aucun paramètre sportif, chrono, règlement, affinité ou résultat historique modifié ; aucune fusion, aucun déploiement, aucune dépense ni activation de facturation.


### V396.1 — intégration des contrôles télémétriques V178 — 1 janvier 2027

- L'audit V396 a été enrichi à partir de `V178/seven_circuit_event_validation_v178.json` : 7 circuits ont passé le contrôle synchronisé GPS/car_data (42 tours, RMSE < 10 m) : Bahreïn (6,422 m), Silverstone (5,434 m), Spa/Belgique (4,927 m), Canada (4,586 m), Japon (3,313 m), Monza (3,834 m), Autriche (4,271 m). Monza était déjà pilote accepté V136 ; les six autres restent candidats de recherche, en attente de l'alignement GPS/portions V136 et de la validation des duels V393.
- COTA reste accepté V136 par sa source correcte. La source V178 ayant un dossier Austin qui correspond à Miami est ignorée.
- V178 exclusions conservées : Espagne RMSE 10,972 m ; Imola 88,670 m ; Abu Dhabi 81,959 m ; Brazil données sprint, pas qualifying ; Mexico/Chine/Zandvoort/Australia sans car_data qualifying dans la source V178 ; Hockenheim/Nürburgring sans télémétrie continue. Les diagnostics secondaires V308 pour Mexico/Brazil/Chine/Australia/Zandvoort sont météo non vérifiée et ne valent pas validation qualifying.
- V396 distingue désormais `candidate_raw_telemetry_gate_passed` (6 nouveaux circuits), `candidate_alignment_rejected` (Espagne), `candidate_widths_missing` (Imola), `candidate_not_telemetry_audited` (Mexico, Brazil, Australia, Hockenheim, Nürburgring, Chine), les deux layouts rejetés et les deux pilotes acceptés.
- Tests V396 étendus ; CI run 53102446486 completed/success : https://github.com/arnorafter/jeu-f1/actions/runs/53102446486 . Les runs 53102425992/53102419401 testaient une version de test obsolète (attente 13 candidats) ; le test corrigé du run 53102440130 et le workflow final 53102446486 sont verts.
- Rapport V396 mis à jour. PR #243 reste brouillon, aucun merge/déploiement.


### V397 — 1 janvier 2027 — alignement GPS en pleine résolution

- Deux archives privées du Library et le classeur `Calcul_geometrie_portions_18_circuits_v1.xlsx` ont été matérialisés localement, sans être copiés dans GitHub. SHA-256 enregistrés dans `V397/telemetry_alignment_audit_v397.json`.
- Reprise de la méthode V182 exacte (ICP rigide 2D, 8 orientations, 25 itérations, fit tronqué 85 %, métriques tous points), avec six tours secs de six pilotes distincts et météo vérifiée pour chaque circuit du groupe V182.
- Huit circuits passent : Mexico RMSE max 4,369 m ; Canada 3,839 ; Brazil 3,876 ; Australia 6,481 ; Espagne 7,653 ; Autriche 4,344 ; Chine 5,034 ; Japon 2,316. Couverture min. entre 97,852 et 98,991 %, cohérence directionnelle >=99,714 %, écart longueur <0,4 %.
- Deux rejets : Abu Dhabi RMSE 43,695 m ; Zandvoort 30,949 m (météo non vérifiée). Pas de promotion.
- V178 : Bahreïn, Silverstone, Spa/Belgique, Canada, Japon, Monza, Autriche passés sur 42 tours synchronisés GPS/car_data. COTA et Monza restent pilotes acceptés V136. Union des validations V136/V178/V182 : 13/18 circuits.
- Les cinq bloqués : Abu Dhabi, Zandvoort, Imola (84 points, 88,670 m RMSE V178, sans largeur), Hockenheim (118 points bacinger, sans largeur ni télémétrie qualifying 2024), Nürburgring (131 points bacinger, sans largeur ni télémétrie qualifying 2024). Hockenheim layout GP-Strecke 2002–2019 confirmé historiquement.
- Ajout `V397/telemetry_alignment_audit_v397.json`, tests et workflow. Rapport : `SUIVI/EXECUTIONS/V397-ALIGNEMENT-GPS-18-CIRCUITS-2027-01-01.md`.
- CI V397 run 53103582122 completed/success ; V396 run 53102542727 success. PR #243 toujours brouillon. Aucun merge/déploiement.
- Limite : validation de centerline/alignement GPS uniquement, pas de certification FIA des limites, pas de branchement complet moteur actif ni validation continue entre échantillons. Aucun chapitre incidents/pénalités/Safety Car avant résolution latérale.


### V398 — 1 janvier 2027 — reprise ciblée des cinq circuits bloqués

- Source locale inspectée : `DONNEES_F1_COMPLETES_RESULTATS.zip`. Pour Abu Dhabi 2024 (session_key 9658) et Imola 2024 (9511), GPS location + laps + weather sont présents. Six tours secs de six pilotes distincts ont été sélectionnés avec le filtre V182 (tours valides, 3 secteurs, non pit-out, pluie=0 sur le tour ±30 s, météo proche).
- Abu Dhabi : référence NOR tour 15, 323 échantillons ; les cinq autres tours donnent RMSE 5,739–5,937 m, couverture 98,452–99,381 %, direction 99,689–100 %. Longueur du tour de référence 5 207,604 m vs V115 5 281 m (-1,390 %, statut conditionnel 1–2 %). Ancien bacinger 43,695 m n'est donc pas la dernière preuve : les tours GPS se recoupent bien, mais la longueur/layout et les largeurs restent à régler.
- Imola : référence VER tour 17, 293 échantillons ; les cinq autres tours donnent RMSE 6,500–7,081 m, couverture 98,294–98,977 %, direction 100 %. Longueur 4 850,106 m vs V115 4 898,161 m (-0,981 %). Centreline GPS dense techniquement reconstructible ; largeurs gauche/droite toujours absentes.
- Zandvoort : archive F1Archive 2024 Dutch GP Qualifying confirme 714 620 lignes de télémétrie, 35 731 échantillons par pilote (20 pilotes). L'archive locale n'a pas le flux location, mais météo 79 échantillons et pluie=0 sur toutes les observations. Il faut télécharger les positions F1Archive puis lancer ICP.
- Hockenheim : F1Archive 2019 German GP Qualifying confirme 701 440 lignes, 35 072 échantillons par pilote (20). La géométrie TUMFTM V361 a 914 points avec largeurs. Les fichiers locaux Jolpica ne contiennent que timing ; il faut télécharger les positions F1Archive et aligner.
- Nürburgring : F1Archive 2020 Eifel GP Qualifying confirme 745 660 lignes, 37 283 échantillons par pilote (20). TUMFTM V361 a 1 029 points avec largeurs. Télécharger les positions et aligner.
- Les coordonnées GPS et la télémétrie F1Archive ne sont pas copiées dans GitHub : leur page About précise que disponibilité publique ne vaut pas droit de redistribution. Seules métriques, provenance et URLs sont conservées.
- Nouveaux fichiers : `V398/missing_circuit_recovery_v398.json`, `V398/test_missing_circuit_recovery_v398.py`, workflow `.github/workflows/v398-missing-circuit-recovery.yml`. Rapport `SUIVI/EXECUTIONS/V398-RECUPERATION-5-CIRCUITS-2027-01-01.md`.
- Aucun des cinq circuits n'est promu production ; aucune modification des règles/chronos/coefficients, aucun branchement moteur, aucun merge/deploy. Continuer la géométrie des duels uniquement.


### V399/V400 — 1 janvier 2027 — audit GPS live et géométrie des cinq circuits

- V399 ajoute un client F1Archive read-only avec retries/rate pacing, sélection de tours qualifying secs et ICP rigide 2D indépendant du module V182 (le PR merge-base ne contenait pas V182). Les positions brutes restent en mémoire uniquement ; seuls les agrégats sont sortis en artifact CI 7 jours.
- V399 live audit run 53108385342 success : https://github.com/arnorafter/jeu-f1/actions/runs/53108385342 . Les tests V399 passent également sur le commit 2e11338.
- Abu Dhabi 2024 qualifying : 6 tours secs ; interlap max RMSE 6,014 m, couverture 99,067 %, direction 99,843 %. GPS 5 231,371 m. TUMFTM 1 110 pts + widths : RMSE max 9,472 m, coverage 97,477 %, length 5 546,570 m ; delta -5,683 %, rejet.
- Zandvoort 2024 qualifying : 6 tours secs ; interlap max RMSE 5,818 m, coverage 98,682 %, direction 100 %. GPS 4 211,104 m. TUMFTM 864 pts + widths : RMSE max 4,285 m, coverage 98,958 %, direction 99,814 %, length 4 316,484 m ; delta -2,441 %, rejet. Très bonne concordance spatiale locale mais longueur/layout non réconcilié.
- Hockenheim 2019 qualifying : 6 tours sur 7 candidats ; interlap max RMSE 6,386 m, coverage 98,881 %, direction 100 %. GPS 4 565,444 m. TUMFTM 914 pts + widths : RMSE max 2,567 m, coverage min 99,015 %, direction 100 %, length 4 569,202 m ; delta -0,082 %, **pass geometry gate**. Pilote 16 tour 2 exclu explicitement (coverage 94,639 %), remplacé par pilote 55 tour 11.
- Nürburgring 2020 qualifying : 6 tours secs ; interlap max RMSE 4,197 m, coverage 99,325 %, direction 100 %. GPS 5 085,390 m. TUMFTM 1 029 pts + widths : RMSE max 5,505 m, coverage 99,223 %, direction 100 %, length 5 144,105 m ; delta -1,141 %, conditionnel.
- Imola 2024 local : 6 tours secs ; interlap max RMSE 7,081 m, coverage 98,294 %, direction 100 %, longueur 4 850,106 m vs V115 4 898,161 m (-0,981 %). Centreline dense possible mais aucune largeur gauche/droite vérifiée ; 84-pt candidate antérieure insuffisante.
- Rapport V400 : `SUIVI/EXECUTIONS/V400-AUDIT-GPS-5-CIRCUITS-2027-01-01.md`.
- Résultat : les cinq circuits ont maintenant une preuve GPS multi-tours. Hockenheim passe le gate centreline/longueur TUMFTM ; Nürburgring conditionnel ; Abu Dhabi et Zandvoort rejetés sur longueur/layout ; Imola bloque sur largeur absente. Aucun n'est encore production-ready tant que les duels et limites ne sont pas validés.
- CI V399 run 53108385342 success ; aucun merge/deploy. PR #243 reste draft. Continuer l'intégration Hockenheim puis la réconciliation Nürburgring, sans ouvrir incidents/pénalités/Safety Car.


### V401 — 1 janvier 2027 — Hockenheim passe les premiers duels géométriques 2 voitures

- V400 a fait passer Hockenheim au gate GPS/TUMFTM : six tours secs, 914 points + widths, RMSE max 2,567 m, coverage min 99,015 %, direction 100 %, delta longueur -0,082 %.
- V393 track pack : statut Hockenheim changé de `not_audited` à `candidate_duel_geometry_passed_pending_runtime_validation`. V394 le refuse toujours par défaut ; l'opt-in `allow_unvalidated=True` est obligatoire pour les essais.
- Ajout des scénarios `inside_pass_clearance` et `outside_pass_clearance` à V384, sans modifier les quatre scénarios historiques. Les tests V384 ont été étendus à six entrées.
- V401 intérieur avec marge (-3,0 m) : 5 instants, 0 overlap, contact_free/candidate_accepted vrais, tous les deux dans les limites ; marge SAT minimale +0,890 m ; marge bord min attaquant 2,101 m, défenseur 5,326 m ; sur virage gauche, C00 classé intérieur.
- V401 extérieur avec marge (+3,0 m) : 0 overlap, test passe ; C01 est intérieur et C00 extérieur sur les instants côte à côte d'un virage gauche.
- Contrôle négatif `inside_pass` historique (-2,0 m) : 1 overlap à t=4 s, marge SAT -0,073 m ; candidat rejeté alors que les deux voitures restent dans les limites. Le système détecte donc le contact réel et ne valide pas tous les profils.
- Fichiers : `V401/test_hockenheim_duel_geometry_v401.py`, workflow `.github/workflows/v401-hockenheim-duel-geometry.yml`, rapport `SUIVI/EXECUTIONS/V401-HOCKENHEIM-DUELS-2027-01-01.md`.
- CI V401 run 53108969269 success ; V384/V385 run 53108964964 success après mise à jour des tests des six scénarios.
- Limites : simulation V377 synthétique, 18 voitures / cinq instants, pas trajectoire réelle en course ni swept continuous collision ; moteur actif non raccordé. Hockenheim reste candidat recherche et refusé par défaut dans V394. Ne pas déclarer latéralité résolue globalement.
- Prochaine priorité : Hockenheim sur plusieurs segments et validation continue entre échantillons, puis appliquer le même pipeline au Nürburgring conditionnel.

- Revalidation finale après ajout du contrôle négatif et statut V394 : V401 run 53109155400 completed/success (intérieur clair, extérieur clair, intérieur serré détecté comme collision ; régressions V393/V394/V395 vertes).


### V402/V403 — 1 janvier 2027 — balayage temporel conservateur Hockenheim

- V402 `swept_world_duel_v402.py` consomme les poses XY de V393 et analyse chaque intervalle par segment de déplacement relatif des centres + cercles circonscrits aux véhicules. Intervalle certifié libre uniquement si distance minimale du segment > somme des rayons ; sinon unresolved, jamais assimilé automatiquement à une collision.
- V401 tests Hockenheim réparés/nettoyés et intégration V402 ajoutée. V403 ajoute des tests d'intégration sur Hockenheim réel (centreline TUMFTM candidat), scénarios intérieur clair / intérieur trop serré, vérifie que les intervalles unresolved ne sont pas déclarés collisions.
- Hockenheim inside_pass_clearance, 5 poses / 4 intervalles : aucun overlap échantillonné ; 0–2 s min centres 4,999 m vs rayon somme 4,924 m => certified clear ; 2–4 s 3,000 m => unresolved ; 4–6 s 2,916 m => unresolved ; 6–8 s 6,181 m => certified clear. Total 2 certified clear, 2 unresolved. Le scénario n'est donc pas certifié libre de collision sur toute la durée.
- Cas négatif `inside_pass` conserve un overlap échantillonné et reste rejeté. Test un croisement entre deux poses sans overlap aux extrémités : unresolved, pas faux clear ni fausse collision.
- CI V401 run 53110564766 success ; CI V403 run 53110565044 success. V403 vérifie tests V402/V401/V393/V394/V395 + compilation.
- Rapport : `SUIVI/EXECUTIONS/V402-V403-BALAYAGE-TEMPOREL-HOCKENHEIM-2027-01-01.md`.
- Limites : V402 suppose mouvement relatif linéaire entre poses ; cercles circonscrits très conservateurs ; pas de solveur exact de rectangles en rotation, pas de courbure/accélération bornée entre poses, pas de raccordement au moteur actif. Hockenheim reste candidat recherche et refusé par défaut dans V394. Ne pas déclarer la latéralité globalement résolue.
- Suite : raffinement des intervalles unresolved avec sous-échantillons issus du mouvement intégré / solver continu, puis validation sur plusieurs secteurs Hockenheim. Aucun travail incidents/pénalités/Safety Car.


### V413 — 1 janvier 2027 — garde d'acceptation continue des duels

- V413 ajoute un gate fail-closed entre le résultat échantillonné V395 et le balayage conservatif V404. Un candidat n'est accepté que si chaque intervalle est certifié libre ; un intervalle unresolved bloque l'acceptation.
- Le test d'intégration Nürburgring à 899,44 m confirme un cas important : 0 chevauchement aux poses échantillonnées, mais chevauchement au point milieu dans le modèle interpolé. V413 le rejette explicitement.
- Le probe à 404,94 m conserve 4/4 intervalles certifiés libres et passe le gate V413.
- Tests automatisés V413 et compilation V393/V394/V395/V401/V404/V413 déclenchés par workflow dédié ; résultat CI à confirmer après publication.
- Les scénarios sont synthétiques. Le modèle V404 reste limité à centres linéaires et cap interpolé par arc court ; aucune affirmation de validation sur trajectoire de course réelle.
- Aucun paramètre sportif, dimension, géométrie, résultat antérieur, responsabilité, incident, pénalité ou Safety Car modifié. PR #243 reste en brouillon ; aucun merge/deploy/paiement.


### Confirmation CI V413 — 1 janvier 2027

- GitHub Actions push run [53116014552](https://github.com/arnorafter/jeu-f1/actions/runs/53116014552) : `success`.
- Job `continuous-duel-gate` : tests d'intégration V413 réussis et compilation `V393 V394 V395 V401 V404 V413` réussie.
- Cette confirmation porte sur le commit code/workflow `32963aa3e577cf1172184624e8b4971954ff72bf`. Les deux commits de suivi append-only suivants ne modifient pas le code testé.


### V415 — 1 janvier 2027 — reprise des trois tracés V406 dans le calcul de duel

- L'adaptateur V415 transforme les coordonnées V406 Abu Dhabi/Zandvoort/Imola en géométrie métrique V393 via projection azimutale équidistante locale ; les profils de largeur restent absents.
- Six probes synthétiques (intérieur/extérieur par circuit) passent dans V393 → V404 → V413.
- Résultat : Abu Dhabi 2/2 passes (4/4 intervalles chacun) ; Zandvoort intérieur passe (4/4), extérieur refusé (3/4 libres, 1 unresolved) ; Imola 2/2 passes (4/4).
- Les six scénarios ont zéro overlap échantillonné. Les cinq passes V413 ne sont que des passes de dégagement/contact sous le modèle interpolé et mouvements synthétiques. Aucune validation de trajectoire réelle, aucune marge de bord de piste disponible, aucune acceptation production.
- V415 CI run 53129211425 success ; V403 intégration/régression run 53129211378 success. Le rapport détaillé est SUIVI/EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md.
- Verrou suivant : traiter le cas Zandvoort extérieur non résolu, obtenir des largeurs locales fiables pour les trois circuits et multiplier les secteurs testés. Aucun chapitre incidents/pénalités/Safety Car avant clôture de la latéralité.
- Cumul global inchangé à 87 %, delta global +0 point.


### V416 — 1 janvier 2027 — raffinement temporel Zandvoort extérieur

- Le probe de référence à 2,0 s reste bloqué par V413 (3/4 libres, 1 unresolved).
- Un test complémentaire subdivise les mêmes keyframes synthétiques à 0,5 s (17 poses sur 8 s), sans modifier le gate, les dimensions, les seuils ou le modèle de collision.
- Le raffinement obtient 16/16 intervalles certifiés libres, 0 unresolved et passe V413. Le scénario grossier demeure refusé dans la matrice QA ; aucune fausse promotion du résultat grossier.
- V415 CI run 53129775180 success (tests V415, régressions V413/V404, compilation). Le rapport V415 a été complété avec ce résultat.
- Portée limitée : mouvement synthétique et modèle interpolé seulement ; aucun profil local de largeur ni preuve de trajectoire réelle. Pas de statut production et avancement global inchangé à 87 %.


### V417 — 1 janvier 2027 — couverture de fenêtres séparées sur les trois tracés

- Huit probes synthétiques intérieur/extérieur exécutés sur les fenêtres de virage stables séparées disponibles : Abu Dhabi 1 fenêtre, Zandvoort 2 fenêtres (884,0 m et 2325,5 m), Imola 1 fenêtre.
- Chaque probe : 0 overlap échantillonné, 8/8 intervalles certifiés libres, 0 unresolved, gate V413 accepté. Timeline à 1 s, modèle V404 inchangé.
- La recherche actuelle ne trouve pas deux fenêtres séparées admissibles sur Abu Dhabi ni Imola ; pas de géométrie ajoutée artificiellement. Les résultats restent synthétiques, sans largeur locale ni preuve de limites de piste.
- V415 CI run 53129899793 success ; V403 régression run 53129899804 success, avec tests V403/V405/V415, V404/V402/V401/V393/V394/V395 et compilation.
- Rapport mis à jour dans SUIVI/EXECUTIONS/V415-DUELS-3-CIRCUITS-2027-01-01.md. Aucun circuit promu production, cumul global inchangé à 87 %.


### V418 — 1 janvier 2027 — audit des sources de largeur locales

- TUMFTM `racetrack-database` contient des profils de largeur droite/gauche extraits d'images satellite pour Yas Marina (1110 points) et Zandvoort (864 points, classé DTM par la source). Le README indique que la qualité varie fortement selon les lieux.
- Recalage exploratoire V406/TUM à 300 points : Yas RMS 24,08 m (échelle 0,96996), Zandvoort RMS 11,99 m (échelle 0,99424). Trop élevé pour transférer les largeurs. Ce premier filtre n'est pas un ICP complet ; aucune correspondance de station n'est acceptée.
- Imola : source FIA WEC/ELMS trouvée avec largeur globale 9 m seulement, sans profil local. Interdiction de convertir cette largeur globale en profil constant.
- Aucun CSV tiers importé, aucune largeur injectée, aucune marge de bord produite. V393 reste fail-closed avec marges inconnues.
- Rapport V418 et JSON : `V418/AUDIT_PROFILS_LARGEUR_EXTERNES_V418.md`, `V418/external_track_width_source_audit_v418.json`. Licence TUM LGPL-3.0 et dérivation OSM/ODbL à examiner avant redistribution.
- Aucune promotion production, aucun changement des règles sportives ou de la logique d'incident. PR #243 reste draft, avancement global 87 %.

### V419 — 1 janvier 2027 — Imola : largeur 9 m non constante, source contradictoire

- La fiche ELMS/FIA WEC publie une largeur globale de 9 m, mais Visitare Imola indique une plage de 10 à 15 m. Aucune des deux sources ne fournit de largeur gauche/droite à chaque station.
- Décision obligatoire : ne pas traiter 9 m comme largeur réelle constante. Un scénario uniforme 9 m reste autorisé uniquement pour des tests synthétiques de sensibilité, avec l'étiquette ASSUMED_TEST_WIDTH_NOT_TRACK_PROFILE ; il ne valide jamais les limites de piste.
- Source plage 10–15 m : https://visitareimola.it/eng/enzo-e-dino-ferrari-racetrack/racetrack/?print=print. Source fiche ELMS/FIA 9 m : https://press.fiawec.com/assets/fileuploads/64/2a/642a9e394534c.pdf#page=19.
- Profil local géoréférencé gauche/droite de la configuration automobile exact toujours requis pour produire des marges. En attendant, V393 fail-closed et marges inconnues.
- Addendum intégré à V418/AUDIT_PROFILS_LARGEUR_EXTERNES_V418.md et manifeste JSON associé. Aucun code moteur ou règle sportive modifié ; aucune promotion production ; avancement global 87 %.


### V420 — 1 janvier 2027 — Imola : extraction des métadonnées officielles des virages

- Source : présentation officielle Autodromo « Presentazione MICE Autodromo 2021 », section THE RACETRACK. Le document donne la longueur auto (4 909 m), le sens antihoraire, les 21 virages, les largeurs extrêmes (10 à 15 m) et, pour chaque virage T1–T21, hauteur, longueur et rayon.
- Les 21 fiches ont été structurées dans `V420/imola_official_turn_metadata_v420.json`. Les rayons T9/T16 sont conservés comme variables, sans estimation arbitraire.
- Le test V406 vérifie les 21 virages, leur ordre, les valeurs positives, le sens et l'absence explicite de profil local gauche/droite.
- CI V396 push [53131209254](https://github.com/arnorafter/jeu-f1/actions/runs/53131209254) : success ; le test V406 augmenté et les suites V396/V393/V394/V395/V362/V375 passent.
- Limite : la source n'associe pas chaque virage à une abscisse curviligne sur V361/V406 et ne donne aucun bord gauche/droit par station. Ce pack sert à contrôler/segmenter le tracé, pas à calculer des marges de bord.
- Imola reste bloqué pour la certification des limites. Le scénario uniforme 9 m reste QA synthétique uniquement, jamais profil réel. Aucun changement de code moteur ou de règle sportive ; aucun merge/déploiement ; avancement global 87 %.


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


### V426 — 1 janvier 2027 — correction de compilation CI Imola

- Contrôle du workflow V396 sur HEAD V425 : les tests V422 et V424 étaient présents dans la commande unittest, mais leurs dossiers étaient absents de la commande compileall. Le run précédent 53132081283 était vert (36 tests puis 15 tests), mais ne compilait pas ces deux packages.
- Correction publiée : `V422` et `V424` ajoutés à compileall. Commit `bd6355cd8f319d85d5052ba840244defcae97c94`.
- Rapport détaillé : `SUIVI/EXECUTIONS/V426-CI-COMPILE-IMOLA-2027-01-01.md`.
- Le run post-correction reste à vérifier. Pas de modification du moteur de dépassement, des règles, ni des statuts de circuits. Les limites de localisation et de profils de largeur restent actives. Avancement 87 %.


### V427 — correction effective compileall Imola — 1 janvier 2027
- Relecture du YAML publié : malgré la note V426, compileall omettait toujours V422 et V424.
- Correctif appliqué dans `.github/workflows/v396-full-calendar-track-geometry.yml` : les deux dossiers sont maintenant explicitement compilés.
- Commit : `04401b04ad8af8f2fa6652badabcda5ca1f7a1f0`. Rapport : `SUIVI/EXECUTIONS/V427-CI-COMPILE-IMOLA-2027-01-01.md`.
- Aucun run post-correctif encore retourné au moment du relevé. Pas de validation CI annoncée.
- Le blocage principal demeure : géoréférencement des 19 virages FIA et profils de bords locaux. Aucun changement de règles/moteur, avancement 87 %.


### V428 — candidat géométrique externe Imola — 1 janvier 2027
- RaceTrack Atlas geometry.json fournit un candidat `imola-gp` identifié comme configuration Grand Prix automobile ; le site précise que Variante Bassa moto est exclue et que la pit lane est séparée. Données dérivées OSM, licence ODbL 1.0.
- Relation OSM 9291096 ; way course connu 1025616648 ; pit lane 196368195 ; membres bypass moto exclus : 176764793, 1025616646, 1025616647.
- Longueur candidate 4 904,5 m (-4,5 m / -0,0917 % vs FIA 4 909 m). V361 est à 4 907,091 m (-1,909 m / -0,0389 %). Les deux passent la longueur globale ; cela ne tranche pas la fidélité géométrique. Recalage spatial non calculé.
- Audit et tests fail-closed V428 ajoutés ; workflow V396 inclut V428. Rapport : `SUIVI/EXECUTIONS/V428-CANDIDAT-GEOMETRIE-IMOLA-2027-01-01.md`.
- CI post-V428 non encore vérifiée. Aucune station de virage, largeur locale, marge latérale ou certification duel n'est ajoutée. Avancement 87 %.


### V429 — correction de numérotation Imola — 1 janvier 2027
- Détection d'une collision de version : V428 était déjà utilisé pour Abu Dhabi multi-fenêtres. L'audit Imola a été déplacé sous V429 ; le test Abu Dhabi préexistant est conservé intact.
- Le workflow V396 appelle maintenant `V429.test_imola_external_car_layout_candidate_v429` et compile V429 ; les fichiers Imola ont été supprimés du package V428.
- Rapport : `SUIVI/EXECUTIONS/V429-CANDIDAT-GEOMETRIE-IMOLA-2027-01-01.md`. CI post-correction encore en attente.
- Aucun changement moteur/règles ni certification latérale. Avancement 87 %.


### V430 — Abu Dhabi : rejet de la source TUM Yas Marina — 1 janvier 2027
- Audit du CSV TUM YasMarina (1 110 points) : longueur fermée recalculée 5 546,57 m ; écart +5,029 % vs FIA 2025 (5 281 m). Meilleur recalage circulaire de similarité avec V406 : RMS 23,83 m, échelle 1,02844.
- La source TUM correspond à l'ancienne configuration 2009–2020 (5,554 km / 21 virages), pas au tracé F1 2021-onward (5,281 km / 16 virages). Ses largeurs gauche/droite sont explicitement rejetées pour V406.
- V406 reste candidat centreline (5 292,75 m, +0,223 % vs FIA), sans largeur locale ; marges de bord inconnues.
- Fichiers : `V430/yas_marina_source_rejection_v430.json`, `V430/test_yas_marina_source_rejection_v430.py`. Rapport : `SUIVI/EXECUTIONS/V430-ABU-DHABI-REJET-SOURCE-TUM-2027-01-01.md`.
- CI [53137471382](https://github.com/arnorafter/jeu-f1/actions/runs/53137471382) success : V428/V429/V430, régressions V415/V413/V404 et compileall V393/V404/V413/V415/V428/V429/V430.
- V428/V429 : l'audit de stabilité de latéralité reste actif. La seconde fenêtre de virage Abu Dhabi n'est pas certifiée ; le candidat local échoue au contrôle de stabilité sur toute la phase de chevauchement. V413 certifie l'absence de contact sous son modèle d'interpolation, pas l'identité intérieur/extérieur.
- Aucun profil de largeur importé, aucune marge de bord certifiée, aucun raccordement moteur ni changement de règle sportive. Avancement global 87 %, delta fonctionnel +0. PR #243 reste draft ; aucun merge/déploiement.


### V430 — correspondance WGS84 locale Imola — 1 janvier 2027
- Comparaison de huit points successifs du GeoJSON source V361 avec les coordonnées Atlas `imola-gp`, dans le même ordre : écarts Haversine 1,03–8,91 m, moyenne 4,62 m. Premier point V361 à 1,43 m du marqueur Finish OSM Atlas.
- Portée limitée au premier segment ; aucun recalage global, aucune correspondance de tout le tour, aucun virage T1–T19 localisé, aucune largeur gauche/droite. Pas de certification latérale ni duel.
- Ajout de `V430/imola_initial_segment_coordinate_alignment_v430.json` et test dédié ; workflow V396 inclut V430. Rapport V429 corrigé sur les IDs OSM : relation 9291096 v6 et pit lane 196368195, aucun faux ID de way de course conservé.
- CI post-V430 encore en attente. Avancement global 87 %.

- Validation CI : [V396 run 53137678022](https://github.com/arnorafter/jeu-f1/actions/runs/53137678022) — success ; V430 tests, all geometry regressions and compileall through V430 passed.


### V431 — Imola OSM relation topology
- Relation 9291096 v6, layout automobile `imola-gp`, 32 ways dans l'ordre Atlas. Les 31 jonctions sont exactes par node ID et la boucle se referme sur le nœud initial 4797338707.
- Bypass moto way IDs 176764793 / 1025616646 / 1025616647 et pit lane 196368195 exclus. Le marqueur de départ 5106325593 est conservé comme nœud de jonction du parcours, pas comme segment.
- Ceci ne valide que la chaîne topologique OSM, pas l'alignement global à V361, les stations T1–T19 ou les largeurs. V431 ajouté aux tests/compileall du workflow V396. Avancement 87 %.

- CI V431 : [V396 run 53138569454](https://github.com/arnorafter/jeu-f1/actions/runs/53138569454) — success ; V431 chain tests, geometry regression suite and compileall through V431 passed.


### V432 — Abu Dhabi : centreline OSM actuelle et deux fenêtres latérales — 1 janvier 2027
- Nouvelle source : Race Track Atlas, relation OSM 11378665, snapshot OSM 2026-06-12, centreline Grand Prix actuel 2021+, 351 points fermés, sens antihoraire. Références FIA/Yas Marina : 5 281 m et 16 virages.
- Longueur recalculée : 5 296,915 m (+15,915 m / +0,301 %). V406 : 5 292,744 m (+11,744 m / +0,222 %). Recalage circulaire 400 points : RMS 3,044 m, échelle 1,000317, même sens. Les deux extractions étant OSM-derived, ce résultat est une corroboration de forme et non deux levés indépendants.
- V432 transforme la centreline en géométrie V393 et la rééchantillonne à 10 m sans ajouter de largeur. Deux fenêtres stables ont été retenues à 2 730 m et 5 150 m (séparées de 2 420 m). Quatre probes synthétiques (intérieur/extérieur sur chaque fenêtre, pas de 1 s sur 8 s) : 0 overlap, 0 intervalle balayé non résolu V413, gate V413 accepté, côté intérieur constant sous V429.
- Les marqueurs de virage Atlas sont lap-fraction-derived (0/16 match par nom OSM) ; ils ne sont pas utilisés comme stations FIA exactes.
- **Limite restante :** le centreline ne donne aucun bord de piste ; zéro champ `width` ou `width:*` dans les 38 éléments OSM contrôlés. Aucun profil gauche/droite station par station, aucune marge de bord et aucune limite de piste certifiée. La largeur générale 12 m n'est pas injectée.
- Fichiers : `V432/abu_dhabi_osm_centerline_v432.json`, `V432/test_abu_dhabi_osm_centerline_v432.py`. Workflow V396 : V432 est présent dans triggers, unittest et compileall.
- CI [run 53138886725](https://github.com/arnorafter/jeu-f1/actions/runs/53138886725) — success : 52 tests, 15 tests de régression, compileall V432.
- Rapport : `SUIVI/EXECUTIONS/V432-ABU-DHABI-OSM-CENTRELINE-DUELS-2027-01-01.md`. HEAD `6e22e14193eb70cf23dd8e23ef55c1111599f5b9`. PR #243 reste draft ; aucun merge/déploiement. Avancement 87 %, aucun changement moteur ou règles.


### V434 — alignement complet des centrelines Imola
- Comparaison intégrale WGS84 Track Atlas GP (325 points, commit `2d396b7b67c3195f4bf2c663615e3b134e0d651a`) ↔ V361 (84 points, commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6`), sans recalage : moyennes 1,893 m / 1,913 m ; RMS 2,289 m / 2,271 m ; maxima 5,287 m / 5,014 m ; 407/407 sommets sous 10 m.
- Longueurs mesurées 4 904,629 m / 4 898,212 m, delta 6,417 m. Les 19 marqueurs Track Atlas restent candidats (8 nommés, 7/19 OSM name-match, 12/19 lap-fraction), pas des stations FIA validées.
- Snapshots, JSON métriques, unittest et rapport `SUIVI/EXECUTIONS/V434-ALIGNEMENT-COMPLET-IMOLA-2027-01-01.md` ; workflow V396 étendu à V434. Aucun profil de largeur, aucun duel certifié. Avancement 87 %.


### V435 — Imola mapped barriers/runoff inventory
- Track Atlas surroundings (OSM snapshot 2026-10-05) contient 1 886 features ; extraction des 150 barriers et 14 runoff sand polygons, 164 objets géométriques avec OSM IDs. Distances centreline : 10/150 barriers <10m, 78/150 <20m ; 12/14 runoffs <10m, 14/14 <20m ; minima 6,840m et 6,718m.
- Les murs/clôtures et polygones sable ne sont pas les bords de chaussée ; couche explicitement incomplète, pas de kerbs trouvés. Interdiction de dériver une demi-largeur, une marge ou une latéralité depuis ces objets. Pas de duel certifié.
- Artefacts V435 JSON/test, workflow V396 étendu. Avancement 87 %, moteur/règles inchangés.


### V436 — orthophoto régionale Imola
- Source prioritaire trouvée : Regione Emilia-Romagna, campagne photogrammétrique 2022/23 sur Imola, orthophoto RGB/NIR WMS 20 cm, précision planimétrique attendue ±30 cm (1σ), DTM LiDAR 0,5 m, CC BY 4.0. Page officielle : https://geoportale.regione.emilia-romagna.it/approfondimenti/prodotti-lidar-e-ortofoto ; WMS RGB/NIR référencés dans le rapport V436.
- Récupération WMS non réussie dans cette session : pas de raster, pas de limites asphaltées tracées. C'est un chemin d'acquisition identifié, pas une certification.
- V435 CI run 53141559055 success : tests V434/V435, régressions et compileall passés. Projet 87 %.



### V437 — correction de l'import du type d'incident dans la session live (1 janvier 2027)
- Diagnostic reproductible depuis les logs GitHub Actions du run 53141685086 : cinq tests de session live échouaient avec `name 'IncidentKindV373' is not defined`, tandis que 163 tests et 65 sous-tests passaient.
- Cause : `V261/live_race_session_v261.py` utilise `IncidentKindV373.COLLISION` dans le traitement des incidents mais ne l'importait pas depuis `V373.incident_policy_v373`.
- Correction ciblée : ajout de `IncidentKindV373` à l'import existant, sans modifier les règles, taux, seuils, pénalités ou effets d'incident.
- Commit correctif : `67bdb917206e7d42357d1eef4daeb774ca21f836`.
- Validation déclenchée sur le commit : workflow V373 incident/live race, workflow V295/V296 pluie et régressions géométriques. Résultats encore en cours au moment de cette note ; aucune réussite finale n'est revendiquée.
- Avancement global maintenu à 87 % jusqu'à confirmation des tests et d'un gain fonctionnel validé.


### V437 — Abu Dhabi : choix assumé d'un corridor provisoire pour poursuivre le jeu
- À la demande de l'utilisateur, le niveau de précision est adapté à l'objectif immédiat : tests de duels fonctionnels, pas certification des limites FIA au centimètre.
- Corridor de travail : 12 m nominal, 6 m de chaque côté de la centreline V432, 530 stations à 10 m. Le profil est explicitement étiqueté provisoire/QA-only ; il ne fonde aucune pénalité réelle ni décision officielle de sortie de piste.
- V437 teste quatre probes : deux fenêtres de virage stables × intérieur/extérieur ; chaque probe doit passer V393 (rectangles sans contact), V413 (balayage continu), V429 (identité inside/outside stable) et produire des marges positives pour les deux voitures dans le corridor provisoire.
- Fichiers : `V437/abu_dhabi_provisional_corridor_v437.json`, `V437/test_abu_dhabi_provisional_corridor_v437.py`, rapport `SUIVI/EXECUTIONS/V437-ABU-DHABI-CORRIDOR-PROVISOIRE-DUELS-2027-01-01.md` ; workflow V396 étendu.
- CI V437 à confirmer. Si une assertion échoue, corriger la géométrie/probe sans relâcher les gardes V413/V429. Aucun merge/déploiement ; avancement global 87 % jusqu'à CI verte.


### V439 — Imola raccordé au pipeline de duels avec corridor provisoire (1 janvier 2027)
- Pour ne plus bloquer l'avancement sur l'acquisition raster indisponible, un mode QA/jeu explicitement provisoire est ajouté dans V394 : largeur uniforme 9,0 m (4,5 m de chaque côté), choisie comme enveloppe conservatrice parmi les valeurs publiques contradictoires (guide Autodromo 10–15 m ; fiches ELMS/WEC 9 m).
- Le chargement Imola par défaut reste refusé ; seul `allow_unvalidated=True` permet le corridor `provisional_9m_uniform_corridor`. La note qualité précise que ce n'est pas un profil topographique station-wise ni une certification de limites FIA.
- V395 peut désormais faire passer Imola dans le pipeline de dépassement 2D V393 + balayage continu rectangles V404 avec opt-in explicite. Tests V394/V395 étendus pour charger Imola et exécuter un scénario complet.
- V396 conserve la centreline Imola sans largeur factice. Orthophoto non acquise ; pas de promotion production stricte.
- Rapport : `SUIVI/EXECUTIONS/V439-INTEGRATION-PROVISOIRE-DUELS-IMOLA-2027-01-01.md`.
- Avancement global maintenu à 87 % en attendant validation CI et branchement de cette option dans les scénarios actifs.


### V437 — Abu Dhabi : probes de duels validées sur corridor QA provisoire
- Le run CI 53143627194 a exécuté V437 : 3/3 tests PASS. Quatre probes V393/V413/V429 : deux fenêtres stables, côté intérieur et extérieur ; rectangles sans contact, balayage continu accepté, identité inside/outside stable.
- Marges minimales positives sur le corridor provisoire 12 m : 1,09 m / 1,19 m / 1,32 m / 1,31 m pour les quatre cas. La géométrie centreline est V432, 530 stations à 10 m ; 6 m de demi-largeur de chaque côté.
- Cette approximation est autorisée par l'utilisateur pour poursuivre les tests ; elle ne vaut pas relevé FIA, ni décision officielle de track limits. Ne plus bloquer les tests de duels sur l'absence de frontières au centimètre.
- Le run complet a échoué seulement sur V436 (assertion de statut devenue obsolète après V437) et V438 (égalité exacte de flottants). Les deux tests ont été corrigés. Le run complet suivant doit confirmer la chaîne et compileall.
- Aucun changement moteur ou règles, aucun merge/déploiement. Avancement 87 % en attendant le run complet vert.


### V440 — Abu Dhabi full-lap validation
- Couverture QA ajoutée sur les 16 marqueurs de virage, deux côtés de dépassement par virage (32 probes), plus contrôle de couverture du corridor sur la boucle complète.
- Fenêtres choisies localement à proximité des marqueurs, avec direction gauche/droite vérifiée sur la centreline ; marqueurs lap-fraction non considérés comme apex FIA.
- Chaque scénario doit réussir V393/V413/V429, sans overlap ni intervalle non résolu, et avec marges positives dans le corridor provisoire V437.
- Corridor 12 m toujours QA-only ; aucun usage pour les pénalités réelles ou la certification des limites. Rapport V440 et workflow CI mis à jour.
- Correction du test V436 : clés normalisées `wall_left` et `wall_right`.
- Attendre le CI complet avant de déclarer Abu Dhabi terminé. Pas de merge/déploiement.


### V441 — correction de l'assertion de cardinalité Imola (1 janvier 2027)
- Après correction V437 du champ `distance_m`, le chargement Imola fonctionne mais les workflows V393 et V403 ont échoué sur une assertion de test obsolète : le candidat V396 contient 83 stations, alors que le test V394 attendait 84.
- Correction limitée au test : cardinalité attendue 83 et profils QA droite/gauche de 83 valeurs. Aucune modification des données géométriques V396, aucune station inventée, aucune règle de course ni seuil de duel changé.
- Commit : `cc693c74968335cfca4fdb05eb9a09b8d33c7add`.
- Rapport : `SUIVI/EXECUTIONS/V441-CORRECTION-TEST-IMOLA-83-POINTS-2027-01-01.md`.
- CI post-correction déclenchée ; résultats encore attendus au moment de la note. Abu Dhabi multi-fenêtres a un run réussi sur le commit précédent, mais V440 pleine boucle et la suite globale ne sont pas encore déclarés verts.
- Avancement global maintenu à 87 % jusqu'à confirmation des workflows.


### V442–V443 — profils de jeu Abu Dhabi et Imola
- Le profil Abu Dhabi V442 est désormais chargeable : V223 mouvement + centreline OSM V432 + corridor QA provisoire V437 à 12 m, 6 m par côté. Métadonnées de jeu : 5 281 m FIA, 16 virages, antihoraire, 58 tours.
- Le profil Imola V440 est chargeable : V223 mouvement + V394 géométrie provisoire 9 m, métadonnées FIA 4 909 m, 19 virages, antihoraire, 63 tours.
- Le test Imola a été corrigé pour la cardinalité réelle de 83 points de V396.
- Les duels Abu Dhabi pleine boucle V440 couvrent les 16 virages, intérieur/extérieur (32 probes), avec zéro overlap et zéro unresolved dans le run observé.
- Les profils sont disponibles par loader Python ; aucune intégration d'un menu graphique de sélection n'est annoncée. Les largeurs provisoires servent à la QA/gameplay, pas aux limites officielles ou pénalités.
- Rapport : `SUIVI/EXECUTIONS/V442-V443-PROFILS-JOUABLES-ABU-DHABI-IMOLA-2027-01-01.md`.
- Attendre le workflow complet V396 (incluant V440/V442) avant de déclarer la validation terminée. Aucun merge/déploiement, règles sportives inchangées.


### V465 — détection de présence d'un duel sur les 18 GP (1 janvier 2027)

- Le catalogue V92 contient déjà 18 fenêtres actives. V465 les réutilise au lieu de créer un second catalogue ou de recalculer la réussite d'un dépassement.
- V261 initialise automatiquement V465 pour le GP de la session et enregistre les snapshots de progression synchronisés. Les noms officiels Australia/Brazil sont mappés vers Australie/Brésil dans V92.
- V465 détecte uniquement la présence d'une paire dans la fenêtre ; il publie un flash `OVERTAKE_OPPORTUNITY`, conserve un historique court dans l'état live et ne libère pas l'attente de décision du joueur.
- Règle à conserver : la détection d'un duel ne vaut jamais décision de dépassement réussi/raté. Le calculateur de réussite existant reste inchangé.
- Optimisation des performances : pas de scan avant l'entrée dans la fenêtre ; chaque tour cesse d'être rescanné lorsque les voitures déjà engagées sur ce tour ont franchi la fenêtre. Les nouveaux entrants réouvrent le scan.
- V465 CI run 53210930639 : **success**, 8 tests passés.
- Intégration live : V460 run 53210995846, V373 run 53210995816 et V86 run 53210995864 sont en cours/attente. Les échecs antérieurs V460/V373 du commit précédent sont conservés ; ils ne sont pas considérés comme validés.
- Aucun changement de paramètres sportifs, du calculateur de réussite, des dimensions véhicules, des corridors de piste, des pneus ou de la Safety Car. Aucun merge dans `main`, aucun déploiement.
- Rapport : `SUIVI/EXECUTIONS/V465-DETECTION-DUELS-18-CIRCUITS-2027-01-01.md`.


### Complément V465 — V460 session live validée

- V460 run 53210995846 : **success**, 28 tests + 2 sous-tests passés en 21,31 s. Les deux expirations de tests live observées sur le premier raccordement ne se reproduisent plus après la limitation des scans V465 à la fenêtre active.
- V465 run 53210930639 : **success**, 8 tests passés.
- Les workflows V373 live integration (53210995816) et V86 full regression (53210995864) restent à confirmer. Les anciens échecs sont conservés dans l'historique, pas effacés.
- Ne pas augmenter le pourcentage global avant le retour de V373 et V86.


### Complément V373 — course live réelle à 18 voitures validée

- V373 run 53210995816 : **success**. Les étapes V454, V455, V458, V373 incidents/race-control/pénalités, test de course live réelle à 18 voitures et tests HTTP/API sont toutes réussies.
- V460 run 53210995846 : **success**, 28 tests + 2 sous-tests.
- V465 run 53210930639 : **success**, 8 tests.
- La seule validation globale restante est V86 run 53210995864, encore en cours. Les anciens échecs du commit avant optimisation restent conservés ; les nouveaux runs verts remplacent seulement leur statut de validation, pas leur historique.


### Clôture V465 — détection live sur les 18 circuits validée (1 janvier 2027)

- V465 run 53210930639 : **success**, 8 tests.
- V460 run 53210995846 : **success**, 28 tests + 2 sous-tests.
- V373 run 53210995816 : **success**, course réelle 18 voitures, incidents/race-control/pénalités et HTTP/API.
- V86 run 53210995864 : **success**, dont V332 simulation complète des 18 GP avec toutes les équipes, V342 audit d'identité et V198 audit GPS.
- V295/V296 run 53210995850 : **success**, pluie pleine saison et dashboard.
- V465 est le détecteur de présence d'un duel, pas un calculateur de réussite. Le calculateur existant est inchangé ; aucun résultat de dépassement n'est inféré de la seule présence du duel.
- La première version a exposé deux timeouts live ; l'optimisation de scans par fenêtre/tour les a corrigés. Les anciens runs restent conservés, et les runs verts ci-dessus sont les validations finales.
- Aucune règle sportive, aucun coefficient, aucune dimension véhicule ou largeur de piste modifiés. Aucun merge dans `main`, aucun déploiement, aucune dépense/facturation.
- Pourcentage global maintenu à 87 % ; la livraison V465 clôt ce bloc, pas l'ensemble du jeu.
- Rapport : `SUIVI/EXECUTIONS/V465-DETECTION-DUELS-18-CIRCUITS-2027-01-01.md`.


### V466 — raccordement protégé de la télémétrie latérale (1 janvier 2027)

- V466 relie les snapshots latéraux explicites de V261 au chemin géométrique V464 → V155 → V462, sans créer de nouveau calcul de réussite.
- Garde-fous : 18 voitures exactes, IDs connus, offset latéral signé et fini pour chaque voiture, timestamp valide. Toute donnée absente bloque le transfert.
- V261 tente désormais le transfert automatiquement lorsqu'un ingress V464 est configuré. Le résultat et la raison de non-transfert sont exposés dans `duel_geometry_handoff`.
- Limite constatée : le producteur natif V373 fournit encore des segments longitudinaux sans `lateral_offset_m`. Le pont est prêt, mais le flux natif n'active pas encore la résolution latérale. Aucun côté intérieur/extérieur n'est inventé.
- Aucun coefficient, barème, calculateur V155/V462, règle sportive, dimension ou largeur de piste modifié.
- V466 CI run 53212917441 a échoué à la collecte en raison des chemins d'import historiques absents du workflow. PYTHONPATH corrigé dans le workflow ; run correctif 53212957540 à confirmer.
- V86 run 53212909392, V373 run 53212909377 et V460 run 53212909345 déclenchés sur le raccordement V261 ; résultats à confirmer.
- Avancement global conservé à 87 % ; le raccordement conditionnel ne clôt pas encore la géométrie latérale. Aucun merge dans main, aucun déploiement.
- Rapport : `SUIVI/EXECUTIONS/V466-RACCORDEMENT-TELEMETRIE-LATERALE-2027-01-01.md`.


### Complément de validation V466 — CI ciblée verte

- V466 run 53212957540 : **success**, 9 tests passés (4 tests V466 + 5 régressions V464), 0,15 s.
- Le run 53212917441 est conservé comme échec initial de collecte dû au PYTHONPATH ; le workflow corrigé est vert.
- V460 run 53212992544 : success. V373 run 53212992399 et V86 run 53212992410 : en cours au moment du relevé.
- Cette preuve valide le raccordement conditionnel et le refus propre des snapshots sans données latérales. Elle ne prouve pas encore que V373 produit les offsets latéraux : tâche 56 toujours ouverte, géométrie latérale live non clôturée.
- Avancement global maintenu à 87 %, delta +0. Aucun merge ni déploiement.
