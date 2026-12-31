# V376 — scénarios déterministes de dépassement

## Objectif
V376 met en situation le contrat V374 sur deux géométries réelles déjà présentes dans le calendrier : Imola (84 points) et Hockenheim (914 points). Il recherche un virage non rectiligne dans chaque ligne centrale source, détermine son sens local via V375, puis place explicitement l'attaquant à l'intérieur et le défenseur à l'extérieur.

## Ce que les tests vérifient
- Le sens de circulation des deux sources est validé par le registre V375.
- Un virage réel est trouvé dans chaque géométrie ; aucun virage n'est codé en dur.
- À engagement confirmé, l'attaquant intérieur déclenche l'obligation de laisser un espace.
- Cette obligation ne force pas le défenseur à céder la position ; les deux voitures peuvent rester côte à côte.
- Sans preuve d'engagement, aucune obligation d'espace n'est déclenchée.
- L'absence de largeurs source à Imola reste explicitement absente ; Hockenheim conserve ses largeurs source.

## Limites importantes
C'est un test de cohérence géométrie → côté intérieur/extérieur → décision sportive. Ce n'est pas encore une simulation physique de deux voitures : il n'existe ici ni trajectoire dynamique de l'adversaire, ni enveloppe de collision, ni mesure longitudinale d'engagement. Le booléen d'engagement est un paramètre de scénario de test, pas une télémétrie live. Les largeurs source ne sont pas assimilées à des limites FIA homologuées.

## Exécution
`PYTHONPATH=V376:V375:V374:V362:V360:V357 python -m unittest discover -s V376 -p 'test_*.py' -v`
