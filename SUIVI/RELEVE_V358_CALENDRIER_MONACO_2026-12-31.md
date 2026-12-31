# Relevé V358 — calendrier actuel et variantes Monaco différées

Date : 31 décembre 2026

## Clarification de périmètre confirmée
- Le calendrier officiel courant reste fixé à **18 circuits**.
- Hockenheim et Nürburgring sont déjà inclus dans ces 18 entrées.
- Deux configurations supplémentaires sont prévues pour plus tard : **Monaco classique** et **Monaco redessiné**.
- Le total cible sera de 20 configurations seulement après leur intégration effective.
- Les deux variantes Monaco ne sont pas ajoutées à OFFICIAL_GPS, ne sont pas comptées dans les 18 profils actuels et ne remplacent aucun circuit existant.

## Travail technique réalisé
- V358 expose maintenant PLANNED_CIRCUIT_CONFIGURATIONS_V358 avec les deux variantes et le statut PLANNED_NOT_IN_OFFICIAL_CALENDAR.
- L'inventaire V358 distingue le calendrier courant (18) des deux configurations planifiées (2) et expose le total potentiel après intégration (20).
- Le README V358 documente explicitement cette distinction.
- Un test dédié vérifie que Hockenheim et Nürburgring restent dans les 18 et que les deux variantes Monaco ne sont pas comptées dans le calendrier actuel.
- Les sources de profils restent inchangées : V223 pour les 18 circuits actuels avec références de vitesse provisoires ; V141 pour 12 centerlines avec hypothèses V162 explicites ; V115 reste descriptif et impropre à un profil local de vitesse.

## Garde-fous
Aucun circuit officiel n'est supprimé, remplacé ou renommé. Aucun coefficient, chrono, réglage, règlement, roster, résultat historique ou calibration de production n'est modifié. Les variantes Monaco restent à concevoir et intégrer dans un chantier ultérieur distinct.

## Validation
Le workflow V358 doit être relancé sur la nouvelle tête après ces changements. Ne pas annoncer la validation CI de cette révision avant confirmation du run correspondant.
