# Essais libres — stratégie, carburant, pneus et classement

**Statut : règles de conception validées par le joueur — 26 décembre 2026.**
**Complément à :** `REGLAGES_ESSAIS_LIBRES_REFERENCE.md`.
Ce document complète les règles des trois séances sans modifier les quatre programmes techniques ni les huit paramètres de réglage déjà validés.

## 1. Choix avant chaque séance

Avant chacune des trois séances, le joueur choisit séparément :

- **Orientation de la séance :** plutôt course ou plutôt qualification.
- **Charge de carburant :** 10 %, 25 %, 50 % ou 100 % de la capacité du réservoir.
- **Programme technique :** l'un des quatre programmes validés (Aérodynamique, Grip mécanique, Freinage, Vitesse et traction).

L'orientation course/qualification détermine le contexte de performance à travailler et les conditions d'évaluation des réglages. Elle ne remplace pas le choix du programme technique. La charge de carburant est une décision de simulation et doit influencer le poids et le comportement chronométrique selon le modèle physique réel du jeu. Aucun kilogramme ou coefficient de consommation ne doit être inventé pour cette intégration.

## 2. Visibilité des informations à la concurrence

| Information | Visible aux concurrents ? |
|---|---|
| Temps au tour et classement | Oui |
| Type de pneus utilisé (tendre, medium, dur, intermédiaire, pluie) | **Oui** |
| Orientation de la séance (course ou qualification) | Non |
| Charge de carburant (10/25/50/100 %) | Non |
| Programme technique choisi | Non |

Les concurrents peuvent donc observer les chronos et les pneus, mais ne peuvent pas déduire avec certitude la charge d'essence ni savoir si le pilote travaille en configuration course ou qualification. Cette incertitude est volontaire et doit être conservée dans l'interface et les données communiquées aux équipes IA.

## 3. Classement après chaque séance

À la fin de chacune des trois séances, afficher un classement complet des **18 pilotes**, du premier au dernier, avec au minimum :

- position ;
- pilote et écurie ;
- meilleur temps de la séance ;
- écart au meilleur temps.

Le classement doit inclure tous les pilotes, même ceux qui n'ont pas réalisé de temps exploitable : leur statut doit être explicite et ils ne doivent pas disparaître de la liste. Le classement d'une séance ne doit pas être confondu avec le classement cumulé du week-end.

## 4. Garde-fous

- Les trois séances conservent leurs choix indépendants : l'orientation, le carburant, le programme et le train de pneus peuvent varier d'une séance à l'autre.
- Le type de pneus est une information publique ; ne pas le masquer dans les tableaux ou journaux visibles.
- Ne jamais afficher à la concurrence la quantité d'essence ou l'orientation de programme du joueur.
- Ne pas fabriquer de chronos, consommation, masse de carburant, usure ou effet de pneus. Utiliser les modèles validés et signaler toute donnée physique manquante.
- Les règles précédemment validées sur les trois séances, les quatre programmes, les huit paramètres, les plages d'information et les optima cachés restent inchangées.

## État du raccordement logiciel — V266

- Le formulaire Nouvelle partie comporte désormais les choix par séance : orientation course/qualification, carburant 10/25/50/100 %, programme technique et type de pneus.
- Le serveur valide les trois séances et sépare explicitement les informations privées (orientation, programme technique, carburant) des pneus publics.
- Le contrat de classement accepte les 18 pilotes, trie les temps, calcule les écarts au meilleur temps et conserve les pilotes sans temps.
- Le rendu HTML du classement complet est exposé pour les données chronométrées d'une séance.
- La boucle physique d'essais libres n'est pas encore raccordée : aucun chrono ni effet de carburant/programme n'est simulé à ce stade.


## Implémentation physique V267 — 27 décembre 2026

- Chaque séance dure 60 minutes et utilise le moteur physique V40/V41 tour par tour. Le classement retient le meilleur tour de chaque pilote sur la séance.
- Les huit réglages saisis (0 à 100) sont appliqués par séance. Les trois pilotes de l'écurie du joueur partagent le même jeu de réglages pour cette séance ; les adversaires utilisent les estimations imparfaites V254.
- L'orientation course/qualification sélectionne la cible approuvée V244/V251 correspondante. Le malus linéaire V237 est appliqué en interne à chaque tour ; les optima restent cachés.
- Le modèle V40 ne contient pas de capacité de réservoir. Pour convertir les pourcentages sans inventer une masse de réservoir, V267 définit 100 % comme la consommation V40 de 305 km plus deux tours de marge ; 10/25/50 % sont des fractions de cette charge de référence. Cette convention est explicite dans l'interface et pourra être ajustée si une capacité officielle différente est validée.
- Les pneus Soft/Medium/Hard sont simulés et leur composé est public. Les choix d'essence, d'orientation et de programme technique restent privés.
- Limites : simulation sèche uniquement ; Hockenheim et Nürburgring restent au calendrier mais leur simulation est bloquée faute d'ancre de chrono approuvée ; pas encore de ravitaillement ni de passage aux stands en essais.
