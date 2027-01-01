# V446 — duels continus sur trois circuits

Le point d'entrée `three_circuit_continuous_duels_v446.py` charge les centrelines
V406/V415 pour Abu Dhabi, Zandvoort et Imola, puis réutilise les corridors
provisoires V442/V440 uniquement pour Abu Dhabi et Imola. Zandvoort conserve
des largeurs inconnues.

Chaque duel est audité par V393 et accepté uniquement après certification
continue V413/V404. Les trajectoires sont des probes de QA synthétiques.
