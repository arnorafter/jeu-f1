# V312 — diagnostic numérique V178 / V183

## Résultat exact

V312 compare les valeurs publiées sur les trois GP communs (Canada, Japon, Autriche), pour chacune des six caractéristiques. Il conserve la précision des sources et calcule les écarts V183 broad – V178. Les deux valeurs V178 nulles (sortie de virage au Canada et au Japon) restent nulles ; aucun pourcentage n'est calculé sur une base nulle.

## Découverte déterminante

Dans l'archive V183, les valeurs **freinage fort, freinage moyen, virage rapide et virage lent sont exactement identiques entre les scénarios strict et broad**, pour chacun des trois GP (12 cellules). Seules les deux caractéristiques d'accélération changent entre ces deux scénarios (6 cellules).

Pourtant, V178 et V183 broad divergent aussi sur les quatre caractéristiques non liées à l'accélération : par exemple le freinage fort au Japon est 763,015 m dans V178 contre 891,3 m dans V183 (+16,8 %), tandis que le virage lent au Canada est 2 268,699 m contre 1 897,4 m (-16,4 %). Les seuils de sortie de virage et de relance ne peuvent donc pas expliquer à eux seuls le désaccord global.

## Conséquence technique

Les contrats écrits V178 et V183 broad sont alignés sur les fenêtres de lissage, le seuil de freinage, les catégories de portions, les seuils d'accélérateur et la priorité d'allocation. Mais la comparaison des résultats montre que le traitement effectif n'est pas identique. Le dépôt contient le JSON et le validateur de V178, **pas le générateur exécutable qui a produit les 42 tours**. V183 possède son générateur. Sans l'implémentation V178 d'origine ou un artefact brut complet et reproductible, prétendre avoir déjà isolé le bug serait infondé.

## Prochaine correction nécessaire

Récupérer l'implémentation V178 ou reconstruire un replay de référence explicite à partir des 42 tours et de la géométrie, puis instrumenter les différences à chaque étape : échantillons conservés, fenêtres de lissage, timestamps GPS interpolés, progression centreline, découpe des intervalles, priorité d'affectation et cumul par catégorie. Les 18 cellules doivent être rapprochées avant de choisir la version canonique.

Aucun volume n'est promu. Aucun score pilote, coefficient V4 ou règle de jeu n'est modifié.
