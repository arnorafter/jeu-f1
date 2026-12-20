# V126 — complément : inventaire des références historiques

Le fichier data/f1-legacy-reference-inventory-v126.json conserve séparément des
références historiques déjà présentes dans les classeurs de travail.

- Hockenheim 2019 : 20 lignes de qualifications, source attribuée à Jolpica.
- Nürburgring 2020 : 20 lignes de qualifications, source attribuée à Jolpica.
- Monaco 2024 : une vue pilote (36 lignes : 20 qualifications, 16 course) et
  une vue agrégée équipe/pilote (10 agrégats Q, 9 agrégats course, 20 lignes Q,
  16 lignes course).

Les deux vues Monaco proviennent du même ensemble OpenF1 2024 sur cinq GP :
elles ne sont pas des sources indépendantes. Monaco reste hors du calendrier
validé à 18 GP.

Les deux références allemandes ne sont que des classements et chronos de
qualification. Elles n'apportent ni secteurs ni télémétrie continue. Les temps
manquants restent null et ne sont pas reconstruits.

Cet inventaire est indépendant du contrat moteur d'incidents V126. Il est en
lecture seule et ne peut pas modifier les règles, les notes, les coefficients,
les probabilités de Safety Car ou les modèles physiques.
