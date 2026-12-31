# V118 — audit de préparation de nouvelle saison

V118 ajoute un audit déterministe et consultable de ce qui est réellement disponible pour créer une saison. Il contrôle le roster V53, les six écuries, le calendrier des 18 GP, les profils pilote V51 et les 18 profils géométriques V115/V116.

L'audit sépare trois états :
- **available** : source et données disponibles pour le périmètre annoncé ;
- **partial** : une partie est raccordée, mais la calibration complète ou la génération manque ;
- **missing** : aucune source approuvée n'est raccordée au générateur.

## Limites explicitement recensées

- Le potentiel moteur/châssis est disponible dans les 108 cellules V120 et appliqué au temps de base par l'adaptateur V92/V103. Il ne remplace pas le chrono de base ni la conversion du pilote en secondes.
- Les 18 chronos neutres sont désormais calculés par V132 et raccordés à V117 via V275. La conversion des caractéristiques pilote en secondes reste manquante ; les distances/tours et le carburant sont disponibles via V272/V282, tandis que les optima des huit réglages restent partiels.
- V94 valide une stratégie slick explicitement fournie ; il ne choisit pas les arrêts. La physique intermédiaire/pluie n'est pas intégrée.
- V117 accepte des plans de course explicites mais ne doit pas recevoir de valeurs synthétiques en production.

## API

GET /api/new-game/readiness renvoie les états, leurs sources, les manques et la politique fail_closed_no_unapproved_defaults. L'API ne démarre aucune simulation.

Aucune règle sportive, aucun coefficient, aucune valeur approuvée ni aucun historique ne sont modifiés.

Tests : python -m pytest -q V118/test_f1_new_game_readiness_v118.py


## Mise à jour V120

Le potentiel statique moteur/châssis n'est plus un élément partiel : V120 embarque les 18 profils de sollicitation normalisés et les 108 cellules officielles recalculées depuis le classeur figé. Les autres données manquantes (chronos de base, distance/tours, carburant, optima des réglages) continuent de verrouiller la génération complète de saison.


## Raccordement confirmé V92/V120 — 20 décembre 2026

Le référentiel JSON V120 est désormais la source de vérité utilisée par V92 pour
appliquer le gain statique moteur/châssis à `base_lap_time_s`. Un test croisé
recalcule les 108 cellules (18 GP × 6 équipes) et compare les gains moteur,
châssis et voiture à l'identique entre V92 et V120. V103 et le pont saisonnier
V127 passent par ce raccordement.

Cela ne lève pas les quatre blocages de production : le chrono de base par GP,
la conversion pilote en secondes, la distance/tours de course, le carburant et
les optima de réglage restent à définir à partir de sources approuvées.



## Raccordement Safety Car dynamique — V128

Le contexte physique V127 et le pont strict V128 sont maintenant disponibles.
V128 reçoit les 18 plans explicites V117, refuse toute Safety Car préprogrammée,
puis exige une source d'incidents et une politique Safety Car fournies par
l'appelant pour chaque GP. Le précontrôle API
`POST /api/new-game/validate-dynamic-season-inputs` valide les entrées et
confirme que la liaison des politiques reste à faire ; il ne lance aucune course.

Le générateur d'incidents et la politique Safety Car de production restent
**missing**. Aucun taux, seuil, durée, panne, ou comportement par défaut n'est
inventé. Les références historiques et fixtures QA ne sont jamais injectées
dans une partie.


## Mise à jour V272 / V282

Les 18 nombres de tours sont maintenant disponibles via V272. Le carburant initial manquant est calculé par V119 à partir de la consommation V40 en Performance, de la note `tactics` V51 et de la réserve de deux tours ; V91 applique le même facteur à la consommation réelle. Le readiness reste bloqué par les chronos de base et la politique dynamique d'incidents/Safety Car, entre autres entrées partielles.


## Confirmation CI — intégration carburant V282

Le workflow V86 sur le commit `32a2e2b157439ac73bc72d3a14fbd6c40e75732c` est terminé avec succès : 539 tests réussis, 1 ignoré et 17 sous-tests réussis ; l'audit GPS V198 est également vert. Sur le commit suivant `fb9b5d90597a6d86b7c9c43439cfc4c43106a561`, les workflows V86, V236 et V235 sont tous terminés avec succès. Le test V119 couvre maintenant le scénario V273/V257 avec les 18 carburants absents ; V111 valide le même payload sans lancer la simulation.

Le readiness global reste volontairement fermé : les chronos de base et la politique d'incidents/Safety Car dynamique ne sont pas encore raccordés. Aucun lancement complet de championnat n'est revendiqué.


## Correctif readiness V302 — chronos neutres et rythme pilote séparés

V302 vérifie les 18 chronos neutres V132/V275 dans l’ordre officiel. V118 les classe désormais `available` et isole la conversion des caractéristiques pilote en secondes dans une catégorie `driver_pace` distincte, toujours `missing` faute de calibration approuvée. Le readiness global reste fermé ; aucun coefficient pilote ni chrono n’est inventé.


## Mise à jour V359 — chronométrie pilote disponible

La catégorie driver_pace est désormais classée available : la calibration
V318 est approuvée et figée sur 18 pilotes × 18 GP (324 couples), et le pont
V319 applique ces effets aux parcours de saison V103 et de course live V261.
Les réflexes restent exclus du calcul chronométrique. Aucun profil, coefficient,
association ou résultat V318/V319 n'est modifié.

Le readiness global reste false : la politique de génération d'incidents et de
décision Safety Car dynamique reste manquante, et plusieurs autres catégories
demeurent partielles. Cette correction réconcilie le statut du tableau avec le
code déjà livré ; elle ne prétend pas rendre la saison prête à être lancée.
