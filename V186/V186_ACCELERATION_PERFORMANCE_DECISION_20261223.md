# V186 — critère 5 : performance en accélération

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## 1. Objet

Mesurer l'effet de la caractéristique pilote « performance accélération » sur le temps au tour, sans la confondre avec :
- la maîtrise de l'accélération (critère 6) ;
- la performance de freinage ou les virages ;
- les coefficients V4 et les notes pilote gelés.

## 2. État des données vérifié

Le socle GPS/projection/synchronisation est validé sur les 18 tours témoins Canada, Japon et Autriche (diagnostic 15). Cela autorise l'analyse des intervalles synchronisés, mais ne valide pas leur affectation aux événements d'accélération.

La référence V178 définit deux familles candidates :
- sortie : accélération lissée positive, throttle moyen ≥60 %, dans les 250 m après la portion lente précédente (rayon <80 m) ;
- relance : accélération lissée positive, throttle ≥95 %, dans les 120 m après la portion moyenne précédente (rayon 80–250 m).

Les diagnostics 09 à 14 montrent :
- chevauchements spatiaux importants entre les deux masques ;
- reconstruction actuelle incompatible avec les zéros V178 en sortie de virage au Canada et au Japon ;
- médiane glissante 5 échantillons puis gradient attestée dans V174, mais non prouvée comme méthode V178 ;
- générateur historique V178 et arbitrage exact des chevauchements non retrouvés.

Les volumes V178 de référence sur les sept circuits restent conservés ; ils ne sont pas recalibrés.

## 3. Méthode de mesure de performance proposée

Une fois les intervalles admissibles établis et affectés sans ambiguïté :

1. Comparer les pilotes sur les mêmes portions d'accélération, circuit par circuit.
2. Utiliser les intervalles synchronisés et leurs distances GPS projetées.
3. Mesurer le temps réel parcouru sur chaque portion par intégration intervalle par intervalle : `dt = distance_intervalle / vitesse_moyenne_intervalle`.
4. Comparer ce temps à une référence commune construite sur les mêmes portions et les mêmes conditions d'échantillonnage.
5. Agréger les écarts de temps par pilote, en conservant les résultats par circuit et par type de portion.
6. Écarter les portions non comparables ; ne pas remplacer les données manquantes par une moyenne inventée.

Cette méthode produit directement un écart en secondes. Elle n'introduit aucun coefficient note→secondes et ne modifie pas V4.

## 4. Décision de validation

**CRITÈRE 5 NON VALIDÉ — conversion en secondes définie, mais calcul pilote bloqué.**

Il manque encore une classification V178 reproductible des intervalles sortie/relance. Choisir arbitrairement une priorité entre les masques ou une dérivée de vitesse donnerait un résultat artificiel. Aucun score pilote ni gain/perte en secondes n'est publié à ce stade.

## 5. Action technique obligatoire avant calcul

- reconstruire les événements sur abscisse curviligne avec les ancrages précédents ;
- conserver les deux masques et les distances aux deux ancres dans le journal d'audit ;
- tester la fenêtre temporelle centrée sur intervalle avec les méthodes d'accélération candidates, sans en déclarer une historique sans preuve ;
- documenter les cas de chevauchement et l'effet de chaque arbitrage ;
- comparer les six volumes V178 séparément sur les sept circuits de référence ;
- ne retenir aucune règle qui ne passe pas les contrôles de conservation de distance et de reproduction.

Aucun seuil 250 m / 120 m / 60 % / 95 %, aucune note pilote, aucun coefficient V4, aucune règle pneus/trafic gelée ne sont modifiés.

## 6. Suite séquentielle

Le critère 6 (maîtrise accélération) ne commence pas avant clôture du critère 5. Les règles de maîtrise devront mesurer la progressivité et la coordination de l'accélérateur, sans recompter la performance pure déjà mesurée ici.


## 7. Résultat du replay réel complémentaire — 18 tours

Le replay a été vérifié sur l'archive brute V180, dont les 18 paires GPS/car_data sont identiques aux témoins source (contrôle d'intégrité V186). Les comparaisons ci-dessous utilisent le filtre d'accélération minimale 1 m/s². Elles sont des diagnostics, pas des volumes validés.

| Circuit | Politique de chevauchement | Sortie V186 / V178 (m) | Relance V186 / V178 (m) | Distance ambiguë (m) |
|---|---|---:|---:|---:|
| Canada | conserver le chevauchement | 2 102 / 0 | 151 / 5 985 | 4 081 |
| Japon | conserver le chevauchement | 3 628 / 0 | 1 487 / 3 576 | 2 745 |
| Autriche | conserver le chevauchement | 1 743 / 1 334 | 448 / 5 030 | 3 919 |
| Canada | ancre la plus proche | 2 632 / 0 | 3 703 / 5 985 | 0 |
| Japon | ancre la plus proche | 3 861 / 0 | 3 999 / 3 576 | 0 |
| Autriche | ancre la plus proche | 2 115 / 1 334 | 3 996 / 5 030 | 0 |
| Canada | sortie prioritaire | 6 184 / 0 | 151 / 5 985 | 0 |
| Japon | sortie prioritaire | 6 373 / 0 | 1 487 / 3 576 | 0 |
| Autriche | sortie prioritaire | 5 662 / 1 334 | 448 / 5 030 | 0 |
| Canada | relance prioritaire | 2 102 / 0 | 4 233 / 5 985 | 0 |
| Japon | relance prioritaire | 3 628 / 0 | 4 231 / 3 576 | 0 |
| Autriche | relance prioritaire | 1 743 / 1 334 | 4 367 / 5 030 | 0 |

**Constat : aucune politique ne reproduit les références.** Supprimer l'ambiguïté par une priorité arbitraire ne résout pas l'écart : elle déplace simplement plusieurs kilomètres d'une catégorie vers l'autre. Les sorties Canada/Japon restent non nulles alors que la référence V178 est nulle. Le critère ne peut donc pas être clôturé sur la séparation actuelle sortie/relance.

## 8. Arbitrage demandé

Deux voies propres sont possibles :

**Option A — recommandée : une seule caractéristique « performance accélération ».**  
Conserver les fenêtres post-virage comme zones candidates, mais réunir les portions admissibles en un ensemble unique pour mesurer la performance pure. Comparer les temps de parcours sur portions homologues, sans chercher à reconstituer artificiellement la distinction sortie/relance. Cela correspond à la caractéristique unique du jeu et évite une priorité arbitraire entre deux masques qui se chevauchent. Les volumes V178 restent des références historiques non reproduites, non des cibles forcées.

**Option B — conserver deux sous-familles distinctes.**  
Ne pas calculer la caractéristique tant que le générateur V178 ou une table historique d'événements ne permet pas de retrouver l'affectation exacte. Cela préserve strictement la séparation historique, mais bloque la conversion en secondes et retarde la clôture du critère.

Aucune des deux options ne change les coefficients V4, les notes des 18 pilotes du jeu ou les seuils géométriques/télémétriques. Aucun résultat pilote n'est calculé avant l'arbitrage.

## 9. Arbitrage utilisateur — option A validée

**Validation utilisateur : 23 décembre 2026.** Les deux sous-familles historiques « sortie » et « relance » sont réunies pour mesurer l'unique caractéristique pilote « performance accélération ».

### Règle d'allocation V186 retenue

- Une portion est candidate si elle appartient à l'union des deux fenêtres géométriques V178 et satisfait le signal télémétrique d'accélération positive ainsi que le seuil d'accélérateur correspondant à au moins une des fenêtres.
- Si les deux fenêtres se chevauchent, la portion est affectée **une seule fois** à `acceleration_performance`.
- Aucune priorité « sortie d'abord », « relance d'abord » ou ancre la plus proche n'est appliquée.
- Les distances candidates sortie, relance et chevauchement restent publiées comme diagnostics séparés ; elles ne sont pas additionnées pour calculer la distance de la caractéristique.
- Les fenêtres historiques et seuils 250 m / 120 m / 60 % / 95 % restent inchangés. Cette décision ne prétend pas reproduire les volumes historiques V178 séparés.

### Implémentation

Le moteur `V186/projected_interval_allocation_v186.py` alloue désormais l'union sous la clé unique `acceleration_performance`, avec le mode `union_once_option_a`. Le contrôle de conservation de distance continue de s'appliquer. Le test de chevauchement vérifie que l'intersection est comptée une seule fois dans la caractéristique unifiée.

Commits :
- `6022136dd9e5de2a517cd105d418ea36e6c3de6b` — moteur unifié.
- `9982ae9860861cce388e7871f06b68f5a2c722ef` — test de non-double-comptage.

### Statut après arbitrage

**RÈGLE D'ALLOCATION OPTION A IMPLÉMENTÉE — validation numérique pilote encore à faire.**

Les tests automatisés n'ont pas été lancés : aucun workflow GitHub Actions n'a été associé au commit de test (recherche événement `push` : zéro run). Le test est ajouté au dépôt mais ne doit pas être annoncé comme exécuté.

### Étape suivante obligatoire

Exécuter le replay sur les 18 tours témoins et contrôler :
1. conservation de distance intervalle par intervalle ;
2. absence de double comptage dans l'union ;
3. couverture et temps mesuré sur les portions communes ;
4. écarts par circuit, sans utiliser les numéros de pilotes 2024 comme roster du jeu.

La conversion pilote en secondes ne sera publiée que lorsque les 18 pilotes du jeu auront des données/notes et que les portions de référence seront homologues. Les pilotes OpenF1 2024 ne servent qu'à valider l'instrumentation.


## 10. Replay corrigé de l'union — 18 tours témoins

Replay GitHub Actions : run `51380442759`, commit testé `10b8e5f942826665e8612ce392f8f3603e2aabfd`. Le job `replay` est terminé avec conclusion `success`. L'archive brute des témoins a été vérifiée avant calcul.

Résultats au seuil d'accélération positive de 1,0 m/s² :

| Circuit | Tours | Distance `acceleration_performance` (m) | Candidats sortie (m) | Candidats relance (m) | Intersection diagnostique (m) |
|---|---:|---:|---:|---:|---:|
| Canada | 6 | 6 450,435 | 9 025,909 | 6 271,753 | 4 149,305 |
| Japon | 6 | 7 997,578 | 8 748,155 | 7 565,980 | 2 819,061 |
| Autriche | 6 | 6 113,165 | 7 970,807 | 6 266,345 | 3 918,580 |

Les distances « sortie » et « relance » sont des diagnostics qui se recouvrent ; elles ne doivent pas être additionnées. La distance publiée pour la caractéristique est la distance effectivement allouée après l'ordre de priorité des autres familles et l'union sans doublon.

Qualité GPS minimale observée : Canada 98,54 %, Japon 99,115 %, Autriche 98,75 %. RMSE cross-track maximal : Canada 3,07 m, Japon 1,815 m, Autriche 4,013 m. Les 18 tours témoins ont été vérifiés contre l'archive source.

### Décision de clôture technique

**VALIDÉ :** définition unifiée Option A, intégration de `acceleration_performance`, absence de double comptage, exécution du replay corrigé et contrôle des trois circuits témoins.

**NON VALIDÉ / NON CALCULÉ :** conversion en secondes et classement des 18 pilotes du jeu. Le replay utilise les 18 tours témoins OpenF1 pour valider l'instrumentation ; il ne constitue pas un jeu de données nominatif des 18 pilotes du jeu. La référence V178 sortie/relance demeure non comparable à la caractéristique unifiée. Aucun gain en secondes n'est donc publié.

Le critère 5 est clôturé pour sa définition et son allocation technique, mais reste ouvert pour la calibration pilote en secondes dès que des données homologues des pilotes du jeu seront disponibles. Aucun coefficient V4 ni aucune note pilote gelée n'a été modifié.


## 11. Clôture opérationnelle du critère 5 — replay final

Replay final contrôlé : GitHub Actions run `51380442759`, job `replay`, conclusion `success`. Les étapes de vérification des témoins, d'exécution du replay, de sauvegarde des rapports et d'upload sont toutes réussies.

Résultats Option A, seuil d'accélération positive `1.0 m/s²`, six tours par circuit :

| Circuit | Distance allouée à `acceleration_performance` | Distance ambiguë sortie/relance | Couverture GPS minimale |
|---|---:|---:|---:|
| Canada | 6 450,435 m | 4 149,305 m | 98,540 % |
| Japon | 7 997,578 m | 2 819,061 m | 99,115 % |
| Autriche | 6 113,165 m | 3 918,580 m | 98,750 % |

Les rapports `preserve`, `nearest_anchor`, `out_first` et `relaunch_first` donnent la même distance allouée pour l'union Option A. L'intersection reste un diagnostic et n'est pas ajoutée une seconde fois. Les données sources des 18 tours ont été vérifiées par l'étape dédiée du workflow.

### Décision

**CRITÈRE 5 — CLÔTURÉ POUR LA DÉFINITION, L'ALLOCATION ET LE REPLAY TECHNIQUE.**

La caractéristique unique `acceleration_performance` est implémentée et son replay témoin est exécuté avec succès. Le périmètre de calcul de la caractéristique est figé pour la suite du moteur.

**Réserve conservée, sans bloquer le passage au critère 6 :** les distances de témoins ne sont pas des gains/pertes en secondes pour les 18 pilotes du jeu. Les pilotes OpenF1 utilisés ici servent uniquement à valider l'instrumentation. La conversion pilote en secondes reste une tâche de calibration distincte, qui exigera des données homologues et traçables. Aucune valeur n'est inventée et aucun coefficient V4 ou score gelé n'est modifié.

Le critère 6, `acceleration_mastery`, peut donc commencer sur une base de séparation fonctionnelle : il devra mesurer le contrôle/progressivité de l'accélérateur, et non la performance pure déjà isolée ici.
