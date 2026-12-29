# V328 — diagnostic GPS OpenF1 contre centreline TUMFTM V141

V328 compare les 72 tours GPS V325 aux tracés détaillés disponibles dans V141. La méthode réutilise le diagnostic ICP rigide multi-départs V193 : rotation + translation, sans mise à l'échelle ajustée ni interpolation.

**Important :** les résultats sont exclusivement diagnostiques. Les centreline V141 ne remplacent pas le classeur géométrique V182, et aucune distance des six caractéristiques n'est promue. Les seuils de V182 ne sont pas appliqués à une source géométrique différente.

Le workflow télécharge l'artefact brut V325, lance l'alignement, publie le JSON en artefact GitHub Actions et conserve les données brutes hors du dépôt.
