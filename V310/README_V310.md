# V310 — matrice d'exposition télémétrique 18 circuits × 6 caractéristiques

V310 consolide les diagnostics V174, V309 et V308 dans l'ordre exact du calendrier officiel V114. Il ne remplace aucun de ces rapports sources.

## Couverture
- V174 : 11 circuits issus de l'archive OpenF1 et du classeur quatre-GP.
- V309 : 5 circuits récupérés depuis l'archive dédiée OpenF1 2024 (Mexico, Brazil, Australia, Zandvoort, China).
- V308 : 2 circuits historiques FastF1 (Hockenheim 2019, Nürburgring 2020).

**Résultat : 18/18 circuits couverts**, avec pour chacun les événements/tour et les mètres classifiés/tour pour FP, FM, VR, VL, AP et AM. Les valeurs sont des médianes inter-pilotes après moyenne des tours sélectionnés par pilote.

## Limites conservées
- Il s'agit d'une matrice circuit × caractéristique, pas encore de la matrice pilote × circuit ni d'un calcul de delta chronométrique.
- Le détecteur AP/AM reste diagnostique : le contrôle V178 signalait une faible capture AP et V308 relève zéro AP/tour au Nürburgring.
- La météo de Bahreïn est non vérifiée ; Spa-Francorchamps reste mixte et non filtrable dans V174.
- Hockenheim et Nürburgring reposent sur des données historiques et un adaptateur de cadence FastF1 spécifique.
- Aucun coefficient V2 n'est appliqué ; le spread de 0,199 s/GP n'est pas encore reproduit ; aucun changement moteur.

## Exécution
```bash
python V310/build_exposure_matrix_v310.py
python -m pytest -q V310/test_exposure_matrix_v310.py
```
