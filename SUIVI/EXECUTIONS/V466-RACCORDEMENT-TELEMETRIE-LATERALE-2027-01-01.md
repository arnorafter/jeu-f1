# V466 — raccordement protégé des positions latérales au résolveur existant

Date : 1 janvier 2027  
Branche : `feature/v453-live-session-wheel-audit-contract`

## Livraison

- Nouveau module `V466/explicit_lateral_handoff_v466.py`.
- Nouveau test `V466/test_explicit_lateral_handoff_v466.py`.
- V261 transmet automatiquement un snapshot à V464/V155 lorsqu'une télémétrie latérale explicite est présente.
- Le passage exige exactement les 18 voitures connues, un offset latéral signé fini par voiture et un timestamp valide.
- Si l'offset latéral manque, le flux est refusé proprement : aucune position intérieure/extérieure n'est inventée, aucun résultat de dépassement n'est produit.
- Le calculateur de réussite V155/V462, ses coefficients et ses règles ne sont pas modifiés.

## Limite actuelle, affichée sans ambiguïté

Le producteur V373 utilisé par la course live fournit actuellement des segments longitudinaux, sans `lateral_offset_m`. Le nouveau pont est donc raccordé et prêt, mais il reste en attente de ces mesures latérales dans le flux live natif. Il ne faut pas annoncer que les duels latéraux sont résolus dans la course courante tant que cette donnée n'est pas effectivement fournie.

## Validation

- Workflow V466 : [run 53212957540](https://github.com/arnorafter/jeu-f1/actions/runs/53212957540) — en cours au moment de la rédaction.
- Régression V86 : [run 53212909392](https://github.com/arnorafter/jeu-f1/actions/runs/53212909392) — en cours au moment de la rédaction.
- V373 : [run 53212909377](https://github.com/arnorafter/jeu-f1/actions/runs/53212909377) — en cours au moment de la rédaction.
- V460 : [run 53212909345](https://github.com/arnorafter/jeu-f1/actions/runs/53212909345) — en cours au moment de la rédaction.
- Le premier run V466 [53212917441](https://github.com/arnorafter/jeu-f1/actions/runs/53212917441) a échoué à la collecte des tests, car le workflow n'avait pas les chemins PYTHONPATH historiques. Le workflow a été corrigé ; le run suivant est la validation à retenir si vert.

## Statut de progression

Cette livraison ferme le contrat de transmission conditionnelle, pas le blocage de la géométrie latérale. Avancement global conservé à 87 % jusqu'à validation CI et alimentation réelle du champ latéral. Aucun merge dans main, aucun déploiement, aucune modification sportive.


## Complément CI — validation ciblée réussie

- V466 run [53212957540](https://github.com/arnorafter/jeu-f1/actions/runs/53212957540) : **success**, 9 tests passés en 0,15 s (4 nouveaux tests V466 + 5 tests V464).
- Le run précédent [53212917441](https://github.com/arnorafter/jeu-f1/actions/runs/53212917441) reste archivé comme échec de collecte lié au PYTHONPATH incomplet ; le workflow corrigé est vert.
- V460 run [53212992544](https://github.com/arnorafter/jeu-f1/actions/runs/53212992544) : success sur la mise à jour documentaire V261.
- V373 run [53212992399](https://github.com/arnorafter/jeu-f1/actions/runs/53212992399) et V86 run [53212992410](https://github.com/arnorafter/jeu-f1/actions/runs/53212992410) : encore en cours au moment de ce complément.
- Le succès ciblé valide le contrat de transfert et le fail-closed. Il ne valide pas la production native des offsets latéraux par V373 ; le blocage de la géométrie latérale live reste donc ouvert.
