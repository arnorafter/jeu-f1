# V211 — raccordement des pénalités de faux départ au classement

## Objectif
V210 détecte un faux départ et calcule la pénalité approuvée de 5 secondes dans son rapport de départ. V211 transmet cette pénalité au temps final de la course avant le classement officiel V95.

## Contrat
- Les évaluations V210 doivent couvrir exactement les 18 voitures classées.
- Une voiture marquée faux départ reçoit exactement +5,0 secondes.
- Une voiture non marquée faux départ doit avoir une pénalité nulle.
- Le classement final est recalculé après ajout des pénalités, puis envoyé à `classify_race_v95`.
- Le barème V95 10/6/4/3/2/1 et le partage des points en cas d'égalité restent inchangés.
- Les snapshots tour par tour, les décisions IA, le ledger physique et les arrêts restent inchangés ; le rapport de classification expose le temps final corrigé et l'audit des pénalités.
- Les objets d'entrée sont immuables.

## Limites
V211 raccorde le résultat de pénalité au classement V95 pour un résultat V93 déjà simulé. Il ne lance pas lui-même la séquence V210 ni la course V103 complète ; le futur orchestrateur de départ devra produire les observations de mouvement, exécuter la course, puis appeler ce pont avec les résultats cohérents.
La trajectoire physique du tour de formation n'est pas simulée ici. V86/V91 sont des moteurs tour par tour et les flux V161/V167 restent explicitement séparés de leur horloge physique ; les réutiliser comme s'ils étaient synchronisés serait trompeur.

## Tests
Workflow dédié : `V95 + V187 + V209 + V210 + V211`.
