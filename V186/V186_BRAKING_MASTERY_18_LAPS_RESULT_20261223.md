# V186 — résultat réel du contrôle maîtrise du freinage sur 18 tours

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`  
Workflow : `51317657553` — terminé avec succès.

## 1. Récupération et intégrité des données

Les 18 fenêtres historiques ont été récupérées directement depuis l'API OpenF1 (sessions de qualification 2024) et archivées dans le dépôt par le workflow V186.

| Circuit | Session OpenF1 | Tours | Échantillons réels | Échantillons attendus | Concordance |
|---|---:|---:|---:|---:|---:|
| Bahreïn | 9468 | 6 | 2 063 | 2 063 | 6/6 |
| Silverstone | 9554 | 6 | 1 947 | 1 947 | 6/6 |
| Spa-Francorchamps | 9570 | 6 | 2 536 | 2 536 | 6/6 |
| **Total** | | **18** | **6 546** | **6 546** | **18/18** |

Les nombres d'échantillons concordent exactement avec l'extraction historique V176/V186. Les 18 tours disposent de données ; aucun tour n'est manquant.

## 2. Résultat décisif : le signal frein n'est pas analogique

Distribution des valeurs du canal `brake` sur les 6 546 échantillons :

| Valeur | Nombre | Interprétation |
|---:|---:|---|
| 0 | 5 557 | frein inactif |
| 100 | 988 | frein actif |
| 104 | 1 | valeur aberrante hors plage |
| **Total** | **6 546** | |

Le canal ne contient aucune valeur intermédiaire entre 0 et 100. Il est donc essentiellement binaire sur ces 18 tours, avec un échantillon aberrant à 104.

Conséquence : les deux indicateurs initialement proposés — oscillation analogique de pression et progressivité du relâchement — ne peuvent pas discriminer les pilotes sur cette source. Les résultats dégénérés (oscillation nulle, relâchement monotone à 100 %) sont un effet de la quantification du signal, pas une preuve que les pilotes ont la même maîtrise.

Le premier découpage automatique repère 127 séquences positives de frein dans l'échantillonnage. Ce nombre est descriptif uniquement : il ne constitue pas encore une segmentation validée des vrais événements de freinage.

## 3. Signal secondaire examiné : dynamique de vitesse

Un indicateur exploratoire de jerk (variation temporelle de l'accélération, dérivée troisième de la vitesse) a été calculé avec des ajustements polynomiaux locaux de 5, 7 et 9 échantillons.

| Fenêtre locale | Médiane de jerk absolu |
|---:|---:|
| 5 échantillons | 62,33 m/s³ |
| 7 échantillons | 26,20 m/s³ |
| 9 échantillons | 18,35 m/s³ |

Corrélations de rang entre fenêtres, sur les 18 tours :
- 5 vs 7 échantillons : Spearman 0,705 ;
- 5 vs 9 échantillons : Spearman 0,492 ;
- 7 vs 9 échantillons : Spearman 0,789.

La sensibilité au lissage est importante. À l'intérieur de chaque circuit, les corrélations sur six tours seulement sont instables. Le jerk brut ne peut donc pas encore servir de note de maîtrise : il est sensible au filtrage, à l'échantillonnage, au tracé et aux conditions de chaque événement.

## 4. Décision technique

**La méthode initiale par modulation de pression est rejetée pour cette source.** Le test sur les 18 tours a bien été exécuté, mais il démontre une limite de mesure, pas une validation de la caractéristique n° 2.

Aucun coefficient chronométrique, aucune note pilote et aucune règle moteur ne sont créés à partir de ces résultats. Aucun changement n'est apporté à la performance freinage n° 1, acceptée par l'utilisateur, ni aux coefficients V4, aux autres caractéristiques gelées ou aux systèmes pneus/trafic.

## 5. Suite du travail

Poursuivre sans solliciter l'utilisateur pour retrouver les fichiers :
1. conserver les données brutes récupérées dans GitHub ;
2. exploiter les positions GPS déjà présentes dans les sources du projet pour aligner les événements comparables par portion ;
3. tester la stabilité de mesures de décélération/jerk et de relâchement à position de piste comparable, sans réutiliser la performance maximale de freinage comme score ;
4. ne retenir une mesure que si elle est robuste aux fenêtres de lissage et distingue les pilotes au sein d'un même circuit ;
5. ne pas brancher la caractéristique au moteur et ne pas convertir en secondes avant cette validation.

## Fichiers et reproductibilité

- `V186/fetch_braking_mastery_18_laps.py` : récupération OpenF1 des 18 fenêtres exactes et calcul exploratoire.
- `V186/raw_braking_mastery_18_laps/raw_car_data_18_laps.json` : données car_data brutes récupérées.
- `V186/raw_braking_mastery_18_laps/braking_mastery_18_laps.json` : résultats détaillés par tour et événement.
- `V186/raw_braking_mastery_18_laps/braking_mastery_18_laps.csv` : tableau synthétique des 18 tours.
- Artefact GitHub Actions : `v186-braking-mastery-18-laps-raw-and-results`, run 51317657553.

**Statut : 18/18 tours récupérés et contrôlés ; indicateur pédale non discriminant car signal binaire ; caractéristique n° 2 non validée ; recherche d'un proxy dynamique géométriquement contrôlé à poursuivre.**
