# V318 — calibration chronométrique pilote définitivement figée

Date de décision utilisateur : 31/12/2026. Statut : **VALIDÉE ET FIGÉE**.

## Règles gelées
- 18 pilotes × 18 GP = 324 couples.
- Note neutre : **75**.
- Somme des six coefficients : **0,009 s par point et événement**.
- Chaque pilote conserve 525 points (7 notes) ; total général 9 450.
- R (réflexes) est inclus dans les 525 points mais exclu du calcul chronométrique.
- Seuls Hamilton et Antonelli changent ; les 16 autres profils sont identiques à V304.
- AP utilise le proxy V310 `slow_corner_exit_opportunities_per_lap`. AM reste distinct.
- Affinités V316 : code -2/-1/0/+1/+2 correspond à un gain de +0,30/+0,15/0/−0,15/−0,30 s par tour. V318 exprime le **delta de temps** (convention opposée au gain) : `delta_temps = +0,15 × code`. Le pont V319 convertit ce delta en gain V316 avant de le transmettre au moteur V91. V318 et ses résultats figés restent inchangés.
- Aucun ancien coefficient de pondération globale n'est appliqué aux deltas en secondes.

## Profils définitifs
| Note | Hamilton | Antonelli |
|---|---:|---:|
| FP | 78 | 70 |
| FM | 78 | 70 |
| VR | 78 | 75 |
| VL | 70 | 70 |
| AP | 71 | 82 |
| AM | 83 | 83 |
| R | 67 | 75 |
| **Total** | **525** | **525** |

## Coefficients définitifs V318
| Trait | Coefficient (s/point/événement) |
|---|---:|
| FP | 0.002183002 |
| FM | 0.001785753 |
| VR | 0.000183587 |
| VL | 0.000320431 |
| AP | 0.002147212 |
| AM | 0.002380015 |
| **Somme** | **0.009000000** |

Formule par trait : `(75 - note) × coefficient × exposition par tour`. Les six contributions sont additionnées, puis le delta d'affinité V316 est ajouté. Delta négatif = gain de temps ; positif = perte.

## Écart saisonnier
La référence de calibration gelée est **0,218160491 s/GP** (3,926888837 s sur 18 GP), soit **0,2182 s/GP** arrondi à quatre décimales. Le recalcul V318 après intégration des nouveaux profils Hamilton/Antonelli donne Lewis Hamilton comme meilleur cumul (-2,556964 s) et Fernando Alonso comme cumul le plus élevé (+1,369925 s). Le chiffre historique V2 de 0,199 s/GP n'est pas reproduit par les données V310/V316 disponibles ; il reste un repère historique, pas la valeur active. Le calcul exact V318 est généré par `build_frozen_18x18_matrix_v318()`.

Les rangs V317 (victoires, podiums, P16-P18) sont des résultats analytiques comparatifs, pas une validation complète du moteur de course.

## Tests
```bash
python -m unittest V318.test_driver_chronometry_frozen_v318 -v
```

## Historique
V304 reste inchangée comme archive. V313/V317 restent des audits. V310/V316 sont les sources versionnées. Toute évolution future devra créer une version supérieure ; V318 ne sera pas modifiée silencieusement.
