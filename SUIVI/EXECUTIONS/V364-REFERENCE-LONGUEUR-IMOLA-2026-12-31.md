# Exécution V364 — contrôle longueur officielle Imola

Date : 31 décembre 2026

- Le contrôle V363 a été fusionné après réussite de ses workflows CI. La CI post-fusion V363 est en cours au relevé.
- Vérification complémentaire de la longueur Imola : polyligne projetée 4 907,09 m contre 4 909 m sur la carte FIA 2025 ; écart −1,91 m (−0,039 %).
- Le tracé reste insuffisamment dense : segment maximal 427,28 m. La cohérence de longueur globale ne valide pas les détails locaux.
- Correction documentaire du P95 : la convention nearest-rank donne 241,52 m ; la première note V363 affichait 213,71 m avec un index arrondi vers le bas. La méthode est désormais explicite dans V364.
- Code d'audit générique et six tests ajoutés. Aucune coordonnée, largeur, règle, coefficient ou paramètre de simulation n'a été changé.
- Avancement global maintenu à 87 %.

## Correction de test CI
La première exécution V364 a échoué sur un fixture de percentile : la ligne de test n'était pas fermée, donc l'audit ajoutait correctement le segment de fermeture de 100 m. Le fixture a été corrigé pour attendre 100 m. Run initial 52987343308 en échec sur un seul test ; relance run 52987444517 en attente au relevé. Aucun défaut de production du module n'a été démontré.
