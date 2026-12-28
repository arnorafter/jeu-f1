# V295 — Audit de couverture pit lane des 18 GP

V295 produit un état de couverture vérifiable des 18 manches officielles en appelant exclusivement le fournisseur V294. Pour chaque GP, le rapport indique si une valeur de transit dispose d'une provenance, les sessions/années et le nombre d'échantillons disponibles, ou l'erreur qui laisse le champ non résolu.

- Aucun temps de remplacement n'est généré.
- Aucun champ V264 n'est modifié et le manifeste n'est pas déclaré prêt.
- La mesure conserve la sémantique V91/V294 : transit dans la voie des stands hors immobilisation pour changement de pneus ; ce n'est pas la perte nette par rapport à un tour sur piste.
- Les erreurs d'une manche ne masquent pas les résultats des autres.
- Hockenheim 2019 et Nürburgring 2020 ne sont pas assimilés à des observations OpenF1 2023+.

Lancer : `python -m pytest -q V295/test_pit_lane_coverage_audit_v295.py`.

Pour auditer les données en direct : appeler `audit_official_pit_lane_coverage_v295()` dans un environnement autorisé à joindre OpenF1. Le rapport est un diagnostic, pas un fournisseur de fallback.
