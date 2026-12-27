# V186 — maîtrise du freinage : correction du protocole temporel

Date : 24 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Pourquoi reprendre le calcul

L'audit spatial précédent a identifié un défaut bloquant : les échantillons sans freinage étaient supprimés avant le calcul des dérivées. Des points qui n'étaient pas consécutifs dans la télémétrie pouvaient donc être rapprochés artificiellement. Le calcul du jerk n'était pas fiable. L'interpolation GPS aux extrémités constituait une seconde source de couverture artificielle.

Le canal `brake` reste binaire/quasi binaire. La progressivité analogique de pédale est donc écartée. La performance maximale de freinage et la décélération ne deviennent pas un score de maîtrise : elles appartiennent au critère 1.

## Correctif ajouté

Nouveaux fichiers :
- `V186/braking_mastery_timestamped_probe_v186.py`
- `V186/test_braking_mastery_timestamped_probe_v186.py`

Le nouveau probe :
1. conserve l'ordre temporel et tous les échantillons d'origine ;
2. sépare les épisodes au relâchement du frein et à chaque trou temporel supérieur à 0,75 s ;
3. calcule les dérivées uniquement entre échantillons réellement consécutifs dans un épisode ;
4. n'interpole ni n'extrapole aucun point ;
5. conserve le jerk comme diagnostic exploratoire de stabilité, sans score pilote, classement ou conversion en secondes ;
6. rejette les timestamps dupliqués et les valeurs non valides.

Tests unitaires ajoutés :
- séparation au relâchement ;
- séparation lors d'un trou temporel ;
- jerk nul pour une décélération constante synthétique ;
- rejet des timestamps dupliqués.

**État des tests : ajoutés au dépôt, mais non exécutés dans cet environnement.** Les précédents workflows Actions ne sont pas une preuve d'exécution Python lorsqu'ils échouent avant le démarrage du runner. Ne pas annoncer ces tests comme réussis avant un run réellement exécuté.

## Prochaine vérification

Rejouer ce probe sur les flux bruts archivés, avec timestamps réels, puis mesurer :
- couverture des échantillons et trous temporels ;
- nombre d'événements complets par tour ;
- stabilité du jerk sous plusieurs résolutions de lissage ;
- cohérence sur les mêmes zones de piste ;
- séparation statistique avec la performance de freinage n°1.

Les données OpenF1 restent un échantillon de télémétrie externe : elles ne représentent pas directement les 18 pilotes du jeu. Aucun score du roster du jeu ne peut être déduit par simple correspondance de numéros.

## Décision à ce stade

**Critère 2 : NON VALIDÉ.** Le protocole est corrigé sur le défaut de compression temporelle, mais le replay réel et la robustesse restent à démontrer. Aucun coefficient V4, note pilote, règle sportive, paramètre pneus/trafic ou autre caractéristique gelée n'a été modifié.
