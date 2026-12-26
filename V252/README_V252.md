# V252 — intégration du malus de réglage dans les chronos de course

V252 raccorde les optima approuvés V248/V249/V250 et la calibration moteur V251
au calcul de malus V244/V237, puis transmet un malus par pilote et par tour au
moteur physique V86.

- Les 8 réglages choisis sont validés pour chacun des 18 pilotes.
- Le calcul utilise les optima cachés du GP, de la saison, de la météo et de la séance RACE.
- Le coefficient sportif V237 reste inchangé : 0,00526316 seconde par point d'écart et par tour.
- Le malus est ajouté au chrono de chaque tour avant l'accumulation du temps total.
- Le moteur refuse de démarrer si le mode d'intégration exige un malus et qu'une voiture n'en possède pas.
- Aucun optimum ni détail d'écart par paramètre n'est renvoyé.
- Cette première liaison au moteur V86 est volontairement limitée au sec : V86 bloque toujours la pluie tant que la physique des pneus pluie/intermédiaires n'est pas intégrée.

Le moteur V86 reste rétrocompatible : les simulations historiques sans V252
conservent le comportement précédent. La calibration source et les snapshots
antérieurs ne sont pas modifiés.
