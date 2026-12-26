# V205 — expertise des inversions de rang V204

## Objectif
Isoler les événements V204 où le classement passe de l'attaquant devant au défenseur devant, puis documenter la chronologie et la disponibilité des brackets GPS déjà calculés par V204.

## Méthode
- Ne retenir que les changements d'ordre vers `DEFENDER_AHEAD`.
- Calculer le délai entre le timestamp candidat et le premier snapshot commun suivant.
- Réutiliser les deux échantillons exacts avant/après des brackets V204, sans recalcul, interpolation ni seuil.
- Distinguer les cas avec deux brackets GPS, un seul ou aucun.
- Conserver séparément le changement de rang et les distances point-à-point.

## Garde-fous
- Aucun seuil spatial ou temporel.
- Aucune dimension de voiture, largeur de piste ou hypothèse de chevauchement.
- Aucun changement de règle sportive, coefficient, pondération ou calendrier.
- `pass_confirmed=false` partout, y compris si une distance mesurée vaut zéro.
- Le cas Japon sans GPS apparié reste explicitement sans preuve GPS.

## Tests
`PYTHONPATH=. pytest -q V205/test_rank_reversal_forensics_v205.py`

## Exécution
`python -m V205.audit_rank_reversal_forensics_v205 --v204 V204/position_gps_rank_crosscheck_v204.json`
