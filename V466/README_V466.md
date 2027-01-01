# V466 — raccordement protégé de la télémétrie latérale

V466 relie les snapshots latéraux explicitement disponibles dans V261 au résolveur géométrique V464/V155.

- Exactement 18 voitures connues sont exigées.
- Chaque voiture doit fournir un `lateral_offset_m` signé et fini.
- Un champ absent, une grille incomplète ou une identité inconnue bloque le transfert.
- Les snapshots valides sont transmis à V464 ; les résultats restent calculés par V155 puis validés par V462.
- Aucune position intérieure/extérieure n'est déduite des écarts au classement ou de la progression longitudinale.
- Aucun coefficient, barème ou calculateur de réussite n'est modifié.

**Limite native connue :** V373 ne fournit actuellement que les segments longitudinaux. Le raccordement V466 est prêt mais reste inactif en course live tant que le producteur ne fournit pas les offsets latéraux. Le statut est donc fail-closed, pas une validation complète des duels latéraux.

Validation : `python -m pytest -q V466/test_explicit_lateral_handoff_v466.py V464/test_live_duel_telemetry_ingress_v464.py`.
