# V186 — décision critère 4 : performance en virage lent

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Définition retenue

Un virage lent est identifié par la géométrie de référence : rayon inférieur à 80 m. La géométrie est le masque de sélection ; elle ne constitue pas à elle seule une mesure de performance.

## Contrôle des volumes sur les 18 tours témoins

Le diagnostic V186 n°16 donne les comparaisons cumulées suivantes :

| Circuit | Référence V178 | Candidat V186 | Écart |
|---|---:|---:|---:|
| Canada | 2 268,7 m | 1 849 m | -18,5 % |
| Japon | 2 733,9 m | 2 366 m | -13,5 % |
| Autriche | 2 153,5 m | 1 764 m | -18,1 % |

Un diagnostic exploratoire antérieur était beaucoup plus proche, mais la reconstruction plus récente n'est pas cohérente avec la référence. Il serait incorrect de déclarer la reproduction des volumes validée ou d'ajuster un seuil pour forcer la correspondance.

## Conversion pilote en temps — méthode retenue

Même principe que le critère 3, conformément à la décision utilisateur :

1. Comparer les pilotes sur les mêmes portions géométriques de virage lent, circuit par circuit.
2. Calculer la vitesse moyenne de chaque pilote sur chaque portion, à partir des intervalles car_data synchronisés et projetés.
3. Calculer l'écart de temps sur la portion par intégration de la vitesse, et non par un coefficient arbitraire appliqué à une note :
   `delta_t = longueur_portion / vitesse_pilote - longueur_portion / vitesse_reference`
   (avec intégration intervalle par intervalle lorsque la vitesse varie).
4. Agréger les écarts des portions valides en un cumul pilote, en conservant séparément les résultats par circuit.
5. Ne comparer que des portions homologues ; ne pas comparer directement des vitesses absolues entre virages de géométries différentes.

## Limite et statut

**Méthode de conversion retenue ; calcul pilote non encore exécuté.** La classification géométrique est définie, mais la reproduction des volumes V178 sur les 18 tours témoins reste à corriger. Aucune note pilote ni seconde gagnée/perdue n'est publiée sur cette base tant que le contrôle des portions et la comparabilité des échantillons ne sont pas établis.

Aucun coefficient V4, note pilote gelée, paramètre voiture, pneu ou trafic n'est modifié.

## Suite

Critère 5 : performance accélération.
