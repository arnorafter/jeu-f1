# V183 — verrou de reproductibilité avant extension des six volumes

## État
**Bloqué volontairement : les volumes V183 ne sont pas publiables.**

V181 et V182 sont livrés sur `main`, avec leurs workflows GitHub Actions réussis. V182 valide 9 circuits sur 11 géométries détaillées (66 tours) ; Abu Dhabi et Zandvoort sont rejetés, Imola est exclu faute de densité géométrique.

## Extension préparée
Les six nouveaux circuits à traiter sont Australie, Barcelone, Brésil, Chine, Mexique et Austin, soit 36 tours. Les RMSE maximaux par circuit sont respectivement 6,481 m, 7,653 m, 3,819 m, 5,034 m, 4,369 m et 3,873 m : les six passent le contrôle d'alignement V182.

## Contrôle de reproductibilité
Avant d'utiliser les nouvelles données, le prototype V183 a été confronté aux trois circuits déjà présents dans V178 et disponibles aussi dans V180 : Canada, Japon et Autriche.

Les volumes d'accélération obtenus ne reproduisent pas les références V178 :
- Canada : sortie de virage 2 788 m contre 0 m ; relance 9 639 m contre 5 984,688 m.
- Japon : sortie de virage 4 093 m contre 0 m ; relance 11 647 m contre 3 575,656 m.
- Autriche : sortie de virage 2 186 m contre 1 333,795 m ; relance 10 849 m contre 5 029,746 m.

Les diagnostics des six nouveaux circuits sont conservés dans le JSON à titre exploratoire uniquement. **Ils ne doivent pas être intégrés au classeur de suivi, à la formule chronométrique ni aux notes des pilotes.**

## Travail restant avant validation
1. Reproduire les volumes V178 sur Canada, Japon et Autriche.
2. Verrouiller le lissage sur 1 seconde, les fenêtres valides et les trous exclus.
3. Vérifier la projection temporelle car_data/GPS et le partage des intervalles traversant plusieurs portions.
4. Clarifier la sélection de la portion de virage précédente et la priorité entre sortie de virage et relance.
5. Relancer les six nouveaux circuits uniquement après réussite des contrôles de référence.

## Gouvernance
Le seuil V177 de 22,222222 m/s² reste inchangé. Aucun score des 18 pilotes du jeu, gain/perte chronométrique, coefficient ou règle sportive n'est modifié. La caractéristique « Qualifications » reste hors périmètre.
