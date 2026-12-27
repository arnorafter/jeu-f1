# V279 — règle carburant simple et définitive

## Course
Carburant au départ = (nombre de tours + 2) × consommation théorique maximale par tour.
La consommation maximale est celle du mode moteur validé le plus gourmand (pleine puissance). Le calcul reste prudent même si le pilote attaque à chaque tour. Les deux tours supplémentaires constituent l'unique réserve ajoutée.

Le Safety Car n'a pas besoin d'être anticipé : sa réduction de consommation réelle augmente la marge restante. Il ne faut jamais réduire le carburant de départ en supposant qu'une Safety Car surviendra.

## Qualifications
Carburant = nombre de tours prévus × consommation théorique maximale par tour. Aucun supplément arbitraire.

## Essais libres
Le choix validé reste 10 %, 25 %, 50 % ou 100 % de la référence de carburant des essais libres, calculée par le simulateur de séance. Le choix reste privé, comme le programme de travail.

## Intégration
apply_simple_race_fuel_v279 applique automatiquement la quantité calculée aux 18 voitures de chacun des 18 Grands Prix, sans demander de réserve ou de tableau de modes moteur au joueur. Les modes moteur de la simulation restent gérés par la configuration de course, indépendamment du calcul de carburant.

Les anciens modules V274–V278 sont conservés comme historique et ne sont pas modifiés.
