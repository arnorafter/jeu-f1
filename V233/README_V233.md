# V233 — verrouillage du calendrier complet de la saison

## Pourquoi
Le moteur V97 sait exécuter plusieurs Grands Prix, mais il accepte une liste fournie par l'appelant. Sans contrôle supplémentaire, une saison pourrait être lancée avec un circuit oublié, un doublon ou un ordre différent du calendrier officiel du jeu.

## Livré
- Contrôle strict des 18 Grands Prix validés, dans l'ordre officiel V114.
- Refus explicite d'une saison incomplète, avec circuit manquant, doublon ou circuit inconnu.
- Délégation inchangée de la simulation et du classement au moteur V97.

## Ce que cela ne change pas
Aucune règle sportive, aucun barème, aucune caractéristique de pilote ou de voiture, aucun coefficient et aucune physique ne sont modifiés. Les 18 circuits sont conservés.

## Validation
Cinq tests couvrent le calendrier complet, un circuit manquant, un doublon, un ordre incorrect et la délégation au moteur V97.
