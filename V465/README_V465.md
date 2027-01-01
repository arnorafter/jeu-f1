# V465 — détection de présence d'un duel sur les 18 circuits

V465 raccorde la session de course live V261 au catalogue existant
`V92/V92_pass_windows_18.csv`. Les 18 circuits possèdent chacun une fenêtre
de détection active. Les snapshots synchronisés produits par V373 sont
enregistrés via V158 et adaptés au détecteur V92.

## Rôle exact

- Détecter deux voitures qui franchissent la fenêtre du circuit dans l'écart
  temporel déjà défini par V92.
- Publier un flash `OVERTAKE_OPPORTUNITY` dans la session V261.
- Ne pas déclarer un dépassement réussi ou raté.
- Ne pas recalculer les probabilités, gains, coefficients ou règles du
  calculateur de réussite existant.
- Dédupliquer une même paire sur une même fenêtre et un même tour.

V465 ne remplace pas V464 : V464 reste le chemin explicite de résolution
géométrique entrée/sortie lorsqu'une télémétrie et des fenêtres géométriques
appropriées sont fournies. V465 répond au besoin plus simple de présence d'un
duel sur chacun des 18 circuits.

## Validation

`python -m pytest -q V465/test_live_duel_presence_ingress_v465.py`

Le test vérifie les 18 fenêtres, la détection d'une paire proche, l'absence de
détection hors seuil, la déduplication et l'absence de décision de réussite.
