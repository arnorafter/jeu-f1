# V163 — chaîne longitudinale complète des duels

V163 orchestre réellement les interfaces existantes :

1. V161 calcule les mouvements des 18 voitures sur une horloge commune.
2. L'adaptateur V161 transforme chaque frame en état V160.
3. V160 intègre les vitesses pour produire les distances intra-tour et les tours individuels.
4. V92 détecte les franchissements de fenêtres de dépassement.
5. V155 compare l'ordre de passage à l'entrée et à la sortie et conclut
   `PASS_COMPLETED` ou `DEFENDED`.

## Exécution

La fonction `run_duel_pipeline_v163` reçoit le profil du circuit, les 18
paramètres dynamiques, les fenêtres V92/V155 et le contexte des pilotes.
Tous les paramètres restent explicites. Le résultat conserve
`SIMULATION_GENERATED`.

## Validation

Les tests automatisés couvrent deux scénarios contrôlés :
- voiture initialement derrière, accélération supérieure, inversion géométrique
  confirmée à la sortie ;
- voiture initialement derrière, accélération inférieure, position défendue.

Ces tests prouvent la continuité technique V161→V160→V92→V155 sur des données
synthétiques. Ils ne constituent pas une validation empirique de fréquence de
dépassement ni une calibration F1. Le moteur V161 est longitudinal : il ne
modélise pas encore le choix de trajectoire latérale, le placement côte-à-côte,
les collisions, le DRS ou le comportement aérodynamique en air sale.

Aucun code V86, chrono, coefficient pilote, règle sportive ou réglage n'est
modifié. Qualification reste hors périmètre.
