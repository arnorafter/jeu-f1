# V186 — récupération des règles exactes de fenêtres V177/V178 (diagnostic 17)

Date : 22/12/2026

## Découverte source déterminante

Le code et le manifeste V177 étaient déjà conservés dans le dépôt. Ils précisent ce qui manquait aux sondes précédentes :

- Une fenêtre d'environ 1 seconde est centrée sur chaque intervalle car_data, pas sur chaque échantillon pris isolément.
- Elle n'est valide que si son étendue réelle est comprise entre 0,75 et 1,25 seconde et si aucun trou interne ne dépasse 0,75 seconde.
- Le frein est actif si au moins 50 % des échantillons de cette fenêtre ont brake > 0.
- Le seuil fort/moyen est le 75e percentile des décélérations positives des fenêtres frein-actives : 22,222222 m/s². Il reste gelé.

Le manifeste V177 précise aussi que la sortie V177 utilisait une hausse de throttle d'au moins 10 points dans l'ancienne zone géométrique liée au rayon <50 m, tandis que la relance utilisait throttle ≥95 % dans la zone 50–100 m.

V178 a ensuite changé les définitions d'accélération :
- sortie : accélération positive et throttle moyen ≥60 % dans les 250 m après le virage lent précédent (rayon <80 m) ;
- relance : accélération positive et throttle ≥95 % dans les 120 m après le virage moyen précédent (rayon 80–250 m).

Ces règles V178 remplacent donc les anciennes fenêtres V177 pour les circuits ajoutés. Elles ne doivent pas être mélangées.

## Travail ajouté

Un module V186 construit désormais une fenêtre centrée sur chaque intervalle, contrôle les durées et trous, mesure la majorité de frein actif et calcule une pente locale OLS explicitement identifiée comme candidate numérique. La spécification retrouvée ne précise pas suffisamment la dérivée historique exacte ; ce choix reste donc une reconstruction testable, pas une affirmation de reproduction.

Des tests unitaires couvrent la pente, le frein actif majoritaire, les fenêtres invalides et les timestamps non monotones.

## Conséquence pour les essais précédents

Le diagnostic 16 reste un essai exploratoire, mais il n'utilisait pas intégralement la fenêtre centrée sur intervalle retrouvée dans V177. Ses volumes ne sont pas retenus.

Une première sonde intervalle-centrée a rapproché les volumes géométriques rapides/lents des références, mais les volumes de freinage et d'accélération restent trop éloignés. Aucun résultat n'est validé.

## Prochaine étape

Rejouer les 18 tours avec cette fenêtre intervalle-centrée, conserver la dérivée comme paramètre de comparaison (pente locale, gradient lissé et médiane-5), puis comparer séparément :
1. le nombre et la distance des fenêtres frein-actives ;
2. les volumes freinage fort/moyen avec le seuil 22,222222 inchangé ;
3. les fenêtres de sortie et relance V178, sans arbitrage caché des chevauchements ;
4. la priorité freinage → virage → accélération et la conservation des distances.

Le « go » reste conditionné à la reproduction des six volumes V178 sur les sept circuits témoins, puis à l'extension contrôlée aux 18 circuits.

Aucun coefficient V4, note pilote, temps pilote ou règle sportive n'est modifié. Qualifications reste hors périmètre.
