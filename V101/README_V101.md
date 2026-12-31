# V101 — moteur physique à source d'événements par tour

## Livraison
V101 est une version additive du moteur V91. Elle conserve les modèles de voitures, états pneus/moteur, consommation, arrêts, décisions pilote et calculs physiques de V91, mais ajoute un point d'injection appelé au début de chaque tour.

## Contrat de l'événement
- La fonction fournie reçoit le numéro du tour et le classement du tour précédent.
- Elle doit retourner un booléen indiquant l'état Safety Car décidé par le contrôle de course pour ce tour.
- Elle est appelée une fois par tour, avant le calcul des 18 voitures.
- Les décisions restent externes : V101 ne détecte pas automatiquement les incidents, ne crée pas de VSC, et n'invente aucune règle de déploiement, de regroupement, de retardataires ou de relance.
- Sans source d'événements, V101 reproduit exactement le comportement V91, y compris le calendrier statique existant.

## Effet physique
L'état retourné alimente la situation pilote et les conditions physiques de chaque voiture pendant le tour concerné. Le registre physique indique l'état Safety Car réellement consommé par le calcul V40.

## Limites
Cette version permet une décision externe à chaque frontière de tour. Elle ne modélise pas encore le regroupement spatial, la vitesse d'une voiture de sécurité, les écarts neutralisés, ni la procédure physique de relance. Ces mécanismes exigeraient des règles sportives ou des coefficients supplémentaires non validés ; ils ne sont pas inventés ici.

## Tests reproductibles
`python -m pytest -q V101/test_f1_event_driven_race_engine_v101.py`

Le test couvre : intervention au cours de la boucle, accès au snapshot du tour précédent, cohérence du registre physique pour 18 voitures, équivalence V91 en mode statique et rejet d'un retour non booléen.


## Affinités pilote/circuit — règle unique

V101 consomme directement le gain/malus par tour transmis par V316 et V91. Ce gain est réparti en trois tiers identiques, sans mesure de distance ni conversion. Un gain positif est retranché au temps de tour ; un malus négatif l'augmente. Les tours de formation sont exclus.
