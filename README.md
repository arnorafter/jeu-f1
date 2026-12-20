# jeu-f1

Projet de jeu de gestion et simulation de Formule 1.

## Référentiel technique officiel

Le seul référentiel actif pour le potentiel chronométrique statique des voitures est [le référentiel officiel moteur et châssis](SPECIFICATIONS/MOTEUR_CHASSIS_REFERENCE_UNIQUE.md). Le classeur approuvé reste la source de vérité.

Le raccordement de ce potentiel au moteur de course est implémenté dans [V92](V92/README_V92.md). V92 prépare la grille pour le moteur V91 sans modifier les règles sportives ni les effets dynamiques.

Les systèmes distincts de fiabilité/usure moteur, de modes moteur, de consommation, de pneus et de stratégie de course restent séparés de cette calibration statique.

## Prochain raccordement

Le chantier V98 documente le contrat de raccordement de la Safety Car à l'orchestration de saison, ainsi que les limites actuelles entre neutralisation physique V91 et contrôle de course V87 : [V98 — contrat de raccordement](V98/README_V98.md). Cette note est une spécification de travail, pas une fonctionnalité livrée.


## Suivi du projet

Consulter le [tableau de bord horaire](SUIVI/AVANCEMENT_HORAIRE.md) pour l'avancement, les deltas, les livraisons et les tests.
