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
