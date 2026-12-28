# V291 — mesure du transit pit lane OpenF1

V91 additionne `RaceConfigV91.pit_lane_loss_s` et le temps de changement de pneus calculé par le moteur. V291 évite donc de double-compter l'immobilisation :

`composante pit lane = lane_duration - stop_duration`

- Le module exige une clé OpenF1 numérique fournie explicitement et vérifie que la session est une session Race.
- Il calcule la médiane des passages pour lesquels les deux durées existent et sont cohérentes.
- Il refuse les sessions où `stop_duration` manque (notamment les données antérieures à la disponibilité de ce champ) ou si le transit est nul/négatif.
- Le résultat est une composante de transit à ajouter au changement de pneus V91. Ce n'est **pas** une mesure de la perte nette par rapport à un tour effectué sur la piste.
- Les valeurs explicitement fournies gardent la priorité ; aucune valeur n'est inventée.
- Les GP sans session sélectionnée et les circuits allemands sans session OpenF1 accessible restent bloquants.

Test ciblé : `python -m pytest -q V291/test_openf1_pit_lane_source_v291.py`
