# V229 — intégration contrôlée des preuves physiques

V229 rend possible le remplissage réel du registre V228 sans jamais convertir les notes de jeu en grandeurs physiques.

## Fonctionnement
Chaque valeur doit être accompagnée de :
- l'identifiant exact d'une voiture officielle ;
- le champ et son unité exacte ;
- une valeur numérique finie dans une plage de contrôle ;
- une catégorie de source technique reconnue ;
- une référence documentaire et une date ;
- le statut explicite `approved`.

Les doublons, valeurs booléennes/NaN, unités erronées, sources non approuvées, identifiants inconnus et tentatives d'écrasement sont rejetés. Les tests synthétiques ne sont pas une source admissible. L'ingestion travaille sur une copie du registre et conserve la provenance champ par champ.

## États indépendants
La disponibilité des quatre entrées de mouvement et celle des neuf entrées de forces sont suivies séparément. « Prêt pour revue » ne signifie pas que les données sont automatiquement activées dans une course : la revue et le raccordement V161/V168 restent nécessaires.

## Limite documentaire constatée
Les publications publiques 2026 consultées décrivent des voitures d'une autre génération et d'autres spécifications que les écuries/pilotes du jeu. Elles ne sont donc pas injectées dans les voitures du jeu. Aucune valeur physique n'est ajoutée sans preuve applicable à la voiture concernée.

## Test
`python -m unittest V229.test_f1_validated_physical_evidence_v229 -v`

Aucune règle sportive, note, pondération, coefficient ou version antérieure n'est modifiée.
