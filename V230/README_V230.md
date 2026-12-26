# V230 — caractéristiques F1 vérifiées : règlement 2024 et télémétrie réelle

## Ce que l'on peut renseigner sans inventer
V230 ajoute des caractéristiques communes vérifiées par le règlement FIA 2024 :
- masse minimale réglementaire de la voiture sans carburant : 798 kg ;
- masse minimale réglementaire de l'unité de puissance complète : 151 kg ;
- moteur thermique : 1,6 litre, 6 cylindres en V à 90° ;
- débit massique de carburant maximal : 100 kg/h ;
- puissance maximale de déploiement MGU-K : 120 kW ;
- contraintes minimales de répartition de masse avant/arrière en qualifications.

Attention : les 798 kg ne sont PAS la masse sèche du châssis à entrer dans le calcul Newtonien. C'est la masse minimale FIA de la voiture selon sa définition réglementaire, sans carburant. La masse de l'unité de puissance est une borne réglementaire, pas la masse exacte de chaque motoriste.

## Mesures réelles déjà disponibles dans le dépôt
V230 relit les 42 synthèses télémétriques V178 :
- 7 circuits : Bahreïn, Silverstone, Spa, Canada, Japon, Monza et Autriche ;
- 6 tours de référence par circuit ;
- vitesses moyennes observées en virages lents/rapides ;
- décélérations moyennes en freinage fort/moyen ;
- accélérations et commandes d'accélérateur par type de zone.

Ces chiffres servent à confronter le comportement du jeu à des mesures réelles de 2024. Ils ne sont pas réattribués aux 18 pilotes du jeu, qui sont issus de plusieurs générations.

## Contrôle des vitesses de pointe FIA
Deux feuilles officielles FIA « Race Maximum Speeds » sont enregistrées :
- Australie 2024 : 326,8 km/h au speed trap ;
- Monza 2024 : 357,1 km/h au speed trap.

Ce sont des vitesses effectivement observées en course. Elles dépendent du réglage, du DRS, de l'aspiration, du vent et des conditions. Elles ne constituent donc pas une vitesse maximale intrinsèque sans DRS ni aspiration.

## Ce qui reste confidentiel ou non publié par équipe
Le règlement public ne donne pas les courbes de puissance/couple homologuées par motoriste, les rapports de boîte, les cartes d'appui/traînée, les forces de freinage ou les cartes d'adhérence propres aux équipes. Ces données restent inconnues tant qu'une source technique fiable ne les établit pas.

V230 refuse donc de renseigner ces valeurs par supposition. Les champs physiques de V228 restent à compléter avec des spécifications documentées ou des paramètres calibrés explicitement identifiés comme tels.

## Sources
- FIA, 2024 Formula 1 Technical Regulations, Issue 7, 31 July 2024, Articles 4 and 5.
- FIA, 2024 Australian Grand Prix Race Maximum Speeds.
- FIA, 2024 Italian Grand Prix Race Maximum Speeds (Monza).
- Mesures OpenF1 internes au dépôt, synthèses V178, 42 tours de référence sur 7 circuits.

## Test
`PYTHONPATH=. python -m unittest V230.test_f1_regulatory_and_measured_vehicle_baseline_v230 -v`

Aucune règle sportive, pondération, note pilote, coefficient gelé ou valeur moteur/châssis V120 n'est modifiée.
