# V414 — raccord du gate V413 au probe Nürburgring — 2027-01-01

## Contexte et priorité
La continuité V413 impose de ne jamais accepter un duel dont les intervalles ne sont pas certifiés libres. Le probe V405 du scénario intérieur à marge élargie produisait quatre intervalles certifiés libres, mais le candidat restait refusé par le contrôle longitudinal V385/V383. Le rapport de diagnostic précédent exposait cette distinction sans encore faire passer le résultat par le gate commun V413.

## Changement ciblé
- Le test V405 importe maintenant `audit_continuous_duel_acceptance_v413`.
- Le probe Nürburgring à 899,44 m continue de documenter le chevauchement intermédiaire.
- Le probe à 404,94 m vérifie explicitement les deux dimensions de la décision : `sampled_contact_free=True`, `swept_fully_certified_clear=True`, mais `accepted=False` si le résultat métier longitudinal du candidat reste refusé.
- Aucun seuil longitudinal, dimension véhicule, rayon, profil de trajectoire, géométrie ou règle sportive n'a été changé.

## Validation
- Commit code : `ba60b35dd3ea737c62c72e6f3e87bdc05fd7dc42`.
- Le workflow V403 sur le parent `b19cf43` est confirmé success : tests V403, V405, V404, V402, V401, V393, V394, V395 et compilation.
- Pour le commit V414, aucun run Actions n'est encore retourné par la recherche des runs associés au SHA au moment de ce relevé. La validation CI de ce nouveau commit reste donc en attente ; aucun succès n'est revendiqué.

## Portée et limites
Le test conserve les trajectoires synthétiques et le modèle V404 (centres linéaires, cap interpolé par arc court). Il ne constitue pas une validation de trajectoires réelles en course, ni une promotion du Nürburgring en production. La géométrie reste refusée par défaut par le chargeur de production.

Aucun merge, aucun déploiement, aucune dépense, aucune activation de facturation.

## Confirmation CI — 1 janvier 2027

- V405 push run [53122486913](https://github.com/arnorafter/jeu-f1/actions/runs/53122486913) : success ; le probe Nürburgring intégrant désormais V413 passe.
- V403 push run [53122486815](https://github.com/arnorafter/jeu-f1/actions/runs/53122486815) : success ; intégration V403, test V405, régressions V404/V402/V401/V393/V394/V395 et compilation réussis.
- Le code testé est le commit `ba60b35dd3ea737c62c72e6f3e87bdc05fd7dc42`. Les commits suivants ajoutent uniquement le suivi V414.
- La PR #243 est toujours ouverte en brouillon, non fusionnée.
