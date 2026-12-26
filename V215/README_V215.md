# V215 — continuité d'état physique V91

## Objectif

V215 rend possible le découpage d'une simulation V91 en plusieurs segments sans réinitialiser l'état physique entre eux. Chaque voiture expose un snapshot qui conserve, par copie profonde, l'objet réel d'état des pneus V40 et l'état moteur V41, ainsi que le carburant, l'horloge de course, les temps de franchissement, les arrêts, le mode de conduite et les composés déjà utilisés.

Le moteur V91 accepte ce snapshot comme état initial et renvoie un nouveau snapshot final. Les segments utilisent une numérotation de tours globale (start_lap / end_lap) et conservent le nombre total de tours de la course (race_laps). Cela permet de simuler le tour de formation comme premier segment, puis de reprendre la course au tour suivant avec les mêmes états.

## Preuve de continuité

Le test de référence compare :
- une course V91 exécutée sans interruption ;
- le même événement exécuté en deux segments, avec capture et restauration des 18 snapshots entre les deux.

Les journaux physiques, décisions pilote, arrêts, classement final et états finaux doivent être identiques. Le test vérifie également l'isolation des objets mutables et interdit de restaurer le snapshot d'une voiture sur une autre.

## Limites

V215 prouve la continuité carburant/pneus/moteur dans le moteur V91 par tours. Il ne transforme pas les vitesses moyennes en trajectoire instantanée et ne prétend pas raccorder automatiquement V161/V212/V214 au moteur V91. La synchronisation de la cinématique du tour de formation avec cette continuité physique reste l'étape suivante.

Aucune règle sportive, aucun seuil de départ, aucune pénalité, aucun coefficient, aucune pondération, aucun réglage et aucune calibration gelée ne sont modifiés.
