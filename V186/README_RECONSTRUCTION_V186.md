# V186 — reconstruction du moteur six caractéristiques

## Objet
Reconstruction indépendante du moteur V177/V178 à partir des spécifications conservées. Le générateur historique exact n'a pas été retrouvé : aucune équivalence historique n'est revendiquée.

## Pipeline désormais raccordé
- Synchronisation GPS/car_data avec exclusion des trous GPS supérieurs à 0,75 s.
- Projection GPS sur la centerline et calcul de l'abscisse curviligne orientée.
- Fenêtre temporelle centrée par intervalle, 0,75–1,25 s, sans trou interne supérieur à 0,75 s. La durée couverte tient compte du demi-pas d'échantillonnage aux deux extrémités : quatre échantillons à 4 Hz couvrent environ 0,96 s, et ne sont plus rejetés à tort pour un écart point-à-point de 0,72 s.
- Signal d'accélération candidat : pente OLS locale sur la fenêtre d'environ une seconde. Cette méthode reste à confirmer contre la méthode historique.
- Masques circulaires séparés : 250 m après portion lente (rayon médian <80 m) et 120 m après portion moyenne (80–250 m).
- Accélération : définition canonique V178 = accélération positive et accélérateur moyen ≥60 % (sortie) ou ≥95 % (relance). Le seuil de 1 m/s², présent dans le code V174 antérieur, est conservé uniquement comme analyse de sensibilité, pas comme règle par défaut.
- Découpage des intervalles aux frontières physiques des portions et des fenêtres post-virage.
- Allocation exclusive freinage → virage → accélération, avec conservation des distances.
- Chevauchements sortie/relance conservés comme ambiguïtés ou comparés selon quatre politiques explicites ; aucune priorité non documentée n'est imposée par défaut.

## Paramètres conservés
- Seuil freinage fort/moyen : 22,222222 m/s².
- Frein actif : au moins 50 % des échantillons de la fenêtre avec brake >0.
- Sortie : accélération positive et throttle moyen ≥60 %.
- Relance : accélération positive et throttle moyen ≥95 %.
- Intervalle car_data supérieur à 0,75 s exclu.
- Distance d'intervalle : vitesse moyenne × durée, répartie au prorata de la distance curviligne traversée.

## Rejeu réel des témoins V178
- 18/18 tours témoins retrouvés : six au Canada, six au Japon, six en Autriche.
- Géométrie source conservée depuis le classeur V178, SHA-256 `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`.
- Les quatre politiques de chevauchement sont enregistrées dans `V186/replay_reports/` : preserve, nearest_anchor, out_first, relaunch_first.
- Les volumes de virages rapides/lents sont proches des références.
- Les volumes de freinage et d'accélération ne reproduisent pas encore les références circuit par circuit. Aucune politique testée ne valide les six volumes.
- L'archive V180 utilisée pour le rejeu a été vérifiée contre l'archive source V178 : les 36 fichiers GPS/car_data (18 tours × 2 flux) correspondent exactement, ligne par ligne après tri chronologique, aux enregistrements de l'archive source sélectionnés entre le début officiel du tour et sa durée officielle.
- SHA-256 archive source V178 : `cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10`. SHA-256 extraction V180 : `ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575f`.
- Rapport de preuve et comptes d'échantillons : `V186/v186_witness_source_integrity.json` (18/18 tours, 18/18 GPS et 18/18 car_data exacts).

## Prochaine étape
Retrouver l'archive télémétrique exacte ou la méthode historique de calcul, puis résoudre les écarts de freinage et d'événements d'accélération sans ajuster artificiellement les seuils. Reproduire les six volumes sur les sept circuits V178 avant extension aux 18 circuits.

## Garde-fous
Aucun temps pilote, classement ou score des 18 pilotes du jeu n'est calculé. Aucun coefficient V4, aucune note pilote et aucune règle sportive n'est modifié. Les règles pneus restent gelées. Qualifications reste hors périmètre.

## Tests
Les tests unitaires V186 sont exécutés dans GitHub Actions. Le moteur ne sera déclaré validé qu'après reproduction vérifiable des six volumes sur les sept circuits V178.

## Comparaison méthodologique V174 — non substituable à V178 (23/12/2026)

Le code historique V174 a été retrouvé dans `V174/f1_six_feature_telemetry_exposure_v174.py` et relu. Il ne constitue pas le générateur V178 : ses définitions diffèrent matériellement et ne doivent pas être importées comme correctif de segmentation.

| Élément | V174 | Référence V178 conservée |
|---|---|---|
| Courbure virage | Courbure GPS calculée dynamiquement après lissage spatial 7 points, puis médiane 5 points ; seuil 0,0015 m⁻¹ | Types et portions géométriques issus du classeur de portions |
| Freinage fort/moyen | Accélération ≤ −15 m/s² ; moyen entre −15 et −4 m/s², frein actif | Décélération lissée positive ; fort au seuil relatif top-quartile V177 (seuil de calibration 22,222222 m/s²), moyen = reste du freinage candidat |
| Sortie de virage | Accélération ≥ 1 m/s² et accélérateur ≥95 %, mémoire de virage lent 2,5 s | Accélération positive, accélérateur moyen ≥60 %, zone géométrique de 250 m après portion lente (rayon <80 m) |
| Relance | Accélération ≥1 m/s² et accélérateur ≥95 %, mémoire de virage rapide 2,5 s | Accélération positive, accélérateur moyen ≥95 %, zone géométrique de 120 m après portion moyenne (rayon 80–250 m) |
| Exclusivité | Masques exclusifs par ordre fixe des six clés | Allocation d'intervalles sur portions physiques, priorité freinage → virage → accélération |

Conclusion : le lissage médian V174 (fenêtre 5 points) est une piste de sensibilité possible, mais ses classes et seuils ne reproduisent pas la définition V178. Le substituer au moteur V186 ou reprendre ses seuils ferait dériver les règles validées. Aucun changement de code actif, de seuil, de volume de référence, de coefficient V4 ou de note pilote n'est donc autorisé sur cette seule base.

La prochaine comparaison recevable doit isoler uniquement le filtre/lissage du signal de vitesse, en gardant strictement identiques les fenêtres temporelles, seuils V178, géométrie, synchronisation et allocation. Elle devra être rejouée sur les 18 tours témoins et comparer les six volumes et leurs statistiques de signal. Les données sources brutes et le générateur exact V178 restent nécessaires pour établir la reproduction historique.


## Test expérimental isolé — filtre médian vitesse 5 points (23/12/2026)

Une option strictement expérimentale `--speed-filter median5` a été ajoutée au rejeu V186. Elle applique un filtre médian de cinq échantillons à la vitesse (en m/s) avant le calcul de la pente OLS locale. L'option par défaut reste `none`, sans changement du chemin numérique existant. Le filtre ne change ni les fenêtres temporelles, ni les seuils V178, ni la géométrie, ni la synchronisation, ni l'allocation des portions. Il ne reprend aucun seuil ou masque de classes V174.

Cette option est une expérience de robustesse du signal, pas une validation historique. Des tests unitaires vérifient son caractère opt-in, le rejet des valeurs d'option inconnues et la suppression d'une pointe artificielle isolée. Le rejeu complet des 18 tours témoins avec `median5` doit encore être exécuté et comparé aux références V178 ; aucun gain de fidélité n'est présumé avant lecture des résultats.
