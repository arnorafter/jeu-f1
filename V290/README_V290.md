# V290 — égalités de qualification départagées par l'heure de réalisation

## Règle sportive

Pour deux pilotes ayant exactement le même meilleur chrono en Q1 ou Q2,
le pilote qui a terminé ce tour en premier est classé devant. Le champ
`completed_at_s` est le temps écoulé depuis le début de la séance concernée,
en secondes. Il doit provenir de l'observation réelle du tour, et non de
l'heure à laquelle une saisie tardive est effectuée.

Le classement est trié par chrono croissant, puis par `completed_at_s`
croissant uniquement en cas d'égalité exacte. Si deux pilotes ex æquo ont
le même horodatage, le résultat est refusé comme ambigu ; aucun départage
arbitraire par nom ou identifiant n'est appliqué.

## Format de grille conservé

- Q1 : les 18 pilotes prennent part à la séance ; les neuf plus rapides passent en Q2.
- Q2 : seuls ces neuf pilotes sont classés pour les positions 1 à 9.
- Les neuf autres conservent leur ordre Q1 pour les positions 10 à 18.
- Les tentatives observées sont limitées à deux par pilote et par séance.
- Une grille complète exige les 18 temps Q1 et les neuf temps Q2 attendus.

## Interface et moteur

- Le panneau Nouvelle partie demande l'instant réel d'obtention du tour, en secondes depuis le début de Q1 ou Q2.
- Le serveur conserve l'API historique `POST /api/new-game/qualifying/attempts` en V286 ; V290 expose le classement sportif via `POST /api/new-game/qualifying/classification` et la grille complète via `POST /api/new-game/qualifying/grid`.
- V290 valide les secteurs/chronos par V286 et transmet l'ordre à V187.
- Les 18 emplacements de grille sont contrôlés, sans re-tri supplémentaire.

## Exclusions

Q1 et Q2 uniquement ; aucun Q3. EL1, EL2 et EL3 restent des essais libres séparés.
Aucun chrono, timestamp, tentative, élimination, pénalité ou coefficient n'est inventé.
