# Point de reprise V86 / V163 — 22 décembre 2026

## État vérifié de la branche main

Branche principale après fusion de la PR #18 : `c341cfe25cc208a4d72fbb6b7bf3afaa6b99b8a2`.

### V86 — sources déjà présentes dans main

Les sources V86 ne sont pas manquantes. Elles sont présentes et correspondent aux commits historiques d'origine :

- `V86/f1_integrated_race_engine_v86.py` — moteur intégré (365 lignes), blob `b577a9f56c806c4db4ceae5e84c07bc1fa98320f`.
- `V86/test_f1_integrated_race_engine_v86.py` — tests dédiés (128 lignes), blob `1629869481544a23e0c233e0947cbc97497c1f01`.
- `V86/run_v86_integrated_demo.py` — démonstration reproductible.
- `V86/V86_demo_summary.json` — résumé de démonstration.
- `V86/README_V86.md` — documentation du moteur et de ses limites.

Les dépendances historiques V39–V53 sont restaurées par le workflow `.github/workflows/v86-dependency-regression.yml` depuis `F1_Race_Physics_V57_research_package.zip`, avec contrôle d'intégrité et vérification des modules requis.

Régression V86 élargie exécutée le 21 décembre 2026 : workflow run `50751684677`, résultat **278 tests passés en 25,49 s**.

## V163 — chaîne de duels fusionnée

PR #18, « V163 — chaîne V161 → V160 → V92 → V155 », fusionnée dans main.

Commit de fusion : `c341cfe25cc208a4d72fbb6b7bf3afaa6b99b8a2`.

La chaîne exécute :
1. V161 : mouvement longitudinal synchronisé des 18 voitures.
2. V160 : intégration des vitesses en progression intra-tour.
3. V92 : détection d'une opportunité sur une fenêtre de dépassement.
4. V155 : confirmation du résultat par l'ordre géométrique à l'entrée et à la sortie.

Le jeu de tests V163 a d'abord révélé deux défauts de scénarios : le poursuivant rapide avait déjà dépassé avant l'entrée de la fenêtre, et le cas de défense dépassait le seuil de proximité V92. Les distances initiales des fixtures ont été corrigées sans changer le moteur ni les règles. Résultat final : **4 tests passés en 0,17 s**.

Après fusion, les workflows V163, V155 et V159 sont tous verts sur le commit de fusion.

## Limite technique restante — ne pas masquer

V163 n'est pas encore branché au runtime de course V86. V86 calcule actuellement des états physiques et des temps au tour ; il ne publie pas de sous-états intra-tour synchronisés avec distance, vitesse, accélérateur et frein.

Cette limite est déjà explicitée dans `V158/README_V158.md`. V161 produit des états longitudinaux à partir d'un profil de piste et de paramètres dynamiques de voiture fournis explicitement. Ces paramètres de test ne doivent pas être présentés comme une calibration F1 réelle ni déduits artificiellement des classements ou des temps au tour.

## Prochaine étape de développement

Préparer V164 : définir le producteur de sous-états intra-tour à partir du runtime physique de course, puis le raccorder au collecteur V158 et à la chaîne V163. Avant d'activer le dépassement dans une course V86, établir une correspondance traçable entre les états physiques V86 et les paramètres dynamiques V161. Si une donnée manque, la laisser explicitement manquante ou étiquetée comme hypothèse ; ne pas inventer de télémétrie réelle.

Aucune règle sportive, note pilote, coefficient validé, ni mécanique pneus/trafic gelée n'a été recalibrée dans cette reprise.

## V164 — raccordement du flux runtime aux duels (fusionné)

PR #19 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `326bf32fc8f9a89306501b801cb8ceb1c4b32fc5`.

V164 consomme un `ProgressStreamV157` produit par le collecteur V158, conserve la provenance, détecte les opportunités via V92, puis fait résoudre par V155 exactement la même paire et le même tour.

Tests V164 : **6 réussis en 0,04 s** sur snapshots synthétiques explicites de 18 voitures. Les tests couvrent dépassement, défense, absence d'opportunité, provenance et garde-fous de cohérence.

Workflow CI : `V164 runtime-to-duel pipeline`, push et pull request réussis.

Le raccordement logiciel côté consommateur est maintenant livré. La limite ne change pas : V86 ne publie toujours pas de sous-états intra-tour. La production de ces snapshots depuis un moteur de mouvement réellement exécuté reste le prochain chantier. Aucune donnée n'a été reconstruite depuis les temps au tour.


## V165 — producteur de snapshots depuis le moteur de mouvement (fusionné)

PR #20 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `1d449d1f12845222813a6afef314307f916a6063`.

Fichiers livrés :
- `V165/f1_motion_run_progress_adapter_v165.py`
- `V165/test_f1_motion_run_progress_adapter_v165.py`
- `V165/README_V165.md`
- `.github/workflows/v165-motion-to-progress-stream.yml`

V165 convertit chaque frame horodatée de V161 en snapshot synchronisé V158 contenant les 18 voitures. Il conserve distance intra-tour, vitesse, accélérateur, frein, erreur latérale et provenance. Le numéro de tour par voiture n'avance que lorsqu'un retour de distance modulo circuit est observé. Les frames incomplètes, runs vides et tentatives de requalification de la provenance sont rejetés.

CI GitHub Actions : **5 tests réussis en 0,06 s** (run `51075905734`).

La chaîne producteur V161 → V165 → V158 → V157 est maintenant disponible ; son flux est consommable par V164 (V92/V155). Attention : V161 reste un solveur de mouvement paramétré et explicitement simulé. V165 ne constitue pas encore le raccordement natif au moteur physique V86, qui reste au niveau du tour. La prochaine étape est donc V166 : faire évoluer V86 pour exposer des états dynamiques intra-tour cohérents avec sa physique, sans reconstruire ces états depuis les chronos et sans modifier les règles ni coefficients gelés.


## V166 — contrat de liaison V86 / mouvement intra-tour (fusionné)

PR #21 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `b7cfe73e07b7f64eadf07bf7bc2120260fc4f04a`.

Fichiers livrés :
- `V166/f1_v86_motion_contract_v166.py`
- `V166/test_f1_v86_motion_contract_v166.py`
- `V166/README_V166.md`
- `.github/workflows/v166-v86-motion-contract.yml`

V166 exécute V86 sans le modifier, puis accepte un flux V161→V165 uniquement si les 18 identifiants sont identiques, si la longueur de circuit correspond à celle de V86 (tolérance 0,5 m) et si la provenance reste `SIMULATION_GENERATED`. Les tests CI ont réussi : **4 tests passés en 0,08 s** (run `51078063800`).

Limite explicitement inscrite dans le résultat : `EXTERNAL_PARAMETERIZED_MOTION_NOT_NATIVE_V86_PHYSICS`. Le flux de mouvement conserve son horloge indépendante et n'est pas présenté comme causalement ou temporellement synchronisé avec les chronos/états physiques V86. Aucun mouvement n'est inféré depuis les temps au tour.

### Prochaine étape réelle
V167 devra définir les états dynamiques manquants du moteur de course (accélération, freinage, vitesse, distance, commandes) et les lois/entrées nécessaires à leur calcul, puis les intégrer à un pas de temps V86. Les paramètres non validés devront rester isolés et étiquetés comme hypothèses ; les règles sportives, coefficients et modèles pneus/trafic gelés restent intouchables.


## V167 — fondation cinématique à pas de temps (fusionné)

PR #22 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `96357aaddcf44433e8ce29838406acf91cea221f`.

Fichiers livrés :
- `V167/f1_v86_time_step_runtime_v167.py`
- `V167/test_f1_v86_time_step_runtime_v167.py`
- `V167/README_V167.md`
- `.github/workflows/v167-v86-time-step.yml`

V167 exécute V86 et enrichit le flux paramétré V161 avec accélération (différence finie de vitesse), distance absolue (intégration trapézoïdale des vitesses), compteur de tours, états par voiture et validations strictes sur les 18 identifiants, les horodatages et le circuit. CI PR #22 : workflow `51079140936`, job terminé avec succès ; les 4 tests V167 sont passés.

**Limite maintenue explicitement :** V86 et V161 ont toujours des horloges indépendantes. V167 ne calcule pas encore les forces ni la dynamique depuis les états pneus/carburant/moteur V40/V41. Aucun chrono V86 n'est utilisé pour inférer une vitesse ou une trajectoire. Les paramètres V161 restent externes et paramétrés ; les tests sont synthétiques. Le statut retourné est `NO_CAUSAL_V86_FORCE_TYRE_OR_ENGINE_COUPLING`.

Aucun fichier V86/V40/V41, règlement, coefficient, note pilote ou modèle pneus/trafic gelé n'a été modifié.

### Prochaine étape réelle — V168
Construire le couplage causal : identifier les entrées physiques réellement disponibles dans V40/V41, déterminer quelles grandeurs manquent pour calculer accélération/freinage et vitesse, et ne brancher dans la boucle V86 que les relations physiques justifiables. Toute donnée ou relation non validée restera isolée comme hypothèse ; pas de recalage à partir des chronos de référence.


## V168 — bilan des forces longitudinales et liaison carburant V86 (fusionné)

PR #23 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `99da425a31841976252cc8471801f61cb62c63d4`.

Fichiers livrés :
- `V168/f1_v86_force_balance_v168.py`
- `V168/test_f1_v86_force_balance_v168.py`
- `V168/README_V168.md`
- `.github/workflows/v168-force-balance.yml`

V168 ajoute un intégrateur longitudinal basé sur le bilan des forces : force motrice, freinage, traînée aérodynamique, résistance au roulement et pente, puis accélération, vitesse et distance. Premier couplage causal limité avec V86 : la masse de carburant du ledger V86, par voiture et par tour, contribue à la masse inertielle à chaque frame.

Les forces motrices/freinantes et coefficients véhicule restent des entrées externes explicites ; aucun couple moteur ou force pneu n'est déduit des états V40/V41. Les commandes et l'horloge sont fournies par l'appelant. Les tests utilisent des paramètres synthétiques et ne constituent pas une calibration F1.

CI : workflow réussi sur le commit de tête `6e61407f9c8dcd6def36eb375ddf3bd92dd1a0dc`, 4 tests V168 passés. Un premier run sur le commit intermédiaire précédent a échoué à cause d'une ligne de code invalide ; elle a été corrigée avant le run vert et avant fusion.

Aucun code V86/V40/V41, règle, coefficient gelé, note pilote ou mécanique pneus/trafic n'a été modifié.

### Prochaine étape — V169
Étudier les paramètres moteur et pneus réellement disponibles dans les archives V40/V41 et définir des interfaces de force traçables. Ne raccorder des forces moteur ou pneus que si les modèles et leurs unités permettent une conversion démontrable ; sinon conserver les entrées externes et la limite explicite.


## V169 — audit des sources de force V40/V41 et contrat dimensionnel (fusionné)

PR #24 fusionnée dans `main` le 22 décembre 2026.
Commit de fusion : `92e58b341821dd27f8a822e2e2519880e79cf37e`.

Les sources originales ont été extraites en lecture seule depuis `F1_Race_Physics_V57_research_package.zip` sur la branche d'audit `v169-source-audit`, workflow run `51090748852`. SHA-256 :
- V40 `f1_race_physics_v40.py` : `4646add0802235264e54d4590f80f88e4f93d22df126de55ce6f52e4c1c9a22e`.
- V41 `f1_engine_reliability_v41.py` : `924b259fe8c00f8a858c28f2283015624da33407eb761236cd18373aea9a3f2a`.
- V41 intégration `f1_integrated_physics_v41.py` : `123906024c82dd0b964854a5cafa47b743264fa3a8904e51cd13445f2963d0a0`.

Constat de source : V40 fournit usure, température, carburant, delta de temps au tour et indices de demande du circuit ; V41 fournit santé des quatre composants et indice de risque. Aucun ne fournit couple/puissance moteur, rapport de boîte, rayon de roue, coefficient de friction pneu, charge normale, force de freinage, masse sèche ou surface de traînée. Les indices traction/freinage sont des indices de demande, pas des capacités. Le delta de temps, la santé moteur et l'usure pneu ne sont pas convertibles en newtons.

V169 ajoute une matrice de disponibilité et un contrat dimensionnel externe : force aux roues = couple aux roues / rayon effectif ; limite pneu = coefficient de friction × charge normale ; force utilisable = minimum des deux. Le contrat exige une preuve externe horodatée. Les fixtures de test sont explicitement inéligibles à la physique de course.

CI PR #24 : run `51091235933`, succès, **6 tests passés**. Un premier run a révélé une attente erronée dans un test (calcul N.m / m) ; l'attendu a été corrigé puis la campagne complète a réussi.

Aucune force moteur ou pneu n'est raccordée à V86 faute de sources physiques présentes. Aucun code V40/V41/V86, coefficient gelé, règle, note pilote ou mécanique pneus/trafic n'a été modifié.

### Prochaine étape — V170
Exploiter les archives de télémétrie synchronisée et inventorier, par pilote/session, quelles sources réelles existent pour vitesse, régime moteur, accélérateur, frein, position GPS et éventuelles mesures complémentaires. Évaluer si un couple aux roues ou une charge normale peut être estimé avec une méthode documentée et des données suffisantes. Sans couple/adhérence directement mesurés ou modèle calibré, ne pas injecter de force calculée dans V86.
