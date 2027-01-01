# V413 — garde d'acceptation continue des duels — 1 janvier 2027

## Changement ciblé
Ajout de `V413/continuous_duel_acceptance_v413.py`. Ce module combine le résultat échantillonné V393/V395 et le balayage conservatif V404. Un candidat n'est accepté que si les poses échantillonnées sont sans chevauchement **et** si tous les intervalles sont certifiés libres. Un intervalle unresolved bloque donc l'acceptation ; un chevauchement au point milieu est signalé distinctement.

## Tests d'intégration
- Nürburgring, station 899,44 m : le scénario passe l'audit échantillonné mais le balayage détecte un chevauchement au point milieu ; V413 doit le rejeter.
- Nürburgring, station 404,94 m : les quatre intervalles sont certifiés libres ; V413 doit autoriser le candidat sous le modèle interpolé V404.
- Les deux probes restent synthétiques et ne constituent pas des trajectoires de course.

## Limites conservées
La preuve V404 reste conditionnée à des centres interpolés linéairement et des caps interpolés par arc angulaire court. Ce n'est pas une preuve sur la dynamique réelle arbitraire. Aucune largeur, géométrie, dimension, règle sportive ou responsabilité n'est inventée/modifiée. Aucun incident, pénalité ou Safety Car.

## CI
Résultat à confirmer par GitHub Actions après publication du commit.

Aucun merge, déploiement, paiement ou activation de facturation.


### Confirmation CI V413 — 1 janvier 2027

- GitHub Actions push run [53116014552](https://github.com/arnorafter/jeu-f1/actions/runs/53116014552) : `success`.
- Job `continuous-duel-gate` : tests d'intégration V413 réussis et compilation `V393 V394 V395 V401 V404 V413` réussie.
- Cette confirmation porte sur le commit code/workflow `32963aa3e577cf1172184624e8b4971954ff72bf`. Les deux commits de suivi append-only suivants ne modifient pas le code testé.
