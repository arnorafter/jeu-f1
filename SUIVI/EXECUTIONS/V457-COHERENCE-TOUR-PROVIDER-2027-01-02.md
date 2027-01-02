# V457 — rejet des échantillons de trajectoire hors tour

Date : 2 janvier 2027, 16:34 Europe/Paris

## Contrôles de départ
- Dépôt : `arnorafter/jeu-f1`.
- Branche de référence : `main`, HEAD observé : `123e3fcf6a6c266747da5ced9c3583d0ebda3df5`.
- Branche de travail : `feature/v393-track-frame-duel-geometry`.
- PR #242 : ouverte, non fusionnée ; HEAD avant cette modification : `9fd724c7a3b763e5b8687cdac6bdd2e342b6d5a6`.
- Les workflows V261, V455, V413, V403 et V393 associés à ce HEAD étaient terminés avec succès.
- La continuité, le suivi et la décision définitive d'affinité pilote/circuit ont été consultés. Aucun barème sportif ni paramètre validé n'est modifié.

## Modification ciblée
Le pont fournisseur V261 rejetait auparavant une valeur `lap` fournie par le provider en la convertissant implicitement avec `int(...)`. Un échantillon pouvait donc être accepté et étiqueté avec un autre tour que celui de la frontière live qui avait déclenché l'appel.

Le provider doit maintenant fournir un entier strictement égal au tour live courant. Les booléens, chaînes, nombres non entiers et numéros de tour différents sont refusés avant la publication. Le défaut reste isolé du moteur sportif : les erreurs de télémétrie ne modifient pas le classement ni les chronos de course.

## Tests ajoutés
- Régression ciblée : un provider qui renvoie un échantillon étiqueté tour 1 lors de l'appel du tour 2 est refusé.
- Le test vérifie qu'aucune trajectoire n'est publiée et que la source n'est pas déclarée active.

## Commits
- `4ef53b5` — garde de cohérence du tour dans le pont V261.
- `b72c19b` — test de régression du provider hors tour.

## CI
- Workflow V261 Live Duel Trajectory Bridge déclenché par la modification.
- Le résultat post-modification doit être contrôlé avant de déclarer V457 validé.

## Portée
Cette livraison fiabilise l'étiquetage temporel du pont ; elle ne crée pas de fournisseur de mouvement et ne prétend pas raccorder automatiquement V161/V377 au moteur V101. Les trajectoires restent absentes lorsqu'aucun provider explicite ne fournit les données physiques synchronisées. Aucune trajectoire n'est reconstruite depuis les écarts chronométriques ou le classement.

Aucun merge, rebase, déploiement, paiement ou activation de facturation.
