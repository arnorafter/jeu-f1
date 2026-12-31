# V358 — garde de schéma du dataset de circuits

Date : 31 décembre 2026

## Constat et travail réalisé

Après fusion de V357, le dernier contrôle validait correctement les valeurs
géométriques, mais certaines formes JSON incorrectes (racine non objet ou
entrée de circuit non objet) pouvaient déclencher une exception Python
incidente avant le message de validation attendu.

V358 ajoute un garde de type fail-closed avant l'audit V357. Il vérifie les
conteneurs racine/circuits/points et le type de l'identité de circuit, puis
réutilise V357 pour tous les contrôles géométriques.

## Périmètre préservé

Aucune donnée source, coordonnée, longueur V115, calibration, note pilote,
coefficient, chronométrie, météo, pneu, règle de course ou résultat historique
n'est modifié. Les 12 centerlines V141 restent distinctes des 18 circuits
officiels du jeu. Aucun calcul de vitesse, mouvement ou Safety Car n'est ajouté.

## Validation

Le workflow dédié V358 exécute cinq tests, dont un contrôle sur le vrai dataset
V141. Le résultat CI doit être vérifié avant toute fusion ; aucun succès CI
n'est revendiqué dans ce rapport initial.

## Travail lancé dans cette exécution

- Bloc : intégrité des données de circuits.
- Livrable : V358, garde de schéma et cinq tests dédiés.
- Non travaillé : moteur de course, profils de vitesse, incidents, Safety Car,
  réglages, chronométrie et données historiques.
