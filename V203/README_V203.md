# V203 — distance GPS brute entre les deux pilotes

## Objectif
Mesurer directement la distance euclidienne entre les coordonnées GPS brutes des deux pilotes, aux timestamps strictement communs, sans dépendre d'une centerline ni d'un recalage ICP.

## Méthode
- Pour chaque candidat avec deux tours GPS appariés, construire les tables par horodatage exact.
- Retenir le timestamp commun le plus proche de l'événement et conserver aussi le dernier échantillon commun avant/à l'événement et le premier après/à l'événement.
- Calculer la distance euclidienne XY avec l'échelle 0,1 m/unité déjà utilisée par V194.
- Conserver les distances sur le tour complet à titre descriptif.
- Pour les 31 événements comparables à V202, vérifier que la distance brute est cohérente avec la distance reconstruite depuis les composantes longitudinale et latérale V202.

## Limites
- La distance est celle entre deux points GPS, pas entre les carrosseries.
- Elle ne sépare pas à elle seule les composantes longitudinale et latérale.
- Aucun modèle de largeur/longueur des voitures, aucune largeur de piste et aucun seuil de proximité n'est supposé.
- Aucun point GPS n'est interpolé.
- `pass_confirmed=false` partout ; aucune règle sportive ou aucun coefficient modifié.

## Tests
`PYTHONPATH=. pytest -q V203/test_audit_raw_pairwise_gps_distance_v203.py`

## Exécution
`python -m V203.audit_raw_pairwise_gps_distance_v203 --v192 V192/full_lap_overtake_telemetry_v192.json --v202 V202_INPUT/gps_joint_alignment_v202.json`
