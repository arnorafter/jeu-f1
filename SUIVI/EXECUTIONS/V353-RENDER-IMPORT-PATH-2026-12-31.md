# V353 — correctif de démarrage Render après fusion #194

Date : 31 décembre 2026

## Incident observé
Après la fusion de PR #194, le build Render a réussi, mais le premier processus applicatif a échoué pendant l'import de V293 → V117 → V91 :
`ModuleNotFoundError: No module named 'f1_integrated_race_engine_v91'`.

Le module se trouve dans `V91/`, et le snapshot de physique dans `V215/`. V111 ajoutait seulement la racine du dépôt et `runtime/` à `sys.path`. Les imports top-level de ces deux répertoires versionnés n'étaient donc pas résolus dans le contexte Render.

## Correctif proposé
PR #195 ajoute explicitement `ROOT / "V91"` et `ROOT / "V215"` à `sys.path` avant les imports applicatifs. Le changement est limité à V111 et ne modifie aucun calcul de course ni aucune règle sportive.

## Validation
- Le build Render du commit fusionné a réussi.
- Le premier processus a échoué sur l'import V91 ; un second processus a ensuite démarré et a répondu aux requêtes de health check, mais l'événement Render final reste `update_failed`. Le service ne doit donc pas être déclaré pleinement déployé.
- PR #195 : https://github.com/arnorafter/jeu-f1/pull/195
- Régression V86 déclenchée sur la PR ; résultat à confirmer avant fusion.
