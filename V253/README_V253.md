# V253 — raccord au moteur réellement utilisé par la saison

V253 prolonge V252 vers le moteur V91 utilisé par l'orchestration V103 et le
lanceur V119. Il prépare un plan de Grand Prix à partir des huit réglages choisis
pour chacun des 18 pilotes, résout les optima cachés via V244 et attache un malus
RACE par tour aux voitures V91.

La fonction de saison exige les 18 GP dans l'ordre officiel et un jeu de réglages
complet pour chaque pilote et chaque GP. Le verrou V91 bloque une course si une
voiture n'a pas reçu son malus approuvé. Les tours de formation ne sont pas
pénalisés. Les snapshots et les règles sportives restent inchangés.

Cette version ne modifie pas encore le contrat HTTP/UI de V119 : l'écran doit
encore fournir les huit réglages de chaque pilote pour chaque GP avant que le
lanceur puisse l'activer. L'intégration V253 est testée au niveau du vrai chemin
V103 → V102 → V101 → V91, mais le parcours complet depuis l'interface reste à faire.

Test de régression : `python -m pytest -q V253/test_live_season_setup_penalty_v253.py`.
