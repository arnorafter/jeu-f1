# V253 — raccord au moteur réellement utilisé par la saison

V253 prolonge V252 vers le moteur V91 utilisé par l'orchestration V103 et le
lanceur V119. Il prépare un plan de Grand Prix à partir des huit réglages choisis
pour chacun des 18 pilotes, résout les optima cachés via V244 et attache un malus
RACE par tour aux voitures V91.

La fonction de saison exige les 18 GP dans l'ordre officiel et un jeu de réglages
complet pour chaque pilote et chaque GP. Le verrou V91 bloque une course si une
voiture n'a pas reçu son malus approuvé. Les tours de formation ne sont pas
pénalisés. Les snapshots et les règles sportives restent inchangés.

## Raccord avec l'interface et le lanceur

Le parcours est désormais raccordé par V257 : V113 collecte explicitement les
huit valeurs 0–100 des trois pilotes de l'équipe du joueur pour chacun des
18 GP (54 fiches). V257 complète les 15 pilotes adverses avec les décisions
V254, sans accès aux optima cachés, puis appelle V253 pour préparer les 18 plans.
V119 utilise ce parcours dès que `player_setups_by_gp` est présent dans le
payload. Chaque fiche humaine doit également transmettre sa plage ingénieur
finalisée, identifiée par son GP et son pilote. V257 vérifie côté serveur les
54 fiches, les 432 valeurs choisies et l'appartenance de chaque valeur à sa
borne finale ; les fiches absentes, non finalisées, mal identifiées ou hors
plage sont rejetées. Aucune valeur n'est inventée.

La réponse de validation V119 peut confirmer que les 18 pilotes ont reçu leur
malus. Une réponse de planification d'essais libres, à elle seule, ne signifie
pas que le malus a été appliqué à une course.

## Limites

- Le joueur doit renseigner explicitement les 54 fiches ; aucun réglage n'est
  prérempli.
- Les indications V236 des essais libres ne sont pas automatiquement converties
  en valeurs saisies dans ces fiches.
- Le raccord V253/V257 documenté ici reste limité à la saison sèche ; les
  composés intermédiaires/pluie ne sont pas activés par cette version.
- La porte readiness globale demeure fermée tant que les autres dépendances de
  production, notamment la politique incidents/Safety Car, ne sont pas approuvées.

Test de régression : `python -m pytest -q V253/test_live_season_setup_penalty_v253.py`
et `python -m pytest -q V257/test_opponent_ai_season_binding_v257.py`.
