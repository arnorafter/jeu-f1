# V266 — intégration des choix d'essais libres

- Le formulaire Nouvelle partie propose, pour chacune des trois séances, un programme technique, une orientation course/qualification, une charge d'essence (10/25/50/100 %) et un composé de pneus.
- L'API valide les trois choix indépendamment. L'orientation, le programme technique et le carburant sont explicitement privés ; le composé de pneus est public.
- L'API de classement accepte les données de chronométrage réelles des 18 pilotes, trie les temps, calcule l'écart au meilleur temps et conserve les pilotes sans temps.
- L'écran expose window.displayFreePracticeClassificationV266(session, rows) pour afficher le classement complet lorsqu'une séance lui transmet ses données chronométrées.
- Tests couvrent la validation, les endpoints, la confidentialité, le tri, les écarts et la présence des 18 pilotes.
- Aucune consommation, masse de carburant, incidence chronométrique ni temps de tour n'est inventé.

## Limite d'intégration restante

Le formulaire et les contrats API sont raccordés. La boucle physique qui exécute réellement les trois séances et appelle le rendu de classement à la fin de chacune n'est pas encore reliée au moteur de course. Les effets du carburant et de l'orientation sur les chronos restent bloqués jusqu'à validation des sources physiques et des calibrations.
