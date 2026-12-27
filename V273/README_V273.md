# V273 — graines techniques déterministes de saison

## Fonction

V273 fournit une graine technique reproductible pour chacune des 18 manches officielles. La graine est calculée par SHA-256 à partir d'un identifiant de version, du nom de saison et du nom du Grand Prix. Une même saison et un même calendrier produisent donc les mêmes graines.

Les graines ne déterminent aucun choix sportif : elles ne définissent ni chrono, ni carburant, ni météo, ni stratégie pneus, ni incident, ni politique Safety Car. Elles ne rendent pas le contrat V117 complet et ne déclenchent aucune simulation.

## Préserver une graine explicite

Le payload peut fournir un objet `seeds` indexé par nom officiel de GP. Toute graine entière explicitement fournie est conservée exactement ; les autres manches reçoivent leur graine calculée.

## API

`POST /api/new-game/seeds`

Payload minimal :

```json
{"schema_version":1,"season_name":"Saison 2027"}
```

Réponse : 18 entrées ordonnées, avec `gp`, `seed` et `source` (`explicit` ou `generated_deterministically`).

## Tests

`python -m unittest V273.test_f1_season_seed_generator_v273 -v`

La régression globale V86 inclut aussi le test unitaire V273 et les tests HTTP V111.

## Limites

La graine ne remplace aucun champ V117 restant bloquant. La météo, les chronos individuels, le carburant de course, les tours, les stratégies et les politiques Safety Car restent soumis à leurs sources et règles approuvées respectives.
