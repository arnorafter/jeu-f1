# État central du chantier chronométrique des 18 pilotes

**Mise à jour : 22 décembre 2026**  
**Dépôt :** `arnorafter/jeu-f1`  
**Branche de référence :** `main`  
**Commit de main au contrôle :** `87e567ddbe0127c63568b185d4834d577fcd3c7d`

Ce document est le point d'entrée de synchronisation. Les résultats expérimentaux restent dans leurs branches et PR respectives ; ils ne sont pas réputés intégrés à `main tant que leur PR n'est pas fusionnée.

## Règles inviolables

- Les pilotes 2024 sont des instruments de mesure uniquement, jamais les 18 pilotes du jeu.
- Les six caractéristiques directes au chrono restent : performance freinage (FP), maîtrise freinage (FM), virage rapide (VR), virage lent (VL), performance accélération (AP), maîtrise accélération (AM).
- Les notes et coefficients V4 gelés ne sont pas modifiés.
- La formule V4 ne doit pas être recalculée tant que les quatre notes FP/FM/AP/AM de chaque pilote ne sont pas sourcées de manière traçable.
- La caractéristique « Qualifications » du jeu n'est pas commencée. Elle ne pourra être abordée qu'après clôture et validation de ce chantier de données, segmentation et calibration.
- Aucun volume exploratoire ne devient une donnée officielle du classeur ou de la formule sans reproduction des références, contrôles qualité et validation explicite.

## État factuel consolidé

| Sujet | État au 22/12/2026 | Référence |
|---|---|---|
| Géométrie candidate des 18 circuits | V174 : 1 455 portions, 15 901 points ; géométrie seule, pas une validation télémétrique | V174 sur main |
| Alignement GPS V182 | 9 acceptés, 2 rejetés (Abu Dhabi, Zandvoort), Imola exclu pour densité initiale insuffisante ; 66 tours / 11 circuits contrôlés | V182 sur main, run 51150181919 réussi |
| Base GPS/géométrie selon V178 + V182 | 13/18 circuits après dédoublonnage ; ce chiffre ne signifie pas que les six volumes événementiels sont validés sur 13 circuits | V178 + V182 |
| Segmentation événementielle de référence | 7 circuits / 42 tours selon V178 | V178 sur main |
| Reproduction du moteur V178 | BLOQUÉE : le prototype V183 ne reproduit pas les volumes de sortie de virage et relance sur Canada, Japon et Autriche | PR #41 |
| Exposition physique par portions | Un audit distinct V183 annonce 9 circuits / 54 tours / 698 portions, conservation temporelle sur 54 tours ; il s'agit d'une base d'exposition et non de la validation des six catégories V178 | PR #42, branche dédiée |
| Comparaison de définitions V177/V178 | Analyse exploratoire sur 9 circuits / 54 tours ; divergences persistantes pour les zones d'accélération | PR #40 |
| Notes pilotes / coefficients V4 | Coefficients retrouvés ; quatre notes pilote FP/FM/AP/AM restent à sourcer ; pas de cumul final certifiable | fichier V183/driver_score_traceability_v183.md |
| Hockenheim / Nürburgring | Géométries candidates seulement ; collecte FastF1 non acquise | PR #43 |
| Abu Dhabi / Imola / Zandvoort | V185 exploratoire indique un alignement géométrique amélioré après densification, mais ne constitue pas une validation indépendante : la densification interpole les segments existants et ne crée pas d'information GPS nouvelle ; sources GeoJSON non officielles et qualité visuelle/layout à confirmer | branche V185, sans PR ni CI enregistrée |

## Branches et demandes de fusion ouvertes

| PR | Branche | État | Décision / réserve |
|---|---|---|---|
| [#44](https://github.com/arnorafter/jeu-f1/pull/44) | `v185-densified-centerline-alignment` | Brouillon, non fusionnée | Audit de centerlines densifiées ; résultat 12/12 exploratoire, revue indépendante requise |
| [#43](https://github.com/arnorafter/jeu-f1/pull/43) | `v184-historical-circuit-geometry-telemetry` | Brouillon, non fusionnée | Géométries candidates + collecteur ; collecte de télémétrie échouée |
| [#42](https://github.com/arnorafter/jeu-f1/pull/42) | `v183-nine-circuit-portion-exposure` | Brouillon, non fusionnée | Exposition par portions ; ne valide pas la segmentation événementielle six catégories |
| [#41](https://github.com/arnorafter/jeu-f1/pull/41) | `v183-six-feature-reproduction-gate` | Brouillon, non fusionnée | Verrou de reproduction ; statut bloqué |
| [#40](https://github.com/arnorafter/jeu-f1/pull/40) | `v183-six-feature-definition-comparison` | Brouillon, non fusionnée | Comparaison exploratoire ; divergences restantes |
| [#34](https://github.com/arnorafter/jeu-f1/pull/34) | `v179-option-b-18-pilots-seven-gp` | Brouillon, non fusionnée | Notes provisoires exclues ; ne pas utiliser pour FP/FM/AP/AM |
| [#1](https://github.com/arnorafter/jeu-f1/pull/1) | `dev/v116-practice-integration` | Brouillon, non fusionnée | Ancien chantier distinct ; ne pas confondre avec le chantier télémétrie pilote |

## État de la branche V184 — collecte historique

Commit actuel lors du contrôle : `e8f7f3547163682a84be86aae24bbbd04d8f9875`.

Le run initial `51157357552` a uploadé un artefact, mais ses deux sessions sont en échec avec zéro tour sélectionné :
- Hockenheim 2019 : `DataNotLoadedError`.
- Nürburgring 2020 : `DataNotLoadedError`.

Le workflow contenait `continue-on-error: true`, ce qui permettait à GitHub Actions de présenter le job comme réussi malgré l'échec du script. Cette option a été retirée. Les runs de contrôle sur le commit `e8f7f35` sont explicitement en échec :
- [51157949105](https://github.com/arnorafter/jeu-f1/actions/runs/51157949105) : failure.
- [51157937977](https://github.com/arnorafter/jeu-f1/actions/runs/51157937977) : failure.

L'audit complet est archivé dans [V184/collection_run_51157357552_audit.md](V184/collection_run_51157357552_audit.md). Ne pas compter les deux circuits comme collectés ni alignés.

## V185 — branche de recherche non intégrée

Branche : `v185-densified-centerline-alignment`, commit actuel `999001c877983bde6cdbf6776846aa724c0d77f0`. PR brouillon #44 ouverte, non fusionnée. Les runs 51158527688 et 51158512010 échouent au test de validation du rapport JSON ; aucune CI verte pour le commit actuel.

Le JSON V185 annonce 12 circuits / 72 tours passés, mais la CI de la branche actuelle échoue au contrôle du rapport pré-calculé. Le résultat ne peut donc pas être considéré comme reproduit. La méthode densifie les géométries par interpolation linéaire à 1 m et mesure la proximité des points GPS avec les sommets densifiés. Cette opération peut améliorer l'approximation numérique de la distance à la ligne, mais ne remplace pas une meilleure source géométrique et ne rend pas les 84 points initiaux d'Imola plus informatifs. Les géométries Abu Dhabi, Imola et Zandvoort sont explicitement d'origine GeoJSON non officielle dans le rapport. Le statut PASS du rapport est donc un résultat de méthode à auditer, pas une autorisation de déclarer les trois circuits validés. Cette branche doit être comparée et testée avant toute PR ou intégration.

## Priorités de reprise

1. Retrouver et rétablir le code algorithmique exact qui a produit les références V178 ; le fichier V178 sur main est un validateur de rapport, pas le moteur de segmentation.
2. Reproduire les références V178 sur Canada, Japon et Autriche, notamment fenêtres de lissage, synchronisation temporelle, frontières de portions, priorité des événements et allocation des intervalles.
3. Auditer séparément l'exposition physique V183 sur neuf circuits et le résultat exploratoire V185, sans les confondre avec les six volumes finaux.
4. Réparer la collecte FastF1 V184 seulement après diagnostic de l'indisponibilité des endpoints/données ; exiger six tours valides par session et des flux car_data/position exploitables.
5. Compléter les sources géométriques manquantes et contrôler layouts, qualité et provenance.
6. Raccorder les six notes par pilote à des sources approuvées, sans inventer FP/FM/AP/AM.
7. Recalculer les volumes et la calibration sur le périmètre complet uniquement après les gates précédents.

**Aucun pourcentage global de progression n'est publié ici : les chantiers n'ont pas encore un dénominateur commun vérifié.**


## Synchronisation GitHub — contrôle final

- Le README de `main` pointe vers ce document central.
- Les travaux V183/V184/V185 identifiés sont conservés sur leurs branches et référencés par PR ; aucun n'a été présenté comme fusionné.
- V184 : tests de sélection des tours réussis, collecte Hockenheim/Nürburgring en échec ; l'artefact de collecte ne constitue pas une télémétrie exploitable.
- V185 : workflow de tests en échec sur le commit de tête ; son rapport JSON pré-calculé n'est pas accepté comme résultat reproductible.
- Les PR #40 à #44 restent ouvertes en brouillon. La PR #43 a une branche à réconcilier après les corrections de workflow ; aucune fusion automatique n'a été faite.
- Le dépôt distant contient les commits de documentation et les branches de travail contrôlées. La synchronisation de dépôt ne signifie pas que les livrables non validés sont prêts à intégrer.


## V186 — audit de traçabilité V177/V178 (22/12/2026)

- Audit publié : [V186 — audit de traçabilité du moteur V177/V178](../V186/AUDIT_TRAÇABILITE_MOTEUR_V177_V178.md).
- Les branches V145–V147 ont été retrouvées. Elles contiennent l'allocation temporelle des signaux car_data aux portions physiques, mais pas la segmentation événementielle six catégories.
- Le code V177 présent sur main est un validateur de manifeste JSON, pas le moteur de calcul. V178 est également un validateur de rapport. Les méthodes sont décrites dans les README/manifeste, mais le programme ayant produit les distances de référence n'a pas encore été retrouvé.
- Le calcul V183 est donc un prototype de reconstruction, non une reproduction démontrée du moteur d'origine.
- Conséquence : le verrou de reproduction Canada/Japon/Autriche reste actif ; aucun volume exploratoire n'est promu.

## Derniers contrôles CI et corrections

- V185 : l'échec du run 51158527688 était dû à une dépendance CI manquante (`openpyxl`), pas à un échec numérique de l'algorithme. Le workflow a été corrigé sur la branche V185, commit `9d6a22f0c2e3d563cd52fe9c6fa8d2736e110b8a`. Les runs 51159150827 et 51159135319 sont verts. Après intégration de main dans la branche, le run 51159400638 est également vert.
- V184 : le diagnostic F1Archive run 51159065645 a réussi et a produit un artefact diagnostic (20 résultats de classification de session). Ce succès confirme l'accès au diagnostic API, pas l'existence des flux GPS/car_data historiques requis. La collecte FastF1 Hockenheim/Nürburgring run 51159039395 a échoué. Le diagnostic F1Archive confirme des résultats de session et classements, mais ne fournit pas les flux GPS/car_data nécessaires ; ce n'est pas une collecte télémétrique exploitable.
- Les branches de PR sont en avance sur main et en retard de quatre commits de documentation/gouvernance ; elles sont volontairement non fusionnées. Aucune fusion n'est autorisée par cet audit.


## Synchronisation des branches actives avec main

Le commit `5fb373e54b9fa230243f3d0bc8f5c61e9224629e` de main a été intégré dans les cinq branches actives V183–V185 via des commits de fusion à deux parents. Comparaison GitHub contrôlée ensuite : les cinq branches sont `ahead` et `behind=0` par rapport à main.

| Branche | Commit de synchronisation |
|---|---|
| `v185-densified-centerline-alignment` | `704b06faf597fb2abadec008dc8dd0638865a609` |
| `v184-historical-circuit-geometry-telemetry` | `fd9cc4d43938c863c5aa73efd122d60ef08805a8` |
| `v183-nine-circuit-portion-exposure` | `fe397912378809b4f15c2d161119da1475b2c4f4` |
| `v183-six-feature-reproduction-gate` | `c5dd4304cbdddd11c55229e29798c65414aa851a` |
| `v183-six-feature-definition-comparison` | `c5b2847e642eaaf79d6c9c6a3fdb3f3796324b83` |

Contrôles CI après synchronisation :
- V185 run `51159400638` : success.
- V184 F1Archive diagnostic run `51159440097` : success, diagnostic uniquement.
- V183 reproduction gate run `51159036924` : en cours au dernier relevé.
- V183 définition comparative run `51159577742` : queued au dernier relevé.

Les PR #40 à #44 restent des PR de travail non fusionnées. La PR #34 (profils provisoires V179) et la PR #1 (intégration entraînement V116) restent historiques et hors du périmètre de synchronisation actif ; les notes FP/FM/AP/AM provisoires de V179 demeurent exclues.


## Résultat de la recherche historique du moteur V177/V178

Recherche élargie effectuée le 22/12/2026 sur les 51 branches distantes, les commits des répertoires V177/V178 et les PR fusionnées #32 et #33.

- Branche V177 retrouvée : `v177-event-based-braking-acceleration`, PR #32 fusionnée. Son script Python est un validateur JSON, pas le calculateur événementiel. Les cinq commits du dossier V177 et le diff de la PR ne contiennent pas le moteur.
- Branche V178 retrouvée : `v178-seven-circuit-event-validation`, PR #33 fusionnée. Les commits ajoutent la traçabilité des tours, la réconciliation des volumes, le README, le manifeste et le validateur, mais pas le calculateur.
- V174 contient bien un pipeline de classification GPS/car_data, mais ses seuils et règles sont différents de V177/V178 ; il ne peut pas être utilisé comme moteur historique.
- V145 contient la projection et l'allocation des intervalles aux portions, mais pas la classification événementielle.

Conclusion : le moteur historique exact n'est pas récupérable dans les branches/PR contrôlées car il n'a pas été commité dans ces livrables. Il faut reconstruire une implémentation indépendante, explicitement nouvelle, et la faire reproduire les références V178 avant toute validation. Voir le rapport V186.


## V186 — reconstruction versionnée du moteur six caractéristiques (22/12/2026)

- Branche : `v186-reconstructed-six-feature-engine`.
- PR brouillon #45 : https://github.com/arnorafter/jeu-f1/pull/45
- Commit de tête : `14309afba8bd94d5c00b37ec53dadfd9896dd0bc`.
- Livrables sauvegardés : moteur Python V186 v0.1, tests unitaires, README de reconstruction, copie immuable du manifeste V178 et workflow CI dédié.
- Le moteur est une reconstruction indépendante des spécifications écrites, pas le moteur historique retrouvé.
- Les règles reprises incluent le seuil gelé de 22,222222 m/s², les six catégories exclusives, la fenêtre de freinage documentée, les zones d'accélération et l'exclusion des intervalles avec trou supérieur à 0,75 s.
- La CI n'avait pas encore publié de run au moment de ce contrôle. Ne pas considérer les tests comme passés avant le résultat GitHub Actions.
- La reproduction des volumes V178 sur Canada, Japon et Autriche reste non démontrée : les données brutes synchronisées et la sémantique exacte des frontières/allocation doivent encore être raccordées. Aucun volume de référence n'est forcé.
- Aucun changement des notes, coefficients V4, règles sportives ou de la caractéristique Qualifications.
- Règle de conservation : toute évolution ultérieure doit être commise sur la branche V186 avec tests et rapport; les références V177/V178 ne sont jamais écrasées.


### Contrôle V186 — correction de conformité et nouvelle source documentaire (22/12/2026, 20:26 UTC)

- Les workflows GitHub Actions V186 sur le moteur initial ont passé (run 51160782465, push ; run 51160797703, pull request).
- Une revue de conformité contre le README V178 a détecté une erreur dans la première implémentation : le seuil de sortie de virage avait été codé comme une hausse de throttle de 10 points. V178 prescrit une accélération positive et un throttle moyen ≥60 % dans les 250 m après le virage lent précédent. Le code a été corrigé et un test de non-régression ajouté.
- Relance : accélération positive et throttle ≥95 % dans les 120 m après le virage moyen précédent. Les zones doivent être calculées en amont à partir de la distance réelle parcourue et des classes de rayon; elles ne sont pas encore produites par le moteur.
- Les workflows sur le code corrigé et les tests ajoutés ont passé : run 51161357701 (push), run 51161368137 (pull request), run 51161381518 (push), run 51161392761 (pull request).
- Nouvelle pièce retrouvée dans la Library : `Calibration_empirique_F1_donnees_reelles_v2.xlsx`. Son inventaire documente la fusion de `TELEMETRIE_F1_RESULTATS.zip` (12 dossiers initiaux, avec un dossier « austin » qui est en réalité Miami) et `DONNEES_F1_COMPLETES_RESULTATS.zip` / Kit v9 (15 dossiers réels, malgré un README annonçant 16; Bahreïn absent). Il indique 13 circuits principaux uniques avec car_data brut après fusion, Miami exclu, et trois circuits (Bahreïn, Silverstone, Spa) avec seuls indicateurs agrégés.
- Cette pièce est un inventaire et une synthèse de calibration, pas les deux archives brutes elles-mêmes. Les archives brutes ne sont pas encore retrouvées dans la Library consultée. Le moteur ne doit donc pas prétendre avoir traité ces 13 circuits.
- Le classeur indique aussi une couverture 2024 de 16 circuits avec au moins un indicateur (13 bruts + 3 agrégés), Hockenheim et Nürburgring restant sans télémétrie continue. Les indicateurs agrégés ne permettent pas de reconstruire les six distances événementielles.
- La PR #45 reste brouillon et non fusionnée. Sa branche est resynchronisée avec main après le commit `ca21c3324145477ea2002bd9e0cecac982740c54`.
- Le périmètre de validation reste : reproduction des six volumes V178 circuit par circuit sur Canada, Japon et Autriche, puis les sept circuits témoins V178. Aucun calcul pilote, changement de coefficients, de notes ou de Qualifications.


### Synchronisation finale V186 — 22/12/2026 20:28 UTC

- Tête de branche V186 : `c110739784e7b64808ce9eab4ac741b794a001cd`.
- Comparaison GitHub avec `main` : branche en avance de 10 commits, en retard de 0.
- PR #45 : ouverte, brouillon, mergeable ; non fusionnée volontairement.
- CI sur le commit courant : run 51161717012, pull_request, conclusion SUCCESS.
- Tests de seuils V178 ajoutés : sortie de virage à 60 % (pas une hausse de 10 points), relance à 95 %.
- Le classeur de calibration V2 retrouvé documente les deux archives sources et une fusion de 13 circuits bruts, mais les ZIP bruts eux-mêmes ne sont pas présents dans les dossiers Library parcourus ni dans les packages V74/V84 inspectés. Les packages V74/V84 contiennent des profils géométriques, scripts et résultats d'audit, pas les flux car_data/location bruts.


### V186 — récupération des 18 tours témoins et alignement GPS (22/12/2026)

- Contrôle croisé du manifeste V178 et de l'artefact brut V180 (workflow 51137541833) : les 18 couples pilote/tour sont tous présents dans V180, sans manque ni tour supplémentaire parmi les trois circuits témoins.
- Canada : 6/6 couples exacts ; RMSE maximal 3,839 m ; couverture centerline minimale 98,509 % ; direction minimale 100 %.
- Japon : 6/6 ; RMSE maximal 2,316 m ; couverture minimale 98,622 % ; direction minimale 99,714 %.
- Autriche : 6/6 ; RMSE maximal 4,344 m ; couverture minimale 98,958 % ; direction minimale 100 %.
- Les 18 tours passent les critères GPS/centerline RMSE <10 m, couverture ≥95 %, direction ≥95 %. Méthode : coordonnées x/y ×0,1 m, ICP rigide 2D multi-départs, ajustement robuste 85 %, sans ajustement d'échelle ni interpolation.
- Réserve : SHA-256 V180 = ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575f, différent du SHA du ZIP mentionné dans V178 (cf65f98ae2b3612ab066eace5baac57573531b94406449a5737bcf3a2f9a5d10). Les couples et tours concordent, mais l'identité binaire des archives n'est pas prouvée.
- Ce contrôle valide la récupération des bons tours et leur alignement géométrique uniquement. Les volumes des six caractéristiques ne sont pas recalculés ni validés. La synchronisation temporelle GPS/car_data, la projection sur portions, le lissage et l'allocation unique restent à implémenter et comparer aux références.
- Rapport détaillé : `V186/V186_SOURCE_RECONCILIATION_18_REFERENCE_LAPS.md` sur la branche V186.
- Aucun score pilote, seconde pilote, coefficient V4, note ou règle sportive modifié ; aucune caractéristique Qualifications traitée.


### V186 — premier diagnostic de reproduction sur 18 tours (22/12/2026)

- Un premier pipeline indépendant a été exécuté sur les 18 couples exacts récupérés : projection GPS sur les segments de centerline, abscisse curviligne, interpolation temporelle vers car_data, lissage candidat, découpage sur les portions et allocation exclusive.
- Les catégories virage rapide/lent sont très proches des références V178 : écarts cumulés par circuit de -0,7 % à -3,7 % au Canada, -0,1 % à +0,1 % au Japon et -1,8 % à -1,8 % en Autriche. C'est un diagnostic prometteur de la projection et de l'allocation géométrique, pas une validation complète.
- Freinage : les totaux et la séparation fort/moyen restent à réconcilier ; le seuil gelé n'a pas été modifié.
- Accélérations : écarts majeurs (sortie de virage non nulle au Canada/Japon alors que V178 indique zéro ; relance fortement sous-estimée). Les zones post-corner, le mapping des portions moyennes et le lissage restent incorrects ou incomplets.
- Rapport détaillé : `V186/V186_WITNESS_REPRODUCTION_DIAGNOSTIC_01.md` sur la branche V186.
- Aucun volume prototype n'est promu en référence ; aucun coefficient, note, seconde pilote ou règle sportive n'a changé ; Qualifications non traitée.


### V186 — expérience isolée de lissage du freinage (22/12/2026)

- Deux méthodes candidates ont été testées sur les mêmes 18 tours : pente OLS de la vitesse sur fenêtre centrée ~1 s ; dérivée numérique de vitesse puis moyenne centrée ~1 s.
- La pente OLS sous-estime le freinage fort de 68 à 78 % sur Canada, Japon et Autriche : candidate écartée comme reproduction de V178.
- Dérivée + moyenne centrée : plus proche pour le freinage fort, mais le freinage moyen reste surévalué (+0,8 à +1,1 km par circuit). Candidate non validée.
- Le seuil fort/moyen 22,222222 m/s² est conservé. Aucun seuil n'a été retouché pour faire correspondre les totaux.
- Il reste à comparer les conventions de dérivée sur timestamps irréguliers et à associer la fenêtre valide aux intervalles physiques plutôt qu'à des labels ponctuels.
- Rapport : `V186/V186_BRAKING_SMOOTHING_EXPERIMENT_02.md` sur la branche V186.
- Aucun changement des notes, coefficients V4, secondes pilote, règles sportives ou caractéristique Qualifications.


### V186 — audit des drapeaux géométriques de traction (diagnostic 03, 22/12/2026)

- Lecture directe des onglets `Portions successives` et `Méthode et limites` du classeur géométrique.
- Le drapeau `Relance/traction présente` est une zone indicative géométrique de 120 m en aval de points de rayon <100 m ; le classeur précise qu'il ne s'agit pas d'une mesure d'accélérateur.
- Le drapeau `Freinage présent` est une zone indicative géométrique de 160 m en amont de points de rayon <100 m ; ce n'est pas une mesure de freinage.
- Comptages sur les trois témoins : Canada 85 portions (11 lentes, 26 moyennes, 52 marquées traction) ; Japon 101 (11, 32, 68) ; Autriche 69 (8, 19, 31).
- Les fenêtres géométriques post-virage existent au Canada et au Japon. Cela ne contredit pas les zéros V178, qui sont des résultats télémétriques après conditions d'accélération/throttle et affectation exclusive.
- Décision : ne pas utiliser les drapeaux traction comme labels de relance. Recalculer les fenêtres à partir de l'abscisse curviligne, puis évaluer l'accélération lissée et le throttle par intervalle physique.
- Rapport : `V186/V186_ACCELERATION_GEOMETRY_AUDIT_03.md`.
- Aucun volume d'accélération validé ; aucune modification des seuils V178, des notes pilotes, coefficients V4 ou règles. Qualifications hors périmètre.


### V186 — sensibilité au point de départ des fenêtres post-virage (diagnostic 04, 22/12/2026)

- Comparaison géométrique circulaire sur Canada, Japon, Autriche, avec fenêtres V178 inchangées (250 m après virage lent <80 m ; 120 m après virage moyen 80–250 m).
- Convention fin de portion vs début de portion testée séparément ; les fenêtres qui se chevauchent sont réunies sans double comptage.
- Sortie géométriquement éligible par tour (fin/début) : Canada 1 870/1 820 m ; Japon 2 254/2 185 m ; Autriche 1 735/1 789 m.
- Relance géométriquement éligible par tour (fin/début) : Canada 1 987/1 809 m ; Japon 2 984/2 973 m ; Autriche 1 843/1 757 m.
- La convention « fin de portion » est la lecture la plus littérale de « après la portion », mais reste une hypothèse à confronter aux intervalles télémétriques. Aucun volume n'est validé.
- Rapport : `V186/V186_POST_CORNER_ANCHOR_SENSITIVITY_04.md`.
- Prochaine étape : appliquer les deux masques aux abscisses curvilignes car_data et mesurer accélération lissée/throttle par intervalle, avec journal des exclusions et de la priorité exclusive.


### V186 — audit de cohérence freinage (diagnostic 05, 22/12/2026)

- Relecture du manifeste de référence V178 : il indique un seuil numérique `22.222222` mais décrit explicitement la séparation fort/moyen comme le quartile supérieur de la calibration V177, les autres décélérations positives frein-actif étant classées moyennes.
- Le rôle exact du champ numérique n'est pas expliqué dans le manifeste. Le code V186 qui l'utilise comme seuil direct fort/moyen n'est donc pas démontré conforme à la définition textuelle V178.
- Les expériences de lissage et les volumes fort/moyen précédents restent exploratoires ; ne pas les présenter comme reproduction.
- Action : retrouver la calibration V177 et identifier le sens exact de 22.222222 avant de verrouiller la classification freinage.
- Rapport : `V186/V186_SPECIFICATION_CONTRADICTION_AUDIT_05.md`.
- CI du commit précédent : succès. Ce succès valide les tests existants, pas la reproduction historique des volumes.


### V186 — correction de provenance du seuil freinage (diagnostic 06, 22/12/2026)

- Relecture directe de V177 (README, manifeste JSON, validateur) corrige le diagnostic 05 : le seuil 22,222222 m/s² est bien le 75e percentile groupé des décélérations positives des fenêtres brake-active sur les 18 tours V177 (Bahreïn, Silverstone, Spa).
- V178 le réutilise sans réoptimisation sur sept circuits. Il n'y a donc pas de contradiction entre la définition par quartile et le seuil numérique ; le seuil est issu du quartile V177 puis figé pour V178.
- Définition V177 : fenêtre centrée ~1 s, durée 0,75–1,25 s, aucun trou interne >0,75 s ; brake-active si au moins 50 % des échantillons ont brake >0.
- Limite : les fichiers V177 présents conservent la documentation, les manifestes, les agrégats et un validateur, mais pas le calculateur brut ayant construit les fenêtres et calculé le percentile. La reproduction indépendante du percentile reste à faire.
- Rapport correctif : `V186/V186_SPECIFICATION_CORRECTION_06.md`. Il supersède explicitement le diagnostic 05 ; ne pas modifier le seuil.
- Prochaine étape : reconstituer la série V177 brute et vérifier le percentile 22,222222, puis appliquer le même protocole aux 18 tours témoins Canada/Japon/Autriche.


### V186 — reproductibilité brute du percentile V177 (diagnostic 07, 22/12/2026)

- Sources contrôlées : README/manifeste/CSV/validateur V177, contrôleur V176, inventaire de provenance V62, archives V180 et V184.
- Le seuil 22,222222 est bien documenté comme 75e percentile groupé des décélérations positives des fenêtres brake-active sur 18 tours Bahreïn/Silverstone/Spa.
- Le calculateur historique n'est pas présent ; le validateur V177 contrôle la valeur et les agrégats déjà inscrits, sans recalcul depuis les échantillons bruts.
- Le classeur cité par V177 est décrit dans l'inventaire V62 comme contenant des indicateurs agrégés pour Bahreïn/Silverstone/Spa, sans car_data brut.
- L'archive V180 brute ne contient pas Bahreïn, Silverstone ni Spa ; l'artefact V184 téléchargé ne concerne que Hockenheim/Nürburgring.
- Conclusion : impossible de recalculer indépendamment le percentile avec les sources actuelles. Le seuil reste une constante historique documentée et figée ; aucune substitution par d'autres circuits.
- Rapport : `V186/V186_V177_RAW_PERCENTILE_REPRODUCIBILITY_AUDIT_07.md`.
- Prochaine priorité : reconstruction exacte de l'allocation des événements sur les 18 tours V178 Canada/Japon/Autriche, où les flux bruts sont présents.


### V186 — changement de définition des accélérations V177 → V178 (diagnostic 08, 22/12/2026)

- V177 utilisait des zones V174 liées aux rayons <50 m (sortie, avec hausse throttle ≥10 points) et 50–100 m (relance, throttle ≥95 %).
- V177 reconnaissait que la sortie était trop restrictive (15,967 m sur six tours à Silverstone) et devait être retravaillée.
- V178 remplace cette définition : sortie = accélération lissée positive + throttle moyen ≥60 % dans les 250 m suivant le virage lent précédent (rayon <80 m) ; relance = accélération lissée positive + throttle ≥95 % dans les 120 m suivant le virage moyen précédent (rayon 80–250 m).
- V178 conserve zéro sortie au Canada et au Japon sans imputation.
- Le premier classificateur V186 reçoit une zone post_corner_zone déjà construite et ne reconstruit pas les fenêtres V178 depuis les portions/rayons/abscisses curvilignes ; il n'est donc pas une reproduction V178.
- Rapport : `V186/V186_ACCELERATION_RULES_V177_V178_CHANGE_AUDIT_08.md`.
- Prochaine tâche : construire directement les masques 250 m / 120 m selon V178 et comparer les deux conventions d'ancrage sur les 18 tours témoins.


### V186 — chevauchement des fenêtres d'accélération (diagnostic 09, 22/12/2026)

- Audit géométrique des fenêtres V178 : après portion lente (<80 m), 250 m ; après portion moyenne (80–250 m), 120 m.
- Approximation par portions : Canada 2 014,5 m sortie candidate / 1 762,5 m relance candidate / 1 339,3 m de portions communes ; Japon 2 344,0 / 3 222,7 / 1 934,1 m ; Autriche 1 828,0 / 1 907,7 / 1 433,5 m.
- Les fenêtres ne sont pas géométriquement exclusives. La priorité V178 freinage→virage→accélération ne résout pas la priorité entre les deux classes d'accélération.
- Ne pas forcer de priorité ou ventiler les intersections. Prochaine analyse : conserver les deux distances d'ancrage, accélération lissée et throttle moyen par intervalle, puis tester les affectations candidates contre les références.
- Rapport : `V186/V186_ACCELERATION_WINDOW_OVERLAP_AUDIT_09.md`. Mesures géométriques seulement, non promues en volumes télémétriques.


### V186 — sonde télémétrique des fenêtres d'accélération (diagnostic 10, 22/12/2026)

- 18 tours témoins Canada/Japon/Autriche analysés sur archive brute V180, avec alignement ICP V182, projection GPS sur centreline et interpolation curviligne aux timestamps car_data.
- Test exploratoire des ancres début/fin de portion, fenêtres 250 m après virage lent et 120 m après virage moyen, accélération lissée >0 et throttle moyen 60 % / 95 %.
- Résultat non conforme : sortie éligible 8,8–10,2 km par six tours au Canada/Japon alors que les références V178 sont à zéro pour ces circuits. Ce n'est pas une nouvelle mesure validée ; cela démontre que l'affectation des ancres/lissage/intervalle ne reproduit pas V178.
- Détails : `V186/V186_ACCELERATION_INTERVAL_PROBE_10.md` et CSV associé. Aucun seuil ajusté, aucun volume promu.
- Prochaine action : audit événementiel individuel, chaînage des ancres dans l'ordre du parcours, fenêtres traversant les limites, lissage et affectation des deux catégories. Aucune note pilote/coeff V4 modifiés ; Qualifications non commencée.


### V186 — contrôle exact des masques et filtre d'accélération (diagnostic 11, 22/12/2026)

- Masques géométriques circulaires recalculés à 0,25 m, depuis la fin de la portion lente/moyenne précédente, fenêtres limitées à 250 m / 120 m.
- Par tour : Canada sortie 1 870,0 m, relance 1 987,8 m, intersection 1 539,8 m ; Japon 2 254,5 / 2 983,8 / 1 640,8 m ; Autriche 1 734,5 / 1 843,5 / 1 325,0 m.
- La sonde télémétrique 10 retient encore presque toute la fenêtre comme accélération éligible. Le choix début/fin d'ancre n'explique pas les zéros sortie V178 Canada/Japon.
- Le calcul gradient vitesse + moyenne glissante ne peut pas être assimilé au lissage V178 sans preuve. Ne pas modifier seuils ni arbitrer arbitrairement sortie/relance.
- Rapport : `V186/V186_ACCELERATION_MASK_FILTER_AUDIT_11.md`. Aucune mesure promue, aucun coefficient/score pilote modifié, Qualifications non commencée.


### V186 — comparaison isolée des méthodes d'accélération (diagnostic 12, 22/12/2026)

- Comparaison sur les 18 tours témoins des méthodes gradient brut, lissage vitesse→gradient, gradient→lissage, pente OLS locale et différence arrière→lissage.
- Sur six tours, distances positives avec throttle moyen ≥60 % : Canada 18,6–19,3 km ; Japon 23,2–23,9 km ; Autriche 18,4–18,9 km. Avec ≥95 % : Canada 17,1–17,8 km ; Japon 21,4–21,9 km ; Autriche 17,4–17,9 km.
- Les méthodes numériques donnent des résultats proches. Le calcul de dérivée seul n'explique donc pas les zéros sortie V178 Canada/Japon.
- Le diagnostic n'applique pas les fenêtres géométriques 250/120 m et ne produit pas de volumes de caractéristiques.
- Rapport : `V186/V186_ACCELERATION_SMOOTHING_COMPARISON_12.md`; script reproductible : `V186/compare_acceleration_smoothing_methods_v186.py`.
- Prochaine priorité : chaînage des portions/événements dans le sens de parcours et récupération d'éventuelles tables intermédiaires historiques. Aucun seuil, coefficient ou score pilote modifié ; Qualifications non commencée.


### V186 — récupération du lissage V174 (diagnostic 13, 22/12/2026)

- Découverte dans `V174/f1_six_feature_telemetry_exposure_v174.py` : médiane glissante centrée sur 5 échantillons de vitesse (m/s), puis `numpy.gradient(smoothed_speed, time_s)`.
- Ce code est une piste historique vérifiable, mais ne prouve pas que le générateur V178 l'a repris à l'identique.
- Test exploratoire sur 18 tours témoins, hors masques géométriques : accélération positive + throttle ≥60 % : Canada 19 276,4 m ; Japon 23 306,0 m ; Autriche 18 938,5 m. Avec throttle ≥95 % : 17 801,3 m ; 21 348,0 m ; 17 848,1 m.
- Le lissage V174 seul ne résout pas les zéros sortie V178 Canada/Japon. Les fenêtres 250/120 m et l'affectation exacte restent à intégrer/valider.
- Rapport : `V186/V186_V174_MEDIAN5_ACCELERATION_PROBE_13.md`; script : `V186/v174_median5_acceleration_probe_v186.py`.
- Aucun seuil/coefficient/score pilote modifié ; aucune caractéristique Qualifications commencée.


## Addendum V275 — raccordement des chronos neutres aux plans de course (28 décembre 2026)

- Sur la branche de travail PR #165 `fix/v119-auto-bind-player-setups`, V275 lit les 18 chronos neutres V132 et V117 les affecte par circuit aux 18 voitures de chaque manche. Cette intégration n'est pas encore dans `main` : PR #165 reste ouverte et en brouillon.
- V92 demeure la seule couche appliquant le potentiel moteur/châssis V120, une fois après le chrono neutre. V261 applique également V92 avant le moteur V101 en course interactive.
- Les ancres sont 16 références qualification 2024, Hockenheim Q2 2018 et Nürburgring Q2 2020. Les deux GP allemands sont au même niveau d'intégration fonctionnelle, mais leurs années historiques sont conservées. Aucune Q3 n'est utilisée.
- Limite inchangée : les vitesses de ventilation par catégorie V132 sont provisoires et la calibration physique des temps de portions reste à valider. Le chrono total est ancré ; la répartition des temps de portions ne doit pas être présentée comme une mesure télémétrique.
- Le chrono neutre de circuit n'est pas un chrono individuel pilote. Le chantier des six caractéristiques directes au chrono (FP, FM, VR, VL, AP, AM) et de la formule V4 reste soumis à la collecte traçable des données manquantes ; aucun coefficient note→secondes n'est ajouté.
- Le manifeste V264 passe à 90 occurrences non résolues sur cette branche. Le rythme individuel reste explicitement non prêt dans V118.


## Addendum V283 — séparation expérimentale du trafic et de la réponse pilote (28 décembre 2026)

- V283 prolonge V153/V154 avec 18 simulations distinctes, une par pilote officiel, la cible en tête et les 17 voitures témoins décalées de +10 s par tour. Les paramètres de course sont identiques et la graine est fixe.
- Le résultat V283 conserve les chronos tour par tour, décisions de conduite, usure pneus, delta physique et santé moteur, puis compare le temps isolé au temps V153 en grille complète.
- La différence isolé/grille mesure une sensibilité aux interactions de course. Elle ne constitue pas un effet causal individuel ni une conversion note→secondes. Les physiques V40/V41 restent exploratoires.
- CI V86 run 52292088865 : 549 tests réussis, 1 ignoré, 17 sous-tests réussis ; audit V198 réussi.
- Aucun volume V178, note FP/FM/AP/AM ou coefficient V4 n'est modifié/promu. La catégorie rythme individuel reste manquante ; toute calibration reste bloquée jusqu'à des notes sourcées et une reproduction télémétrique conforme.


## V303 — audit de traçabilité des six caractéristiques pilote — 28 décembre 2026

- Le contrat V171 et le roster V114/V116 ont été rapprochés sur les 18 identités du jeu.
- Les 12 attributs généraux V51/V116 ne sont pas substituables aux six caractéristiques directes au chrono FP/FM/VR/VL/AP/AM.
- Le contrat source V171 indique explicitement que les six notes directes ne sont ni présentes dans le fichier roster actuel ni jointes aux 18 pilotes du jeu. Les pilotes de télémétrie 2024 sont des instruments de mesure, pas les pilotes du jeu ; aucun rapprochement ou transfert de notes n'est autorisé.
- La couverture documentaire reste 13 circuits avec télémétrie continue, 3 avec données agrégées uniquement et 2 sans télémétrie. Cela ne permet pas de fabriquer les six scores manquants.
- Les expériences V150/V152/V153/V154/V283 restent exploratoires et ne produisent pas de coefficient causal note→secondes.
- V303 ajoute un audit automatique et un diagnostic de préparation fail-closed : driver_pace est explicitement manquant ; aucune formule n'est calculée ; Qualifications reste hors périmètre.
- Aucun score FP/FM/AP/VR/VL/AM, coefficient V4 ou règle sportive n'est modifié. Les notes générales restent intactes.
- Les tests V303 sont intégrés aux workflows ciblé V295/V296 et général V86. Résultats CI à attendre sur le HEAD courant avant de considérer la livraison validée.


### V303-B — examen du classeur V4 dans la Library — 28 décembre 2026

- Le classeur `Bloc1_socle_chronometrique_pilotes_V4.xlsx` a été retrouvé dans la Library et inspecté. Sa feuille d'introduction le désigne explicitement comme travail de calibration non validé.
- Il reprend 17 profils et laisse Damon Hill sans notes. Son essai chronométrique utilise trois attributs généraux (virages rapides, virages lents, pilotage sec) et des coefficients testés de 0,0001 à 0,0030 s/point/tour ; aucun coefficient n'est approuvé.
- Il ne remplace donc pas la source manquante des six caractéristiques directes FP/FM/VR/VL/AP/AM pour les 18 pilotes. Aucune valeur ni aucun coefficient n'en est importé.
- V303 enregistre cette provenance et teste explicitement l'interdiction de promouvoir le classeur V4 en source approuvée.


### V303-C — contrôle du roster V19 — 28 décembre 2026

- Le CSV roster actuel et le classeur de référence V19 retrouvés dans la Library contiennent 18 pilotes, 12 attributs par pilote et un total de 900 points par pilote.
- Les classements contextuels V19 sont explicitement exploratoires. Ils ne constituent pas les six caractéristiques directes au chrono FP/FM/VR/VL/AP/AM du contrat V171.
- Les profils généraux restent utilisés pour leur périmètre prévu, sans dériver les six notes directes ni importer de coefficient note→secondes.
- V303 vérifie désormais la source du roster général et interdit explicitement la promotion des classements contextuels en scores directs.


## V304 — récupération des notes directes et sélection V2 (28/12/2026)

Le relevé historique des notes du 21/12/2026 a été récupéré : les 18 pilotes officiels ont chacun les six caractéristiques directes FP/FM/VR/VL/AP/AM et la note R (Réflexes). Chaque ligne totalise 525 points. Le total des 18 pilotes est de 9 450 points. Les identités sont contrôlées contre le roster officiel V114/V171.

L'utilisateur a explicitement choisi V2 comme base de travail. Coefficients en secondes par point et par événement : FP 0,001125 ; FM 0,000954 ; VR 0,000050 ; VL 0,002721 ; AP 0,002414 ; AM 0,001736 ; somme 0,009. Note neutre 75 ; delta négatif = gain, positif = perte. R est exclu du calcul chrono.

Le module V304 conserve les notes, les coefficients, les contributions détaillées par trait et un calcul isolé testé. Le statut V2 demeure « base de travail sélectionnée », pas « calibration finale gelée ». Aucun branchement dans le moteur de course n'est encore effectué : la prochaine livraison doit mesurer la distribution des écarts sur 18 pilotes × 18 circuits et contrôler l'équilibre de saison avant raccordement contrôlé. V120 moteur/châssis reste séparé.

V303 reste l'audit historique de la situation avant récupération. V304 le supersède sur l'état des notes et coefficients ; il ne rend pas les pilotes 2024 substituables et ne modifie pas les règles sportives ni les caractéristiques de qualification.


## V305 — audit de couverture des expositions V2

V305 confronte le calendrier officiel de 18 GP aux lignes d'exposition du diagnostic V174. La couverture est de 11/18 ; Mexique, Brésil, Australie, Hockenheim, Nürburgring, Zandvoort et Chine ne disposent pas de ligne V174. Aucune interpolation n'est permise. Les données V174 proviennent des pilotes de télémétrie 2024, uniquement comme instruments de mesure.

La couverture médiane V174 est 84,59 %. Bahreïn est météo non vérifiée et Spa mixte/non filtrable. Le détecteur AP ne capture que 13,5 événements pour 75,25 opportunités de sortie de virage lent sur les 11 circuits (≈17,9 %). V178 valide la qualité sur sept circuits / 42 tours mais conserve les définitions d'accélération comme candidates et la normalisation comme diagnostic.

Conséquence : V2 demeure la base de coefficients sélectionnée, mais la matrice historique 18 × 18 et son spread annoncé de 0,199 s/GP ne sont pas encore reproductibles à partir des sources présentes. V305 audite les preuves sans calculer de secondes, sans imputer les circuits manquants et sans modifier V2. Le prochain chantier doit résoudre les sept expositions absentes, stabiliser AP et retrouver la conversion historique entre exposition et secondes avant le raccordement au moteur.


## V306 — couverture géométrique 18 GP récupérée, exposition télémétrique toujours partielle

Le classeur source `Calcul_geometrie_portions_18_circuits_v1.xlsx` a été retrouvé dans la Library. SHA-256 vérifié : `91e1d41b22943d239a314f926a954841c601616e7dce7cc2e75670fe4d0d969e`, identique au hash de géométrie V178. V306 archive 18 lignes de circuit et 1 455 portions ; écart absolu maximal de longueur 0,393 %.

Cette source complète la géométrie, pas la télémétrie. Les zones freinage/traction sont des estimations structurelles, sans vitesse, freinage ou accélération mesurés ; elles ne sont pas converties en événements FP/FM/VR/VL/AP/AM. V174 reste 11/18 avec les mêmes sept circuits absents. Aucune valeur n'est imputée et aucune seconde n'est calculée.

Le workflow V86 inclut le test V306 ; run `52391573209` queued au relevé. V2 demeure la base sélectionnée, sans intégration au moteur ni validation finale du benchmark 0,199 s/GP.


## V307 — raisons primaires des sept expositions absentes

Le JSON V178 est désormais lu comme source primaire. Les sept absences V174 sont qualifiées : 4 GP sans car_data de qualifications (Mexique, Chine, Zandvoort, Australie), 1 GP avec données de sprint seulement (Brésil), 2 GP sans flux GPS/car_data continu de qualifications (Hockenheim, Nürburgring). V178 valide 7 autres GP sur 42 tours, déjà compris dans V174 : aucune couverture supplémentaire. Les exclusions d'alignement V178 sur Abu Dhabi, Imola et Espagne/Barcelone ne signifient pas que ces GP sont absents de V174 ; le dossier Austin identifie Miami.

V307 automatise ce crosswalk et vérifie les motifs contre le fichier V178 réel. V306 corrigé : écart de longueur signé accepté, mesures physiques négatives et valeurs non finies refusées. La première CI V306 a eu 595 succès et 2 échecs dus à ce validateur ; V86 run 52395841317 (correction) encore en cours au relevé, V86 run 52396007683 (V307) queued. Pas de validation finale du benchmark V2 0,199 s/GP.


## V308–V311 — couverture complète des expositions et matrice pilote-GP

V308/V309 récupèrent les sept expositions qui manquaient au périmètre initial V174 : Hockenheim 2019 (38 tours, 19 pilotes), Nürburgring 2020 (40, 20), Mexique (40, 20), Brésil (34 tours secs, 19 ; 197 tours humides exclus), Australie (38, 19), Zandvoort (38, 19) et Chine (40, 20). V310 rassemble les 18 circuits × 6 caractéristiques à partir de V174 (11), V309 (5) et V308 (2). Régression V86 du commit V310 : run 52399043243, 616 tests réussis, 1 ignoré, 51 sous-tests réussis.

V311 construit les 324 lignes pilote × GP avec les notes V304 et les événements par tour V310. La formule candidate est delta = (75 − note) × coefficient V2 × événements par tour. Événements appliqués à 100 %, sans affinité pilote-circuit, sans compensation ; gain négatif/perte positive ; somme directe des 18 GP par pilote. L'objectif utilisateur est l'écart entre le cumul du meilleur et celui du pire pilote ; pas de moyenne, pas de dispersion par circuit et pas de contrainte de somme des coefficients.

Base V2 diagnostique : Jenson Button −4,322210 s ; Kimi Antonelli +3,330188 s ; spread cumulé 7,652398 s. Le benchmark historique 0,199 s/GP n'est pas reproduit. Le classeur Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx n'a pas été retrouvé dans la Library ou le dépôt ; l'historique indique une optimisation des moyennes saisonnières avec somme de coefficients 0,009, méthode rejetée par la consigne utilisateur ultérieure. Les coefficients V2 sont conservés comme base de travail uniquement, non comme résultat final certifié. Aucune intégration production.


### Correction de statut V311 — CI confirmée le 28 décembre 2026

V86 run 52400285428 sur le commit 99db397960a0f3dfbbb70631a7faa001ae96b3a4 : succès, 621 passed, 1 skipped, 51 subtests passed. V311 ne vérifie plus une somme cible des coefficients ; il exige seulement les six traits. Les coefficients V2 courants ne sont pas modifiés. Tête documentaire actuelle : af46bec354de7f8f692881a27e5938043a03dc16. PR #183 ouverte en brouillon, non fusionnée.
