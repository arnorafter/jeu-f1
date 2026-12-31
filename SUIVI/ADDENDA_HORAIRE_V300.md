# Addendum append-only — V300 — 28 décembre 2026

Branche : `feature/v295-season-rain-integration` · PR #177 · base `feature/v294-rain-slick-physics`.

## Banc de sensibilité isolé de l'intensité de pluie

V300 ajoute `run_rain_sensitivity_v300`, un banc d'expérience qui exécute la même course live V101/V299 sur la timeline météo V292 avec plusieurs intensités de pluie explicitement fournies par l'appelant.

Chaque scénario expose la couverture des 18 voitures et des tours, puis ventile entre tours RAIN et NONE :
- usure moyenne par tour ;
- consommation de carburant moyenne ;
- delta physique pneus moyen ;
- temps moyen au tour ;
- gomme et carburant restants ;
- temps final moyen et nombre d'arrêts.

## Garde-fous

- Statut explicite `EXPLORATORY_NOT_APPROVED`.
- Les intensités de scénario (0,25 / 0,50 / 0,75 dans le test) sont uniquement des entrées expérimentales. Ce ne sont ni des valeurs par défaut, ni une recommandation, ni une calibration de production.
- Aucun mapping `track_wetness` → `rain_intensity`, aucune intensité par défaut, aucun composé humide, aucun changement de coefficient V40/V41.
- Aucun raccord automatique à V261, aucun changement de paramètres de production ou de règles sportives.
- Le banc refuse les scénarios vides, dupliqués, non numériques, non finis ou hors bornes, ainsi qu'une grille autre que les 18 voitures.

## CI

- Nouveau module : `V300/rain_sensitivity_v300.py`.
- Tests : `V300/test_rain_sensitivity_v300.py`.
- Documentation : `V300/README_V300.md`.
- Workflow ciblé : [run 52357674686](https://github.com/arnorafter/jeu-f1/actions/runs/52357674686), en cours au moment de ce relevé.
- Régression générale : [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730), en attente au moment de ce relevé. Aucun résultat n'est présumé.

Commits : module `0cfb307c`, tests `9d1540cf`, documentation `a4b16e3b`, CI ciblée `74b084af`, CI générale `8ef68cab`.

Aucun pourcentage global supplémentaire n'est revendiqué avant validation CI et clôture des tâches de readiness. Aucun merge, rebase, déploiement, service externe, coût ou facturation.


### Résultat CI ciblée — V300 — 28 décembre 2026

- Workflow V295/V296 [run 52357674686](https://github.com/arnorafter/jeu-f1/actions/runs/52357674686) : **success — 87 tests réussis et 15 sous-tests réussis**.
- Les trois scénarios d'intensité sont exécutés sur 18 voitures et 4 tours ; les journaux physiques et classements sont complets pour chaque scénario.
- Les contrôles de saisie (liste vide, doublons, booléen, NaN, hors bornes), grille incomplète et timeline non contiguë sont verts.
- La régression générale V86 [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730) reste en cours. Aucun succès global n'est annoncé avant son achèvement.


### Régression générale V86 validée — V300 — 28 décembre 2026

- GitHub Actions V86 [run 52357683730](https://github.com/arnorafter/jeu-f1/actions/runs/52357683730) : **success — 577 tests réussis, 1 ignoré et 22 sous-tests réussis**.
- Cette exécution inclut le test V300 de sensibilité, V299, V298 et le socle historique intégré. Les étapes du job, y compris l'audit GPS V198 et le dépôt de son artefact, ont toutes terminé avec succès.
- La CI ciblée V300 reste verte : 87 tests + 15 sous-tests (run 52357674686).
- Un second run ciblé sur la version qui publie l'artefact JSON du banc est en cours : [run 52358099278](https://github.com/arnorafter/jeu-f1/actions/runs/52358099278). La version du workflow qui ajoute explicitement V292/V294 au PYTHONPATH est suivie dans ce run ; aucun artefact n'est déclaré disponible avant son upload.


### Correctif du runner de rapport — 28 décembre 2026

- Le premier lancement du runner JSON [run 52358099278](https://github.com/arnorafter/jeu-f1/actions/runs/52358099278) a échoué avant la simulation : le PYTHONPATH dédié au script n'exposait pas le module de snapshot V215 importé par V91. Les suites de tests ciblées et générale précédentes étaient vertes ; l'échec concernait uniquement le nouveau runner d'artefact.
- Correction minimale du workflow : ajout explicite de V215 dans le PYTHONPATH du runner. Aucun code physique ni module historique n'a été modifié.
- Nouveau run ciblé [52358298487](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487) en attente ; l'artefact JSON ne sera déclaré disponible qu'après succès de l'étape de génération et de l'upload.


### Seconde régression générale V86 validée — 28 décembre 2026

- GitHub Actions V86 [run 52358099375](https://github.com/arnorafter/jeu-f1/actions/runs/52358099375) : **success — 577 tests réussis, 1 ignoré et 22 sous-tests réussis**.
- Cette exécution valide le test V300 ajouté, le pont V299 et le socle historique sur la référence PR.
- Une précision a été ajoutée au contrat V300 : la timeline V292 fournit uniquement les marqueurs RAIN/NONE ; les températures et le vent restent ceux de la configuration V91 de base et ne sont pas injectés tour par tour. Le rapport expose maintenant explicitement `temperature_timeline_applied=false`, `wind_timeline_applied=false` et les températures de base utilisées.
- Les nouveaux tests de ce contrat et le workflow avec l'artefact JSON sont suivis dans les runs [52358474578](https://github.com/arnorafter/jeu-f1/actions/runs/52358474578) et [52358474727](https://github.com/arnorafter/jeu-f1/actions/runs/52358474727), encore en attente.


### Premier rapport numérique reproductible — artefact CI — 28 décembre 2026

Le runner V300 [run 52358298487](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487) a généré et téléversé l'artefact [v300-rain-sensitivity-report](https://github.com/arnorafter/jeu-f1/actions/runs/52358298487/artifacts/18077660320).

Scénario de démonstration contrôlé : 18 voitures, 4 tours, un seul tour pluvieux (tour 2), 18 arrêts planifiés au tour 2 pour conserver un protocole identique. Températures de base fixes ; seuls les marqueurs RAIN/NONE sont repris de V292.

| Intensité expérimentale | Temps moyen au tour (ensemble) | Temps final moyen | Delta physique pneus moyen sur le tour pluvieux |
|---:|---:|---:|---:|
| 0,25 | 92,2732 s | 390,9471 s | 1,3361 s |
| 0,50 | 92,3524 s | 391,2642 s | 1,6531 s |
| 0,75 | 92,4317 s | 391,5812 s | 1,9701 s |

Sur le seul tour pluvieux, l'usure moyenne observée baisse de 0,02279 à 0,02039 et la consommation moyenne de 1,485 à 1,455 kg lorsque l'entrée d'intensité augmente de 0,25 à 0,75 ; le delta physique pneus augmente. Ce sont les effets des coefficients V40 déjà existants, pas une calibration nouvelle.

**Portée limitée :** quatre tours synthétiques, un seul tour de pluie, température/vent fixes, arrêts identiques. Ces valeurs ne suffisent pas à calibrer les 18 GP ni à valider un mapping de l'humidité de piste. Elles restent exploratoires et non approuvées.
