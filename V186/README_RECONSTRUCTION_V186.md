# V186 — reconstruction du moteur six caractéristiques

## Objet
Implémentation indépendante, versionnée à partir des définitions écrites V177/V178. Le moteur historique exact n'a pas été retrouvé : ce code ne prétend donc pas être le générateur d'origine.

## Règles reprises
- Fenêtre de freinage centrée d'environ 1 seconde, valide sur 0,75–1,25 s et sans trou interne supérieur à 0,75 s.
- Frein actif si au moins 50 % des échantillons de la fenêtre ont brake > 0.
- Seuil fort/moyen gelé à 22,222222 m/s².
- Virages rapides/lents issus des catégories géométriques de portions.
- Sortie de virage : accélération lissée positive et accélérateur moyen ≥60 % dans les 250 m suivant la portion précédente de virage lent (classe de rayon <80 m).
- Relance : accélération lissée positive et accélérateur moyen ≥95 % dans les 120 m suivant la portion précédente de virage moyen (classe de rayon 80–250 m).
- Affectation exclusive avec priorité freinage → virage → accélération.
- Intervalles avec trou supérieur à 0,75 s exclus.

## Contrat d'entrée
Les échantillons doivent déjà être synchronisés sur le même axe temporel. Les zones out_corner et relaunch doivent être produites en amont à partir de la géométrie des portions et de la distance parcourue depuis le précédent virage admissible. L'accélération fournie doit être le signal lissé conformément à la fenêtre temporelle V178. Le moteur utilise vitesse moyenne × durée pour la distance de chaque intervalle.

## Limites
- Le lissage temporel historique exact, l'interpolation GPS/car_data et la projection sur portions ne sont pas encore raccordés.
- Les limites et priorités à l'intérieur d'une portion traversant plusieurs catégories doivent être vérifiées contre le moteur historique absent.
- Les références V178 sont conservées sans forcer artificiellement les résultats.
- Pas de secondes pilotes, de classement, de notes, de changement de formule V4 ou de travail sur Qualifications.

## Validation
`python -m unittest V186.test_reconstructed_six_feature_engine_v186`
La reproduction reste bloquée jusqu'à comparer les six volumes par circuit sur Canada, Japon et Autriche, puis les sept circuits V178.

## Conservation
Chaque changement est commité avec tests et rapport. Les références V177/V178 ne sont jamais écrasées. Toute évolution des règles reçoit une version distincte.
