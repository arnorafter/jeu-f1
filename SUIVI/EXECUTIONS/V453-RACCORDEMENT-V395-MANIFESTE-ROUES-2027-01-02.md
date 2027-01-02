# V453 — raccordement du manifeste de roues au pipeline V395

Date : 2 janvier 2027, 09:46 Europe/Paris

## Livraison additive
- V453 valide le roster exact de 18 voitures et les 18 enregistrements de dimensions via V451.
- Les cartes d'empattement et de voie validées sont transmises au pipeline de dépassement V395.
- V452 réaudite le flux suivi exact produit par V395 ; V453 refuse toute divergence entre les audits géométriques.
- V395, V452, les paramètres sportifs et les versions antérieures restent inchangés.
- Les entrées de dimensions synthétiques utilisées dans les tests restent exclusivement des fixtures QA.

## Validation GitHub Actions
- Workflow : [V453 Production Wheel Manifest to V395 Overtake Pipeline](https://github.com/arnorafter/jeu-f1/actions/runs/53274052167).
- Run : `53274052167`, conclusion `success`.
- Tests : **28/28 réussis** en 2,355 s : V453 5, V452 6, V451 6, V450 6, V395 5.
- Compilation : `python -m compileall -q V377 V385 V393 V394 V395 V404 V440 V442 V444 V446 V450 V451 V452 V453`, réussie.
- Commit de tête testé par le workflow PR : `2dc2b4c31808dc41f50bc34a3c63316454acd8da` (merge ref de PR #244, incluant la tête de branche `b8efc929cae1d8a7ed091e8cc1ff652cb3e171f2`).

## Portée et limites
Le raccordement technique V395 ↔ V450/V451/V452 est maintenant couvert par CI. Il ne clôt pas la latéralité de production : aucune preuve source traçable et complète des empattements/voies des 18 voitures n'est encore intégrée. Les tests utilisent des fixtures QA synthétiques et ne prouvent pas des dimensions réelles.

PR #244 reste ouverte en brouillon, sans fusion ni déploiement. La PR #242 reste distincte et non fusionnée. Avancement fonctionnel conservé à **87 %**, delta **0 point**. Aucun travail incidents/pénalités/Safety Car commencé.

Aucune dépense, facturation ou modification de moyen de paiement.
