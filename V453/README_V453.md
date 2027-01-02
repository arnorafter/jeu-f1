# V453 — manifeste de géométrie des roues vers le pipeline de duel

V453 raccorde les dimensions validées par V450/V451 au pipeline de duel réel V395.

## Contrat

- L'appelant fournit les 18 identifiants de voitures et exactement un enregistrement de preuve par voiture.
- Le roster doit correspondre exactement aux voitures présentes dans la simulation V377.
- V451/V450 vérifient les types, les dimensions finies et positives, les doublons, la couverture du roster, la provenance textuelle et le SHA-256 déclaré.
- Les cartes wheelbase et track sont transmises à V395 sans substitution par les dimensions de carrosserie.
- Toute donnée absente, mal formée ou tout roster divergent est rejeté ; aucun chiffre de secours n'est inventé.

## Limite importante

Le dépôt ne contient pas encore de manifeste de dimensions de roues réel et documenté pour les 18 voitures. Les données synthétiques de test servent uniquement à vérifier le contrat logiciel. Elles ne constituent ni une source véhicule, ni une validation physique, ni une autorisation de mise en production.

V453 prouve donc le raccordement et le rejet fail-closed, pas la disponibilité de données réelles. Le pipeline de course actif n'est pas déclaré raccordé par ce module isolé.
