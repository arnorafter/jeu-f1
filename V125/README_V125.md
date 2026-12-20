# V125 — raccordement des fenêtres Safety Car historiques au moteur

V125 relie une fenêtre V124 explicitement sélectionnée à l'adaptateur de calendrier V99 et au plan de contrôle V98. Le plan est ensuite exécutable par le moteur V102 et peut être transmis au parcours de classification/saison V103.

## Contrat
- L'appelant sélectionne l'incident historique ; V125 ne choisit pas entre plusieurs Safety Cars.
- L'appelant fournit explicitement la décision déjà prévue par le jeu concernant la libération des retardataires.
- Les tours de neutralisation restent exactement ceux de l'intervalle inclusif V124.
- Le plan V98 existant impose DEPLOY, QUEUE, CALL-IN et RESTART. Les fenêtres trop courtes ou terminant sur le dernier tour sont rejetées : aucun tour de transition n'est inventé.
- Le config d'origine n'est pas muté ; une copie avec le calendrier Safety Car exact est retournée.
- Aucun VSC, aucune probabilité, aucun coefficient et aucune règle sportive nouvelle.

## Test reproductible

```bash
PYTHONPATH=V91:V98:V99:V101:V102:V124 python -m unittest discover -s V125 -p "test_*.py" -v
```
