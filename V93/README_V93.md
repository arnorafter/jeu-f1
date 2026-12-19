# V93 — première course réellement exécutée avec le potentiel voiture

V93 ajoute une fonction d'orchestration minimale : elle prépare les 18 voitures avec le potentiel statique V92 pour le GP demandé, puis transmet cette grille au moteur physique V91 inchangé.

## Fonction
`simulate_integrated_race_v93(cars, config, gp)` retourne le résultat V91 et les six potentiels voiture utilisés. Le calcul statique est appliqué une seule fois à la copie de grille ; la grille source n'est pas modifiée.

## Validation
Le test d'intégration utilise le roster officiel de 18 pilotes restauré par la CI depuis l'archive historique, exécute une vraie boucle V91, vérifie les 18 classements, les 72 décisions et enregistrements physiques sur quatre tours, les 18 arrêts planifiés, la transmission de la Safety Car et la présence des six profils voiture. Un second test vérifie la reproductibilité et l'absence de mutation des voitures source.

Circuit et conditions de ce test sont synthétiques. Cette livraison prouve l'enchaînement V92 → V91, pas encore une simulation de saison, une interface jouable ou la complétude de toutes les règles de pneus humides et de neutralisation.
