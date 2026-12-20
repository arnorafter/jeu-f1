# V114 — roster officiel et prévalidation de nouvelle partie

V114 ajoute un service de prévalidation qui lit le roster V53 directement depuis le ZIP historique versionné dans le dépôt. Le service vérifie l'intégrité de l'archive, l'unicité des 18 pilotes, la présence des six écuries validées, exactement trois pilotes par écurie et la présence des 12 notes officielles par pilote (réglages, dépassement, défense, qualification, risque, gestion pneus, virages rapides/lents, tactique, pression, sec, pluie).

## API
- `GET /api/new-game/roster` : renvoie les 18 identités officielles et les six équipes.
- `POST /api/new-game/validate` : vérifie le nom de saison, l'écurie sélectionnée et le calendrier complet des 18 GP ; renvoie le roster et la liste explicite des entrées techniques encore manquantes.

L'écran V113 affiche désormais les trois pilotes officiels de l'écurie sélectionnée avec leurs 12 notes et ne sauvegarde le brouillon qu'après validation serveur. Cette validation instancie également les 18 objets `DriverProfileV51` et les 18 objets `CircuitProfile` simplifiés via V116.

## Limite volontaire
`ready_for_simulation` reste faux. Les profils géométriques simplifiés des 18 circuits sont maintenant disponibles via V115. Ils ne constituent pas une calibration physique complète et ne fixent pas les distances de course. Les nombres de tours, chronos de base, carburants initiaux et plans de course restent à raccorder sans hypothèse arbitraire. V114 n'invente aucune de ces données et ne déclenche pas V103/V110 prématurément.

Aucune règle sportive, aucun coefficient et aucune donnée historique ne sont modifiés.

Tests : `python -m pytest -q V114/test_f1_new_game_setup_v114.py V111/test_f1_web_service_v111.py`.