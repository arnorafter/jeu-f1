# V179 — Option B appliquée aux 18 pilotes sur 7 GP

## Profils pilotes
Le tableau utilise les 18 pilotes du jeu et les six critères directs FP, FM, VR, VL, AP et AM.

- VR et VL sont repris sans modification du profil de référence V19.
- FP, FM, AP et AM sont des notes de travail générées à partir du tableau provisoire de référence existant, puis recentrées individuellement à 75. La méthode conserve l'ordre relatif, arrondit en entiers par plus grand reste et garantit une somme de 1 350 pour chaque caractéristique (18 × 75).
- Les notes générées ne sont pas un verrou de production ; elles sont explicitement marquées comme valeurs de travail.
- La régularité R n'entre pas dans les six critères directs.

## Formule Option B
Poids acceptés :
- FP ×4
- FM ×2
- VR ×2
- VL ×1
- AP ×1
- AM ×4

Les deux familles ont chacune un poids total de 7 :
- Famille 1 : FP + FM + AP = 7.
- Famille 2 : VR + VL + AM = 7.

Formule appliquée au périmètre disponible :
`delta[p,c] = -K × Σ((N[p,k] - moyenne_p(N[k])) × W[k] × (V[c,k] / V[k]))`

- `V[c,k]` : distance mesurée du critère k sur le circuit c.
- `V[k]` : volume total du critère k sur les sept circuits retenus.
- Chaque GP est centré sur les 18 pilotes : gains et pertes s'annulent à l'échelle du GP.
- Aucun coefficient de préférence par GP.
- Négatif = gain de temps ; positif = perte de temps.

Le facteur K est calibré pour une amplitude moyenne de 0,333 s par GP, amplitude définie comme l'écart maximal-minimal entre les 18 pilotes.

## Résultat partiel
- 7 GP seulement : Bahreïn, Silverstone, Spa, Canada, Japon, Monza, Autriche.
- Amplitude par GP : 0,276 à 0,440 s ; moyenne 0,333 s.
- Écart cumulé extrême sur ces sept GP : 2,218 s.
- Ce n'est pas le résultat des 18 GP : aucune extrapolation n'est faite.

## Famille et volumes
Les volumes bruts en mètres sont différents entre les familles (23,55 % / 76,45 %), mais l'Option B normalise chaque critère par son volume saisonnier et donne un poids total identique de 7 à chaque famille. Cette normalisation est appliquée dans le calcul ; aucun multiplicateur correctif supplémentaire n'est ajouté.

## Limites
- Les notes FP/FM/AP/AM sont générées et restent à valider.
- Le calcul porte sur sept circuits seulement, faute de télémétrie GPS/car_data qualif synchronisée de qualité pour les onze autres.
- Le facteur K est recalibré sur les sept GP disponibles pour retrouver l'amplitude moyenne cible de 0,333 s ; il ne doit pas être présenté comme le facteur final des 18 GP.
- Aucun coefficient Option B ni règle sportive n'est modifié.

## Tests
`PYTHONPATH=. python -m pytest -q V179/test_f1_option_b_seven_gp_v179.py`
