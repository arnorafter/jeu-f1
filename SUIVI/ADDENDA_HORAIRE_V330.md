# Relevé de développement V330 — 31/12/2026

## Travail réalisé

1. Raccordement du pont V319 dans V103 (saison classée) et V261 (Grand Prix live).
2. Conservation du calcul chronométrique V318 comme delta de temps ; conversion explicite du gain d'affinité V316 avant passage au moteur V91, qui conserve les trois tiers égaux.
3. Raccordement systématique : l'ancien drapeau live V314 n'est plus nécessaire pour activer la calibration approuvée.
4. Ajout de tests de couverture pour V318, V319, V103 et V261.
5. Ajout du comparatif déterministe 18 pilotes × 10 GP (180 couples) dans V330.
6. Ajout à l'écran live d'une lecture du delta V318, du gain V316 et de l'impact net par tour.

## Résultat de la comparaison 10 GP

- Meilleur delta cumulé : Michael Schumacher, −1,310277 s.
- Delta cumulé le plus élevé : Fernando Alonso, +0,518616 s.
- Écart cumulé : 1,828893 s, soit 0,182889 s/GP.
- Il s'agit de deltas de référence par tour additionnés sur dix circuits, pas de temps de course ni de classement final simulé.

## Invariants

Aucune note pilote, aucun coefficient V318, aucune association V316, aucune règle sportive, aucun barème de points et aucune règle Q1/Q2 modifiés. V314 et les versions antérieures sont conservées.

## État de validation

La PR #192 est ouverte. Les workflows GitHub Actions doivent confirmer le dernier commit avant fusion. Ne pas annoncer la livraison validée tant que V86 et V295/V296 ne sont pas verts.
