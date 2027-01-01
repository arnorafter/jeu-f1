# V437 — Abu Dhabi : corridor provisoire pour débloquer les tests de duels

Date : 1 janvier 2027

## Décision de développement

Le blocage sur l'obtention de frontières mesurées au mètre près est levé pour les tests de développement. V437 utilise un corridor provisoire nominal de 12 m autour de la centreline OSM actuelle V432, avec 6 m de demi-largeur de chaque côté.

Ce profil est explicitement une approximation de QA, pas une mesure FIA des limites de piste. Il ne doit pas servir à prononcer une sortie de piste réelle ni une pénalité sportive définitive. La source publique de présentation du circuit mentionne une largeur générale de 12 m, mais ce chiffre n'est pas un relevé local de la configuration GP 2021+ ; V437 l'utilise uniquement comme dimension de travail pour les essais.

## Géométrie

- Centreline : V432, relation OSM 11378665, layout GP 2021+.
- Longueur de la polyline OSM : 5 296,915 m ; référence FIA : 5 281 m.
- Échantillonnage : 10 m ; 530 stations.
- Demi-largeur gauche provisoire : 6 m.
- Demi-largeur droite provisoire : 6 m.
- La centreline n'est ni déplacée ni recalée dans V437.

## Tests ajoutés

V437 reconstruit un TrackGeometryV393 depuis la centreline et ajoute les deux demi-largeurs provisoires. Il rejoue les quatre scénarios déjà définis pour Abu Dhabi : intérieur et extérieur sur deux fenêtres de virage stables et séparées.

Chaque scénario vérifie :
- absence de chevauchement des rectangles des deux voitures ;
- acceptation par le balayage continu V413 ;
- stabilité de l'identité intérieur/extérieur V429 ;
- présence d'une marge positive aux bords provisoires pour les deux voitures.

## Périmètre et limites

- Le profil sert à faire fonctionner les tests de duels et de marge de bord.
- Il ne certifie pas les limites FIA exactes, la zone de dégagement, les vibreurs ou les murs.
- Il ne change ni les règles de dépassement, ni les pénalités, ni le moteur de simulation.
- Si une meilleure source de bords est récupérée plus tard, le profil pourra être remplacé sans bloquer les tests de duels.

## CI / livraison

V437 est ajouté au workflow V396 (tests et compileall). Le workflow est lancé sur la branche de travail ; résultat à confirmer.
PR #243 reste ouverte et en brouillon. Aucun merge ni déploiement.
Avancement global maintenu à 87 % jusqu'à réussite CI et validation de la série de probes.
