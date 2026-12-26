# V202 — alignement GPS commun des deux pilotes

## Objectif
V201 a montré que l'écart latéral entre les deux trajectoires au voisinage des événements est inférieur à l'erreur combinée des alignements indépendants. V202 teste l'hypothèse selon laquelle le recalage indépendant de chaque pilote introduit un décalage relatif artificiel.

## Méthode
- Pour chaque candidat disposant de deux tours GPS et d'une centerline V141, concaténer les coordonnées brutes des deux pilotes.
- Ajuster une seule transformation rigide ICP sur le nuage combiné.
- Appliquer strictement la même rotation et translation aux deux trajectoires ; cette transformation conserve leurs différences XY relatives.
- Projeter ensuite chaque trajectoire ordonnée séparément sur la centerline commune pour calculer la progression et l'offset latéral orienté selon son sens de déplacement.
- Comparer le timestamp commun le plus proche de l'événement et les échantillons enregistrés qui l'encadrent.
- Comparer les offsets obtenus avec le diagnostic indépendant V201.

## Garde-fous
- Aucun GPS interpolé, aucun seuil, aucune hypothèse de largeur de piste ou de voiture.
- Le résultat reste diagnostique ; `pass_confirmed=false` partout.
- Les circuits sans centerline V141 et les événements sans tour apparié restent présents et non calculables.
- Aucun règlement, coefficient, pondération ou calendrier sportif modifié.
- Un alignement commun est une hypothèse de méthode, pas une preuve que les coordonnées brutes sont correctement référencées entre les deux pilotes.

## Tests
`PYTHONPATH=. pytest -q V202/test_audit_joint_gps_alignment_v202.py`

## Exécution
`python -m V202.audit_joint_gps_alignment_v202 --v192 V192/full_lap_overtake_telemetry_v192.json --v201 V201_INPUT/gps_lateral_offsets_v201.json`
