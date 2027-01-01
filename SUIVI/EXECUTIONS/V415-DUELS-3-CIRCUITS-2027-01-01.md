# V415 — duels intérieur/extérieur sur Abu Dhabi, Zandvoort et Imola — 1 janvier 2027

## Objectif
Raccorder les trois tracés récupérés en V406 au même calcul géométrique de duel V393, au balayage continu V404 et au gate fail-closed V413. Le travail porte uniquement sur des duels à deux voitures.

## Adaptateur de géométrie
- Nouveau module `V415/three_circuit_duel_adapter_v415.py`.
- Conversion des coordonnées lon/lat V406 vers un plan métrique local par projection azimutale équidistante sphérique.
- Reconstruction des abscisses curvilignes à partir de la polyligne fermée.
- Les largeurs restent explicitement absentes : les valeurs V406 sont des références globales, pas des profils locaux gauche/droite. Aucune marge de bord de piste n'est calculée ni présumée.

## Scénarios exécutés
- Six probes synthétiques : un dépassement intérieur et un dépassement extérieur sur une fenêtre de virage stable pour chacun des trois circuits.
- Les 18 flux de voitures sont synchronisés ; la paire C00/C01 est seule évaluée par le calcul V393.
- Dimensions de voiture et mouvements sont des entrées de test synthétiques, pas des mesures de télémétrie réelle.
- Même chaîne de calcul : V393 (projection monde, rectangles orientés, intérieur/extérieur) → V404 (balayage continu conservatif) → V413 (acceptation fail-closed).

## Résultats CI
GitHub Actions V415 run [53129211425](https://github.com/arnorafter/jeu-f1/actions/runs/53129211425) : **success** sur le commit `a2f3abcd44fd4cbc4f39b7390fcec2b68822d514`.

| Circuit | Côté | Overlaps échantillonnés | Intervalles libres certifiés | Non résolus | Gate V413 |
|---|---|---:|---:|---:|---|
| Abu Dhabi | Intérieur | 0 | 4/4 | 0 | Accepté pour le seul contrôle de contact |
| Abu Dhabi | Extérieur | 0 | 4/4 | 0 | Accepté pour le seul contrôle de contact |
| Zandvoort | Intérieur | 0 | 4/4 | 0 | Accepté pour le seul contrôle de contact |
| Zandvoort | Extérieur | 0 | 3/4 | 1 | Refusé |
| Imola | Intérieur | 0 | 4/4 | 0 | Accepté pour le seul contrôle de contact |
| Imola | Extérieur | 0 | 4/4 | 0 | Accepté pour le seul contrôle de contact |

La CI V403 d'intégration et de régression, sur le même commit, est également verte : [run 53129211378](https://github.com/arnorafter/jeu-f1/actions/runs/53129211378). Elle exécute les tests V403/V405/V415, les régressions V404/V402/V401/V393/V394/V395 et la compilation.

## Interprétation et limites
- Les six scénarios ont zéro overlap aux poses échantillonnées.
- Le gate V413 refuse correctement le scénario extérieur Zandvoort : un intervalle sur quatre reste non résolu. Il n'est pas transformé en passage sûr.
- Les cinq autres scénarios sont certifiés sans contact **sous le modèle interpolé V404 et les mouvements synthétiques de test uniquement**.
- Aucun de ces résultats ne certifie les limites de piste : V406 ne fournit pas de largeur locale gauche/droite. Les résultats « accepté » signifient uniquement que le gate de contact continu V413 passe, pas que le dépassement est légal ou prêt pour la production.
- Aucun circuit n'est promu production, aucun chargement par défaut n'est activé, et aucun raccordement au moteur de course actif n'est effectué.
- Aucun paramètre sportif, priorité, responsabilité, règle d'incident, pénalité ou Safety Car n'est modifié.

## Suite prioritaire
1. Examiner et raffiner l'intervalle non résolu de Zandvoort extérieur sans relâcher le gate V413.
2. Acquérir/valider des profils locaux de largeur gauche/droite pour Abu Dhabi, Zandvoort et Imola avant toute affirmation sur les limites de piste.
3. Étendre les probes à plusieurs secteurs et changements de courbure, puis raccorder au moteur actif uniquement après validation des sources et des contrôles.
4. Garder la PR #243 en brouillon tant que les gates globaux et les preuves de production ne sont pas clos.

**Avancement global conservé à 87 % (delta fonctionnel global +0 point)** : cette livraison fait progresser la validation de recherche des duels, mais ne clôt pas la latéralité générale ni le raccordement production.


## Complément V416 — raffinement temporel Zandvoort extérieur — 1 janvier 2027

- Le probe grossier original (pas de 2,0 s) reste inchangé et conserve son résultat : 3/4 intervalles certifiés libres, 1 unresolved, donc rejet V413.
- Ajout d'un test de raffinement qui repart des mêmes keyframes synthétiques et subdivise la timeline à 0,5 s (17 poses sur 8 secondes), sans modifier les dimensions, le seuil SAT, le modèle V404, le nombre maximal de subdivisions, ni le gate V413.
- Résultat : le test confirme que le probe raffiné est contact-free aux poses, que tous les intervalles sont certifiés libres par V404 et que V413 l'accepte. Le nombre d'intervalles unresolved est nul (16 intervalles évalués).
- Cette résolution démontre que le blocage grossier venait d'une preuve temporelle trop peu fine sous le modèle interpolé, et non d'une permission accordée en assouplissant le gate. Elle ne constitue toujours pas une validation de limites de piste, de télémétrie réelle ou de production : les trajectoires sont synthétiques et les profils de largeur locaux manquent.
- V415 CI run [53129775180](https://github.com/arnorafter/jeu-f1/actions/runs/53129775180) : success, y compris le nouveau test de raffinement, les régressions V413/V404 et la compilation.
- Le scénario de référence grossier reste refusé dans la matrice initiale afin de garder visible la différence entre preuve grossière et preuve raffinée.


## Complément V417 — fenêtres de virage séparées — 1 janvier 2027

- Extension des probes à toutes les fenêtres de virage stables et séparées que les trois centrelines permettent d'identifier sans inventer de géométrie : Abu Dhabi 1 fenêtre, Zandvoort 2 fenêtres séparées (stations 884,0 m et 2325,5 m), Imola 1 fenêtre.
- Huit scénarios intérieur/extérieur au total, avec timeline synthétique subdivisée à 1,0 s et 1024 sous-intervalles V404 par intervalle temporel.
- Résultat des huit scénarios : zéro overlap échantillonné, 8/8 intervalles temporels certifiés libres par scénario, zéro unresolved, gate V413 accepté.
- La source ne permet pas de trouver deux fenêtres suffisamment séparées et stables sur Abu Dhabi ni Imola avec le filtre actuel ; le test n'en invente pas. Les huit passes restent synthétiques, sans profils locaux de largeur ni preuve de limites de piste.
- V415 CI [run 53129899793](https://github.com/arnorafter/jeu-f1/actions/runs/53129899793) : success. V403 intégration/régression [run 53129899804](https://github.com/arnorafter/jeu-f1/actions/runs/53129899804) : success, incluant V415/V405 et les suites géométriques V404/V402/V401/V393/V394/V395.
- Ce complément renforce la couverture géométrique de recherche, sans promotion de circuit en production.
