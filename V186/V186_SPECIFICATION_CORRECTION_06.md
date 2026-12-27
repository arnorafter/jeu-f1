# V186 — correction de l'audit de spécification freinage (diagnostic 06)

Date : 22/12/2026
Sources examinées directement :
- `V177/README_V177.md`
- `V177/event_based_six_features_v177.json`
- `V177/f1_event_based_six_features_v177.py`
- `V178/README_V178.md` et `V178/reference_v178_seven_circuit_event_validation.json`

## Correction du diagnostic 05

Le diagnostic 05 concluait à une contradiction entre le champ `22.222222` et la séparation par quartile. Cette conclusion était erronée : la lecture du document V177 complet établit le lien exact.

V177 définit le seuil comme le **75e percentile groupé des décélérations positives dans les fenêtres brake-active** des 18 tours de référence de Bahreïn, Silverstone et Spa. La valeur obtenue est 22,2222 m/s². Le quartile supérieur devient freinage fort ; les autres intervalles de décélération positive deviennent freinage moyen.

V178 réutilise ensuite ce seuil V177 **sans réoptimisation** sur les sept circuits. Il ne recalcule donc pas le percentile sur Canada/Japon/Monza/Autriche. Le champ numérique est bien le seuil opérationnel figé, mais son origine statistique est le percentile V177.

## Ce qui est établi

- Fenêtre centrée d'environ 1 seconde autour de chaque intervalle car_data.
- Fenêtre acceptée si durée 0,75–1,25 s et aucun trou interne >0,75 s.
- Brake-active si au moins 50 % des échantillons de la fenêtre ont brake >0.
- Décélérations positives des fenêtres brake-active regroupées sur les 18 tours V177.
- Seuil du 75e percentile : 22,222222 m/s².
- Décélération positive au-dessus du seuil : freinage fort ; en dessous : freinage moyen.
- Seuil conservé sans recalibrage pour V178.

## Limite de traçabilité restante

Les fichiers V177 présents dans le dépôt contiennent le README, les manifestes JSON, les agrégats, le validateur et ses tests. Le validateur V177 ne calcule pas le percentile à partir des lignes brutes ; il vérifie que le manifeste contient 22,222222 et que les agrégats sont cohérents. Le script historique ayant calculé les fenêtres et le percentile à partir des données brutes n'est pas présent dans les fichiers V176/V177/V178 examinés.

Donc :
- la **définition et la valeur de référence** sont établies par la documentation V177 ;
- la **reproduction indépendante du calcul brut du percentile** reste à faire ;
- le prototype V186 peut conserver 22,222222 comme seuil figé, mais doit vérifier qu'il applique le même signal lissé, les mêmes fenêtres, le même critère brake-active et la même affectation des intervalles.

## Décision

Le diagnostic 05 est supersédé par cette correction. Ne pas modifier le seuil. Ne pas rouvrir les paramètres validés. Prochaine tâche : reconstruire la série des décélérations positives V177 depuis les 18 tours d'origine et vérifier que son 75e percentile reproduit 22,222222, puis appliquer le même protocole aux 18 tours témoins Canada/Japon/Autriche.

Aucun volume n'est promu et aucun calcul de secondes pilote n'est lancé.
