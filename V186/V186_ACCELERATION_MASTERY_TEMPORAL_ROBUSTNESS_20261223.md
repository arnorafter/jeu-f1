# V186 — audit de robustesse temporelle du critère 6

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`  
Nature : calcul indépendant exécuté dans l'environnement disponible, sans GitHub Actions ni service payant.

## 1. Périmètre et données

Analyse du fichier `V186/braking_mastery_spatial_test/raw_location_and_car_data.json` (18 tours témoins : 6 Bahreïn, 6 Silverstone, 6 Spa). Les timestamps GPS et car_data ont été synchronisés par temps réel, sans extrapolation. Un échantillon car_data est retenu uniquement s'il se situe dans l'intervalle GPS observé et si l'intervalle GPS précédent ne dépasse pas 0,75 s.

Ce travail est un audit de sensibilité de la détection événementielle temporelle. Il ne remplace pas la projection GPS sur centerline du script spatial et ne produit aucun score pilote.

## 2. Méthode rejouée

Événement candidat :
- franchissement throttle de <20 % à ≥20 % ;
- frein relâché aux deux échantillons de transition ;
- progression vers ≥95 % dans une fenêtre maximale de 3 s ;
- durée totale observée comprise entre 0,2 et 3 s ;
- échantillons GPS/car_data valides selon la règle de continuité ≤0,75 s ;
- aucun freinage détecté pendant l'événement.

Test de robustesse : même détection avec médiane glissante de largeur 1 (aucun lissage), 3 et 5 échantillons. Les timestamps irréguliers sont conservés. Les événements sont comptés séparément pour chaque largeur ; ils ne sont pas assimilés à des actions de pilotage fautives.

## 3. Résultats

| Circuit | Tours | Événements k=1 | k=3 | k=5 | Validité car_data minimale |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 6 | 33 | 36 | 36 | 97,67 % |
| Silverstone | 6 | 28 | 27 | 26 | 98,45 % |
| Spa | 6 | 30 | 28 | 28 | 98,33 % |
| **Total** | **18** | **91** | **91** | **90** | **97,67 %** |

La médiane du nombre d'événements par tour est comprise entre 5 et 6 selon le circuit et le lissage. Les 18 tours ont une couverture car_data valide supérieure ou égale à 97,67 % selon le contrôle temporel GPS.

## 4. Interprétation et limites

1. Le nombre global d'événements est relativement stable entre les trois largeurs (90 à 91), mais la répartition par tour varie. Le lissage peut ajouter ou supprimer des événements locaux.
2. La stabilité du total ne prouve pas la stabilité de l'identité ni de la localisation des événements. Il faut une association spatiale fiable avant toute comparaison de répétabilité.
3. Le critère de progression monotone utilisé pour construire les événements rend le nombre de retours en arrière non interprétable dans cette sonde : il ne doit pas être présenté comme un indicateur de qualité.
4. Le filtrage GPS temporel confirme une couverture élevée, mais ne valide ni l'alignement géométrique ni la projection sur les portions homologues.
5. Les pentes throttle ne sont pas comparables directement entre circuits : la durée, la vitesse d'entrée, le rapport, le DRS, la courbure et la voiture restent des facteurs de confusion.

## 5. Décision

**CRITÈRE 6 : audit temporel exécuté ; faisabilité du signal confirmée ; scoring pilote toujours non validé.**

Aucun score sur 100, classement des pilotes du jeu, gain en secondes ou coefficient n'est calculé. Aucun coefficient V4, note pilote gelée, paramètre voiture, règle pneus/trafic ou règle sportive n'est modifié.

## 6. Suite technique

La suite utile est de valider l'alignement et la projection GPS sur les trois centerlines, puis d'associer les événements à des portions comparables. Le script spatial existant a été inspecté statiquement mais n'a pas été exécuté ; ses sorties ne sont donc pas présumées valides.
