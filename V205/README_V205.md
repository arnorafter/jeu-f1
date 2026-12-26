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

## Analyse complémentaire des inversions en phase de départ

## Objectif
Examiner les cinq événements V204 où l'ordre relatif des deux pilotes change au premier snapshot de classement commun suivant. V205 croise le flux de position, l'horodatage de démarrage de séance, la télémétrie voiture, les messages Race Control et les arrêts aux stands.

## Méthode
- Sélection des cas uniquement depuis V204 : `position_order_changed_at_next_snapshot=true`.
- Recherche du message exact Race Control `SessionStatus / SESSION STARTED` dans le même événement V190.
- Conservation de l'écart exact entre le candidat et le démarrage de séance.
- Conservation des messages Race Control dans une fenêtre descriptive de ±60 s autour du candidat.
- Conservation des échantillons voiture immédiatement avant/à et après/à l'horodatage candidat ; les lignes source sont triées explicitement par horodatage avant sélection, sans supposer leur ordre d'arrivée.
- Conservation des arrêts aux stands les plus proches pour les deux pilotes, avec leurs écarts temporels signés.
- Conservation des correspondances de tours V192 et des brackets GPS V204.

## Résultat observé — collecte V190/V192/V204
- 5 inversions étudiées ; les 5 disposent d'un message SESSION STARTED.
- Écarts exacts candidat/début de séance : Bahreïn 6,919 s ; Japon 8,250 s ; Australie 10,439 s ; Espagne 10,483 s ; Abu Dhabi 8,194 s. Min 6,919 s ; médiane 8,250 s ; max 10,483 s.
- Japon : drapeau rouge 33,695 s après le candidat, puis séance abortée 34,168 s après le candidat. Les deux pilotes n'ont pas de tour V192 apparié ; pas de GPS exploitable.
- Bahreïn : double jaune secteur 2 à +9,740 s, puis secteur clear à +13,740 s ; les positions du pilote 4 passent de 1 à 7 et celles du pilote 11 de 6 à 4 en moins de 2 s. Les arrêts aux stands connus sont bien plus tardifs.
- Australie : les deux pilotes sont en freinage (brake=100) dans les échantillons voiture voisins ; l'ordre passe de 13/13 à 14/14, puis revient à 13/13 au snapshot suivant. Les arrêts aux stands connus sont plus tardifs.
- Espagne : les deux pilotes sont à pleine accélération dans les échantillons voisins ; le classement passe de 5/6 à 6/5 au snapshot disponible 2,643 s plus tard. Arrêts aux stands connus bien plus tardifs.
- Abu Dhabi : le rang s'inverse en 47 ms ; les deux flux voiture indiquent freinage au voisinage du candidat. Le GPS donne 0,632 m puis 0 m entre points enregistrés, valeurs qui ne sont pas interprétables comme distance entre carrosseries. Un zéro GPS brut ne prouve pas une superposition physique.
- Les pit stops recensés pour les cinq paires ne sont pas contemporains du candidat. Cela écarte un arrêt enregistré exactement à ce moment, mais pas toutes les autres causes de variation du classement.
- Les événements de départ, le flux de position très rapproché et parfois discontinu, et l'absence de GPS au Japon empêchent de conclure à cinq dépassements en course. Aucun cas n'est confirmé.

## Garde-fous
Aucun seuil de départ n'est créé. La fenêtre ±60 s est uniquement une fenêtre de restitution des messages Race Control, pas un seuil de classement. Aucun changement de règle sportive, coefficient, pondération ou calendrier. `pass_confirmed=false` partout.

## Tests
`PYTHONPATH=. pytest -q V205/test_start_phase_rank_reversals_v205.py`

## Exécution
`python -m V205.audit_start_phase_rank_reversals_v205 --v190 V190/overtake_telemetry_context_v190.json --v192 V192/full_lap_overtake_telemetry_v192.json --v204 V204/position_gps_rank_crosscheck_v204.json`

