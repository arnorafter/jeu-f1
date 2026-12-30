# V302 — réconciliation du diagnostic de préparation

V302 ajoute une couche de lecture au-dessus de l'audit historique V118 sans modifier ni réécrire celui-ci.

## Corrections factuelles du tableau de préparation

- Géométrie des 18 circuits : disponible avec réserves de qualité. Les longueurs et répartitions sont présentes ; les facteurs V40 restent des simplifications neutres, pas des mesures physiques.

- Distances des 18 GP : disponibles via V272.
- Charges initiales de carburant : calculées via V282.
- Chronos neutres : disponibles via V130/V132 et raccordés aux plans via V275. Ils sont distincts du rythme individuel des pilotes.
- Rythme pilote : les profils V51/V116 existent, mais leur conversion en secondes par tour reste non calibrée.
- Réglages : le parcours sec est disponible. V322 produit les plages numériques, V257 contrôle côté serveur les 54 fiches et les 432 valeurs humaines, puis V253 raccorde les malus approuvés aux plans V119 pour les 18 voitures de chaque GP. Les choix restent manuels ; la simulation humide n'est pas couverte par ce raccord sec.
- Stratégies slick : raccordées via V284–V288 ; la pluie agit désormais sur les slicks via V294/V295. Les composés intermédiaires/pluie et les changements automatiques restent hors périmètre.
- Météo : génération déterministe de saison raccordée via V292/V295/V321. Cela ne constitue pas une politique Safety Car.
- Incidents/Safety Car : toujours manquants côté production ; V127/V128 fournissent le contrat, pas un générateur validé.

## Garantie

Le rapport V302 ne rend jamais la simulation prête. Il conserve le verrou tant qu'une politique de production d'incidents et de Safety Car n'est pas approuvée. Aucune valeur sportive, coefficient, chronométrage ou règle n'est modifié.

## Test

`python -m pytest -q V302/test_readiness_overlay_v302.py`
