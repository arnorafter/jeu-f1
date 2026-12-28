# V293 — météo interne générée

La simulation ne dépend plus d'un flux météo externe. V293 produit des températures d'air et de piste pour chacun des 18 GP officiels à partir du nom de saison et du GP. Les résultats sont reproductibles, tracés comme données générées et non observées.

- Les enveloppes par circuit sont des plages de conception du jeu, pas des relevés météorologiques réels.
- Les températures explicitement fournies dans un payload restent prioritaires.
- Une paire partielle est refusée.
- Une même saison et un même GP produisent toujours les mêmes températures.
- Une autre saison peut produire une autre paire.
- Le module ne prétend pas simuler la pluie ou intégrer une physique intermédiaire/pluie ; ce chantier reste distinct.
- Aucun règlement, coefficient physique ou barème sportif validé n'est modifié.

Test : `python -m pytest -q V293/test_f1_generated_weather_v293.py`
