# V433 — Abu Dhabi : triage d'une source de largeurs et repérage T7/T16

Date : 1 janvier 2027  
Branche : `feature/v396-full-calendar-track-geometry`  
PR : [#243](https://github.com/arnorafter/jeu-f1/pull/243), laissée en brouillon

## 1. Nouvelle source de largeurs candidate : CHQ 2021 — mise en quarantaine

Un jeu de données publié dans `notparthyt/crxlb-beta` contient une conversion de la piste Assetto Corsa **Abu Dhabi 2021 CHQ v0.9**, attribuée à CHiQuiFReaKy :
- fichier source : `public/tracks/yas_marina_2021/track_data.json`
- commit source : `ba5e917e7e6c0480ae593be4d1e6b99c8ef1b22d`
- blob : `f1465062ce087dee1b49c64adfbd51250d6c0887`
- licence/permission déclarée dans le fichier : **« Permission unverified; private local conversion only »**.

Le fichier présente effectivement des données latérales intéressantes : 1 054 samples à 5,0075 m, 528 points par côté pour les tableaux de bords, 22 checkpoints gauche/droite et des largeurs routières calculées. Mais la présence de ces tableaux ne suffit pas à autoriser leur réutilisation.

### Résultats descriptifs (aucune donnée géométrique copiée dans le projet)

| Indicateur de la source | Résultat |
|---|---:|
| Longueur annoncée par la conversion | 5 277,87 m |
| Référence FIA | 5 281 m |
| Écart de longueur | -3,13 m (-0,059 %) |
| Nombre de samples | 1 054 |
| Pas moyen | 5,0075 m |
| Largeur routière p10 / médiane / p90 | 12,92 / 14,06 / 15,25 m |
| Largeur routière min / max | 10,12 / 20,40 m |
| Corde gauche-droite aux 22 checkpoints, médiane | 14,05 m |
| Corde gauche-droite min / max | 11,97 / 18,63 m |

Attention aux champs :
- `w` est une estimation de largeur routière issue du maillage.
- `wL` et `wR` sont des distances de centreline à des murs/barrières, pas des offsets vers les bords de chaussée.
- Les tableaux `boundaries.left/right` sont des bords dérivés de ce modèle, pas des limites FIA levées indépendamment.
- La conversion déclare 14 virages dans son tableau `turns`, alors que la référence FIA actuelle en compte 16.

### Contrôle de forme contre la centreline V432

Recalage fermé, 600 points à arc égal, recherche de tous les décalages cycliques et des deux sens, transformation de similarité 2D :
- RMS : **187,72 m** ;
- facteur d'échelle : 0,9358 ;
- rotation : -55,03° ;
- sens inverse comme meilleur candidat.

Malgré une longueur globale proche, la forme de cette source ne corrobore pas la centreline OSM actuelle V432. Ce n'est pas une preuve absolue que le modèle représente une autre piste : il échoue simplement à notre contrôle de correspondance et ne peut pas servir de référence de largeur pour V432.

**Décision fail-closed :** source mise en quarantaine pour deux raisons indépendantes : autorisation de réutilisation non vérifiée et correspondance géométrique insuffisante. Aucune coordonnée, aucun profil de largeur et aucun bord de ce fichier n'est importé dans le jeu.

## 2. Source géométrique plus prometteuse : LibreCorsa / Blender

Une piste plus propre juridiquement a été identifiée dans `librecorsa/librecorsa` :
- entrée de circuit `yas_marina_gp`, créditée à **AdityaJainDXB** ;
- licence annoncée : **CC BY-SA 4.0** ;
- le dépôt indique que la piste a été construite dans Blender, et que kerbs, run-offs, lignes peintes et pit lane ont été redessinés à partir d'onboard et de dessins FIA ;
- le constructeur `scripts/tracks/build_blender_track.py` accepte des meshes distincts nommés `Road`, `Kerb`, `Runoff`, `Gravel`, `Grass`, `Wall`, ainsi qu'un mesh `Track_Centreline`. Le code calcule les largeurs depuis le mesh routier.

C'est une architecture de source adaptée à notre besoin : extraire la surface `Road` et calculer les bords gauche/droite station par station, en séparant kerbs, run-off et murs.

Limite actuelle : le dépôt GitHub ne contient pas le GLB livré ; les assets sont hébergés hors GitHub. Les tentatives d'ouverture de l'asset hébergé n'ont pas abouti dans cet environnement. **Aucune largeur n'est donc revendiquée à partir de cette piste pour l'instant.**

Sources :
- [LibreCorsa — crédits et licence Yas Marina](https://github.com/librecorsa/librecorsa/blob/main/CREDITS.md)
- [LibreCorsa — constructeur de circuits Blender](https://github.com/librecorsa/librecorsa/blob/main/scripts/tracks/build_blender_track.py)
- [Track Atlas — géométrie Yas Marina et relation OSM](https://github.com/tobi/track-atlas/tree/2d396b7b67c3195f4bf2c663615e3b134e0d651a/tracks/yas-marina)

## 3. Repérage des deux fenêtres V432 par virage

Le fichier Track Atlas `raw/lovely-gp.json` fournit 16 marqueurs de virage nommés T1–T16, issus de Lovely-Sim-Racing `f12025/abu-dhabi.json`. Le README précise que ces marqueurs sont placés par fraction de tour et que les 16 noms OSM ne sont pas appariés. Ils servent donc à **localiser approximativement** les fenêtres, pas à définir des apex FIA au mètre près.

| Fenêtre de duel V432 | Station V432 | Marqueur le plus proche | Station du marqueur | Écart |
|---|---:|---|---:|---:|
| W1 | 2 730 m | T7 (fraction 0,5167) | 2 728,5 m | 1,5 m |
| W2 | 5 150 m | T16 (fraction 0,9703) | 5 124,5 m | 25,5 m |

Les deux fenêtres sont ainsi étiquetées **proches de T7 et T16**. Ce crosswalk n'ajoute aucune nouvelle certification : les quatre probes synthétiques et la stabilité intérieur/extérieur restent celles de V432.

## 4. État de la piste

- Centreline actuelle V432 : conservée.
- Deux fenêtres de classification intérieur/extérieur : toujours validées en probes synthétiques.
- CHQ 2021 : quarantiné, non importé.
- LibreCorsa Blender : source CC BY-SA prometteuse, mais GLB non récupéré ; extraction des bords en attente.
- Largeurs locales officielles, marges de bord et limites de piste : toujours **UNKNOWN**.
- Aucune modification du moteur, des règles sportives ou de la physique.
- Avancement global maintenu à 87 % ; delta fonctionnel global +0.

Rapport append-only. Aucun merge ni déploiement.
