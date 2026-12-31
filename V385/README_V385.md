# V385 — exécuteur de scénarios de dépassement de bout en bout

V385 exécute les quatre profils V384 dans la chaîne existante :

`V384 → V381 → V380 → V383`

Pour chaque scénario, le résultat expose :
- le plan de phases et les trajectoires latérales générées ;
- les trajectoires réellement suivies par V380 et l'erreur maximale de suivi ;
- le résultat longitudinal V382 (écart côte à côte et avance à la sortie) ;
- les conflits détectés par l'audit d'enveloppes circulaires V383 ;
- l'écart latéral final par rapport à la position initiale de l'attaquant et du défenseur ;
- la concordance entre le résultat longitudinal mesuré et l'attente QA déclarée par V384.

## Résultats attendus des fixtures de test

| Scénario | Résultat longitudinal attendu | Acceptation intégrée |
|---|---|---|
| inside_pass | dépassement réussi | accepté si aucune enveloppe ne se chevauche |
| outside_pass | dépassement réussi | accepté si aucune enveloppe ne se chevauche |
| side_by_side | pas de dépassement terminé | refusé |
| aborted_attempt | tentative avortée | refusé |

Les profils longitudinaux, limites latérales, rayon d'enveloppe et seuils d'acceptation utilisés dans les tests sont des entrées synthétiques de QA. Ils ne constituent ni des dimensions de voiture, ni des coefficients de physique, ni des règles sportives validées.

## Limites conservées

V385 n'ajoute pas de solveur de contact physique. V383 reste un dépistage géométrique par enveloppes circulaires de centre Frenet ; il ne modélise ni rotation, ni forme de carrosserie, ni limites de piste. V380 reste un contrôleur latéral 1D borné. Aucun résultat de test ne certifie encore la position latérale réelle des voitures sur les circuits.
