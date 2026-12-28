# V274 — réutilisation des valeurs par défaut déjà présentes dans V91

V274 supprime deux saisies redondantes du parcours API de création de saison :
- `crew_skill` : valeur par défaut V91 déjà existante, 70 ;
- `pace_variation_s` : valeur par défaut V91 déjà existante, 0,0 s.

L'adaptateur est appliqué à la frontière HTTP avant la validation V117 et avant
la création d'une session live V261. Il ne remplace jamais une valeur fournie :
les valeurs explicites, même invalides, sont conservées afin que V117 les valide
ou les rejette. Le payload reçu par l'adaptateur n'est jamais muté.

V264 classe désormais ces deux champs comme `auto_assignable`, en citant
explicitement leurs valeurs déjà présentes dans V91. Cela retire 36 occurrences
de blocage (18 pilotes × 2 champs) sans créer de nouveau paramètre.

Aucune note pilote, règle sportive, valeur physique, coefficient ou version
historique n'est modifié. Les autres entrées V117 restent obligatoires et
inchangées.

Tests ciblés : `python -m unittest V274.test_v117_existing_driver_defaults_v274 -v`.
