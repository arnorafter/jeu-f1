# V92 — détecteur géométrique intra-tour des dépassements

Cette livraison est additive à V92 potentiel voiture. Elle ne modifie pas les fichiers déjà présents dans ce dossier.

- Détecte le franchissement réel d'une fenêtre à partir de la distance cumulée et des horodatages par voiture/tour.
- Interpole l'instant de passage, compare les voitures au même point et n'émet une opportunité que si l'écart mesuré respecte le seuil de la fenêtre.
- Contrôle les trous de télémétrie, la vitesse minimale, l'erreur latérale, les doublons fenêtre/voiture.
- Fournit une projection XY vers une centerline exprimée en mètres et un adaptateur optionnel vers DuelOpportunityV55.
- Catalogue de test : une fenêtre éligible sur chacun des 18 GP (les 75 fenêtres V89 détaillées restent dans le package de recherche local V90/V89).

## Validation technique
Les tests V92 vérifient l'interpolation, le filtrage qualité, les appariements, la projection XY et la couverture des 18 circuits. Un test local distinct a également fait passer un franchissement détecté par le contrôleur V90 puis par V86 pneus/V55 duels sur une grille de 18 voitures.

## Réserve empirique
Les archives télémétriques versionnées sont des séances de qualification, pas des courses multi-voitures synchronisées. Le détecteur fonctionne sur son contrat de données et sur des scénarios déterministes, mais la fréquence empirique des dépassements et la calibration des gains chronométriques ne sont pas validées sur données de course réelles. La projection GPS exige une centerline du layout exact, le même sens de circulation et une transformation XY alignée. Les gains V89 gardent le statut MODEL_ESTIMATE_NOT_EMPIRICAL.

Aucune caractéristique pilote gelée, aucun coefficient de chrono, aucune pondération ni règle sportive validée n'est modifié. Monaco historique et Monaco BIS restent exclus de l'agrégat des 18 GP.
