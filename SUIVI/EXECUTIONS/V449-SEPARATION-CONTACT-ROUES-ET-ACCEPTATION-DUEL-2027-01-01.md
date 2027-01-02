# V449 — séparation contact, limites de piste et acceptation des duels

Date : 1er janvier 2027, 20h57 (Europe/Paris)

## Constat issu de la CI

Les exécutions sur le commit `25a42299128529095bacc9370da676a15f09d69c` ont révélé une confusion dans V395 : `contact_free` exigeait aussi que la limite de piste soit démontrée. Cela mélangeait deux diagnostics distincts et faisait échouer des tests de géométrie voiture-à-voiture pourtant sans chevauchement.

La CI a également confirmé que les trois couloirs V446 ne fournissent pas, à eux seuls, les dimensions de l'empattement et de la voie des roues. V393 ne peut donc pas compter les roues hors piste sans ces deux entrées explicites. Aucune valeur physique n'a été inventée.

## Modifications additives

- V395 sépare maintenant le contact entre voitures de la légalité des limites de piste.
- `contact_free` signifie uniquement qu'aucun chevauchement de rectangles n'est détecté aux échantillons et qu'aucun intervalle balayé n'est non résolu.
- `candidate_accepted` reste strict : il exige en plus un résultat connu et favorable du contrôle des roues (moins de deux roues hors piste à chaque échantillon).
- V393 conserve le diagnostic de marge de carrosserie comme information distincte. Le compteur de roues n'est renseigné que lorsque empattement et voie sont explicitement fournis.
- Les tests V395/V401/V413 ont été alignés sur cette distinction : une trajectoire sans contact ne devient pas automatiquement un dépassement accepté si les données de roues manquent.

## Commits publiés

- `52cfeda` — séparation contact / acceptation.
- `24fd20a` — maintien du diagnostic de marge de carrosserie distinct du comptage des roues.
- `21ba721` — gate d'acceptation fondé sur le nombre de roues hors piste, lorsqu'il est disponible.
- `e5cd3b9` — tests V395 : données de roues inconnues ne valent pas validation.
- `e073d7a` — tests Hockenheim adaptés au gate strict.
- `987c473` — test V413 : trajectoire claire entre voitures mais non acceptée sans géométrie des roues.

## CI au dernier contrôle

Les runs des commits `21ba721`, `e5cd3b9`, `e073d7a` et `987c473` sont déclenchés mais encore en file d'attente. Aucun succès de ces nouveaux tests n'est revendiqué ici.

## Limite restante

Les données wheelbase/track explicites pour les 18 voitures ne sont pas encore raccordées à la source officielle du véhicule. Tant qu'elles ne sont pas présentes, V393 peut diagnostiquer les rectangles de carrosserie et V404 les balayages voiture-à-voiture, mais le contrôle de la règle « une roue tolérée, deux roues interdites » reste inconnu et bloque l'acceptation d'un dépassement.

Aucune règle sportive, aucun coefficient de performance et aucun paramètre validé n'a été modifié.
