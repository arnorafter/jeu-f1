# V186 — validation séquentielle des six caractéristiques

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`  
Commit de départ contrôlé : `653e5226ddb03700198216cb2a08d32d3a062855`

## Règle de séquencement

Une caractéristique est traitée seule. Elle n'est déclarée validée que si :
1. sa définition respecte la référence V178 et les paramètres gelés ;
2. les données sources et leur provenance sont vérifiables ;
3. les résultats sont comparés séparément par circuit et par tour aux volumes de référence ;
4. les tests automatisés passent sans masquer d'erreur ;
5. aucun écart n'est corrigé par déplacement arbitraire d'un seuil ou d'un coefficient.

Ordre obligatoire :
1. performance freinage ;
2. maîtrise freinage ;
3. performance virage rapide ;
4. performance virage lent ;
5. performance accélération ;
6. maîtrise accélération.

La caractéristique Qualifications reste hors périmètre jusqu'à validation des six précédentes.

## Porte 1 — performance freinage

**Statut : NON VALIDÉE — diagnostic existant insuffisant pour reproduire V178.**

Référence conservée :
- seuil fort/moyen : 22,222222 m/s² (gelé) ;
- frein actif : au moins 50 % des échantillons de la fenêtre avec brake > 0 ;
- fenêtre centrée : durée 0,75 à 1,25 s, sans trou interne supérieur à 0,75 s.

Résultats documentés sur six tours par circuit (Canada, Japon, Autriche) :

| Circuit | Méthode | Fort référence (m) | Fort candidat (m) | Moyen référence (m) | Moyen candidat (m) |
|---|---|---:|---:|---:|---:|
| Canada | pente OLS | 2 136,4 | 659,2 | 1 833,7 | 2 508,5 |
| Canada | dérivée + moyenne | 2 136,4 | 1 952,9 | 1 833,7 | 2 756,7 |
| Japon | pente OLS | 763,0 | 169,4 | 2 851,0 | 2 991,1 |
| Japon | dérivée + moyenne | 763,0 | 790,6 | 2 851,0 | 3 947,6 |
| Autriche | pente OLS | 1 223,2 | 396,6 | 1 948,2 | 2 002,4 |
| Autriche | dérivée + moyenne | 1 223,2 | 1 325,5 | 1 948,2 | 2 742,8 |

Interprétation :
- la pente OLS sous-estime fortement le freinage fort ; elle est écartée comme reproduction de référence ;
- dérivée numérique suivie d'une moyenne centrée rapproche le freinage fort, mais surestime le freinage moyen ; elle n'est pas validée ;
- le seuil gelé n'est pas déplacé pour faire correspondre les volumes ;
- l'erreur restante doit être localisée dans la construction temporelle du signal et l'association entre frein actif, décélération et intervalle physique.

### Test suivant requis pour la porte 1

Produire un journal intervalle par intervalle et par tour, comparant uniquement les conventions de dérivée sur timestamps réels (différence arrière, différence centrée, gradient), sans modifier fenêtres, seuils, géométrie, synchronisation ou allocation. Le rapport doit fournir pour chaque intervalle : timestamps, vitesse brute, dérivée candidate, ratio brake actif, validité de fenêtre, classe retenue, distance allouée et motif d'exclusion.

La validation de la performance freinage reste bloquée tant que ces résultats ne reproduisent pas les références séparément pour les trois circuits et les 18 tours témoins disponibles.

## Portée actuelle des preuves

- 18 tours témoins Canada/Japon/Autriche : sources GPS et car_data vérifiées identiques à l'archive source sélectionnée (36/36 flux).
- La projection GPS et la synchronisation sont validées sur ces 18 tours selon le rapport V186 diagnostic 15.
- Le moteur six caractéristiques demeure une reconstruction provisoire ; le script courant utilise une pente OLS candidate et des labels géométriques/zones déjà fournis.
- Le moteur historique exact ayant généré les manifestes V177/V178 n'a pas été retrouvé dans les PR et répertoires historiques audités.
- Le dernier run GitHub Actions `51278408148` est `action_required` et ne fournit aucun job exécutable consultable ; il ne constitue pas un résultat de tests réussi.

## Garde-fous

Aucun changement des coefficients V4, des notes pilotes, des règles sportives ou des mécanismes pneus/trafic gelés. Aucun résultat exploratoire n'est promu en règle. Aucune caractéristique Qualifications n'est commencée.


---

## Synchronisation documentaire — 24 décembre 2026

Cette mise à jour complète le relevé historique ci-dessus sans effacer les diagnostics antérieurs. Elle référence les décisions et replays effectivement présents sur la branche au commit précédent `820bcca5687bd1a422b1fb9630f6fbe72b8bf872`.

| N° | Caractéristique | État synchronisé | Ce qui est acquis / reste à faire |
|---:|---|---|---|
| 1 | Performance freinage | Acceptée opérationnellement par l'utilisateur pour poursuivre, avec réserve | Base OLS centrée et seuil 22,222222 m/s² conservés. Le rejeu documenté reste à 17/18 tours ; ne pas prétendre à une reproduction historique complète ni recalibrer sans demande. |
| 2 | Maîtrise freinage | Méthode Option 1 retenue ; mesure non validée | Profils spatiaux et épisodes archivés. Répétabilité ≠ qualité ; aucun score pilote validé. |
| 3 | Performance virage rapide | Classification géométrique validée | Validation des portions sur 18 tours. Conversion en secondes / mesure comparative pilote reste distincte et non validée. |
| 4 | Performance virage lent | Non validée | Rayon <80 m retenu, mais volumes V178/V186 divergent d'environ 13,5 à 18,5 % ; méthode de conversion définie, calcul pilote non réalisé. |
| 5 | Performance accélération | Clôturée techniquement pour définition, allocation Option A et replay | Union sortie + relance sans double comptage. Pas de conversion pilote en secondes ni de score validé. |
| 6 | Maîtrise accélération | En cours — NON VALIDÉE | Alignement/projection segmentée prometteurs sur 18 tours ; contrôle indépendant JS uniquement. Exécution Python/SciPy de référence, synchronisation des portions et validation du signal encore requises. |

### Dernier état vérifié du critère 6

Rapport complémentaire : `V186/ACCELERATION_MASTERY_SPATIAL_RECHECK_20261223.md`, commit `820bcca5687bd1a422b1fb9630f6fbe72b8bf872`.

- RMSE maximale par circuit : Bahreïn 3,32 m ; Silverstone 4,22 m ; Spa 2,74 m.
- Progression GPS : 99,34 à 99,95 % du tour ; un échantillon local non monotone sur Spa_11.
- Couverture car_data valide minimale : 97,67 à 98,45 %.
- 98 événements candidats : diagnostic uniquement, aucun score ou temps pilote.

### Porte Qualifications

**Qualifications : NON OUVERTES.** Le critère 6 n'est pas clôturé et le critère 4 reste non validé. Ne pas créer de branche de calcul, modifier les règles de qualification ou commencer leur calibration avant clôture explicite des six caractéristiques.

### Garde-fous inchangés

Coefficients V4, notes pilotes gelées, paramètres pneus/trafic et règles sportives inchangés. Aucun service payant ni modification de Render production. Cette synchronisation est documentaire : elle ne transforme aucun diagnostic exploratoire en validation.


## Mise à jour du critère 6 — 24 décembre 2026

Rapport complémentaire : `V186/ACCELERATION_MASTERY_PYTHON_PARITY_RECHECK_20261224.md` (commit `09f8516e0a67edcb144d7d3201d0d453f1ac3391`).

- Contre-vérification indépendante des étapes ICP, projection segmentée, sens de progression, synchronisation et détection : 18 tours.
- RMSE segment max : Bahreïn 3,48 m ; Silverstone 4,34 m ; Spa 3,22 m.
- Couverture car_data valide minimale : 97,67 % ; 98,45 % ; 98,33 %.
- 98 événements candidats reproduits (37/28/33), sans score pilote.
- **Réserve :** réimplémentation JavaScript, ICP échantillonné, pas une exécution NumPy/SciPy du script Python officiel. Inversions médianes de throttle nulles ; le signal de maîtrise reste à qualifier.
- **Statut inchangé : critère 6 NON VALIDÉ.** Aucun gain en secondes, classement ou coefficient pilote produit.

La porte Qualifications reste fermée tant que les six caractéristiques ne sont pas clôturées.


## Analyse critique du signal de maîtrise accélération — 24 décembre 2026

Rapport : `V186/ACCELERATION_MASTERY_SIGNAL_CRITIQUE_20261224.md` (commit `40fabac46a82465b3a0878270addeb869419e5cf`).

- Le détecteur identifie une fenêtre 20 % → 95 %, mais la forme intermédiaire de la commande ne conditionne pas la sélection.
- Pas de seuil de résidu GPS maximal appliqué par événement.
- Nombre d'événements par tour variable : aucun usage comme score pilote.
- Comparaison de maîtrise à établir sur des passages homologues : zone, vitesse d'entrée, rapport, accélération longitudinale et DRS, avec répétabilité sur plusieurs tours.
- Aucun score, classement ou gain chronométrique autorisé.
- **Critère 6 NON VALIDÉ ; porte Qualifications fermée.**


## Criblage de comparabilité — critère 6 — 24 décembre 2026

Rapport : `V186/ACCELERATION_MASTERY_COMPARABILITY_SCREEN_20261224.md` (commit `fdce06592fc7812087e224d23dcec78fe90da07f`). Un premier criblage indépendant sur 18 tours détecte 98 événements candidats (37 Bahreïn, 28 Silverstone, 33 Spa). Les plages de vitesse d'entrée sont larges et les rapports multiples ; l'état DRS reste à décoder. L'alignement simplifié atteint une RMS maximale de 9,73 m : insuffisant pour certifier les passages homologues. Cette étape ne valide pas le critère 6 et ne produit aucun score pilote ni gain chronométrique. Le prochain test doit comparer des groupes spatiaux répétés avec tolérances de vitesse, rapport, DRS et résidu GPS contrôlées, puis tester la sensibilité des rayons 100/150/200 m.


## Décision de fiabilité finale — critère 6 — 24 décembre 2026

Rapport : `V186/ACCELERATION_MASTERY_FINAL_RELIABILITY_DECISION_20261224.md`. Verdict : la mesure actuelle n'est pas fiable pour un score pilote ou un gain en secondes. Malgré des groupes candidats trouvés en variant rayon (100/150/200 m), tolérance vitesse (10/20/30 km/h), rapport et DRS brut, la projection indépendante atteint 15,75 m RMS et 30,04 m d'erreur au point événementiel ; le DRS brut n'est pas décodé et les effets voiture/pilote ne sont pas séparés. Recommandation : Option A, sortir ce critère du calcul chronométrique et le conserver descriptif. Option B : nouvelle définition « stabilité de remise des gaz », à valider séparément. Aucune modification des coefficients V4 ou autres paramètres gelés.


## Décision utilisateur — clôture du critère 6 — 24 décembre 2026

L'utilisateur choisit explicitement l'Option A : la mesure actuelle de maîtrise de l'accélération est retirée du calcul chronométrique. Le critère 6 est clôturé comme **non mesurable de façon fiable avec les données actuellement archivées** ; il peut rester une information descriptive/comportementale, sans score pilote, classement ni gain en secondes. Cette décision ne valide pas la caractéristique et ne crée pas de remplacement.

Aucun coefficient V4, note pilote, règle sportive, paramètre pneus/trafic ou autre caractéristique n'est modifié. La porte Qualifications reste fermée.

## Reprise de la séquence — prochain chantier

Conformément à l'ordre obligatoire, le prochain critère à traiter est **2 — maîtrise freinage**. La méthode Option 1 reste la méthode de travail retenue ; son statut reste NON VALIDÉ tant qu'une mesure de qualité discriminante, reproductible et non redondante avec la performance de freinage n'est pas démontrée. Aucun score pilote ni conversion chronométrique ne doit être produit avant cette validation.


## Reprise du critère 2 — 24 décembre 2026

À la suite de la décision utilisateur de clôturer le critère 6 en descriptif uniquement, le travail reprend sur le critère 2 dans l'ordre officiel.

L'audit du précédent test spatial avait identifié une compression fautive de la série temporelle (échantillons non actifs supprimés avant dérivation) et une interpolation GPS aux extrémités. Un nouveau probe horodaté a été ajouté : `V186/braking_mastery_timestamped_probe_v186.py`, avec tests unitaires dans `V186/test_braking_mastery_timestamped_probe_v186.py`. Il conserve les échantillons, coupe les épisodes aux relâchements et trous >0,75 s, et ne calcule les dérivées qu'entre échantillons réellement consécutifs, sans interpolation ni extrapolation.

Rapport : `V186/V186_BRAKING_MASTERY_TIMESTAMPED_PROBE_20261224.md`. Les tests sont ajoutés mais non exécutés ; aucun succès de test n'est revendiqué. **Critère 2 : NON VALIDÉ**, en attente du rejeu sur les flux bruts archivés et de la vérification de robustesse. Aucun score pilote ni conversion en secondes. Aucun paramètre gelé modifié.


## Résultat du rejeu réel horodaté — 24 décembre 2026

Rejeu JavaScript indépendant sur les 6 546 échantillons du fichier brut `V186/raw_braking_mastery_18_laps/raw_car_data_18_laps.json` : 18 tours, 112 événements retenus, 911 échantillons actifs, 3 coupures de trous temporels >0,75 s. Les périodes non freinées ne sont pas compressées et les dérivées ne traversent pas les coupures.

Test de robustesse du jerk par lissage médian 3/5/7 échantillons : accord des rangs 3–5 / 3–7 / 5–7 : Bahreïn 53,3 / 60,0 / 26,7 % ; Silverstone 100 / 60 / 60 % ; Spa 53,3 / 46,7 / 80 %. La hiérarchie reste fortement dépendante du lissage. Le proxy jerk est donc rejeté comme score chronométrique.

Rapport : `V186/V186_BRAKING_MASTERY_TIMESTAMPED_REPLAY_RESULT_20261224.md`. Rejeu effectué en JavaScript indépendant ; il ne constitue pas l'exécution du script Python par Actions. Les données sont des pilotes OpenF1 2024 et ne correspondent pas automatiquement aux 18 pilotes du jeu. **Critère 2 : NON VALIDÉ.** Aucun score, conversion en secondes ou paramètre gelé modifié.


## Test ciblé relâchement / ré-appui — 24 décembre 2026

Sur les 112 épisodes de freinage des 18 tours archivés, 8 transitions throttle <=5 % vers >5 % sont détectées pendant frein actif : Bahreïn 2, Silverstone 1, Spa 5. Les chevauchements frein/gaz médians par tour sont respectivement 7,14 %, 0 % et 9,09 %. Ces événements sont trop rares et non homologués par virage pour qualifier une maîtrise ; le chevauchement peut être volontaire et dépend du contexte de conduite.

Rapport : `V186/V186_BRAKING_MASTERY_RELEASE_REAPPLICATION_TEST_20261224.md`. Conclusion : le proxy ré-appui/relâchement reste descriptif, non validé, sans score ni conversion chronométrique. Les trois voies testées avec cette télémétrie ne donnent pas de mesure fiable à ce stade. Aucun paramètre gelé modifié.


## Décision utilisateur — clôture du critère 2 — 24 décembre 2026

Dernier test réalisé sur l'archive de 259 tours répétés (artefact 17661496141). Le taux de chevauchement frein/gaz présente une dispersion intra-pilote importante (CV médian 37,05 à 49,49 % selon le circuit), les ré-appuis sont rares (médiane nulle par tour) et les positions GPS synchronisées avec car_data sont absentes de cette archive. Les passages ne peuvent donc pas être homologués dans les mêmes virages. Rapport : `V186/V186_BRAKING_MASTERY_REPEATED_LAP_RELEASE_TEST_20261224.md`.

Conformément à l'instruction utilisateur « essaie encore une fois sinon A », ce dernier essai est rejeté et l'option A est appliquée : **critère 2 clôturé comme non mesurable avec la télémétrie disponible, conservé en descriptif uniquement**. Aucun score pilote, classement ou gain/perte en secondes. Les coefficients V4, les notes pilotes et les paramètres gelés restent inchangés.

**Prochain chantier autorisé : critère 3 — performance en virage rapide.** Reprendre la méthode déjà retenue sur portions géométriques homologues et calculer les écarts pilote sur distance réelle, sans coefficient arbitraire. Le critère 3 reste NON VALIDÉ jusqu'à preuve chiffrée et contrôles. Qualifications toujours fermées.


## Décision utilisateur — ouverture des qualifications — 24 décembre 2026

L'utilisateur confirme que, du point de vue des règles du jeu, les six critères sont considérés comme valides et demande de passer au critère Qualifications afin de ne plus bloquer l'avancement.

Cette décision clôt la porte de séquencement au niveau conception/acceptation utilisateur : les six critères restent ceux définis dans les décisions V186 et les exclusions déjà actées restent applicables (maîtrise freinage et maîtrise accélération descriptives, sans score ni conversion chronométrique). Elle n'autorise aucune modification des coefficients V4, des notes pilotes, des paramètres pneus/trafic ou des règles déjà gelées.

Important : cette acceptation de conception n'efface pas les réserves de reproductibilité télémétrique consignées plus haut. Les mesures exploratoires ne sont pas requalifiées rétroactivement en preuves expérimentales. Pour le jeu, on avance sur les six critères retenus ; les audits de données restent des travaux de fiabilité séparés et ne bloquent plus l'ouverture des qualifications.

**Statut : six critères acceptés pour poursuivre la conception du jeu ; porte Qualifications ouverte.**

Travail suivant : spécifier et implémenter le calcul des qualifications sur la base des caractéristiques pilotes et des réglages déjà validés, sans toucher aux six critères ni aux coefficients gelés.
