# V186 — contrôle exact des masques géométriques et du filtre d'accélération (diagnostic 11)

Date : 22/12/2026
Périmètre : Canada, Japon, Autriche ; géométrie v1.3 ; fenêtres V178.

## Recalcul géométrique indépendant

Les fenêtres sont reconstruites sur l'abscisse curviligne fermée du circuit. Pour chaque position, l'ancre est la fin de la portion lente ou moyenne la plus récemment rencontrée dans le sens du parcours. Les fenêtres sont limitées strictement à 250 m et 120 m ; le chevauchement est conservé séparément. Calcul par échantillonnage uniforme de 0,25 m, donc incertitude de discrétisation inférieure à 0,25 m par frontière.

| Circuit | Longueur | Fenêtre sortie | Fenêtre relance | Intersection |
|---|---:|---:|---:|---:|
| Canada | 4 357,5 m | 1 870,0 m | 1 987,8 m | 1 539,8 m |
| Japon | 5 802,9 m | 2 254,5 m | 2 983,8 m | 1 640,8 m |
| Autriche | 4 315,4 m | 1 734,5 m | 1 843,5 m | 1 325,0 m |

Ces longueurs sont des fenêtres géométriques candidates par tour, pas des volumes télémétriques.

## Comparaison à la sonde télémétrique 10

La sonde 10 a classé comme éligibles, sur six tours :
- Canada : 10 192,5 m sortie avec ancre fin, 9 598,7 m avec ancre début.
- Japon : 10 061,9 m sortie avec ancre fin, 8 765,9 m avec ancre début.
- Autriche : 8 882,7 m sortie avec ancre fin, 8 859,5 m avec ancre début.

Rapportées à six tours, ces valeurs restent proches de la fenêtre géométrique candidate totale et sont incompatibles avec les références V178 de sortie à zéro au Canada et au Japon. Le simple choix début/fin d'ancre ne résout donc pas l'écart.

## Diagnostic

1. La reconstruction géométrique des fenêtres est bornée et mesurable ; le chevauchement n'explique pas à lui seul les zéros V178.
2. La condition « accélération positive » de la sonde conserve une fraction anormalement élevée des fenêtres candidates. Le calcul du gradient de vitesse suivi d'une moyenne glissante temporelle n'est pas démontré équivalent au lissage V178.
3. Le V178 survivant spécifie « accélération positive » et « interval mean throttle », mais ne documente pas assez précisément la méthode numérique d'accélération pour reproduire les résultats à partir de la seule prose.
4. Les deux catégories peuvent se chevaucher ; aucun arbitrage sortie/relance n'est suffisamment documenté pour être imposé.

## Décision

Ne pas modifier les seuils 250 m, 120 m, 60 % ou 95 %, ne pas forcer une priorité sortie/relance, et ne pas promouvoir les volumes de la sonde 10. Prochaine recherche : comparer les dérivées avant/après lissage, le centrage des fenêtres et l'agrégation des valeurs aux intervalles physiques ; inspecter les échantillons des cas limites sur Canada/Japon. Si aucune définition historique ne peut être récupérée, l'incertitude doit rester explicite plutôt que d'ajuster une formule pour reproduire les zéros.

Aucun coefficient V4, note pilote, règle sportive ou caractéristique Qualifications n'est touché.
