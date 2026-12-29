# V315 — audit forensique du pipeline de replay V183

## Objet
V315 lit le code exécutable conservé dans `V183/v183_event_definition_comparison.py` et transforme ses opérations en inventaire vérifiable. Ce n'est pas un replay et ce n'est pas une attribution de cause numérique.

## Étapes réellement observées
1. Tri GPS par horodatage.
2. Ajustement GPS/centreline par huit rotations initiales, recherche du plus proche voisin, ajustement de Kabsch itératif et conservation des 85 % de distances les plus faibles.
3. Projection sur un ensemble limité de segments candidats dérivés des quatre sommets les plus proches.
4. Déroulement de la distance puis `maximum.accumulate` pour imposer une progression non décroissante.
5. Synchronisation car_data/GPS par `numpy.interp`.
6. Lissage de l'accélération par régression linéaire de vitesse sur une fenêtre choisie par échantillons les plus proches autour de +/-0,5 s.
7. Filtrage des intervalles selon dt, fenêtre, trous internes et delta de distance.
8. Répartition d'une distance mesurée par vitesse selon les fractions de distance centreline projetée.
9. Priorité explicite freinage > virage > accélération.
10. Sélection de six fichiers GPS par circuit sur la seule base du chemin dans l'archive.

## Points de contrôle révélés par le code
- `numpy.interp` maintient la valeur de bord hors de la plage GPS : les échantillons car_data hors couverture GPS ne sont pas explicitement rejetés ni comptés à part.
- Les horodatages GPS dupliqués ne sont pas explicitement détectés.
- `maximum.accumulate` peut transformer des retours de projection en plateaux ; aucun compteur de corrections/plateaux n'est produit.
- L'ajustement géométrique ne publie que le RMSE final ; pas de diagnostic par portion ni de taux d'ambiguïté des segments candidats.
- Les fenêtres de lissage sont sélectionnées par plus proches échantillons, sans rééchantillonnage sur une grille temporelle fixe.
- Les intervalles exclus ne sont pas ventilés par motif ; il est donc difficile de localiser la perte de distance.
- Les six tours sont sélectionnés par chemin d'archive, sans manifeste de qualité ou de complétude publié dans le résultat.

Ces éléments sont des risques méthodologiques à tester, pas des causes démontrées des écarts V178/V183.

## Limites documentaires
- Le générateur V178 manque dans l'arbre source conservé : seules les validations/manifests sont disponibles.
- L'artefact brut V183 référencé par le run Actions historique n'est plus accessible depuis ce run.
- Aucun replay identique V178/V183 n'a donc été exécuté.

## Conclusion
V315 réduit le champ d'investigation à des contrôles concrets : couverture temporelle GPS, doublons d'horodatage, taux de plateaux après projection, ambiguïté géométrique, distance rejetée par motif et manifeste exact des six tours. Il ne désigne pas encore de cause racine et n'autorise aucune promotion de valeurs.

Aucune note pilote, aucun coefficient V4 et aucune règle de jeu ne sont modifiés.
