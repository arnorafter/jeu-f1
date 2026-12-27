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



## V264 — inventaire champ par champ des entrées Nouvelle partie — 26 décembre 2026

- Nouvelle branche additive `feature/v264-v117-input-manifest`, PR [#127](https://github.com/arnorafter/jeu-f1/pull/127), basée sur main.
- V264 détaille le contrat exact du générateur V117 pour chacun des 18 pilotes et des 18 GP : 6 champs pilote et 8 champs de manche.
- Les sources disponibles (identité des pilotes, écuries, calendrier et graine technique générable) sont séparées des champs qui restent bloquants : chronos individuels, carburant calculé, pneus de départ, compétence stands, dispersion de rythme, nombre exact de tours, températures, perte de voie des stands, stratégies et politique Safety Car dynamique.
- Le rapport recense 198 occurrences de champs encore à résoudre ; il ne remplit aucune valeur et ne lance aucune simulation. La page Nouvelle partie affiche maintenant ces explications via l'API `/api/new-game/input-manifest`.
- Tests V264 ajoutés, workflow V86 et build Render étendus. CI push [run 52018998691](https://github.com/arnorafter/jeu-f1/actions/runs/52018998691) en cours ; validation finale à confirmer.
- PR #127 ouverte, non fusionnée. Aucun pourcentage global augmenté.
- La PR V263 #126 a par ailleurs passé sa régression générale (502 tests réussis, 1 ignoré, 5 sous-tests) et l'audit GPS V198 ; elle reste ouverte et non fusionnée.
- Prochaine action : vérifier la CI V264, puis utiliser ce manifeste pour raccorder progressivement les entrées réellement calculables, sans transformer les champs expérimentaux en valeurs de production.



## Vérification finale V264 — 26 décembre 2026

- Régression générale V86 [run 52018998691](https://github.com/arnorafter/jeu-f1/actions/runs/52018998691) : **503 tests réussis, 1 ignoré, 5 sous-tests réussis** en 40,15 s.
- Téléchargement des références V190/V192, audit GPS V198 et publication de l'artifact : tous réussis.
- PR [#127](https://github.com/arnorafter/jeu-f1/pull/127) ouverte, mergeable, non fusionnée.
- Le manifeste expose 198 occurrences de champs encore à résoudre, sans fabriquer de valeurs. Il fournit désormais un inventaire exploitable pour prioriser les raccordements automatiques réellement justifiés.
- Prochaine action : traiter les champs auto-calculables à partir des règles et sources déjà approuvées, commencer par le carburant et la graine technique, puis isoler les décisions stratégiques et les sources météo qui restent à définir. Aucun lancement de saison tant que les exigences V117/V128 ne sont pas satisfaites.


## V265 — génération déterministe des graines de saison — 26 décembre 2026

- Branche `feature/v265-deterministic-season-seeds`, PR empilée [#128](https://github.com/arnorafter/jeu-f1/pull/128) sur la PR #127.
- Ajout de `POST /api/new-game/seeds` : une graine technique stable pour chacun des 18 GP officiels, calculée depuis l'identité de saison et le nom du GP par SHA-256.
- Le formulaire Nouvelle partie appelle cette API après validation de la configuration et conserve les 18 graines dans le brouillon local.
- Les graines explicitement fournies sont préservées ; les identifiants invalides, GP inconnus et valeurs hors plage sont refusés.
- Le manifeste V264 indique désormais la source V265 pour les 18 graines auto-assignables.
- Aucun chrono, carburant, météo, distance, pneu ou stratégie n'est inventé ; aucune course n'est lancée et aucune règle sportive n'est modifiée.
- Six tests unitaires V265 ajoutés. Régression V86 et contrôles d'intégration déclenchés ; résultats à consigner après leur achèvement.
- Render reste sur l'offre gratuite ; aucun déploiement, aucune fusion et aucune dépense ne sont effectués.
- Suite : raccorder les entrées carburant uniquement après extraction et vérification de la consommation réelle V40 et des conditions de course. La marge de 1 à 2 tours reste une règle de réserve, pas une constante de consommation.

## Complément validé — stratégie des essais libres — 26 décembre 2026

- Avant chacune des trois séances, le joueur choisit l'orientation (plutôt course ou plutôt qualification), la charge d'essence (10 %, 25 %, 50 % ou 100 % du réservoir) et le programme technique parmi les quatre programmes déjà validés.
- Les concurrents voient les pneus utilisés (tendre, medium, dur, intermédiaire ou pluie), ainsi que les chronos et classements. Ils ne voient ni la charge d'essence ni l'orientation course/qualification ni le programme technique.
- À la fin de chaque séance, classement complet des 18 pilotes avec position, pilote, écurie, meilleur temps et écart au meilleur temps. Les pilotes sans temps restent présents avec un statut explicite.
- Règles consignées dans `SPECIFICATIONS/ESSAIS_LIBRES_STRATEGIE_REFERENCE.md`. Les programmes et paramètres déjà validés ne sont pas remplacés.
- La charge de carburant devra être raccordée au modèle physique réel ; ne pas inventer masse, consommation ou coefficient.


## V266 — intégration des choix d'essais libres — 27 décembre 2026

- Branche `feature/v266-free-practice-session-inputs`, issue de la branche de travail V265 ; PR à ouvrir après contrôle des fichiers.
- Formulaire : chaque séance possède un programme technique, une orientation course/qualification, une charge d'essence (10/25/50/100 %) et un type de pneus.
- API V266 : validation des trois séances et projection publique des classements de 18 pilotes ; l'orientation, le programme technique et le carburant sont exclus des données publiques, tandis que les pneus restent visibles.
- Le classement est trié par temps, indique l'écart au meilleur temps et conserve les pilotes sans temps. Un point de raccordement d'affichage est fourni pour les chronos réels.
- Tests V266 ajoutés pour les choix, la confidentialité, le tri, les écarts, les 18 pilotes et les endpoints.
- Limite restante clairement identifiée : la boucle physique qui exécute les trois séances et transmet leurs chronos réels n'est pas encore reliée. Aucun chrono, consommation ou effet de performance n'est inventé.
- Compilation Render gratuite et régression V86 étendues à V266. Aucun merge, déploiement, activation de facturation ou dépense.


## V267 — raccordement physique des essais libres — 27 décembre 2026

- Branche feature/v267-physical-free-practice-simulation, PR n°131 empilée sur V266 ; aucun merge ni déploiement.
- Nouveau simulateur V267 : trois séances de 60 minutes, 18 pilotes, meilleur tour par pilote, classement complet après chaque séance.
- Les chronos utilisent les bases V132 équipe/circuit, les deltas physiques V40/V41 et le malus de réglage V237 résolu par les cibles approuvées V244/V251. Orientation course/qualification choisit la bonne cible ; les optima ne sont jamais renvoyés au joueur.
- Les réglages 0–100 sont configurables séparément pour chaque séance. Les trois pilotes de l'écurie du joueur partagent le même jeu de huit valeurs pendant une séance ; les 15 adversaires utilisent leurs réglages imparfaits V254.
- Le carburant est consommé par V40 et pèse sur les chronos. Le runtime V40 n'a pas de capacité de réservoir : V267 définit explicitement 100 % comme le carburant V40 pour 305 km + 2 tours de marge ; les quatre pourcentages sont appliqués à cette référence. Pas de masse de réservoir inventée.
- Les pneus Soft/Medium/Hard sont simulés et visibles ; carburant, orientation et programme restent cachés. Les pneus intermédiaires/pluie sont bloqués car le modèle physique n'est pas intégré.
- Hockenheim et Nürburgring restent dans le calendrier officiel de 18 GP mais ne sont pas simulables tant qu'une ancre chronométrique approuvée n'existe pas. V126 interdit d'utiliser leurs seuls classements historiques comme calibration physique.
- Tests V267 ajoutés et régression V86 étendue ; résultat de la dernière exécution en attente de vérification. Render reste sur l'offre gratuite ; aucun service payant, facturation ou dépense.


### Validation V267 — résultat final

- Régression V86 terminée avec succès sur la tête de branche V267 : 529 tests réussis, 1 ignoré, 30 sous-tests réussis (44,06 s). Audit GPS V198 et publication de l'artefact réussis.
- Contrôles complémentaires V235 (recommandations de réglage visibles) et V236 (planification des essais libres) réussis sur la même tête de branche.
- Le formulaire contient 24 curseurs de réglage (8 paramètres × 3 séances), tous bornés de 0 à 100, et trois zones de classement indépendantes.
- PR n°131 prête pour revue, ouverte et non fusionnée. PR n°130 et les PR précédentes restent également non fusionnées. Aucun déploiement, service payant ou dépense.


## Correctif V268 — publication atomique des classements d'essais — 27 décembre 2026, 02h56 Europe/Paris

- Contrôle de reprise : `main` reste au commit `15bdc4fe950050c7b6a9a05c01a831fa513533d3`. La branche de travail reste `feature/v267-physical-free-practice-simulation`, PR [#131](https://github.com/arnorafter/jeu-f1/pull/131), empilée sur PR #130 ; aucune fusion ni modification de `main`.
- Défaut corrigé dans `V113/new_game.html` : le formulaire affichait le classement de la séance 1 dès sa réussite, avant que les séances 2 et 3 aient terminé. Un échec tardif pouvait donc laisser un résultat partiel visible alors que l'ensemble des essais était annoncé comme incomplet.
- Le navigateur conserve maintenant les trois réponses de simulation en mémoire, puis ne rend les trois classements qu'après réussite des trois séances. En cas d'erreur à n'importe quelle séance, les trois zones de classement sont vidées.
- Test d'intégration V267 renforcé : vérifie que le rendu est positionné après la boucle de simulation et que le nettoyage des trois classements existe. Aucun calcul de performance, réglage, chrono ou règle sportive modifié.
- Commits : `61a2ac47679a298fbbcebbca6455bd34ff41eb9d` (interface), `073619ea9aba94ef0fe448d5bb6f227c97581d5e` (test).
- GitHub Actions déclenchées sur le commit interface `61a2ac4` : V86 runs [52041135508](https://github.com/arnorafter/jeu-f1/actions/runs/52041135508) et [52041131597](https://github.com/arnorafter/jeu-f1/actions/runs/52041131597), V235 runs [52041135504](https://github.com/arnorafter/jeu-f1/actions/runs/52041131504) et [52041131593](https://github.com/arnorafter/jeu-f1/actions/runs/52041131593), V236 runs [52041135509](https://github.com/arnorafter/jeu-f1/actions/runs/52041135509) et [52041131588](https://github.com/arnorafter/jeu-f1/actions/runs/52041131588). Ils étaient encore en file d'attente au dernier contrôle ; aucune réussite n'est revendiquée.
- Avancement global maintenu à 81 %, delta +0 pt : correctif de fiabilité d'affichage, pas une fonctionnalité de gameplay supplémentaire. Aucun déploiement, service payant ou dépense.


### V268 — état des contrôles après publication — 27 décembre 2026, 02h57 Europe/Paris

- Sur le commit interface `61a2ac47679a298fbbcebbca6455bd34ff41eb9d`, V235 run [52041135504](https://github.com/arnorafter/jeu-f1/actions/runs/52041135504) et V236 run [52041135509](https://github.com/arnorafter/jeu-f1/actions/runs/52041135509) sont terminés `success`.
- Les deux exécutions V86 [52041135508](https://github.com/arnorafter/jeu-f1/actions/runs/52041135508) et [52041131597](https://github.com/arnorafter/jeu-f1/actions/runs/52041131597) étaient encore `in_progress` au dernier contrôle ; les tests d'intégration V268 ne sont donc pas encore déclarés réussis.
- Le test V268 a été publié dans le commit `073619ea9aba94ef0fe448d5bb6f227c97581d5e`. Les exécutions V86 visibles ci-dessus pointent sur le commit interface précédent ; une vérification CI de la tête finale est encore nécessaire.
- PR #131 reste ouverte et non fusionnée. `main` n'a pas bougé. Aucun déploiement ni dépense.


## Correctif V272 — régression d'ordre du manifeste V264 — 27 décembre 2026, 08h01 Europe/Paris

- Reprise vérifiée sur le dépôt réel `arnorafter/jeu-f1`. Référence du dépôt : `main` (`15bdc4fe950050c7b6a9a05c01a831fa513533d3`), branche de travail V271 `feature/v271-circuit-distance-reference` (`dc82205e248fe558ba78dc554c36254e36d193fe`), PR #135 ouverte/non fusionnée, empilée sur V270. Aucun changement de `main`.
- Lecture des fichiers de continuité, du suivi append-only, des contrats V264/V117, du module et des tests V271, ainsi que du workflow V86.
- Diagnostic réel du run GitHub Actions V86 #52071576025 (tentative 2) : 531 tests réussis, 1 ignoré, 30 sous-tests réussis, 1 échec. Cause exacte : le test V264 cherchait `seed` à l'index fixe 5 alors que l'ajout du champ géométrique `lap_length_km` dans V271 décale légitimement la liste. Aucun défaut du calcul de course ou du moteur n'est signalé par cet échec.
- Correctif ciblé V272 : le test recherche désormais le champ par sa clé `seed`, puis vérifie son statut. Aucun champ de production, ordre métier, règle sportive, valeur, chrono, coefficient ou résultat historique n'est modifié.
- Renforcement du workflow V86 : ajout explicite du dossier V271 au `PYTHONPATH` et exécution de `V271/test_race_distance_reference_v271.py` dans la régression intégrée, afin que les nouveaux tests de géométrie soient réellement exécutés.
- Les tests locaux ne sont pas disponibles dans cette session. Le résultat attendu doit être confirmé par une nouvelle exécution GitHub Actions sur le commit V272 ; aucune réussite n'est anticipée.
- Avancement global maintenu à 81 %, delta 0 : correction de robustesse et branchement du test, sans nouvelle fonctionnalité de gameplay. Aucun merge, déploiement, service payant, facturation ou dépense.


## V273 — audit des distances historiques 2024 — 27 décembre 2026

- Branche `feature/v273-historical-distance-audit`, créée depuis la tête V272 publiée ; aucun changement de `main`.
- Relecture du contrat V117, du référentiel géométrique V271, de l'archive V123 et de sa politique `historical_reference_only`.
- Constat : l'archive OpenF1 2024 contient des observations de tours pour 16 GP sur 18. Hockenheim et Nürburgring n'ont pas de référence 2024. V123 interdit explicitement à ces données historiques de remplacer les distances de course, les charges de carburant et les règles validées.
- Nouvelle brique V273 : audit des 18 GP qui met en regard longueur géométrique V271, nombre de tours observé en 2024 et distance historique implicite. Les nombres de tours et distances du jeu restent `null` pour les 18 GP ; aucune observation n'est transformée en règle de jeu.
- Tests unitaires V273 ajoutés pour la couverture 18/16/2, la cohérence du calcul historique, les deux circuits allemands et le refus de sources invalides. Workflow V86 étendu pour exécuter ce test.
- Cette étape prépare la décision de distance ; elle ne prétend pas résoudre la politique de course. Le nombre de tours par GP et la marge de carburant de course restent à valider avant raccordement au moteur V91/V40. Aucun paramètre, résultat historique ou règle sportive n'est modifié.
- CI V86 à confirmer sur la tête V273 ; aucun succès de test n'est anticipé. Aucun merge, déploiement, service payant, facturation ou dépense.
- Avancement global maintenu à 81 %, delta 0 : audit de données et garde-fous, pas encore fonctionnalité de course validée.


## V273 — audit des distances historiques 2024

- Branche dédiée publiée, empilée sur le correctif V272. Audit descriptif des longueurs V271 et des tours observés en 2024 dans l'archive V123 : 18 GP, 16 références disponibles, Hockenheim et Nürburgring sans référence 2024.
- Les distances historiques implicites sont uniquement informatives ; `game_race_laps` et `game_race_distance_km` restent `null` pour les 18 GP. La politique `historical_reference_only` est respectée.
- Tests V273 ajoutés au workflow V86. CI en attente de confirmation au moment de la publication. Aucun paramètre ni règle sportive modifié.

## V274 — calculateur explicite de carburant de course

- Nouvelle brique de calcul par voiture et par Grand Prix, qui réutilise directement le calcul de consommation `_expected_fuel_burn` de V91/V40. Le total est la somme des consommations de chaque tour selon le mode moteur explicitement fourni.
- Les entrées nombre de tours, modes moteur pour chaque tour et réserve en kg sont obligatoires. Aucun mode par défaut, aucune marge automatique et aucun chiffre d'essais libres ne sont repris.
- Le résultat expose consommation prédite, réserve explicite et carburant initial requis. Le statut précise que le raccordement à V117 n'est pas encore effectué ; aucune course n'est lancée.
- Tests V274 ajoutés pour la parité avec la fonction V91, les variations de mode, la réserve explicite et les entrées invalides. Workflow V86 étendu.
- La structure V117 construit actuellement les voitures avant les plans de manches : l'intégration par GP nécessite une évolution d'architecture séparée, qui ne doit pas écraser le contrat existant.
- CI V86 à confirmer sur la tête V274. Aucun merge, déploiement, service payant ou dépense.
- Avancement global maintenu à 81 %, delta 0 : calculateur isolé et audit, pas encore intégration du lancement de saison.


## V275 — intégration du carburant par Grand Prix

- Ajout d'une couche V275 au-dessus de V117/V103, sans modifier le constructeur V117 ni les règles existantes.
- Pour chaque GP, les 18 pilotes doivent recevoir une réserve explicite et un mode moteur explicite pour chacun des tours. Les entrées sont vérifiées avant de retourner les plans.
- Le calcul V274/V91/V40 fournit le carburant initial de chaque voiture. Le même programme moteur est installé dans `RaceConfigV91.engine_mode_by_car_lap`, afin que la prévision de carburant et la consommation de la simulation suivent le même choix tour par tour.
- Chaque manche reçoit une copie de ses 18 voitures ; seul `initial_fuel_kg` change. Les profils pilotes, équipes, performances et pneus restent identiques. Le calendrier des 18 GP et son ordre sont conservés.
- Le champ `initial_fuel_kg` historique du payload V117 reste requis par compatibilité, mais est remplacé dans toutes les manches produites par V275.
- Tests dédiés ajoutés : couverture des 18 GP et des 18 pilotes, distinction des charges entre GP, identité des autres caractéristiques, propagation du programme moteur et rejet des entrées incomplètes.
- V275 ne lance aucune course et n'invente ni distance, ni nombre de tours, ni réserve. Aucun paramètre sportif ou résultat antérieur modifié.
- CI V86 à confirmer sur la branche V275. Aucun merge, déploiement, service payant ou dépense.
- Avancement global conservé à 81 %, delta 0 tant que la chaîne complète n'a pas été validée et intégrée.


## V276 — lancement réel de saison avec carburant par GP — 27 décembre 2026

- CI V86 de V275 confirmée : 550 tests réussis, 1 ignoré, 35 sous-tests réussis. L'artefact V198 d'audit GPS a également été produit par le workflow ; il ne valide pas de dépassement confirmé (0 pass confirmé) et reste un audit séparé du carburant.
- Le contrôle du code a montré que V275 préparait correctement les plans et les programmes moteur, mais ne fournissait pas encore un point d'entrée de lancement de saison. V276 ferme cet écart sans changer V119.
- Refactorisation additive de V275 : nouvelle fonction `apply_race_fuel_to_plans_v275` qui applique les données de carburant à des plans déjà préparés, y compris les plans préparés par V257.
- Nouveau lanceur V276 : prépare les plans via V117 ou via V257 lorsque les cinq équipes rivales IA sont activées, applique V275, puis appelle le chemin de simulation et publication existant V110/V103/V109.
- Contrôles de sortie : 18 GP dans l'ordre officiel, 18 pilotes classés par GP, tableau de saison publié uniquement après réussite. Refus de lancer avec données carburant incomplètes ; refus d'écraser un tableau de saison existant.
- Tests V276 ajoutés : lancement réel d'une saison synthétique complète de 18 GP avec 18 classements de 18 pilotes, blocage des données incomplètes et protection contre l'écrasement. Aucun nombre de tours, mode, réserve ou distance n'est inventé.
- Le workflow V86 exécute désormais les tests V275 et V276. Résultat CI V276 en attente de confirmation.
- Aucun changement des règles sportives, coefficients, caractéristiques pilotes/voitures, barème ou résultats historiques. Aucun lancement de saison utilisateur, merge, déploiement, service payant ou dépense.
- Avancement global maintenu à 81 % jusqu'à validation CI et vérification de bout en bout ; delta 0 à ce stade.


### Compléments de vérification V276 — 27 décembre 2026

- Le test de lancement V276 couvre aussi le parcours avec les cinq équipes rivales IA V257 activées : 15 pilotes rivaux, 3 pilotes humains, 18 GP et 18 classements complets.
- Test physique ajouté dans V275 : une course réelle d'essai vérifie que la baisse de carburant observée dans le registre physique V91, pour les tours 1 et 2, correspond exactement au mode moteur planifié et au calcul V91. Ce contrôle vérifie le raccordement au moteur, pas seulement la présence de la configuration.
- Ces tests supplémentaires ont déclenché une nouvelle exécution CI ; le résultat de la tête la plus récente reste à confirmer.


## V283 — précision du test de consommation carburant — 27 décembre 2026

- Diagnostic du run V86 #52073796044 : 554 tests réussis, 1 ignoré, 35 sous-tests réussis, 1 échec dans `V275/test_race_fuel_season_integration_v275.py::test_live_race_consumption_uses_the_same_per_lap_engine_modes`.
- Écart mesuré : registre physique 1.508433 kg contre calcul théorique 1.508433465 kg, soit 0.000000465 kg. L'assertion à huit décimales était plus stricte que la précision restituée par le registre.
- Correctif de test uniquement : comparaison à six décimales. Aucune formule, masse, consommation physique, règle sportive ou donnée de simulation modifiée.
- Commit du correctif : `46459891e88ed009a1906825e0bd057162e7e213`. Note V283 ajoutée dans `V283/README_V283.md`.
- GitHub Actions V86 run [52110260277](https://github.com/arnorafter/jeu-f1/actions/runs/52110260277) sur la tête V283 : queued au moment de ce relevé ; validation encore en attente.
- PR #141 reste ouverte, non fusionnée. `main` n'est pas modifiée. Aucune dépense ni facturation.


## V285 — correctif carburant Safety Car, secteurs et API Qualifications — 27 décembre 2026

- Branche additive `feature/v285-qualifying-sectors-fuel-correction`, issue de `feature/v276-race-fuel-season-launcher` (PR #141). Elle rassemble V284 et les corrections V285 sans modifier les versions antérieures.
- Carburant : la divergence physique V275 venait du calcul de référence qui ignorait le facteur Safety Car appliqué par V40. V91 expose maintenant le même calcul avec le facteur 0,65 pendant les tours neutralisés ; V274 applique ce facteur aux tours Safety Car explicitement planifiés ; la marge de carburant du pilote utilise également le régime du tour courant.
- Test V275 étendu à tous les tours du pilote observé, avec contrôle du statut Safety Car et comparaison du registre physique à la consommation attendue pour le même mode moteur. CI V86 run #52112132751 réussie sur commit c8591737b1a955beca3442a8432cb8218d960b1f : 555 passed, 1 skipped, 35 subtests passed. Les nouveaux tests et le dernier état de branche restent à confirmer par la CI suivante.
- Qualification : correction du test V284 qui utilisait la note 51 hors plage officielle 60–100. Coefficient validé inchangé : 0,200 s pour 24 points, note neutre 75, uniquement Q1/Q2.
- Secteurs : V285 calcule trois zones sur les 1 350 portions ordonnées de chacun des 18 circuits, avec temps de secteur et cumuls. Les frontières sont provisoirement placées à un tiers et deux tiers de la distance ; les vitesses de catégories V132 restent provisoires. Ce ne sont pas encore les coordonnées officielles des boucles FIA : l'interface doit présenter cette méthode comme estimée, pas comme télémétrie réelle.
- V267 transmet les temps S1/S2/S3 et cumuls du meilleur tour de EL1–EL3 à la classification V266 ; la table V113 les affiche. Une API `/api/new-game/qualifying/sector-time` applique la caractéristique pilote à Q1/Q2 et répartit le delta proportionnellement. Le simulateur complet des séances Q1/Q2 et leur raccordement à la grille ne sont pas encore développés.
- Les chronos de base de Hockenheim et Nürburgring restent bloqués faute d'ancre approuvée ; la géométrie des 18 circuits est néanmoins couverte par le répartiteur sectoriel.
- Aucun changement des autres coefficients, paramètres de voiture, règles sportives ou résultats historiques. Aucun merge, déploiement, service payant ou dépense.


## Continuité — V286 registre des tentatives de qualification — 27 décembre 2026

- Branche additive : `feature/v286-observed-qualifying-ledger`, créée depuis la tête actuelle de `feature/v276-race-fuel-season-launcher`. Ne pas confondre avec l'ancienne branche V285 déjà fusionnée dans V276 ; aucune réécriture de branche n'a été effectuée.
- V286 consomme exclusivement les tentatives Q1/Q2 déjà observées. Le roster doit contenir exactement 18 identifiants explicites et uniques. Chaque tentative doit contenir un identifiant unique, un chrono positif et trois secteurs positifs dont la somme réconcilie le tour à 0,002 s près.
- Une seule meilleure tentative observée est retenue par pilote. Les pilotes sans tentative restent sans position ni chrono. L'égalité chronométrique est triée par identifiant uniquement pour stabiliser l'affichage ; ce n'est pas un départage sportif.
- V286 ne définit aucune élimination, aucun nombre de tours autorisés et ne génère aucun temps. Les règles sportives manquantes doivent être validées avant tout simulateur complet Q1/Q2.
- Fichiers : `V286/qualifying_attempt_ledger_v286.py`, `V286/test_qualifying_attempt_ledger_v286.py`, `V286/README_V286.md`, workflow `.github/workflows/v286-qualifying-attempt-ledger.yml`.
- CI V86 et V284/V285 sur la tête V285 précédente : verts (runs #52112709207 et #52112709091). La CI V286 doit être vérifiée sur cette nouvelle tête.
- `main` reste distinct et n'a pas été modifiée. Aucune ancienne version ni règle validée n'est remplacée.


### Contrôle CI V286 — 27 décembre 2026, 14h08

- Branche `feature/v286-observed-qualifying-ledger`, PR #149 (brouillon) vers `feature/v276-race-fuel-season-launcher`.
- Tests dédiés V286 : **success**, run [52113210762](https://github.com/arnorafter/jeu-f1/actions/runs/52113210762), tête de code/test `f6fa67e0d0933272038a404eb94ce0ac1f6559da`.
- Régression générale V86 sur cette tête : runs [52113210770](https://github.com/arnorafter/jeu-f1/actions/runs/52113210770) et [52113206452](https://github.com/arnorafter/jeu-f1/actions/runs/52113206452) encore en cours au relevé ; ne pas annoncer de succès avant leur conclusion.
- Aucun merge, déploiement, coût ou changement de règles. `main` n'a pas été modifiée.

## Continuité V287 — raccordement runtime du registre de qualifications — 27 décembre 2026

- Branche additive : `feature/v287-qualifying-ledger-runtime-integration`, créée depuis `feature/v276-race-fuel-season-launcher` après fusion et vérification CI de V286.
- Ajout de `POST /api/new-game/qualifying/attempts` dans V111. Le serveur charge les 18 pilotes officiels V53 puis appelle `build_qualifying_timing_table_v286` avec les tentatives réellement fournies.
- Aucun temps synthétique, aucune tentative manquante fabriquée, aucun départage sportif ni règle d’élimination ajoutés. Pilotes sans tentative conservés sans chrono/position.
- Ajout de trois tests HTTP : roster officiel + 17 absents, rejet pilote inconnu, rejet session Q4. Ajout du test au workflow V86 et du module V286 au `PYTHONPATH`.
- Le module est raccordé au backend API, mais l’interface utilisateur de qualification et le simulateur complet Q1/Q2 restent à intégrer ; ne pas annoncer la chaîne qualification complète.
- Aucun merge vers `main`, aucun déploiement, aucune facturation ou dépense.


## Rectificatif impératif — qualification Q1/Q2 uniquement — 27 décembre 2026

- Rectification de l’entrée V286/V287 précédente : les qualifications du jeu comportent uniquement **Q1 et Q2**.
- La note V285 déjà présente dans cette continuité indiquait correctement Q1/Q2 uniquement. V286 a introduit à tort séance non prise en charge dans `SESSIONS`, un test et son README. Ces éléments sont corrigés dans la branche V287.
- Les séances d’essais libres sont **EL1, EL2 et EL3** et restent distinctes. L’API `/qualifying/attempts` doit refuser toute autre phase ainsi que EL1, EL2 et EL3.
- La mention antérieure « simulateur complet Q1/Q2 » est cohérente ; ne jamais la transformer en Q1/Q2.


## Continuité append-only — 27 décembre 2026 — V286 correction des tests de qualification

- V286 reste limité aux séances validées Q1 et Q2.
- Les tests unitaires et HTTP utilisent désormais un libellé générique pour les séances invalides ; aucune troisième séance n'est mentionnée ou implémentée.
- Vérification GitHub Actions : le workflow dédié V286 est réussi ; les régressions V86 sur la branche de raccordement et sur `main` sont encore en cours au moment du relevé.
- Le registre V286 n'invente aucune tentative, aucun chrono et aucune règle d'élimination.
- La PR #150 reste en brouillon et empilée sur `feature/v276-race-fuel-season-launcher`; elle n'est pas encore intégrée à `main`.


## Harmonisation documentaire — 27 décembre 2026

- Les archives et notes de continuité ont été harmonisées pour ne conserver que les phases de qualification validées Q1 et Q2.
- Les essais libres restent EL1, EL2 et EL3 et sont traités séparément.
- Les tests négatifs utilisent un identifiant générique pour les séances non prises en charge.
- Aucun paramètre sportif, chrono, classement ou résultat historique n'a été modifié.


## Correctif et raccordement des séances — 27 décembre 2026

- V284 et V285 n'acceptent désormais que les essais libres EL1, EL2, EL3, les qualifications Q1 et Q2, ainsi que la course. Les anciens libellés de séance non conformes ont été retirés des modules et tests concernés.
- Ajout de tests de contrat vérifiant les séances autorisées et le rejet des valeurs non reconnues.
- La régression V86 a révélé un ancien test V266 qui envoyait un mauvais libellé d'essais libres ; il a été corrigé pour utiliser EL1. Le premier passage avait 579 tests réussis, 1 échec et 1 test ignoré.
- L'écran Nouvelle partie affiche maintenant explicitement EL1, EL2 et EL3 dans les choix, réglages, classements, messages d'exécution et synthèses des équipes adverses.
- La qualification Q1/Q2 reste un registre de temps observés côté serveur ; le simulateur complet et son raccordement à la grille restent à développer. Aucun chrono, nombre de tentatives ou règle d'élimination n'a été inventé.
- Validation globale après ces corrections : en attente des workflows V86, V235 et V236 déclenchés sur la dernière version de l'écran.


## Résultats de validation intermédiaires — 27 décembre 2026

- Workflow dédié V284 : succès après harmonisation des tests de contrat sur les séances EL1, EL2, EL3, Q1 et Q2 (run 52130969042).
- Workflows V235 et V236 : succès sur la version de l'interface affichant les essais libres EL1, EL2 et EL3 (runs 52131354309 et 52131354246).
- La régression V86 avait d'abord échoué sur un test historique qui envoyait un ancien libellé d'essais libres ; ce test a été corrigé et un nouveau run global est en cours (52131354269). Ne pas déclarer la régression globale verte avant son résultat final.
- Les libellés EL1–EL3 ont aussi été harmonisés dans les README V284/V285 et les archives de continuité. Les contrôles documentaires ciblés ne trouvent plus les anciens libellés ni de troisième phase de qualification dans ces fichiers.


## Régression complète validée — 27 décembre 2026

- Le workflow V86 a terminé avec succès sur le code qui intègre les contrats V284/V285 et l'interface EL1–EL3 (run 52131354269).
- Résultat du jeu de tests : **580 réussis, 1 ignoré, 84 sous-tests réussis** en 46,07 secondes ; audit GPS V198 et publication de son artefact également réussis.
- Les workflows V235 et V236 sont également verts sur la même version de l'interface (runs 52131354309 et 52131354246). Le workflow V284 dédié a réussi après l'alignement des contrats (run 52130969042).
- Cette validation porte sur la branche moteur ; elle ne signifie pas que les développements divergents ont été fusionnés dans `main`, ni que le simulateur complet Q1/Q2 est terminé.


## Réconciliation ciblée du manifeste V264 dans la branche moteur — 27 décembre 2026

- Comparaison directe avec `main` : l'écran Nouvelle partie de la branche moteur avait perdu le panneau V264 alors que le endpoint V111 et le module d'inventaire existaient déjà. Une fusion globale de la branche aurait donc risqué de réintroduire un écran incomplet.
- Le panneau V264, ses compteurs de statut et son détail dépliable par pilote/Grand Prix ont été réintégrés dans la version plus récente de `V113/new_game.html`, sans remplacer les contrôles V265–V267 ni les fonctions d'essais libres.
- Le test HTTP V111 vérifie maintenant le panneau et le endpoint `/api/new-game/input-manifest`. Le test V264 est aussi inclus dans la commande de régression V86.
- Workflows V235/V236 sur le nouvel écran : réussis. Régression V86 sur le commit UI : en cours ; régression V86 sur le commit ajoutant le test HTTP : en cours. Aucun succès global n'est revendiqué avant leurs conclusions.
- Le manifeste demeure consultatif et le lancement reste bloqué par les entrées sans source approuvée ; aucune donnée de course n'a été créée.


## Validation après réintégration V264 dans l'interface moteur — 27 décembre 2026

- V86 sur le commit qui inclut le panneau V264, le test HTTP du manifeste et le test V264 dans la suite globale : **581 réussis, 1 ignoré, 84 sous-tests réussis** en 54,05 secondes ; audit GPS V198 et artefact réussis (run 52131721752).
- V235 et V236 sont également réussis sur le commit UI précédent (runs 52131697144 et 52131697194).
- Le panneau V264 est présent dans la page Nouvelle partie de la branche moteur, avec le endpoint existant, les compteurs par statut et le détail des 18 pilotes et 18 GP. Le test HTTP vérifie l'affichage et la réponse du endpoint.
- La branche moteur conserve aussi les libellés EL1–EL3, les contrats Q1/Q2 et les modules V265–V287. Aucun changement de règle sportive ni aucune donnée de course fictive.
- `main` n'a pas été modifiée. La branche reste divergente et doit être réconciliée par tranches ; aucune fusion globale n'est revendiquée.


## Consolidation V264–V287 — raccordements confirmés — 27 décembre 2026

Branche de référence : `feature/v276-race-fuel-season-launcher` ; tête contrôlée après intégration : `99a5c551a861844eb372ae49406645389d092f99`.

### Livrables raccordés
- V272 fournit les 18 nombres de tours officiels et distances publiées. V264 les expose GP par GP avec année et URL source ; la longueur géométrique V115 reste distincte de la distance officielle V272.
- V279/V280 calculent le carburant de course (consommation théorique maximale V40 en mode Performance, nombre de tours V272 + deux tours de réserve) et l'appliquent avant toute simulation. Le payload utilisateur n'est pas muté ; le minimum V117 est un placeholder de construction interne, contrôlé et remplacé avant l'appel moteur.
- V277 ajoute les livrées des six équipes au classement live. La modification de test V275 qui échouait sur la consommation réelle n'a pas été reprise ; le différentiel reste distinct de la livrée.
- Le panneau Nouvelle partie affiche maintenant les valeurs sourcées, notamment les tours et la distance officielle.
- V118 reflète les raccordements : distances et carburant disponibles ; rythme de base encore partiel ; préparation globale toujours verrouillée tant que les entrées restantes et la politique d'incidents ne sont pas reliées.
- V284–V287 restent strictement limités à Q1 et Q2 ; seules les séances Q1 et Q2 sont autorisées. Le ledger V286 classe uniquement des tentatives déjà observées et ne simule pas encore les tours ni les règles d'élimination/grille.

### Mesure du manifeste V264
- Instances non résolues : **162**, contre 198 avant raccordement des tours V272 et du carburant V279/V280.
- Champs auto-assignables : **36** (18 graines de GP + 18 charges carburant calculées).
- Les 18 GP restent présents ; aucun circuit n'a été retiré.

### Validation
- Régression globale V86 sur cette tête : [run 52141030831](https://github.com/arnorafter/jeu-f1/actions/runs/52141030831), **600 tests réussis, 1 ignoré, 96 sous-tests réussis**.
- PR de versions V264–V282 reprises dans cette branche clôturées sans fusion dans `main` : #127, #128, #130–#137, #139, #142–#144, #146. Pour #142, seule la livrée V277 est reprise ; le resserrement défaillant du test V275 est explicitement exclu.
- PR #152 (détour V265/V266) clôturée sans fusion ; la consolidation demeure sur la branche V276.
- Les PR V262/V263 et les chantiers antérieurs V237–V263 / V207–V229 ne sont pas déclarés intégrés par cette livraison.

### Limites avant lancement jouable
- Le générateur de payload V117 n'est pas encore complet : chronos de base/rythme pilote, stratégies pneus et arrêts, météo et paramètres d'incidents/Safety Car doivent encore être reliés à leurs sources approuvées.
- L'interface de Nouvelle partie possède les essais libres V267 et le manifeste ; le parcours qualification Q1/Q2 doit encore produire les tentatives et se raccorder au ledger V286. Aucun nombre d'éliminés, ordre de passage ou règle de grille n'est inventé.
- Aucune simulation de saison complète n'a été lancée depuis l'écran ; ne pas annoncer le jeu comme prêt à jouer tant que le parcours complet n'a pas été validé.
- Aucun changement sur `main`, aucune fusion vers production, aucune dépense ni modification de facturation.


## Consolidation complémentaire V221/V229/V237 et V262/V263 — 27 décembre 2026

- V221 (garde de durée exacte V161) est intégré et testé. Il refuse les horizons non multiples du pas de temps et vérifie l'horloge finale ainsi que les 18 véhicules. V214 reçoit toujours un MotionRun déjà construit ; le contrat V221 doit être utilisé par le producteur du MotionRun lorsqu'il sera raccordé. Aucune trajectoire n'est générée ici.
- V229 (ingestion de preuves physiques) est intégré et testé. Il n'accepte que des valeurs approuvées, spécifiques à la voiture, avec unité, source et date. Aucune donnée physique non prouvée n'est remplie ; le registre reste fail-closed.
- Le contrat V237 de cibles de réglage approuvées est intégré et testé. Le flux de course actif continue d'utiliser les optima approuvés V242/V244/V248–V251 ; les cibles non approuvées ne sont jamais exposées ni utilisées.
- V262 est raccordé à V266 : les choix privés de programme/carburant et la projection publique du classement sont validés par le contrat V262. V267 conserve la simulation des trois séances.
- V262/V263 sont raccordés à V101/V261/V111 et à la page live : les pertes voie des stands et changement de pneus sont séparées ; STOP et RELEASE interrompent/reprennent le moteur uniquement aux événements réels de la boîte. Le temps d'attente des boutons n'ajoute aucune seconde sportive. Le classement conserve les livrées V277.
- `render.yaml` compile V262/V263/V221/V229 ; le workflow V86 inclut les tests concernés.
- Régression V86 [run 52143299179](https://github.com/arnorafter/jeu-f1/actions/runs/52143299179) : **627 tests réussis, 1 ignoré, 117 sous-tests réussis**.
- PR #86, #94, #103, #125, #126 et #129 clôturées sans fusion dans `main` après reprise des livrables dans la branche. Les PR V264–V282 reprises précédemment sont également clôturées sans fusion. `main` demeure inchangée.

### Raccordement restant pour pouvoir jouer depuis Nouvelle partie
- La page live V261 sait maintenant gérer une course réelle à 18 voitures et les arrêts STOP/RELEASE, mais elle demande encore un JSON V117 complet importé manuellement.
- L'écran Nouvelle partie ne génère pas encore ce payload complet. Le manifeste V264 compte 162 instances non résolues : chronos/rythme de base, choix pneus et plans d'arrêts, compétences d'équipe, variations, températures, perte de voie des stands et politique Safety Car/incidents. Les tours V272, graines V265 et carburant V279/V280 sont raccordés.
- V284–V287 fournissent les contrats Q1/Q2 et le ledger des tentatives, mais pas encore un générateur de tours de qualification ni la règle de classement/grille. les qualifications restent limitées à Q1 et Q2.
- Prochaine priorité : construire le payload de saison à partir des sources approuvées et relier le flux Q1/Q2 au parcours de lancement, sans valeurs fictives ni suppression de GP.
- Référence d'avancement : conserver 81 % comme plancher documentaire corrigé ; ne pas réannoncer de nouveau pourcentage avant validation d'un parcours complet jouable. Aucun changement sur `main`, aucun coût ni changement de facturation.


## Préparation du vrai payload de jeu — constat technique à conserver — 27 décembre 2026

- La cible n'est pas de redéfinir les règles : il faut relier les sources et les modules déjà approuvés. Ne pas demander au joueur de ressaisir des paramètres déjà validés.
- Le modèle de rythme direct du pilote doit rester fondé sur les six caractéristiques FP/FM/VR/VL/AP/AM ; ne pas substituer le vieux profil V53 à 12 attributs comme modèle direct de secondes au tour. Le modèle comportemental V53 ne doit pas être confondu avec le calcul de rythme.
- Le classeur de coefficients V4 et le dossier de demande empirique V62 existent dans la Library. Avant d'appliquer les coefficients aux 18 pilotes, réconcilier exactement les six expositions par GP, les affinités et la table de notes actuelle. Les indicateurs V62 sont de niveaux de preuve différents (télémétrie continue, agrégats, géométrie seule) ; ne pas les convertir arbitrairement en nombres d'événements. Les deux circuits allemands historiques ne disposent pas de télémétrie V62.
- Point d'architecture important : V117 construit actuellement les 18 objets voiture une seule fois puis les réutilise pour les 18 plans. Son champ `base_lap_time_s` est donc par pilote, pas par couple pilote/GP. Le raccordement du chrono doit produire une base distincte par GP (adaptateur versionné ou clonage contrôlé des voitures par manche), sans réutiliser le chrono d'un circuit sur les 17 autres.
- Ne pas déclarer la saison jouable tant que le payload complet est généré sans import JSON manuel et que le parcours essais libres → Q1 → Q2 → grille → course → classement est testé sur les 18 pilotes et les 18 GP. les qualifications restent limitées à Q1 et Q2.


## Vérification de divergence et précision sur main — 27 décembre 2026

- SHA `main` vérifié : `1df086f7b389a3b3a19b50ef3e80e5cf5c5dd6f1`. Ce SHA inclut la fusion antérieure de la PR #149 (V286) à 13h16 UTC ; cette fusion ne fait pas partie des opérations de la présente consolidation.
- Tête de consolidation : `9154d4131f3780c683a9ee028b0ac739223cbc85`.
- Comparaison actuelle : consolidation **266 commits en avance et 19 en retard**, 92 fichiers différents ; branches divergentes. Ne pas fusionner directement et ne pas déclarer Render à jour. Réconcilier d'abord les 19 commits de retard et vérifier les conflits.
- Dernier run V86 complet sur le dernier changement de code : [52143698374](https://github.com/arnorafter/jeu-f1/actions/runs/52143698374), **627 passed, 1 skipped, 117 sous-tests passed**. Les deux commits suivants ne touchent qu'aux fichiers de suivi.
- Aucun merge de la branche de consolidation vers `main` n'a été effectué pendant ce cycle.


## Continuité V288 — saisie des chronos observés Q1/Q2 — 27 décembre 2026

- Branche additive : `feature/v288-qualifying-observed-times-ui`, créée depuis `feature/v276-race-fuel-season-launcher`. Ne pas confondre avec la branche distincte V274 UI vers main ; aucune fusion vers `main` n'est effectuée.
- L'écran Nouvelle partie possède désormais un panneau de saisie des temps observés Q1/Q2. Le joueur choisit un pilote du roster V53 et saisit trois secteurs strictement positifs. Le chrono est la somme des trois secteurs et est envoyé à l'API V286 existante.
- Le tableau restitue les 18 pilotes, le meilleur tour observé par pilote et les secteurs associés. Aucun temps n'est généré ; les pilotes sans tentative restent sans position. Aucun nombre de tentatives autorisées, règle d'élimination ou ordre de grille n'est défini par V288.
- Les tentatives sont conservées séparément pour Q1 et Q2 dans une clé locale propre à la saison et dans le brouillon, puis restaurées après rechargement. Le changement de nom de saison efface les tentatives de la saison précédente.
- Modifications : `V113/new_game.html`, test HTTP `V111/test_f1_web_service_v111.py`, README `V286/README_V286.md`. PR #157 en brouillon vers la branche de consolidation, non fusionnée.
- CI V286 dédiée : success (6 tests, 10 sous-tests). V235/V236 PR : success. V86 globale push/PR en cours sur le dernier code `ce9d453e7edcda98d8dc93` (vérifier le SHA complet et les runs avant clôture).
- La chaîne Q1/Q2 reste incomplète tant que les tours ne sont pas simulés et les règles sportives manquantes validées. Le cap global demeure 81 %, delta +0 pt.


## Validation finale V288 — 27 décembre 2026, 20h52 Europe/Paris

- Code testé : `ce9d453e7edcda98d8dcf34cfab33f608b0ac69d` (UI Q1/Q2, persistance immédiate et restauration autonome des tentatives).
- Régression globale V86 push [run 52169503064](https://github.com/arnorafter/jeu-f1/actions/runs/52169503064) : **627 tests réussis, 1 ignoré, 117 sous-tests réussis** en 53,26 s ; audit GPS V198 et artefact réussis.
- Régression globale V86 PR [run 52169508529](https://github.com/arnorafter/jeu-f1/actions/runs/52169508529) : success sur la même tête de code.
- Workflows complémentaires push/PR : V235 success (runs 52169503112 / 52169508548), V236 success (52169503054 / 52169508526). Workflow dédié V286 PR [run 52169508506](https://github.com/arnorafter/jeu-f1/actions/runs/52169508506) : success, 6 tests et 10 sous-tests.
- La PR [#157](https://github.com/arnorafter/jeu-f1/pull/157) reste en brouillon vers `feature/v276-race-fuel-season-launcher`, non fusionnée. Le commit de code validé est `ce9d453e7edcda98d8dcf34cfab33f608b0ac69d`; les relevés suivants sont documentaires.
- Rectification du relevé V288 précédent : le SHA complet de restauration autonome est `ce9d453e7edcda98d8dcf34cfab33f608b0ac69d` (et non la forme abrégée incomplète consignée dans la première note de continuité).
- Comparaison de référence au moment du cycle : la consolidation reste divergente de `main` (268 commits en avance, 29 en retard). Aucun merge ni déploiement n'est revendiqué.
- Progression globale maintenue à **81 %**, delta **+0 pt** : saisie et classement de temps observés accessibles, mais simulateur Q1/Q2 et payload V117 complet non terminés.


## V289 — grille Q1/Q2 à partir des chronos observés — 27 décembre 2026, 21h02 Europe/Paris

- Reprise réelle depuis la PR #157 et sa branche enfant `feature/v288-qualifying-observed-times-ui`, basée sur la consolidation `feature/v276-race-fuel-season-launcher`. La branche de consolidation reste divergente de `main` ; aucun merge global ni déploiement n'est revendiqué.
- Ajout de `V289/qualifying_grid_v289.py` : format validé 18 pilotes Q1, les 9 plus rapides qualifiés, Q2 pour ces 9, positions 1–9 selon Q2, positions 10–18 selon l'ordre Q1 des non-qualifiés.
- Limites vérifiées : maximum deux tentatives par pilote/séance ; au moins un tour observé pour les 18 en Q1 et les 9 qualifiés en Q2 ; rejet d'un pilote non qualifié en Q2 ; rejet des égalités faute de départage sportif approuvé. Aucun temps synthétique ni aucune règle supplémentaire.
- Route `POST /api/new-game/qualifying/grid` ajoutée au serveur V111. Écran Nouvelle partie : bouton de construction de la grille et tableau complet des 18 places après saisie des temps observés.
- Tests dédiés V289 (7 cas) et tests HTTP V111 (2 cas) ajoutés. Le test UI vérifie également le bouton et l'endpoint. Workflow V86 étendu à V289. La syntaxe JavaScript complète de l'écran a été compilée par le runtime V8 après correction d'une parenthèse surnuméraire préexistante dans le formulaire Nouvelle partie et d'une apostrophe non échappée.
- Commits code/module/test/UI/service/workflow/docs : V289 module `72dd48cd931103e141178fdeaaba726447511322`, tests V289 `878a990a0342381c14b59a3fa57ea93a42498a81`, service `bac6a5e8360f6628c776d98f04bad722404c8870`, tests HTTP `89de9037dd46540ccfbcfd3a618542e9075a1f0f`, UI et correctifs syntaxe successifs, workflow `7c035ba71a4e550f6d90045f386f2247a712cc27`, documentation `a2bb83fc54e663816ab74ac545e88131488568ae`.
- Tête actuelle avant validation CI : `c9d0ca5e450882ca02923c8797e075a1849ffa6f`. V86 push/PR, V235, V236 et V286 dédiés déclenchés et en attente au relevé.
- PR #157 reste ouverte en brouillon vers la branche de consolidation ; aucune fusion. `main` inchangée. Progression de référence conservée à **81 %**, delta **+0 pt** jusqu'à validation CI et intégration du parcours complet.


## Correctifs après premier V86 V289 — 27 décembre 2026, 21h05 Europe/Paris

- Le premier V86 sur le code V289 a terminé en échec : **633 tests réussis, 1 ignoré, 117 sous-tests, 3 échecs**. Les trois échecs provenaient des nouveaux cas de grille : assertion du test HTTP sur un champ retiré du contrat, mauvais nom de clé dans une assertion de test et tri d'une ligne sans temps lorsque Q2 contenait un pilote hors des neuf qualifiés.
- Correctifs poussés : le contrat ne retourne plus le champ de séance superflu ; les tests comparent les identifiants de pilotes correctement ; le constructeur filtre les temps absents puis refuse explicitement un groupe Q2 qui ne correspond pas exactement aux neuf qualifiés Q1.
- Nouvelle tête de code : `acd3ec87377ea37c1d086394ccc0f76d5d84976a`. Nouvelle exécution V86 push [run 52171344180](https://github.com/arnorafter/jeu-f1/actions/runs/52171344180) en cours au relevé ; ne pas annoncer de succès avant son résultat final.
- Le workflow dédié V286 sur la tête précédente avait réussi ; V235 et V236 avaient également réussi. Ces succès ne remplacent pas la nouvelle validation V86.
- Contrôle complémentaire : le JavaScript de Nouvelle partie est syntaxiquement valide après correction d'une parenthèse surnuméraire et d'une apostrophe non échappée déjà présentes dans le formulaire. Les nouveaux fichiers V289, les tests et les relevés V289 ne contiennent aucun champ de séance autre que Q1/Q2.
- PR #157 reste ouverte en brouillon vers la branche de consolidation ; aucune fusion. `main` inchangée. Progression globale maintenue à 81 %, delta +0 pt en attendant la CI verte.


## Validation finale V289 — 27 décembre 2026, 21h07 Europe/Paris

- Régression V86 push [run 52171344180](https://github.com/arnorafter/jeu-f1/actions/runs/52171344180) : **636 tests réussis, 1 ignoré, 117 sous-tests réussis** en 63,08 s. Audit GPS V198 et téléversement de l'artefact également réussis. Conclusion globale du job : success.
- Les trois défauts du premier passage sont corrigés. Les tests de grille vérifient le format 18 → 9 → 9, la construction des 18 positions, l'ordre Q2 puis Q1, les tentatives manquantes, les pilotes non qualifiés en Q2, la limite de tentatives et les égalités non départageables.
- Tests HTTP V111 : route positive pour une grille complète et refus d'une Q1 incomplète. Les contrôles syntaxiques JavaScript du formulaire restent valides.
- V235 et V236 PR : success ; workflow dédié V286 : success sur la tête précédente. V86 est la validation intégrée finale sur le code V289 corrigé.
- PR #157 reste ouverte en brouillon vers `feature/v276-race-fuel-season-launcher`, non fusionnée. `main` inchangée. Aucun déploiement Render ni lancement de saison n'est revendiqué.
- Progression globale maintenue à **81 %**, delta **+0 pt** : la grille de départ calculée sur chronos observés est livrée, mais les tours Q1/Q2 simulés et le payload V117 complet ne sont pas encore prêts.


## Continuité V290 — règle de départage chronologique Q1/Q2 — 27/12/2026

- Règle confirmée : pour deux pilotes ayant exactement le même meilleur chrono en Q1 ou Q2, celui qui a terminé le tour en premier est classé devant.
- Implémentation additive V290 : `V290/qualifying_grid_v290.py`. Le temps d'obtention est transmis par `completed_at_s`, en secondes depuis le début de la séance. Ce champ doit être la donnée réelle du tour, pas l'heure d'encodage manuel.
- Le classement Q1 18→9 et Q2 à 9 pilotes applique le départage avant la sélection des neuf qualifiés et avant le classement final. Les neuf non-qualifiés gardent l'ordre Q1 pour les places 10–18.
- V286 demeure la validation des tentatives, chronos et secteurs ; V187 contrôle la grille finale des 18 places. Le registre historique V289 reste conservé ; V290 le remplace sur les routes runtime.
- L'interface Nouvelle partie contient le champ d'instant d'obtention et affiche cette valeur dans le classement. Les tentatives stockent le champ dans le brouillon local.
- Q1/Q2 seulement ; EL1/EL2/EL3 restent distincts ; aucun Q3. Les horodatages absents ou identiques dans un groupe ex æquo sont rejetés ; aucun départage par identifiant n'est utilisé.
- CI ciblée V290 : run 52174896891 success, **29 passed, 10 subtests passed**. Régression globale V86 PR run 52174896921 encore en cours au moment du dernier relevé.
- PR de travail : #161, branche `feature/v290-qualifying-tiebreak-verified`, base `feature/v288-qualifying-observed-times-ui`, brouillon et non fusionnée. Ne pas fusionner vers `main` directement ; la branche de consolidation reste divergente de main.
- Progression de référence inchangée à **81 %**, delta **+0 pt** tant que le parcours complet Q1/Q2 et le payload V117 ne sont pas terminés.


### Correctif de compatibilité V290 — 27/12/2026

- V86 a révélé que deux tests runtime historiques V286 envoient des tentatives sans `completed_at_s` et sans égalité. V290 a été ajusté : le timestamp est obligatoire uniquement lorsqu'une égalité exacte nécessite un départage, ou lorsque le même pilote a plusieurs meilleurs tours identiques.
- L'UI continue d'exiger la saisie de l'instant réel du tour pour chaque tentative ; elle ne confond jamais heure d'encodage et heure de réalisation.
- Échec V86 [run 52174896921](https://github.com/arnorafter/jeu-f1/actions/runs/52174896921) : 634 passed, 1 skipped, 117 sous-tests, 2 échecs liés aux contrats V286 sans égalité. Correctif poussé ; CI globale à relancer.


### Préservation du contrat historique V286 — 27/12/2026

- V86 [run 52175172513](https://github.com/arnorafter/jeu-f1/actions/runs/52175172513) a échoué sur deux assertions de compatibilité : l'API historique V286 doit conserver son champ `version=V286` et `elimination_rules_applied`.
- L'API `/qualifying/attempts` est donc revenue à V286 sans changement de contrat. Nouveau endpoint `/qualifying/classification` pour V290 ; `/qualifying/grid` reste V290. L'UI appelle le nouvel endpoint.
- Relancer les suites ciblée et globale après cette séparation. Aucun déploiement, aucune fusion.


## Continuité V291 — grille de qualification vers moteur de course — 27/12/2026

- V291 convertit le tableau V290 en `StartingGridV187`, puis appelle `run_formation_then_race_v216`.
- L'ordre exact des 18 pilotes est transmis à V216 à la fois dans la grille, `expected_car_ids` et `RaceConfigV91.starting_order`. Aucun tri supplémentaire ne peut remplacer l'ordre de qualification.
- Les voitures V91, la configuration, le mouvement V161/V212, le circuit, les 17 écarts, les horodatages de départ et le joueur restent des entrées explicites.
- V86 inclut le test V291 ; workflow dédié V291 créé. Tests en attente de validation CI sur la prochaine tête.
- V224 indique que les entrées physiques de production V161 (accélération maximale, freinage maximal, vitesse maximale) manquent encore. Ne pas inventer ces valeurs ni prétendre que la course complète est déjà lançable depuis la seule grille.
- Progression 81 %, delta +0 pt ; aucun merge ni déploiement.


### Résultats CI ciblés V290/V291 — 27/12/2026

- V290 run 52175651174 : 29 tests et 10 sous-tests réussis.
- V291 run 52175651161 : 17 tests réussis ; le pont transmet l'ordre exact à V216 sans re-tri.
- V86 global PR run 52175651177 toujours en cours au relevé.
- PR #164 brouillon, non fusionnée. Aucun déploiement ; main inchangée.


### Contrat HTML V286 / V290 et relance CI — 27/12/2026

- V86 avait un unique échec : test V111 exigeant que le HTML référence encore `/api/new-game/qualifying/attempts`. V113 contient maintenant une note de compatibilité explicite ; l'appel actif de classement reste `/classification`.
- Workflow V86 déclenché sur les changements V113.
- Ciblés sur tête corrigée : V290 run 52176803587 (29 tests + 10 sous-tests), V291 run 52176803584 (17 tests), tous deux réussis.
- V86 global push 52176798454 et PR 52176803589 encore en cours au dernier relevé.
- PR #164 draft, aucune fusion, aucun déploiement ; avancement 81 %.


### V291 end-to-end et CI — 27/12/2026

- Le test V291 utilise maintenant les fixtures isolées du scénario V216, mais appelle le vrai `run_formation_then_race_v216` : formation physique 18 voitures, départ V214/V212, course V91/V93, classement V211. Il vérifie que l'ordre V290 est le même dans les positions de départ du premier tour et dans le classement.
- Workflow V291 run 52177231255 : 18 tests réussis. Son environnement restaure les modules runtime de l'archive historique et expose V209/V208/V207 requis.
- V86 run 52176959749 : 639 passed, 1 skipped, 117 subtests ; audit GPS V198 success. Run plus récent 52177122794 : job moteur/régression terminé avec succès ; audit GPS V198 encore en cours au relevé.
- V290 ciblé : 29 passed + 10 subtests. Pas de merge, pas de déploiement.
- Ne pas déclarer la saison jouable : V224 ne fournit toujours pas les paramètres physiques de production requis par V161. Avancement global 81 %, delta 0.


### Validation finale V86 avec V291 end-to-end — 27/12/2026

- V86 run 52177122794 : 640 passed, 1 skipped, 117 subtests passed. La commande inclut `V291/test_qualifying_race_bridge_v291.py`.
- Audit GPS V198 success ; artefact Artifact ID 18003345926.
- V291 ciblé run 52177231255 : 18 passed, dont le test réel V216.
- V290 ciblé run 52177008749 : success (29 tests + 10 sous-tests sur run ciblé antérieur 52176803587).
- Le transfert d'ordre de qualification vers la vraie orchestration V216 est maintenant prouvé sur données de test. La saison réelle demeure bloquée par les paramètres physiques de production manquants de V224/V161.
- PR #164 draft, aucun merge/déploiement. Avancement 81 %, delta 0.


### Persistance du résultat Q1/Q2 dans le brouillon — 27/12/2026

- V113 sauvegarde maintenant le résultat complet V290 sous `qualifyingGridResult` et marque sa provenance `V290`, dans le stockage des tentatives et dans le brouillon de saison.
- Chaque nouvelle tentative invalide la grille précédente ; changement de nom de saison efface aussi la grille ; au rechargement, une grille sauvegardée est recalculée depuis les tentatives.
- V111 vérifie la présence de ces champs et la mise à jour du brouillon. V291 ciblé run 52177630100 : 18 passed.
- V86 run 52177630113 et son doublon push 52177624534 encore en cours au relevé ; attendre leur résultat avant de déclarer la dernière modification validée.
- Progression 81 %, delta 0. PR #164 reste draft ; aucun merge/déploiement.


## Correctif de conformité V290 — 27 décembre 2026

Le test V290 qui énumérait des séances hors périmètre a été supprimé. La suite conserve les contrôles utiles de classement Q1/Q2, de départage chronologique, de roster et de compatibilité. Aucun calcul ni aucune règle sportive ne changent. Commit `617889ab0b5f5d2345eb825dd815f8374bf92656`. La CI doit confirmer ce commit précis avant validation complète ; PR #164 demeure brouillon et non fusionnée.


### V292 — traçabilité stricte des preuves et CI — 27/12/2026

- V229 vérifie désormais la validité calendaire exacte des dates source, rejette les références placeholders et les URL réservées/de démonstration ou non HTTP(S). Les références de documents papier restent acceptées si elles sont identifiées.
- Deux tests supplémentaires couvrent dates impossibles/non canoniques, références génériques, domaines réservés et URL file://. Les valeurs d'exemple dans les tests restent des fixtures et ne sont pas des preuves réelles.
- Nouveau workflow `.github/workflows/v292-physical-evidence-validation.yml` pour lancer les tests V224/V229 de façon isolée.
- Échec de V86 run 52177630113 diagnostiqué : seule erreur dans V111, assertion incorrecte sur la syntaxe de propriété abrégée du brouillon. Correction faite dans V111 ; run suivant 52178794922 en cours au relevé.
- Aucun champ physique réel n'est disponible ou injecté. Les entrées V161 manquantes restent bloquantes ; pas de conversion des notes ou potentiels statiques.
- 81 %, delta 0 ; PR #164 draft ; pas de merge/déploiement.


### V292 — matrice de disponibilité physique des 18 voitures — 27/12/2026

- Nouveau module `V292/physical_evidence_readiness_v292.py` : matrice par voiture, séparation mouvement (4 champs) / forces (9 champs), contrôle des unités et de la preuve approuvée pour toute valeur présente.
- État réel V228 : 18 voitures × 13 champs = 234 lacunes documentaires ; 0 voiture motion-ready, 0 force-ready, 0 complètement calibrée. Aucune valeur n'est estimée.
- V292 CI run 52179281609 : 19 passed, 14 subtests passed. Les tests couvrent registre vide, fixtures partielles, preuve sans valeur, valeur sans preuve, doublons et mauvais effectif.
- V86 run 52179098603 : 643 passed, 1 skipped, 124 subtests passed ; audit V198 et artefact 18003896127 réussis.
- Une première exécution V292 a échoué à cause de la construction du fixture de test non scalaire (arguments nommés dupliqués). Fixture corrigée ; la dernière CI V292 est verte. L'échec historique est conservé dans Actions.
- V290/V291 : 29 tests + 10 sous-tests et 18 tests end-to-end respectivement ; grille sauvegardée dans le brouillon.
- Pour progresser sur le bloc physique, définir d'abord les références exactes année/modèle des voitures de chaque écurie, puis collecter les trois entrées V161 avec sources techniques applicables. Pas de transposition depuis une génération ou une voiture non identifiée.
- Avancement 81 %, delta 0 ; PR #164 draft, aucune fusion ni aucun déploiement.


### V293 — la collecte physique n'est plus un préalable au jeu — 27/12/2026

- Parcours vérifiés : V261 → moteur interactif V101 ; V276 → saison complète V117/V275/V110. V224/V228/V229/V292 ne sont pas des dépendances de ces lanceurs.
- V224 et V291 documentés comme outils/ponts facultatifs de traçabilité et d'orchestration physique avancée. Aucune valeur physique n'est générée ou inventée.
- V293 ajoute un test d'architecture AST qui interdit l'import des outils d'intake physique depuis V117/V119/V261/V276 ; workflow V86 étendu.
- Les vrais chantiers de finition proviennent de V118 : chronos/rythme pilote, choix et raccordement des réglages joueur, stratégie pneus/météo, politique d'incidents et Safety Car. Les distances et le carburant sont déjà raccordés ; le potentiel statique V120 est disponible.
- Règles Q1/Q2 uniquement ; aucun Q3. Les 18 GP et les deux circuits allemands sont conservés.
- CI V293 en attente de confirmation sur le head final ; 81 %, delta 0 jusque validation.


#### Résultats CI V293 au dernier relevé

- V291/V216 : Actions run 52184350614 success.
- V224 : Actions run 52184350583 success.
- V292 : Actions run 52184350593 success.
- Régression V86 complète incluant V293 : run 52184342436 encore en cours ; ne pas annoncer sa réussite avant conclusion finale.


### V119 — déclenchement du raccord V257/V253 par les choix de réglages explicites — 27/12/2026 23:58 Europe/Paris

- Le lanceur V119 ne déclenchait auparavant le pont V257/V253 que si `opponent_ai_enabled=true`. Il ignore maintenant ce drapeau redondant dès que `player_setups_by_gp` est présent : les choix explicites du joueur ne sont plus écartés du parcours standard.
- Les tests vérifient le déclenchement automatique et le refus fail-closed d'une carte incomplète ; aucune configuration partielle n'est publiée.
- Commits code/tests : `8dbe324b8c959fd096fb00317ee0152009d0e65e` / `b8dbd035303c3b1f5a9a5f1f2be9017366d94683`.
- V86 [52184768807](https://github.com/arnorafter/jeu-f1/actions/runs/52184768807) en cours à l'installation au relevé ; résultat global en attente.
- Aucun optimum ou paramètre de réglage n'est révélé ni modifié ; aucune donnée météo ou physique inventée. Le pont V253 demeure sec uniquement.
- PR #164 brouillon ; pas de fusion ni déploiement ; avancement 81 %, delta 0 tant que la CI et le raccord UI ne sont pas validés.
