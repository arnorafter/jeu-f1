# V228 — registre des caractéristiques physiques des 18 voitures

## Ce qui est maintenant raccordé
Pour chacune des 18 voitures et des 6 équipes, V228 reprend les caractéristiques déjà approuvées dans V120 :
- motoriste et ses 4 notes (puissance, couple, rendement énergétique, exploitabilité) ;
- 6 notes de châssis (aérodynamique, équilibre, virages rapides/lents, freinage, traction) ;
- potentiel statique moteur + châssis sur les 18 Grands Prix.

Ces données restent exactement celles du classeur approuvé. Le potentiel en secondes par tour n'est pas transformé en accélération ou vitesse.

## Ce qui manque encore pour la physique réelle
Le registre prépare les 13 champs physiques nécessaires, voiture par voiture :
- Mouvement V161 : accélération maximale, freinage maximal, vitesse maximale et temps de réponse.
- Bilan des forces V168/V206 : couple aux roues, puissance, rapport de boîte, rayon de roue, adhérence, charge normale, force de freinage, masse à vide et surface aérodynamique.

Chaque valeur physique est laissée vide tant qu'une source traçable et son unité ne sont pas fournies. Une fiche peut être complétée avec une spécification commune à l'équipe uniquement si la source justifie explicitement cette portée.

## Résultat
- 18 fiches de voiture générées et contrôlées.
- 6 équipes, 3 voitures par équipe.
- 18 potentiels GP statiques conservés par voiture.
- 13 champs physiques structurés, sans valeur inventée.
- Séparation nette entre caractéristiques de performance déjà validées et données physiques encore à calibrer.

## Tests
`python -m unittest V228.test_f1_vehicle_physical_characteristics_register_v228 -v`

Aucune règle sportive, pondération, note pilote, coefficient gelé ou version historique n'est modifié.
