# V408 — Reprise des validations géométriques des GP restants — 2027-01-01

## Changements réellement effectués

- Le workflow `.github/workflows/v403-hockenheim-swept-integration.yml` exécute désormais explicitement `V405.test_nurburgring_geometry_v405`.
- Le workflow inclut le dossier V405 dans sa compilation et déclenche aussi les contrôles lorsque V405 change.
- Le test Nürburgring est donc exécuté par le workflow V403 existant, au lieu de dépendre d'un workflow V405 isolé qui n'était pas visible dans les runs PR.

## Résultats CI

Run push V403 : https://github.com/arnorafter/jeu-f1/actions/runs/53113601186

- V403 Hockenheim : 5 tests passés.
- V405 Nürburgring : 3 tests passés.
- Régression V404/V402/V401/V393/V394/V395 : 25 tests passés.
- Compilation V393 à V405 : succès.

Le run V403 PR correspondant a également terminé avec succès : https://github.com/arnorafter/jeu-f1/actions/runs/53113607898

## Nürburgring — résultats vérifiés

Données issues du centreline TUMFTM épinglé :
- 1 029 points.
- Longueur du fichier : 5 144,105 m.
- Largeur gauche : 3,887 à 10,761 m.
- Largeur droite : 3,618 à 10,677 m.
- Statut source conservé : `not_audited`.

Les deux pics de courbure signée utilisés pour les sondes :
- Courbure positive : station 899,44 m, rayon local estimé 22,05 m.
- Courbure négative : station 404,94 m, rayon local estimé 13,83 m.

Deux essais de dépassement synthétiques, un sur chaque sens de virage :
- 0 chevauchement aux poses échantillonnées.
- Les deux voitures restent dans les limites aux poses échantillonnées.
- 3 intervalles balayés certifiés libres sur 4.
- 1 intervalle reste non résolu sur 4 dans chaque essai.

Ces sondes utilisent des mouvements synthétiques V377, pas des trajectoires télémétriques de course. Le Nürburgring reste donc non validé pour la production et refusé par défaut dans V394.

## Hockenheim — statut confirmé

- 24 exécutions : 6 profils de duel × 4 stations de départ.
- 5 tests d'intégration V403 réussis.
- Pour le scénario intérieur de référence, V404 certifie 4 intervalles sur 4 sans chevauchement sous l'hypothèse de centres interpolés linéairement et d'orientations interpolées par le plus court arc.
- Cela ne constitue pas une preuve sur des trajectoires de course arbitraires et ne lève pas le blocage de validation runtime/production.

## GP restant à traiter

| Circuit | Blocage vérifié | Décision |
|---|---|---|
| Abu Dhabi | Écart de longueur TUMFTM/GPS de -5,683 % dans l'audit V400 | Ne pas mettre à l'échelle ni accepter sans identifier la variante/layout |
| Zandvoort | Écart de longueur de -2,441 % | Même traitement : réconcilier la variante avant validation |
| Imola | Aucun centreline Imola dans le snapshot TUMFTM épinglé ; largeurs fiables absentes | Rechercher une source adaptée, ne pas inventer les limites |
| Nürburgring | Centreline et largeurs présentes, mais audit qualité non validé et 1 intervalle temporel non résolu par sonde | Raffiner le balayage et réconcilier longueur/layout |
| Hockenheim | Géométrie candidate cohérente et CI réussie, mais runtime/production non validés | Conserver en candidat, pas en production |

## Garde-fous conservés

- Aucun changement des règles d'incidents, pénalités ou Safety Car.
- Aucun changement de priorité sportive ou de responsabilité.
- Pas de décision de sécurité fondée sur les écarts de temps au tour.
- Pas de merge ni de déploiement.
- Pas de promotion d'un circuit au statut production-ready sans preuve.

## Prochaine priorité

1. Réconcilier les variantes/layouts d'Abu Dhabi et Zandvoort avec les données GPS déjà auditées.
2. Trouver une source géométrique traçable pour Imola, notamment ses largeurs gauche/droite.
3. Raffiner le seul intervalle non résolu de chaque sonde Nürburgring, puis élargir les essais à plusieurs courbes.
4. Raccorder uniquement les géométries qui passent les validations au moteur de course actif.
