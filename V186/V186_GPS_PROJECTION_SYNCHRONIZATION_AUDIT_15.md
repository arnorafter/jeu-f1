# V186 — contrôle réel projection GPS et synchronisation car_data (diagnostic 15)

Date : 22/12/2026

## Résultat

Les 18 tours témoins V178 du Canada, du Japon et de l'Autriche ont été retraités avec la géométrie du classeur source et l'archive brute V180.

| Circuit | Tours | RMSE transversal maximal | P95 transversal maximal | Couverture GPS minimale | car_data couvert minimal |
|---|---:|---:|---:|---:|---:|
| Canada | 6/6 | 3,071 m | 6,910 m | 98,889 % | 98,540 % |
| Japon | 6/6 | 1,815 m | 4,005 m | 99,394 % | 99,115 % |
| Autriche | 6/6 | 4,013 m | 7,682 m | 98,997 % | 98,750 % |

- 18/18 trajectoires progressent dans le même sens après détection automatique du sens.
- Les timestamps GPS restent ordonnés. Les échantillons car_data dans les trous GPS supérieurs à 0,75 s sont exclus, conformément à la règle V176/V177.
- La distance curviligne a été interpolée sur les timestamps car_data uniquement lorsqu'ils sont encadrés par des points GPS avec un trou ≤0,75 s.
- Aucun extrapolant GPS n'a été ajouté.

## Méthode exécutée

1. Alignement rigide GPS/centerline par rotation et translation uniquement, sans changement d'échelle.
2. Projection de chaque point GPS sur les segments de la centerline, pas seulement sur les sommets.
3. Calcul de l'abscisse curviligne puis déroulement circulaire dans le sens réel du tour.
4. Interpolation linéaire de cette abscisse sur les timestamps car_data, en excluant les échantillons hors couverture.
5. Tests unitaires séparés sur l'alignement, la projection, les deux sens de circulation, la synchronisation, les trous GPS et la conservation de distance lors du découpage d'intervalles.

## Statut et limites

**Validé :** le socle géométrique et temporel fonctionne sur les 18 tours témoins réels, avec des erreurs transversales compatibles avec le seuil de qualité déjà utilisé pour les témoins.

**Pas encore validé :** l'affectation finale des intervalles aux six caractéristiques et la reproduction des volumes V178. Ce diagnostic ne permet donc pas encore de déclarer les caractéristiques terminées.

La distance parcourue sur les tours témoins n'est pas forcée à la longueur totale du circuit : le GPS n'échantillonne pas nécessairement exactement la ligne de départ/arrivée. Aucun segment manquant n'est inventé.

La source télémétrique utilisée est l'artefact V180 du run GitHub Actions 51137541833. Les identifiants pilote/tour correspondent aux 18 témoins V178, mais l'identité binaire avec l'archive historique V178 n'est pas établie.

Aucun volume de caractéristique, coefficient V4, note pilote, temps pilote ou règle sportive n'est modifié. Qualifications reste hors périmètre.
