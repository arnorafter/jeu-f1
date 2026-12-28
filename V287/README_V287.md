# V287 — politique de stratégie pneus des cinq écuries adverses

## Rôle

V287 fournit au lanceur V119 une politique de décision déterministe pour les
15 pilotes des cinq écuries adverses. Elle produit un composé slick de départ
et les arrêts (tour + composé) attendus par le contrat V284/V286.

Cette livraison est une heuristique de comportement IA, pas un modèle physique
d'usure ni une calibration de performance. Les choix de nombre d'arrêts et de
stint sont des décisions de l'IA ; ils ne sont pas déduits d'un seuil d'usure.

## Entrées autorisées

- Attributs publics du roster V53 : gestion des pneus, tactique et risque.
- Nombre de tours officiel par GP fourni par V272.
- Graine technique entière, avec dérivation stable par GP, écurie et pilote.

La politique ne lit ni les décisions du joueur, ni les optima cachés de réglages,
ni la météo, ni la dégradation des pneus, ni les coefficients de perte dans la
voie des stands. Elle n'ajoute aucun coefficient physique.

## Heuristique actuelle

- Un arrêt si la note de gestion des pneus est au moins 85 ; deux arrêts sinon.
- Le composé de départ dépend de la gestion des pneus, de la tactique, du risque
  et d'une variation pseudo-aléatoire reproductible issue de la graine.
- Le premier arrêt est placé autour de la moitié de course, avec un ajustement
  borné selon les attributs ; le second, lorsqu'il existe, est placé plus tard.
- Les composés des arrêts sont distincts du composé de départ et sont validés
  par le contrat sportif V284/V94.

Ces seuils et fractions sont des paramètres de comportement provisoires. Ils
ne constituent pas des coefficients de dégradation ni des règles sportives
validées. Toute calibration ultérieure devra être documentée séparément à
partir de données de course autorisées.

## Raccordements

- V286 applique les décisions aux plans préparés V257/V119 et revalide les
  allocations par V284/V94.
- V111 injecte V287 dans `POST /api/new-game/validate-engine-inputs` pour
  valider les 54 choix joueur et les 270 choix adverses sans lancer la course.
- Le lancement effectif de saison et les autres entrées non résolues du
  manifeste V264 restent soumis à leurs propres contrôles ; cette validation
  ne signifie pas que toutes les données de production sont disponibles.

## Tests

```bash
python -m pytest -q V287/test_opponent_tyre_strategy_policy_v287.py
```

La couverture vérifie les cinq équipes sur les 18 GP, la validité des arrêts
selon V284, la reproductibilité à graine identique, la variation entre graines,
le rejet des entrées incohérentes et les limites déclarées de la politique.
