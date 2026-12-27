# V291 — transfert de la grille de qualification au moteur de course

V291 transforme le résultat V290 en grille V187 et appelle l'orchestrateur
avancé V216. L'ordre des 18 pilotes est transmis sans tri supplémentaire dans
les 18 emplacements de grille, `expected_car_ids` et
`RaceConfigV91.starting_order`.

Les positions 1–9 proviennent de Q2 ; les positions 10–18 proviennent de Q1.
Le module vérifie l'effectif, les positions contiguës, l'absence de doublons et
la correspondance exacte des identifiants.

## Périmètre et statut

V291/V216 est un chemin d'orchestration physique avancée et un test d'intégration
du transfert de grille. Il n'est pas le lanceur de saison du jeu et ses entrées
de mouvement V161 ne sont pas un préalable à l'utilisation du moteur de course
de gestion.

Le parcours de course jouable existant est distinct : V261 exécute la course
interactive sur V101 ; V276 lance une saison complète de 18 GP à partir des
plans explicites V117, du carburant V275 et du moteur de saison V110. Ces
parcours utilisent les caractéristiques et potentiels statiques déjà approuvés
(V114/V120). Ils ne consomment pas le registre d'intake V224, les preuves
physiques V229 ni le rapport documentaire V292.

## Gouvernance

- Aucune grandeur physique réelle n'est requise pour débloquer V261/V276.
- Aucun chiffre physique fictif n'est injecté dans V161 ou V216.
- Les contrôles V224/V229/V292 restent des outils documentaires facultatifs,
  sans pouvoir bloquer le parcours de gestion.
- Les règles, notes, pondérations et coefficients validés restent inchangés.
- Q1 et Q2 seulement ; aucune Q3.
- Les 18 GP, y compris Hockenheim et Nürburgring, restent dans le calendrier.

La validation V291 utilise des fixtures isolées pour prouver le transfert de
grille. La saison complète V276 est testée séparément avec 18 GP et 18 pilotes
par classement ; cette validation ne prétend pas simuler les chronos Q1/Q2
observés d'une vraie partie.
