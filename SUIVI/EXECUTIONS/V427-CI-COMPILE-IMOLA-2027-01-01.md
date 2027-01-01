# V427 — vérification et correction effective de compileall Imola

Date : 2027-01-01

## Constat
Le workflow réellement présent sur la branche ne correspondait pas à la note V426 : la commande `compileall` terminait à `V406`, sans inclure `V422` ni `V424`. Les deux modules étaient bien appelés par unittest, mais la compilation explicite des deux packages n'était donc pas couverte.

## Correction
Le workflow `.github/workflows/v396-full-calendar-track-geometry.yml` a été réécrit avec la commande :
```sh
python -m compileall -q V115 V141 V361 V362 V375 V393 V394 V395 V396 V406 V422 V424
```
Commit : `04401b04ad8af8f2fa6652badabcda5ca1f7a1f0`.

## Vérification
Au moment du relevé, aucune exécution GitHub Actions n'était encore retournée pour ce SHA, ni sur l'événement push ni sur pull_request. Le correctif est publié, mais sa validation CI reste en attente. Ne pas annoncer la compilation étendue comme réussie avant le résultat du workflow.

## Limites fonctionnelles inchangées
Aucune coordonnée de virage FIA n'a été inventée. Aucun profil local de bord gauche/droit n'a été créé. Aucun duel ou dépassement de production n'est certifié par cette correction purement CI. Aucun moteur ni règle sportive modifié. Avancement global maintenu à 87 %.
