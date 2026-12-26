# V231 — mesures réelles raccordées aux 18 circuits

V231 raccorde les données physiques mesurées disponibles à la base de réglages et de vitesses V229, sans confondre les mesures d'une F1 2024 avec les voitures et pilotes multi-époques du jeu.

## Couverture ajoutée
- 18 circuits conservés dans le calendrier officiel.
- 7 circuits avec six tours de référence et six familles de mesures : Bahreïn, Silverstone, Spa, Canada, Japon, Monza et Autriche.
- 42 agrégats réels : vitesses moyennes dans les virages lents/rapides, décélérations de freinage, accélérations, accélérateur moyen, distances et durées.
- 2 vitesses de pointe officielles FIA en course : Australie 326,8 km/h et Monza 357,1 km/h.

## Règles de prudence
- Les mesures 2024 restent des références de circuit, jamais des notes ou caractéristiques attribuées aux 18 pilotes du jeu.
- Un speed trap en course n'est pas une vitesse maximale sans DRS/aspiration.
- Les 11 circuits sans couverture télémétrique de qualité restent explicitement sans mesure : aucun chiffre n'est extrapolé.
- Les profils de réglages V229 sont conservés sans modification.

## Suite technique
1. Ajouter des speed traps FIA pour davantage de circuits, avec la session et les conditions clairement identifiées.
2. Compléter les mesures de virage et de freinage sur les 11 circuits manquants.
3. Définir les spécifications physiques de référence du jeu dans une ère réglementaire commune, en séparant données FIA, données publiques de motoristes et hypothèses de calibration.
4. Seulement après cela, calibrer le bilan des forces par voiture et raccorder la vitesse calculée au moteur de course.

## Tests
`PYTHONPATH=. python -m unittest V231.test_f1_empirical_circuit_reference_integration_v231 -v`

Aucune règle sportive, note pilote, coefficient gelé ou paramètre moteur/châssis V120 n'est modifié.
