# V320 — Registre complet des 18 Grands Prix

V320 ferme la consolidation du calendrier complet : 18 GP × 6 caractéristiques = **108 cellules**, toutes renseignées avec la matrice géométrique V174 et leur provenance.

## Résultat
- 18 GP uniques, 108/108 cellules géométriques candidates.
- Totaux géométriques contrôlés contre les totaux V174.
- Conservation de la longueur du circuit contrôlée à la tolérance d'arrondi.
- Provenance télémétrique V307 conservée par GP : 13 raw, 3 aggregate, 2 geometry_only.
- Aucune distance mesurée par caractéristique n'est inventée : les cellules de distance télémétrique mesurée restent explicitement nulles tant que le rejeu des intervalles bruts n'est pas validé.
- Aucun temps pilote ni coefficient calculé ou modifié.

## Limite importante
Cette livraison termine le **registre géométrique des 18 GP**, pas la validation physique des six expositions. V174 décrit des proxys géométriques candidats, non des mesures de freinage, d'accélération ou de vitesse en virage. Les divergences V178/V183 sur les circuits de recoupement ne sont donc pas effacées artificiellement.

## Test
`python -m unittest V320.test_full_calendar_exposure_ledger_v320 -v`
