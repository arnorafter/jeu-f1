# V452 — raccordement du manifeste de roues à la géométrie des duels

Date : 2 janvier 2027, 08:40 Europe/Paris

## Priorité
V449/V450/V451 ont établi que le contrôle « une roue tolérée, deux roues interdites » ne pouvait fonctionner sans empattement et voie d'essieu explicites pour les 18 voitures. V451 est validée par GitHub Actions : run 53263915056, succès (6 tests V451 + 6 tests V450 et compilation).

## Livraison additive
V452 ajoute un pont entre le manifeste validé V450/V451 et l'audit géométrique V393 :
- valide d'abord que le roster annoncé correspond exactement aux 18 voitures de la simulation ;
- valide les 18 enregistrements via V451/V450 ;
- transmet les mappings empattement/voie à V393 ;
- ne crée aucune dimension de production et ne modifie aucune règle sportive ;
- conserve le comportement V393 : une roue hors piste tolérée, deux ou davantage non acceptables.

Fichiers ajoutés :
- `V452/wheel_manifest_duel_bridge_v452.py`
- `V452/test_wheel_manifest_duel_bridge_v452.py`
- `.github/workflows/v452-wheel-manifest-duel-bridge.yml`

Les six nouveaux tests utilisent uniquement des données synthétiques QA.

## CI et correction
- Premier run V452 : [53267383099](https://github.com/arnorafter/jeu-f1/actions/runs/53267383099), échec d'un test d'ordre de validation (22/23 tests réussis). Le pont validait les enregistrements avant de comparer le roster à la simulation.
- Correctif ciblé : commit `55b22e15608a79bb19f8c86c00cb3505c338a993`. La comparaison du roster est maintenant effectuée avant la validation des enregistrements, avec contrôle préalable du type des identifiants.
- Nouveau run déclenché sur le commit corrigé : [53267406994](https://github.com/arnorafter/jeu-f1/actions/runs/53267406994). État au moment du relevé : queued ; résultat non encore connu. Aucune réussite n'est revendiquée.

## Portée et limites
Le pont technique est écrit mais le verrou de production reste ouvert : aucune source traçable des dimensions des 18 voitures n'est encore intégrée. Les tests QA prouvent le passage des dimensions fournies jusqu'à V393, pas l'exactitude de dimensions réelles. Le pont n'est pas encore branché au parcours de production V395 et aucun dépassement réel n'est certifié par cette livraison.

Branche : `feature/v393-track-frame-duel-geometry`.
Tête après correctif : `55b22e15608a79bb19f8c86c00cb3505c338a993`.
PR #242 reste ouverte en brouillon ; aucune fusion.
Avancement global conservé à 87 %, delta 0 point tant que la CI corrigée et le raccordement de production ne sont pas validés.
Aucune dépense, facturation ou modification de paiement.
