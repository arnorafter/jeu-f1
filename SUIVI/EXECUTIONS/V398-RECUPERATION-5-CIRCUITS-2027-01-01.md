# V398 — Récupération des cinq circuits bloqués — 1 janvier 2027

## Résultat de la reprise

Les cinq circuits ne sont pas tous dans la même situation. Les recherches dans les archives et l'analyse GPS locale permettent de faire progresser deux circuits immédiatement et de retrouver la télémétrie historique des trois autres.

| Circuit | Nouvelle preuve | Résultat actuel | Blocage restant |
|---|---|---|---|
| Abu Dhabi | 6 tours secs 2024, 6 pilotes | RMSE max inter-tours 5,937 m ; couverture min. 98,452 % ; direction min. 99,689 % | longueur -1,390 % vs V115 ; largeurs absentes |
| Imola | 6 tours secs 2024, 6 pilotes | RMSE max inter-tours 7,081 m ; couverture min. 98,294 % ; direction 100 % | largeurs absentes |
| Zandvoort | F1Archive : 714 620 lignes, 35 731 échantillons par pilote | Position telemetry disponible ; météo locale 79/79 sans pluie | télécharger les positions et aligner |
| Hockenheim | F1Archive 2019 : 701 440 lignes, 35 072 échantillons par pilote | télémétrie historique retrouvée ; TUMFTM 914 points + largeurs | télécharger et aligner |
| Nürburgring | F1Archive 2020 : 745 660 lignes, 37 283 échantillons par pilote | télémétrie historique retrouvée ; TUMFTM 1 029 points + largeurs | télécharger et aligner |

## Abu Dhabi — première reconstruction cohérente

Source locale : `DONNEES_F1_COMPLETES_RESULTATS.zip`, session de qualification 2024, session_key 9658. Six tours valides de pilotes distincts ont été sélectionnés après exclusion des tours de sortie des stands et vérification de la météo sans pluie sur la fenêtre du tour.

| Pilote | Tour | Échantillons GPS | RMSE vs tour de référence |
|---|---:|---:|---:|
| NOR | 15 | 323 | référence |
| PIA | 15 | 327 | 5,799 m |
| SAI | 15 | 323 | 5,739 m |
| HUL | 16 | 323 | 5,900 m |
| VER | 11 | 331 | 5,937 m |
| GAS | 11 | 329 | 5,748 m |

Le tour de référence mesure 5 207,604 m contre 5 281 m pour la référence V115 (-1,390 %). Le résultat se situe dans la zone conditionnelle V182 (>1 % et <=2 %) : la géométrie est cohérente entre pilotes, mais le layout doit être réconcilié avant promotion. Le profil de largeur de la nouvelle ligne GPS n'est pas fourni.

## Imola — centreline GPS dense possible

Source locale : même archive, session de qualification 2024, session_key 9511. Six tours secs de six pilotes distincts.

| Pilote | Tour | Échantillons GPS | RMSE vs tour de référence |
|---|---:|---:|---:|
| VER | 17 | 293 | référence |
| PIA | 14 | 295 | 6,575 m |
| NOR | 18 | 293 | 7,046 m |
| LEC | 20 | 305 | 6,500 m |
| SAI | 19 | 300 | 7,080 m |
| RUS | 17 | 300 | 6,911 m |

Le tour de référence mesure 4 850,106 m contre 4 898,161 m V115 (-0,981 %). La concordance inter-tours est sous le seuil de 10 m et la couverture/direction dépassent les seuils V182. Imola n'est donc plus limité à l'ancien tracé de 84 points : une ligne GPS dense est techniquement reconstructible. Les largeurs gauche/droite restent absentes et aucune donnée brute GPS n'est copiée dans Git.

## Télémétrie historique retrouvée sur F1Archive

- Hockenheim : 2019 German GP Qualifying, 20 pilotes, 35 072 échantillons par pilote (701 440 lignes).
- Nürburgring : 2020 Eifel GP Qualifying, 20 pilotes, 37 283 échantillons par pilote (745 660 lignes).
- Zandvoort : 2024 Dutch GP Qualifying, 20 pilotes, 35 731 échantillons par pilote (714 620 lignes). Les 79 observations météo locales de la session indiquent toutes rainfall=0.

F1Archive documente une API publique en lecture seule permettant de récupérer les positions, les données de voiture et le tracé du circuit. La prochaine étape est d'obtenir les positions brutes de ces trois sessions et de les aligner sur les centreline candidats. Références de session :
- Hockenheim : https://www.f1archive.org/seasons/2019/german/qualifying?tab=data
- Nürburgring : https://www.f1archive.org/seasons/2020/eifel/qualifying?tab=data
- Zandvoort : https://www.f1archive.org/seasons/2024/dutch/qualifying?tab=data

## Droits et gouvernance

F1Archive précise que la disponibilité publique des données ne confère pas automatiquement un droit de redistribution. V398 stocke donc uniquement les métriques et références de source ; aucun fichier de télémétrie brute ni coordonnées GPS dérivées n'est ajouté au dépôt. Une géométrie de production devra utiliser une source dont la licence autorise la redistribution, puis être contrôlée par télémétrie.

## Tests et état de livraison

- `V398/missing_circuit_recovery_v398.json` : inventaire de preuves des cinq circuits.
- `V398/test_missing_circuit_recovery_v398.py` : tests des deux alignements locaux, des trois disponibilités externes et des garde-fous de licence.
- Workflow : `.github/workflows/v398-missing-circuit-recovery.yml`.
- Aucun changement des paramètres sportifs, des chronos, des règlements ou du moteur de course.
- Aucun circuit bloqué n'est promu production.
- Aucun merge ni déploiement. PR #243 reste en brouillon.

## Limites

V398 prouve la cohérence inter-tours de deux sessions locales et l'existence des données historiques pour les trois autres. Il ne valide pas encore les limites de piste, la géométrie de largeur, le branchement au moteur actif, ni les collisions continues entre échantillons. Le travail reste centré sur les duels latéraux à deux voitures.
