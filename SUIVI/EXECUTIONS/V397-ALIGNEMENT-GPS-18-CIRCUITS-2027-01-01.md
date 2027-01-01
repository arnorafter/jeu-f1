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

## Les cinq circuits encore bloqués

1. **Abu Dhabi** : le TUMFTM est +4,796 % par rapport à V115 ; l'alternative bacinger GeoJSON échoue à 43,695 m de RMSE. Pas de promotion.
2. **Zandvoort** : le TUMFTM est +1,434 % par rapport à V115 ; le GeoJSON alternatif échoue à 30,949 m et la météo n'est pas vérifiable dans l'archive qualifying. Pas de promotion.
3. **Imola** : centreline alternatif existant (84 points), mais V178 donne 88,670 m de RMSE ; aucune largeur gauche/droite. Il faut une géométrie plus dense et des largeurs vérifiées.
4. **Hockenheim** : géométrie TUMFTM avec largeurs et candidate bacinger 118 points retrouvées (layout GP-Strecke 2002–2019 confirmé dans l'historique), mais aucune télémétrie qualifying exploitable dans les archives 2024 ; la candidate bacinger n'a pas de largeurs.
5. **Nürburgring** : géométrie TUMFTM avec largeurs et candidate bacinger 131 points retrouvées ; la candidate bacinger a 0,240 % d'écart de longueur mais aucune largeur. Pas de télémétrie qualifying exploitable dans les archives 2024.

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
