# V186 — comparaison OLS linéaire et polynôme local
Date : 2026-12-23
Statut : EXPÉRIMENTATION — OLS 1 seconde reste le meilleur candidat, non validé.

## Objectif
Poursuivre l'optimisation autour de l'OLS local centré sur 1 seconde, sans modifier le seuil de séparation de 22,222222 m/s², les règles de couverture GPS ni les paramètres gelés.

## Protocole
- Mêmes 18 tours témoins et mêmes données car_data/GPS que le benchmark précédent.
- Le tour Spa #11 (3e tour sélectionné) reste rejeté à cause d'un pas GPS projeté non positif.
- Les fenêtres restent centrées sur l'intervalle, avec les garde-fous de validité documentés : durée effective 0,75–1,25 s, aucun trou car_data interne >0,75 s et couverture GPS valide.
- Comparaison de l'OLS linéaire 1,00 s avec un ajustement polynomial quadratique local, dont la dérivée est évaluée au centre de la fenêtre.
- Les fenêtres quadratiques de 1,25 s et 1,50 s sont aussi évaluées, mais elles ne passent que si leur durée effective satisfait les mêmes garde-fous.

## Résultats globaux
Références V177 : fort 4 364,274 m ; moyen 8 380,120 m.

| Méthode | Tours | Fort mesuré | Écart fort | Moyen mesuré | Écart moyen |
|---|---:|---:|---:|---:|---:|
| OLS linéaire 1,00 s | 17/18 | 3 986,067 m | −8,67 % | 7 950,627 m | −5,13 % |
| Quadratique local 1,00 s | 17/18 | 3 966,206 m | −9,12 % | 7 660,590 m | −8,59 % |
| Quadratique local 1,25 s | 17/18 | 2 368,212 m | −45,74 % | 4 340,206 m | −48,21 % |
| Quadratique local 1,50 s | 17/18 | 216,621 m | −95,04 % | 773,625 m | −90,77 % |

## Résultats par circuit — quadratique local 1,00 s
| Circuit | Fort mesuré | Moyen mesuré |
|---|---:|---:|
| Bahreïn | 1 942,758 m | 2 682,089 m |
| Silverstone | 778,220 m | 2 404,088 m |
| Spa (5 tours) | 1 245,229 m | 2 574,413 m |

## Conclusion opérationnelle
Le polynôme quadratique local sur 1 seconde ne fait pas progresser la concordance : l'OLS linéaire reste meilleur sur les deux volumes cumulés. Les fenêtres plus larges sont fortement pénalisées par les garde-fous de couverture et ne constituent pas des candidats exploitables dans ce protocole.

Décision : conserver OLS linéaire centré 1,00 s comme candidat de travail, sans le valider. Le prochain travail doit porter sur la projection GPS de Spa et la compréhension du tour rejeté, puis sur l'analyse des écarts par tour/secteur plutôt que sur l'élargissement arbitraire de la fenêtre.

## Gouvernance
- Seuil 22,222222 m/s² inchangé.
- Aucun coefficient V4, note pilote, règle sportive ou mécanisme pneus/trafic modifié.
- Performance freinage non validée ; ne pas passer à maîtrise freinage.
