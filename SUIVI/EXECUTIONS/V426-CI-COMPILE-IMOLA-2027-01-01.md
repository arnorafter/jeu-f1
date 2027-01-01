# V426 — correction de compilation CI des audits Imola — 1 janvier 2027

## Changement ciblé

Le workflow `.github/workflows/v396-full-calendar-track-geometry.yml` exécutait déjà les suites unittest V422 et V424, mais sa commande `compileall` omettait ces deux répertoires. La mention de V425 indiquant leur inclusion dans la compilation était donc inexacte.

V426 ajoute explicitement `V422` et `V424` à la commande compileall. Aucun module moteur, seuil de dépassement, dimension de voiture, profil de largeur ou statut de validation n'est modifié.

## Vérification de l'état avant changement

- Branche de travail : `feature/v396-full-calendar-track-geometry`.
- HEAD avant V426 : `49494b7623974d4290fe5c41b5a0191fd393fe48`.
- PR #243 : ouverte, draft, base `feature/v393-track-frame-duel-geometry`.
- Main observée : `52df43f245cc4a9c145adf5e09768af49240fc1e` ; aucune fusion ni rebase effectués.
- CI V396 sur HEAD précédent : run 53132081283, success ; 36 tests dans la première suite, 15 dans la seconde. La compilation précédente ne couvrait pas V422/V424.

## Portée et limites conservées

- Les repères FIA Imola 2025 restent relatifs ; aucun stationnement absolu de virage n'est inventé.
- Imola conserve ses largeurs gauche/droite inconnues. La largeur globale de 9 m ne devient pas un profil local.
- Abu Dhabi et Zandvoort conservent leurs blocages de correspondance de tracé/largeur.
- Aucun circuit supplémentaire n'est promu production.
- Aucun changement des règles sportives, du moteur de dépassement ou des incidents.
- Avancement global maintenu à 87 %.

## Résultat

Commit V426 : `bd6355cd8f319d85d5052ba840244defcae97c94`.

La nouvelle exécution CI déclenchée par ce commit doit confirmer les deux suites de tests et la compilation étendue. Ne pas annoncer ce résultat avant la fin du run.
