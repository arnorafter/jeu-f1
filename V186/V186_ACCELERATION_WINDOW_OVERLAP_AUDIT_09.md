# V186 — audit de chevauchement des fenêtres d'accélération (diagnostic 09)

Date : 22/12/2026
Source géométrique : `Calcul_geometrie_portions_18_circuits_v1_3.xlsx`, onglet `Portions successives`.
Spécification : `V178/README_V178.md`.

## Méthode de diagnostic

- Virage lent : portion dont le rayon médian est <80 m.
- Virage moyen : portion dont le rayon médian est compris entre 80 et 250 m.
- Pour chaque portion géométrique, on mesure la distance circulaire depuis la fin de la portion d'ancrage précédente la plus proche, séparément pour les ancrages lents et moyens.
- On marque une portion candidate sortie si la distance au précédent ancrage lent est ≤250 m ; relance si la distance au précédent ancrage moyen est ≤120 m.
- Les longueurs des portions candidates sont additionnées. Il s'agit d'un audit géométrique de masques, pas de distance télémétrique classée : la valeur est approximée au niveau des portions et doit être raffinée aux bornes exactes des intervalles.

## Résultats — approximation par portion

| Circuit | Sortie candidate | Relance candidate | Portion dans les deux masques |
|---|---:|---:|---:|
| Canada | 2 014,5 m | 1 762,5 m | 1 339,3 m |
| Japon | 2 344,0 m | 3 222,7 m | 1 934,1 m |
| Autriche | 1 828,0 m | 1 907,7 m | 1 433,5 m |

Les intersections représentent une part importante des deux masques. La simple union des fenêtres brutes donne aussi des intersections importantes : Canada 1 539,8 m, Japon 1 640,2 m et Autriche 1 325,4 m.

## Interprétation

1. Les fenêtres V178 sont des conditions candidates, pas deux ensembles géométriques mutuellement exclusifs.
2. Un intervalle peut se trouver simultanément dans les 250 m après un virage lent et dans les 120 m après un virage moyen.
3. La priorité V178 « freinage → virage → accélération » n'indique pas à elle seule comment départager sortie et relance lorsqu'elles se chevauchent.
4. Le README V178 qualifie les zones d'accélération de provisoires / hypothèses de recherche, pas de règles de jeu validées.
5. Les zéros Canada/Japon pour la sortie sont des résultats télémétriques à conserver, pas une contrainte à imposer à la géométrie.

## Décision

Ne pas forcer une priorité sortie/relance et ne pas répartir arbitrairement le chevauchement. Le prochain diagnostic doit conserver, pour chaque intervalle télémétrique, les deux distances au dernier ancrage (lent et moyen), l'accélération lissée et le throttle moyen. On pourra alors comparer les règles candidates et leurs agrégats aux références V178, sans modifier les seuils 250 m, 120 m, 60 % et 95 %.

Aucun volume n'est promu. Aucun coefficient V4, note pilote ou règle sportive n'est modifié. Qualifications non commencée.
