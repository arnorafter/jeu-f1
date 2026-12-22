# V186 — audit de cohérence de la spécification freinage (diagnostic 05)

Date : 22/12/2026
Source primaire examinée : `V186/reference_v178_seven_circuit_event_validation.json`, section `method`.

## Constat important

Le manifeste V178 contient simultanément :
- `strong_medium_threshold_mps2: 22.222222`
- `strong_medium_split: "Positive smoothed deceleration while brake-active; top quartile from V177 calibration sample is strong braking, remaining positive deceleration is medium braking."`

Ces deux champs ne disent pas la même chose si l'on traite 22,222222 m/s² comme le seuil direct de séparation fort/moyen. Le texte explicite du champ `strong_medium_split` décrit une séparation par quartile supérieur de la calibration V177, et ne définit pas 22,222222 comme le seuil de séparation. Le rôle exact du champ `strong_medium_threshold_mps2` n'est pas expliqué dans ce manifeste.

## Conséquence sur le prototype V186

Le code `reconstructed_six_feature_engine_v186.py` utilise actuellement 22,222222 m/s² comme seuil direct entre freinage fort et moyen. Cette implémentation ne peut donc pas être considérée comme fidèle à la définition textuelle V178 tant que le rôle du champ numérique n'est pas établi à partir de la source V177 d'origine.

Les essais précédents de lissage et les comparaisons fort/moyen restent des diagnostics exploratoires. Ils ne permettent pas de conclure que la méthode de séparation historique a été reproduite.

## Décision de qualité

- Ne pas retoucher les notes, coefficients ou règles de jeu.
- Ne pas déplacer arbitrairement le seuil 22,222222.
- Ne pas déclarer la classification freinage validée.
- Rechercher la calibration V177 qui définit le quartile supérieur et identifier ce que mesure le champ numérique 22,222222.
- Tant que la calibration d'origine n'est pas retrouvée, conserver deux pistes clairement séparées : reproduction littérale du texte V178 et implémentation actuelle du prototype. Aucune des deux ne devient référence de production.

## Contrôle CI

Le workflow du commit précédent `eafa33a918978d8596a555fb4f3bb5750d4c0684` est terminé avec succès. Cela confirme les contrôles automatisés existants, pas la validité historique des volumes.
