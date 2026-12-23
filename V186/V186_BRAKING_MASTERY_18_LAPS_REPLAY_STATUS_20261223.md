# V186 — maîtrise du freinage : état du rejeu 18 tours

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## État vérifié

Le rapport d'extraction historique `V186_BRAKING_18_LAPS_RAW_EXTRACTION_20261223.md` documente 18 fenêtres de tours et 6 546 échantillons :
- Bahreïn : 6 tours, 2 063 échantillons ;
- Silverstone : 6 tours, 1 947 échantillons ;
- Spa-Francorchamps : 6 tours, 2 536 échantillons.

La sonde expérimentale de maîtrise et ses tests synthétiques sont présents dans le dépôt.

## Limite de cette session

Le classeur brut `OpenF1_4_GP_2024_telemetrie.xlsx` et les lignes horodatées extraites ne sont pas présents dans les fichiers de conversation accessibles ni retrouvés dans la bibliothèque de fichiers consultée. Le dépôt contient le rapport d'extraction, mais pas les séries brutes nécessaires pour calculer les oscillations de pédale et la qualité de relâchement sur chaque événement de freinage.

En conséquence, aucun résultat réel par tour n'est produit dans cette étape. Il serait incorrect de présenter les 18 tours comme testés sur la base des seuls nombres d'échantillons.

## Prochaine action bloquée

Récupérer le classeur source ou un export tabulaire horodaté des 18 fenêtres contenant au minimum :
- identifiant du circuit et du tour ;
- timestamp ;
- vitesse ;
- pression de frein ;
- distance ou position GPS si disponible.

Puis exécuter la sonde sur chaque événement, avec contrôle des intervalles temporels et des trous de télémétrie, et produire le tableau des 18 tours.

## Garde-fous conservés

Aucun coefficient V4, note pilote, seuil ou paramètre gelé n'est modifié. La caractéristique 1 reste acceptée et gelée. La sonde de maîtrise reste expérimentale et non reliée au calcul des temps au tour. Les qualifications ne sont pas abordées.
