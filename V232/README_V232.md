# V232 — dossier moteur et châssis des 18 voitures

## Avancement concret
Les 18 voitures du jeu ont maintenant un dossier moteur/châssis individuel relié aux données approuvées V120 :
- motoriste validé pour chaque équipe ;
- quatre notes moteur V120 ;
- six notes châssis V120 ;
- trois voitures par équipe, six équipes, 18 voitures au total.

Les notes V120 sont des points de performance du jeu. Elles ne sont pas des chevaux, des newton-mètres ou des coefficients aérodynamiques. Elles restent inchangées.

## Référence réglementaire
Les limites FIA 2024 (V6 1,6 litre, six cylindres, débit carburant et MGU-K) sont conservées dans chaque fiche comme simple comparaison technique. Elles ne sont pas automatiquement attribuées aux six voitures du jeu : la grille est un assemblage multi-époques personnalisé et n'est pas une saison historique unique.

La réglementation FIA 2024 fixe notamment un V6 de 1 600 cm³, un débit maximal de carburant de 100 kg/h, et une puissance MGU-K maximale de 120 kW. Ces contraintes ne donnent pas la puissance totale homologuée ni la courbe de couple d'un motoriste.

## Ce qui est désormais renseigné / ce qui ne l'est pas
**Renseigné et traçable :**
- les motoristes Ferrari, Honda, Mercedes et Renault tels que validés pour le jeu ;
- les notes moteur et châssis du classeur approuvé ;
- les références réglementaires FIA 2024, clairement marquées comme comparaison.

**Toujours indisponible en spécifications publiques vérifiables par voiture/époque :**
- puissance réelle et courbe de puissance ;
- couple réel et courbe de couple ;
- rapports de boîte et démultiplication finale ;
- masse sèche réelle de chaque voiture ;
- surface de traînée, carte d'appui et aérodynamique par réglage.

Le simple nom du motoriste ne suffit pas à attribuer les mêmes valeurs à toutes les voitures clientes : l'homologation, l'installation, les cartographies et l'ère peuvent différer.

## Suite
1. Constituer un catalogue de fiches techniques publiques identifiées par saison et modèle de voiture.
2. Relier chaque voiture du jeu à une saison/modèle uniquement si la correspondance est validée.
3. Relever les caractéristiques documentées de moteurs, boîte, masse et aérodynamique ; laisser les champs inconnus vides.
4. Si les fiches historiques sont introuvables, proposer une calibration de jeu distincte, clairement marquée comme estimation, sans la présenter comme une donnée réelle.
5. Une fois les entrées physiques validées, alimenter le calcul de vitesse de pointe, de virage, d'accélération et de freinage.

## Test
`PYTHONPATH=. python -m unittest V232.test_f1_car_powertrain_evidence_register_v232 -v`

Aucune règle sportive, pondération, note pilote, coefficient gelé ou donnée V120 n'est modifiée.
