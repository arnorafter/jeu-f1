# V397 — Alignement GPS des circuits — 1 janvier 2027

## Résultat

L'audit géométrique est maintenant complété par un alignement GPS en pleine résolution pour les circuits disposant d'une télémétrie qualifying exploitable.

- V182/ICP : 8 circuits supplémentaires ou confirmés passent le seuil avec 6 tours secs de 6 pilotes distincts.
- V178 : 7 circuits ont passé son contrôle synchronisé GPS/car_data (42 tours) ; trois recoupent les résultats V182, et trois apportent des validations supplémentaires (Bahreïn, Silverstone, Belgique/Spa).
- V136 : COTA et Monza restent les deux circuits acceptés pour le pilote.
- Au total, **13 circuits sur 18 ont une validation de centreline GPS réussie**. Cela ne signifie pas que les 13 sont déjà branchés au moteur de course ni que les duels sont certifiés en continu.

## V182 — résultats complets

| Circuit | Points géométrie | Tours secs vérifiés | RMSE max | Couverture min. | Écart longueur | Résultat |
|---|---:|---:|---:|---:|---:|---|
| Mexico | 860 | 6/6 | 4,369 m | 98,953 % | -0,158 % | <badge color="success">Pass</badge> |
| Canada | 872 | 6/6 | 3,839 m | 98,509 % | -0,080 % | <badge color="success">Pass</badge> |
| Brazil | 862 | 6/6 | 3,876 m | 98,608 % | -0,102 % | <badge color="success">Pass</badge> |
| Australia | 1 060 | 6/6 | 6,481 m | 98,585 % | +0,392 % | <badge color="success">Pass</badge> |
| Espagne | 931 | 6/6 | 7,653 m | 97,852 % | -0,112 % | <badge color="success">Pass</badge> |
| Autriche | 864 | 6/6 | 4,344 m | 98,958 % | -0,060 % | <badge color="success">Pass</badge> |
| Chine | 1 090 | 6/6 | 5,034 m | 98,991 % | -0,106 % | <badge color="success">Pass</badge> |
| Japon | 1 161 | 6/6 | 2,316 m | 98,622 % | -0,071 % | <badge color="success">Pass</badge> |
| Abu Dhabi | 133 | 6/6 | 43,695 m | 97,744 % | +0,222 % | Rejeté |
| Zandvoort | 119 | 0/6 météo vérifiée | 30,949 m | 98,319 % | -0,085 % | Rejeté |

Méthode : même ICP rigide 2D V182, 8 rotations initiales, 25 itérations, ajustement tronqué à 85 %, métriques calculées sur tous les points. Seuils : RMSE max 10 m, couverture 95 %, cohérence directionnelle 95 %, longueur <=1 % pour pass (entre 1 et 2 % conditionnel). Les 8 circuits pass ont chacun 6 tours secs validés par les observations météo qui encadrent les tours.

## V178 et V136 — recoupement

V178 a validé : Bahreïn (6,422 m), Silverstone (5,434 m), Spa/Belgique (4,927 m), Canada (4,586 m), Japon (3,313 m), Monza (3,834 m), Autriche (4,271 m). Les six tours par circuit ont passé son contrôle GPS/car_data. COTA est accepté séparément par V136 ; le dossier « Austin » de l'archive V178 était en réalité Miami et n'a pas été utilisé comme preuve COTA.

## Les cinq circuits restants — nouvelle récupération V398

Le premier audit V397 utilisait les centreline GeoJSON grossiers pour Abu Dhabi, Imola et Zandvoort. Le contrôle complémentaire V398 montre qu'il faut distinguer l'échec de ces anciennes géométries de la disponibilité de vraies données GPS.

- **Abu Dhabi** : six tours secs de six pilotes distincts ont été extraits de l'archive locale 2024. Alignement des cinq tours de contrôle sur un tour de référence : RMSE max 5,937 m, couverture min. 98,452 %, direction min. 99,689 %. Le centreline dérivé du tour de référence mesure 5 207,604 m, soit -1,390 % vs V115. Statut candidat conditionnel : nouvelle géométrie cohérente, mais longueur à réconcilier et largeurs absentes.
- **Imola** : six tours secs de six pilotes distincts. RMSE max 7,081 m, couverture min. 98,294 %, direction 100 %. Longueur du tour de référence 4 850,106 m, soit -0,981 % vs V115. Statut candidat : géométrie dense dérivable de la télémétrie, mais largeurs gauche/droite manquantes.
- **Zandvoort** : l'archive F1Archive contient bien 714 620 lignes de télémétrie de qualification (35 731 échantillons par pilote). Le flux position local OpenF1 manque, mais la météo locale comporte 79 observations et aucune pluie. Téléchargement des positions F1Archive encore nécessaire.
- **Hockenheim** : la qualification allemande 2019 contient 701 440 lignes de télémétrie sur F1Archive (35 072 échantillons par pilote). Le centreline TUMFTM V361 a 914 points avec largeurs droite/gauche. Téléchargement et alignement de la télémétrie à faire.
- **Nürburgring** : la qualification Eifel 2020 contient 745 660 lignes de télémétrie sur F1Archive (37 283 échantillons par pilote). Le centreline TUMFTM V361 a 1 029 points avec largeurs droite/gauche. Téléchargement et alignement de la télémétrie à faire.

Ces résultats ne promeuvent aucun de ces circuits en production. Les trois sources de positions F1Archive doivent encore être téléchargées et contrôlées ; les profils de largeur d'Abu Dhabi, Imola et Zandvoort restent absents.

## Provenance et reproductibilité

Les résultats V397 sont dans `V397/telemetry_alignment_audit_v397.json`. Les SHA-256 des deux archives de télémétrie et du classeur de géométrie sont inclus dans le JSON. Les archives privées n'ont pas été ajoutées au dépôt. Le test V397 vérifie les huit passes, les deux rejets, les six tours secs et les seuils.

- V397 CI run 53103582122 : success.
- V396 CI run 53102542727 : success.
- PR #243 reste en brouillon, aucun merge ni déploiement.

## Limites à conserver

- Les statuts V178/V182 sont des validations de centreline/alignement GPS, pas une certification FIA des limites de piste.
- Les profils de largeur existent pour 17 circuits TUMFTM, mais Imola n'en a pas ; les cinq circuits bloqués ne sont pas utilisables pour les duels.
- Le branchement complet au moteur actif et la validation continue entre échantillons restent à faire.
- Pas de décision de priorité, faute, pénalité ou Safety Car à ce stade. Le chantier reste concentré sur la latéralité et les duels à deux voitures.
