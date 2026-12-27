# V186 — audit de reproductibilité du percentile V177 (diagnostic 07)

Date : 22/12/2026

## Question

Peut-on recalculer indépendamment le 75e percentile V177 (22,222222 m/s²) à partir des données brutes qui ont produit V177 ?

## Sources effectivement retrouvées

1. `V177/README_V177.md` : décrit la méthode et les 18 tours de référence (Bahreïn, Silverstone, Spa).
2. `V177/event_based_six_features_v177.json` : conserve le seuil 22,222222 et les volumes agrégés.
3. `V177/event_based_six_features_v177.csv` : conserve les agrégats par circuit et catégorie.
4. `V177/f1_event_based_six_features_v177.py` et ses tests : valident le schéma, la valeur déjà inscrite et la cohérence des moyennes ; ils ne recalculent pas le percentile depuis des échantillons bruts.
5. `V176/f1_synchronized_overlays_v176.py` et ses manifestes : contrôlent les six tours par circuit, la couverture et les overlays géométriques ; ne contiennent pas le flux brut permettant de recalculer les décélérations.
6. La source citée par V177 est le classeur `OpenF1_4_GP_2024_telemetrie.xlsx` (SHA256 `d89f7c8e54ce52fa375432026928c88a6918b9f05c4f465253dd27a82b933e36`). L'inventaire V62 décrit explicitement les mesures de Bahreïn, Silverstone et Spa dans ce classeur comme des indicateurs agrégés, sans fichiers car_data bruts.
7. L'archive brute V180 disponible ici couvre Abu Dhabi, Austin (métadonnées à contrôler), Australie, Autriche, Barcelone, Brésil, Canada, Chine, Imola, Japon, Mexique et Zandvoort. Elle ne contient pas Bahreïn, Silverstone ou Spa et ne peut donc pas servir à recalculer le percentile V177.
8. L'artefact V184 téléchargé (SHA256 `9356b0d1c72633cdfb15805ba035cd4c99e857b4ae9ea6a9cbb98433d318201d`) ne contient que des manifestes de sessions Hockenheim et Nürburgring et un cache FastF1 ; il ne fournit pas les 18 tours V177.

## Conclusion

**Le percentile V177 ne peut pas être recalculé indépendamment avec les sources brutes actuellement présentes dans le dépôt et les archives disponibles dans cet environnement.**

La valeur 22,222222 est solidement documentée comme seuil V177 et doit rester figée pour la reproduction V178. Mais les données nécessaires pour reproduire le percentile à partir des 18 tours ne sont pas présentes : il manque les flux car_data horodatés des six tours de Bahreïn, des six tours de Silverstone et des six tours de Spa, ainsi que le script historique de calcul.

Il serait incorrect de fabriquer une série de décélérations à partir des volumes agrégés, ou de remplacer ces trois circuits par des tours d'autres Grands Prix.

## Action technique retenue

- Conserver 22,222222 sans changement.
- Ne pas déclarer le percentile brut recalculé.
- Continuer la reconstruction indépendante du moteur avec les 18 tours V178 Canada/Japon/Autriche, dont les flux bruts V180 sont disponibles.
- Traiter le seuil comme une constante historique documentée, avec une réserve de reproductibilité sur sa calibration V177 d'origine.
- Pour lever définitivement cette réserve, retrouver l'archive ou les fichiers bruts exacts des 18 tours V177, et non une autre séance ou un autre circuit.

Aucun volume n'est promu. Aucun score pilote, temps pilote, coefficient V4 ou règle de jeu n'est modifié. Qualifications non commencée.
