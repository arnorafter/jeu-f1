# V184 — récupération et alignement des deux circuits historiques

## Résultat
**Les deux derniers circuits manquants passent le contrôle GPS/centreline : 12/12 tours.**

- Hockenheim : qualifications 2018, 6/6 tours acceptés ; RMSE maximal 1,998 m ; couverture minimale 95,645 % ; direction 100 %.
- Nürburgring : qualifications GP de l'Eifel 2020, 6/6 tours acceptés ; RMSE maximal 5,219 m ; couverture minimale 99,235 % ; direction 100 %.
- Couverture temporelle car_data/positions minimale : 99,302 %.
- Coordonnées brutes environ 10 fois plus grandes que les mètres ; facteur fixe de conversion retenu : 0,1. Après conversion, les rapports de longueur par tour sont tous compris entre 0,9558 et 1,0019.
- Les longueurs des deux centrelines TUMFTM concordent avec le classeur à moins de 0,01 %.

Le catalogue TUMFTM étiquette Nürburgring « DTM » ; le passage des six tours du GP Eifel 2020 sur cette géométrie confirme que le tracé GP est bien celui représenté.

## Couverture du projet
En dédoublonnant les circuits déjà traités par V178, V185 et V184, les 18 circuits disposent maintenant d'une base GPS/centreline alignée :
- 16 circuits avec échantillons de qualifications 2024 ;
- Hockenheim avec qualifications 2018 ;
- Nürburgring avec qualifications 2020.

Cela ferme le chantier de couverture GPS/géométrie, **pas encore la validation des six volumes événementiels sur les 18 GP**.

## Sources et collecte
FastF1 n'a pas pu télécharger les flux historiques lors du run 51157917816 : les endpoints F1 Live Timing renvoyaient des erreurs et le collecteur n'a extrait aucun tour. Cet essai reste archivé comme échec.

La source alternative F1Archive a été utilisée via son API publique en lecture seule :
- Hockenheim 2018 : 680 900 lignes de télémétrie, 34 045 échantillons par pilote.
- Nürburgring 2020 : 745 660 lignes, 37 283 échantillons par pilote.
- Les six pilotes de tête ont chacun un tour précis, non supprimé, sous statut de piste verte.

Le collecteur récupère séparément les canaux vitesse/accélérateur/frein et les positions GPS, puis effectue l'alignement exact point-segment. Les données brutes sont traitées en mémoire et ne sont ni commitées ni téléversées. Seuls les indicateurs dérivés sont conservés dans v184_historical_alignment_summary.json.

## Précautions
Les pilotes 2018 et 2020 sont uniquement des instruments de mesure. Leurs temps et leurs caractéristiques ne sont pas comparés aux pilotes 2024 et ne servent pas à modifier les notes du jeu ou les coefficients. Les différences de génération de voiture devront être prises en compte si des signaux car_data sont utilisés pour classer les événements physiques.

## Sources
- F1Archive Hockenheim 2018 qualifying : https://www.f1archive.org/seasons/2018/german/qualifying?tab=data
- F1Archive Nürburgring 2020 qualifying : https://www.f1archive.org/seasons/2020/eifel/qualifying?tab=data
- F1Archive API reference : https://www.f1archive.org/api/docs/json
- TUMFTM racetrack database : https://github.com/TUMFTM/racetrack-database

F1Archive précise que la disponibilité publique n'autorise pas automatiquement la redistribution ; ce pipeline conserve uniquement des résultats dérivés.

## Gouvernance
Aucun score de pilote du jeu, seconde, coefficient ou paramètre sportif n'est modifié. La caractéristique « Qualifications » du jeu reste hors périmètre.
