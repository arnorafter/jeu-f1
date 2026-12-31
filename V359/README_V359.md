# V359 — audit de maturité des références de vitesse

## Conclusion
Les quatre références V130 restent des **moyennes de distribution provisoires**
et non des limites de vitesse mesurées propres à chaque circuit :

| Catégorie | Référence conservée |
|---|---:|
| Virage lent | 139,15 km/h |
| Virage moyen | 220 km/h |
| Virage rapide | 279,8 km/h |
| Ligne droite | 319,4 km/h |

Le JSON V130 indique que leur origine est la moyenne des vitesses de segments
GPS estimées en V0 pour l'Australie et Zandvoort. Il ne contient pas les points
GPS bruts, les effectifs d'échantillons, les affectations de portions ni le
calcul détaillé permettant de reproduire ces quatre moyennes.

## Constats techniques
1. Les mêmes quatre vitesses sont réutilisées sur les 18 circuits. Elles ne
   constituent donc pas des profils mesurés spécifiques à chaque piste.
2. V132 conserve 1 350 portions ordonnées, leurs longueurs et leurs rayons
   estimés. Les rayons sont explicitement réservés à une calibration future :
   V223 ne les convertit pas en vitesses.
3. V223 affecte à chaque portion la vitesse de sa catégorie. V161 interpole
   linéairement entre les points successifs. Cette enveloppe ne représente pas
   encore une trace GPS empirique ni une loi validée de freinage/virage.
4. Les avertissements de qualité géométrique V132, notamment les écarts de
   longueur ou les tracés grossiers, doivent rester visibles dans tout travail
   de calibration.

## Ce qui manque avant une validation de production
- Source GPS exploitable, provenance, effectifs et traçabilité des tours retenus.
- Méthode reproductible de filtrage, découpage et attribution des catégories.
- Profils de vitesse par circuit comparés à des mesures indépendantes.
- Modèle rayon/vitesse et transitions de freinage validés sur données, sans
  déduire arbitrairement une loi physique des seuls rayons V132.
- Traitement explicite des avertissements de qualité géométrique.
- Validation chronométrique comparative sans modifier les ancres ni coefficients
  gelés sans décision expresse.

## Garde-fous
V359 est un audit diagnostic uniquement. Il ne modifie aucun des quatre nombres
V130, aucune géométrie V132, aucun profil V223, aucun moteur V161, aucune ancre
de qualification, aucun coefficient voiture/pilote ni aucune règle sportive.
Il ne marque pas les profils comme prêts pour la production.

## Reproduction
`python -m unittest V359.test_f1_speed_reference_readiness_audit_v359 -v`

La fonction `build_speed_reference_readiness_audit_v359()` produit un inventaire
des distances et nombres de portions par catégorie, par circuit, ainsi que les
plages de rayons disponibles et les alertes qualité associées.
