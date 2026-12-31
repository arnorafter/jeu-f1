# Jeu F1 — vérification détaillée des 12 désaccords V198
Date : 31 décembre 2026
Branche : `feature/v332-full-season-integrated-simulation`
Sources : run V86 [52957864677](https://github.com/arnorafter/jeu-f1/actions/runs/52957864677), artefact V198 [18326308272](https://github.com/arnorafter/jeu-f1/actions/runs/52957864677/artifacts/18326308272), données sources V190 [17902446818] et V192 [17905391329].

## Résultat de la vérification
L'artefact V198 contient 48 événements candidats, 35 comparaisons position/GPS, 23 accords et 12 désaccords. Les 12 désaccords sont répartis sur 12 événements. Tous ont un relevé de classement commun à l'horodatage exact de l'événement.

Le code V198 compare le classement à l'horodatage exact avec, pour chaque pilote, l'échantillon GPS enregistré le plus proche. Il n'interpole ni les positions ni le GPS. Le décalage entre l'horodatage du classement et l'échantillon GPS sélectionné va de 24 à 161 ms. Les deux échantillons GPS d'une même comparaison ont le même horodatage : le décalage GPS entre les deux pilotes est donc nul dans les 12 cas.

## Détail des 12 désaccords

| GP | Pilotes (attaquant / défenseur) | Écart longitudinal GPS | Décalage GPS / classement | Somme des distances au centreline |
|---|---:|---:|---:|---:|
| Chine | 31 / 3 | -0,876 m | +161 ms | 12,892 m |
| Chine | 23 / 3 | -12,335 m | -24 ms | 14,302 m |
| Australie | 44 / 14 | -7,374 m | -51 ms | 4,189 m |
| Australie | 20 / 23 | -2,934 m | -88 ms | 3,652 m |
| Canada | 16 / 22 | -3,169 m | +43 ms | 9,183 m |
| Espagne | 55 / 44 | -11,503 m | +40 ms | 5,644 m |
| Autriche | 23 / 22 | -0,306 m | +95 ms | 0,950 m |
| Pays-Bas | 16 / 11 | -4,710 m | +32 ms | 2,540 m |
| Pays-Bas | 10 / 18 | -2,227 m | -113 ms | 4,428 m |
| Mexique | 14 / 30 | -19,681 m | +50 ms | 8,429 m |
| Abu Dhabi | 63 / 10 | +1,272 m | -59 ms | 2,773 m |
| Abu Dhabi | 10 / 63 | -1,272 m | -59 ms | 2,773 m |

Signe négatif : le GPS projeté place le défenseur devant ; signe positif : il place l'attaquant devant.

## Ce que l'on peut conclure
- **Pas de désynchronisation entre les deux GPS** : les échantillons utilisés pour les deux pilotes ont le même horodatage.
- **Décalage temporel résiduel** : le GPS le plus proche n'est pas toujours à l'instant exact du classement (24 à 161 ms). V198 n'interpole pas.
- **Projection géométrique à prendre en compte** : les distances individuelles au tracé varient et la somme de ces distances est parfois supérieure à l'écart longitudinal calculé. Cette somme n'est pas une borne statistique formelle de l'erreur longitudinale ; elle sert seulement de repère de prudence.
- Quatre cas ont un écart longitudinal supérieur à cette somme de distances au tracé : Australie 44/14, Espagne 55/44, Pays-Bas 16/11 et Mexique 14/30. Ils méritent une vérification temporelle et géométrique renforcée.
- Les autres cas ne permettent pas de distinguer proprement une inversion réelle d'un effet de projection ou de proximité temporelle.
- À Abu Dhabi, les deux lignes concernent la même paire de pilotes dans deux événements réciproques séparés de 47 ms. Il faut les traiter comme un seul épisode potentiel à examiner, pas comme deux dépassements indépendants.

## Verdict
**Les 12 désaccords sont expliqués comme des contradictions entre deux mesures, mais leur cause n'est pas encore établie individuellement.** Le diagnostic V198 ne prouve ni 12 dépassements, ni 12 erreurs du moteur, ni 12 erreurs du classement.

Aucune correction de classement, aucun changement de règle sportive et aucune modification du moteur de course ne sont autorisés par ces résultats. La prochaine vérification nécessaire est un audit temporel qui interpole la progression GPS entre les deux échantillons encadrant chaque horodatage de classement, puis contrôle la stabilité de la projection sur les échantillons voisins. Les cas Australie 44/14, Espagne 55/44, Pays-Bas 16/11 et Mexique 14/30 sont prioritaires.

## Garde-fous
- Paramètres sportifs, ratings pilotes, chronos, classements historiques, coefficients et moteur de production inchangés.
- PR #194 conservée ouverte et non fusionnée.
- Aucun coût ou service payant activé.


## Vérification temporelle complémentaire V199 — résultat final

Le workflow V199 [51934553362](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362) a terminé avec succès et publié l'artefact [17905844256](https://github.com/arnorafter/jeu-f1/actions/runs/51934553362/artifacts/17905844256). Les 35 snapshots ont un encadrement GPS commun complet :
- 23 brackets GPS soutiennent l'ordre du classement ;
- 11 brackets montrent le même ordre GPS contradictoire avant et après le snapshot de classement ;
- 1 bracket traverse un changement d'ordre entre les deux échantillons GPS : Espagne, 55/44.

Les 12 désaccords V198 sont donc clarifiés comme suit : 11 contradictions persistantes entre sources, non expliquées par un simple échantillon GPS isolé ou par un croisement temporel dans le bracket ; 1 cas temporellement ambigu. Les 11 cas persistants ne permettent toujours pas d'identifier à eux seuls la source fautive (position feed, alignement/projection GPS ou définition des événements candidats). Aucun dépassement n'est confirmé. **Enquête V198/V199 clôturée au niveau diagnostic ; aucune correction du moteur ou des classements n'est justifiée.**

La météo peut reprendre. Les paramètres gelés restent inchangés.
