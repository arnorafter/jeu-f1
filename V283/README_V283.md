# V283 — comparaison isolée des réponses chronométriques des 18 pilotes

## Protocole

- Reprend les mêmes entrées expérimentales que V153 : Australie, voiture de référence 74,9546706093293 s, 40 kg, Medium au départ, arrêt commun au tour 5 en Hard, équipe 70, variation de rythme 0 s, graine 20261221.
- Exécute 18 simulations distinctes. Dans chaque simulation, un pilote cible reçoit la voiture de référence ; les 17 autres voitures sont décalées de +10 s par tour afin de rester hors de portée pendant l'échantillon de 10 tours.
- Compare le temps du pilote isolé au résultat V153 en grille complète pour mesurer la sensibilité aux interactions de course.

## Portée et limites

V283 est un diagnostic d'interaction et d'exposition, pas une mesure causale de talent. Le delta isolé − grille complète ne constitue pas un coefficient pilote→secondes. Les comportements de décision, la physique V40/V41 et les effets pneus restent expérimentaux. Aucun coefficient V4, note, paramètre de production ou règle sportive n'est modifié.

**Statut :** `EXPLORATORY_NOT_FROZEN`.

Test : `python -m pytest -q V283/test_isolated_driver_chrono_experiment_v283.py`.


## Validation CI V283

GitHub Actions V86 [run 52292088865](https://github.com/arnorafter/jeu-f1/actions/runs/52292088865) : **549 tests réussis, 1 ignoré, 17 sous-tests réussis** ; audit GPS V198 réussi. Le test vérifie les 18 pilotes, 180 tours isolés, la reproductibilité par pilote, la position cible en tête et le statut non gelé.
