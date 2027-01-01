# V445 — raccordement du garde-fou continu au duel géométrique

Date : 1 janvier 2027

## Problème traité
V395 raccordait un scénario de dépassement à la géométrie réelle du circuit, mais son indicateur `candidate_accepted` reposait sur l'acceptation V385 et l'absence de chevauchement aux seuls instants échantillonnés. Il ne rendait pas obligatoire la certification de chaque intervalle entre deux échantillons.

## Livraison additive
- Nouveau module `V445/continuous_track_aware_duel_v445.py`.
- V445 compose V395 avec le garde-fou continu V413, qui appelle l'audit conservatif de rectangles balayés V404.
- Un duel n'est accepté que si V395 l'accepte, si aucun chevauchement n'est observé et si tous les intervalles sont certifiés libres.
- Le nombre de subdivisions reste un paramètre QA explicite (4096 par défaut dans V445) ; aucune dimension véhicule, largeur de piste, tolérance sportive, règle de priorité ou responsabilité n'est inventée.
- Les circuits non audités restent refusés par défaut.

## Tests ajoutés
- Cohérence de l'acceptation échantillonnée et balayée.
- Refus par défaut d'un circuit non audité.
- Validation du paramètre de subdivision.
- Workflow dédié : tests V445, régression V413/V404 et compilation des modules.

## Limites
- Le modèle continu V404 certifie sous son hypothèse d'interpolation linéaire des centres et d'interpolation d'angle par arc le plus court ; il ne prouve pas une trajectoire arbitraire entre échantillons.
- Ce garde-fou ne certifie pas les limites de piste lorsque les largeurs locales ne sont pas connues.
- Il ne décide pas qui est responsable, qui a priorité, ni s'il y a pénalité.
- Aucun changement des règles sportives, de la physique, des profils V440/V442 ou des versions antérieures.

## Statut
Le commit et le résultat GitHub Actions seront inscrits après confirmation réelle. Aucun résultat de test n'est présumé.


## Résultat CI confirmé

- GitHub Actions : [run 53164419262](https://github.com/arnorafter/jeu-f1/actions/runs/53164419262), conclusion `success`.
- Tests V445 : success.
- Régression continue V413/V404 : success.
- Compilation V377/V393/V394/V395/V404/V413/V445 : success.
- Le job `continuous-duel` est terminé avec conclusion success. Aucun test n'est annoncé sur `main` : la validation porte sur la branche dédiée V445.
