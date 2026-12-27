# V291 — transfert de la grille de qualification au moteur de course

V291 transforme le résultat V290 en grille V187 et appelle l'orchestrateur réel
V216. L'ordre des 18 pilotes est transmis sans tri supplémentaire dans :
- les 18 emplacements `StartingGridV187` ;
- `expected_car_ids` de V216 ;
- `RaceConfigV91.starting_order`.

Les positions 1–9 doivent provenir de Q2 ; les positions 10–18 doivent provenir
de Q1. Les 18 identifiants doivent correspondre exactement aux 18 objets
`RaceCarV91` fournis. Le résultat V216 (course, états physiques, pénalités et
classement) est conservé dans le résultat V291.

V291 n'invente aucune donnée de course. Les voitures V91, la configuration
physique, le circuit, les 17 espacements, la télémétrie de mouvement, les
horodatages de départ et le joueur doivent être fournis explicitement.

**Limite restante :** V224 indique que les données physiques V161 de production
(maximum d'accélération, freinage et vitesse) sont encore absentes. V291 peut
raccorder une grille à V216 lorsque ces entrées validées sont disponibles, mais
ne fabrique pas ces valeurs et ne prétend pas lancer une saison jouable depuis
la seule saisie des chronos.


Validation complémentaire : la régression générale V86 doit inclure le test de contrat HTML V111 qui vérifie la conservation de la route historique V286 ; la classification V290 est exposée séparément.
