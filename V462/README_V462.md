# V462 — raccord des résultats géométriques aux signaux de course

V462 convertit exclusivement les résultats explicites de V155 en signaux V258 :
- `PASS_COMPLETED` → `OVERTAKE_CONFIRMED`
- `DEFENDED` → `DEFENCE_CONFIRMED`

Le module vérifie la cohérence du résultat avec l'ordre de franchissement à la
sortie de la fenêtre. Il refuse les issues inventées et les doublons.

**Limite importante :** V462 est un adaptateur testé, pas encore le raccord
automatique du flux télémétrique du moteur V101/V261. V159 documente déjà une
chaîne d'intégration synthétique V158 → V157 → V92 → V155 ; le branchement des
données intra-tour réelles dans cette chaîne reste nécessaire.
