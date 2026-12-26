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

## Résultat observé — run 51936739943
- CI terminée avec succès : 5 tests unitaires ; téléchargements des artefacts V192 et V201 vérifiés ; audit comparatif complet ; artefact V202 publié : [17907671648](https://github.com/arnorafter/jeu-f1/actions/runs/51936739943/artifacts/17907671648).
- 48 candidats conservés sur les 18 circuits : 31 alignements partagés calculés, 12 sans centerline V141, 5 sans correspondance de tour.
- Au point GPS commun le plus proche de l'événement, les 31 paires restent du même côté de la centerline.
- Différence latérale absolue médiane avec alignement partagé : 0,235 m (maximum 1,779 m), contre 0,490 m (maximum 1,996 m) avec l'alignement indépendant V201.
- RMSE de l'alignement partagé : médiane 3,842 m, maximum 9,118 m. Elle est inférieure à la RMSE combinée des alignements indépendants dans les 31 événements (médiane indépendante combinée : 5,478 m).
- Malgré cette amélioration géométrique, la différence latérale absolue reste inférieure à la RMSE partagée pour les 31 événements. La précision ne permet donc toujours pas de conclure sur une position côte à côte.
- Aucun dépassement confirmé ; `pass_confirmed=false` partout.

## Garde-fous et limites
- Aucun GPS interpolé, aucun seuil, aucune hypothèse de largeur de piste ou de voiture.
- Le résultat reste diagnostique ; `pass_confirmed=false` partout.
- Les circuits sans centerline V141 et les événements sans tour apparié restent présents et non calculables.
- Un alignement commun est une hypothèse de méthode, pas une preuve que les coordonnées brutes sont correctement référencées entre les deux pilotes.
- Aucun règlement, coefficient, pondération ou calendrier sportif modifié.

## Tests
`PYTHONPATH=. pytest -q V202/test_audit_joint_gps_alignment_v202.py`

## Exécution
`python -m V202.audit_joint_gps_alignment_v202 --v192 V192/full_lap_overtake_telemetry_v192.json --v201 V201_INPUT/gps_lateral_offsets_v201.json`
