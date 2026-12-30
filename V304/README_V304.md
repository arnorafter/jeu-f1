# V304 — récupération des 18 notes pilote et base chronométrique V2

## Décision de travail
La base de coefficients V2 est explicitement validée par l'utilisateur. La note neutre 75 et le coefficient total 0,009 seconde par point et par événement sont définitifs pour le calcul chronométrique pilote. Aucun recalibrage ni nouvelle validation de ces paramètres n'est à demander.

## Notes directes retrouvées
Les 18 pilotes possèdent chacun sept notes totalisant 525 points :
- FP : performance freinage
- FM : maîtrise freinage
- VR : performance virages rapides
- VL : performance virages lents
- AP : performance accélération
- AM : maîtrise accélération
- R : réflexes

Seules FP/FM/VR/VL/AP/AM interviennent dans le calcul chronométrique. R reste séparé (départs, relances Safety Car et réactions inattendues) et n'entre jamais dans la conversion chrono. Note neutre : **75 (validée définitivement)**.

Les 18 lignes ont été récupérées dans l'échange de travail du 21 décembre 2026 et rapprochées des identités du roster officiel V114/V171. Chaque pilote totalise 525 points ; total général : 9 450.

## Coefficients V2
Unité : seconde par point et par événement. Convention : delta négatif = gain de temps ; delta positif = perte de temps.

| Trait | Coefficient V2 |
|---|---:|
| FP | 0.001125 |
| FM | 0.000954 |
| VR | 0.000050 |
| VL | 0.002721 |
| AP | 0.002414 |
| AM | 0.001736 |
| **Somme validée** | **0.009000** |

Formule appliquée par trait : `(75 - note) × coefficient V2 × nombre d'événements`. Les contributions des six traits sont restituées séparément et leur somme donne le delta chronométrique V2. Aucun effet de R n'est ajouté.

## Périmètre et garde-fous
- V304 fournit les notes et le calcul V2 validé, reproductible et testé.
- Le calcul n'est pas encore injecté dans la boucle de course V101/V132/V261 : la prochaine étape est un test de distribution sur les 18 pilotes et les 18 circuits, puis un raccordement contrôlé.
- Les effets V120 moteur/châssis restent appliqués séparément, une seule fois.
- Aucun changement des règles sportives, des coefficients voiture, des pneus, du calendrier, des réglages ou des qualifications.
- Les données télémétriques 2024 ne sont pas utilisées pour identifier les pilotes du jeu.
- Aucune donnée météo externe n'est requise.


## Référence historique de l'optimisation 18 × 18

Le résultat V2 annoncé lors de l'optimisation du 21/12/2026 est conservé comme référence de comparaison, sans prétendre que le calculateur isolé V304 le reproduit déjà : moyenne saisonnière annoncée par pilote (secondes) : Prost, Montoya, Button, Häkkinen et Schumacher −0,103 ; Vettel −0,093 ; Mansell −0,076 ; Norris −0,072 ; Räikkönen −0,069 ; Piquet −0,068 ; Leclerc −0,049 ; Hill −0,022 ; Russell et Verstappen −0,002 ; Senna 0 ; Antonelli +0,044 ; Hamilton +0,082 ; Alonso +0,096.

L'écart min/max annoncé est de **0,199 s/GP** en V2 contre **0,205 s/GP** en V1 (amélioration annoncée d'environ 2,9 %). Ces résultats sont une cible de reproduction : il faut retrouver la matrice détaillée d'exposition par trait et par circuit avant de les recalculer indépendamment. Le calculateur V304 actuel expose le modèle par événement et ne revendique pas encore cette reproduction.


## Décision utilisateur — paramètres chronométriques validés (30/12/2026)

- Note neutre : **75**.
- Somme des six coefficients : **0,009 seconde par point et par événement**.
- Formule : (75 - note) × coefficient × nombre d'événements ; une note supérieure à 75 donne un gain (delta négatif), une note inférieure à 75 une perte (delta positif).
- Les six contributions FP/FM/VR/VL/AP/AM sont calculées en secondes et additionnées. R (réflexes) reste hors du calcul chronométrique.
- Ces paramètres sont validés définitivement par l'utilisateur : ne pas les recalibrer, les renommer « candidats » ou demander une nouvelle approbation.
- **Aucune pondération globale** voiture/réglages/pilote/affinité ne doit être appliquée aux contributions déjà exprimées en secondes. Les anciennes pondérations globales 10/45/45 et 10/45/30/15 sont retirées du modèle opérationnel et ne doivent pas être réintroduites.
- Les expositions circuit V310 conservent leur statut propre de diagnostic tant que leur validation physique n'est pas achevée ; cela ne remet pas en cause la validation de la note neutre ni des coefficients V2.
