# V127 — contexte physique complet pour décisions d'incident

V127 étend l'entrée de décision du moteur d'événements sans modifier les
calculs physiques ni les règles sportives. À chaque début de tour, le module
fournit au producteur d'incidents et à la politique Safety Car :

- le classement complet du tour précédent ;
- les 18 lignes de journal physique du tour précédent (santé ICE/Turbo/MGU-K/ECU,
  usure pneus, carburant et avertissements) ;
- les arrêts au stand du tour précédent ;
- l'état Safety Car précédent.

Le premier tour reçoit des instantanés vides ; à partir du deuxième, les
instantanés doivent contenir les 18 voitures et le tour attendu. Les événements
doivent appartenir au tour courant et référencer des voitures connues.

## Frontière de règles

Les deux dépendances restent obligatoires et fournies par l'appelant :
- incident_source : déduit les observations d'incident de l'état réel fourni ;
- safety_car_policy : décide explicitement si la Safety Car est active.

V127 n'invente aucune probabilité, aucun seuil, aucune règle de panne, aucun
déclenchement, aucune durée et aucun comportement de relance. La politique de
production doit être conçue et validée séparément. VSC reste exclue.

## Compatibilité

V101 conserve l'ancien event_source(lap, standings) et ajoute
event_context_source(lap, standings, physics_ledger, pit_events). Les deux
interfaces sont mutuellement exclusives. Les appels existants restent valides.

## Tests

Le test principal exécute 18 voitures sur 5 tours avec 18 arrêts planifiés,
puis vérifie que la politique reçoit 18 lignes de télémétrie et les 18 arrêts
du tour précédent avant de décider. Les décisions restent explicites et le
test ne constitue pas une règle de production.
