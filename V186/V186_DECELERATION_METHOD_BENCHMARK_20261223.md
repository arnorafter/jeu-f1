# V186 — benchmark des dérivateurs de décélération
Date : 2026-12-23
Statut : COMPARAISON EXPLORATOIRE — aucun dérivateur validé

## Protocole
Les mêmes 18 tours témoins et la même allocation GPS sont conservés. Le tour Spa #11 reste exclu en raison du pas projeté non positif. Les règles de couverture GPS, les fenêtres frein-actives centrées, le seuil de séparation 22,222222 m/s² et la distance GPS sont inchangés.

Variantes comparées :
- différence finie intervalle : `-(v[i+1]-v[i])/dt` ;
- OLS local centré avec largeurs 0,75 s, 1,00 s, 1,25 s et 1,50 s.
Pour les variantes OLS, les fenêtres restent soumises aux garde-fous historiques documentés : durée effective 0,75–1,25 s, aucun trou interne >0,75 s et couverture GPS valide. Pour la différence finie, l'intervalle est soumis à la validité de la fenêtre centrée correspondante.

## Résultats globaux
Références V177 : fort 4 364,274 m ; moyen 8 380,120 m.

| Variante | Tours | Fort mesuré | Écart fort | Moyen mesuré | Écart moyen |
|---|---:|---:|---:|---:|---:|
| Différence finie intervalle | 17/18 | 4 000,412 m | −8,34 % | 7 559,908 m | −9,79 % |
| OLS 0,75 s | 17/18 | 1 794,986 m | −58,87 % | 3 460,338 m | −58,71 % |
| OLS 1,00 s | 17/18 | 3 986,067 m | −8,67 % | 7 950,627 m | −5,13 % |
| OLS 1,25 s | 17/18 | 2 292,215 m | −47,48 % | 4 456,725 m | −46,82 % |
| OLS 1,50 s | 17/18 | 237,630 m | −94,56 % | 752,617 m | −91,02 % |

## Résultats par circuit
### Différence finie intervalle
| Circuit | Fort | Moyen |
|---|---:|---:|
| Bahreïn | 1 876,190 m | 2 620,063 m |
| Silverstone | 864,831 m | 2 314,959 m |
| Spa (5 tours) | 1 259,391 m | 2 624,886 m |

### OLS 1,00 s
| Circuit | Fort | Moyen |
|---|---:|---:|
| Bahreïn | 1 983,784 m | 2 677,067 m |
| Silverstone | 761,301 m | 2 576,606 m |
| Spa (5 tours) | 1 240,982 m | 2 696,954 m |

## Conclusion
La différence finie intervalle est légèrement moins proche que l'OLS 1,00 s au total, mais reste dans le même ordre de grandeur. Les autres largeurs OLS dégradent fortement les volumes car les fenêtres ne satisfont pas les garde-fous de validité. Cette comparaison ne permet pas d'identifier le dérivateur historique V177/V178 : plusieurs méthodes distinctes peuvent produire des agrégats relativement proches, et les volumes par circuit restent décalés.

Le dérivateur exact reste introuvable dans les artefacts historiques consultés. Aucun réglage ne doit être choisi uniquement pour faire coller les totaux. Il faut retrouver la génération historique ou une spécification plus précise (échantillonnage, dérivation, lissage, gestion des bords et allocation).

## Gouvernance
- Seuil 22,222222 m/s² inchangé.
- Paramètres gelés, notes et coefficients pilotes inchangés.
- Aucune validation de performance freinage.
- Ne pas passer à maîtrise freinage.
