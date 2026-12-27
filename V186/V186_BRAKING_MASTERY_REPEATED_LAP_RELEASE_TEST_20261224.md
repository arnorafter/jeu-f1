# V186 — Dernier test de maîtrise du freinage sur tours répétés — 24 décembre 2026

## Objectif
Tester une dernière piste avant clôture : la stabilité du chevauchement frein/gaz et des ré-appuis sur plusieurs tours d'un même pilote et d'un même circuit, à partir de l'archive brute des 259 tours.

## Source et exécution
- Archive GitHub Actions : artefact 17661496141, téléchargé et inspecté.
- Fichier brut : repeated_lap_braking_raw.json (303 930 245 octets décompressés).
- 259 tours exploitables ; 20 pilotes observés par circuit ; 60 couples pilote-circuit.
- Recalcul indépendant exécuté localement sur les données horodatées.
- Les données car_data contiennent brake, throttle, speed, gear et timestamps, mais pas de position GPS associée à ces échantillons.

## Méthode
Pour chaque tour non pit-out :
- rattachement des échantillons à la fenêtre du tour à partir de date_start et lap_duration ;
- événement freinage si brake >= 50, speed > 0, au moins 4 échantillons, coupure au relâchement ou après un trou >0,75 s ;
- calcul du taux de chevauchement throttle >5 % pendant les événements ;
- détection des transitions throttle <=5 % vers >5 % pendant frein actif ;
- comparaison intra-pilote sur plusieurs tours du même circuit.

## Résultats
| Circuit | Tours | Médiane événements/tour | Médiane chevauchement frein/gaz | Écart absolu médian intra-pilote entre tours |
|---|---:|---:|---:|---:|
| Bahreïn | 83 | 7 | 4,98 % | 2,35 points |
| Silverstone | 84 | 6 | 9,88 % | 4,46 points |
| Spa | 92 | 7 | 5,39 % | 3,42 points |

- 20 groupes pilote-circuit avec au moins deux tours sur chacun des trois circuits.
- La médiane des ré-appuis détectés par tour est nulle sur les trois circuits.
- Coefficient de variation intra-pilote du chevauchement (médiane des groupes) : Bahreïn 49,49 %, Silverstone 37,05 %, Spa 43,49 %.

## Limites et verdict
Ce test ne permet pas de localiser les échantillons dans des virages homologues : l'archive répétée ne contient pas les positions GPS synchronisées avec car_data. Les tours ne sont donc pas comparés sur les mêmes zones physiques. Le chevauchement varie fortement d'un tour à l'autre et les ré-appuis sont trop rares pour discriminer les pilotes. Le taux de chevauchement peut en outre refléter une stratégie de pilotage et non une maîtrise supérieure.

**Résultat : piste rejetée. Le critère 2 « maîtrise du freinage » n'est pas mesurable de façon fiable avec les sources disponibles.** Aucun score pilote, classement ou conversion en secondes n'est autorisé. Cette conclusion ne modifie ni les coefficients V4, ni les notes pilotes, ni les paramètres gelés, ni le bloc pneus/trafic.

## Décision de séquencement
Conformément à l'option A proposée à l'utilisateur, le critère 2 est conservé comme information descriptive uniquement et le travail passe au critère 3 « performance en virage rapide », selon la méthode déjà retenue : portions géométriques homologues, comparaison vitesse/temps sur distance réelle, contrôle des effets voiture et conditions. Le critère 3 ne sera pas déclaré validé sans calcul pilote vérifié.
