# V288 — départage sportif des égalités en qualification et grille officielle

## Règle appliquée

Lorsque deux pilotes réalisent exactement le même meilleur temps de qualification,
celui qui a terminé ce tour en premier est classé devant. Le temps de réalisation
est fourni par `completed_at_s`, en secondes monotones écoulées depuis le début
de la séance concernée.

Le classement est ordonné d'abord par meilleur chrono, puis, uniquement en cas
d'égalité exacte, par `completed_at_s` croissant. Deux temps de réalisation
identiques dans un groupe ex æquo sont refusés comme ambigus : aucun ordre
sportif n'est inventé.

## Raccordements

- V286 reste responsable de la validation des tentatives observées, du chrono,
  des trois secteurs et du roster de 18 pilotes.
- V288 sélectionne le meilleur tour de chaque pilote, applique le départage
  chronologique et transmet l'ordre à V187.
- V187 construit les 18 emplacements de grille sans re-trier le classement.
- L'identifiant pilote est utilisé comme identifiant de voiture dans cette
  première passerelle ; les 18 identifiants sont validés exactement une fois.

## Garde-fous

- Q1 et Q2 uniquement. Aucun Q3.
- Les essais libres restent EL1, EL2 et EL3 et ne sont pas concernés.
- Les chronos et heures de réalisation doivent provenir des tentatives observées.
- Aucun chrono, timestamp, tentative, pénalité ou règle d'élimination n'est généré.
- Une grille officielle n'est pas produite si un des 18 pilotes n'a pas de chrono.
- Aucun coefficient, barème de points, règle de course ou calibration n'est modifié.

## Test

`python -m pytest -q V288/test_qualifying_grid_tiebreak_v288.py`
