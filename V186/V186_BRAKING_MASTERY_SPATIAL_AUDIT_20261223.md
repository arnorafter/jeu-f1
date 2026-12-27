# V186 — Audit du test spatial de maîtrise du freinage — 23/12/2026

## Verdict

Le workflow spatial a réussi techniquement (run 51318812321), a traité 18 tours et a archivé ses sorties. **La mesure de maîtrise du freinage n'est pas validée** et aucune note pilote ni conversion chronométrique ne doit être produite à partir de ce test.

## Résultats observés

- 18/18 tours disposent de données GPS et de décélération frein actif selon le script.
- Échantillons de décélération frein actif : 40 à 76 par tour.
- Accord des ordres entre fenêtres de lissage :
  - Bahreïn : 60,0 % (3–5), 53,3 % (3–7), 53,3 % (5–7).
  - Silverstone : 66,7 %, 60,0 %, 40,0 %.
  - Spa : 53,3 %, 53,3 %, 33,3 %.
- La hiérarchie pilote dépend trop du choix de fenêtre. La comparaison 5–7 tombe à 33,3 % à Spa et 40,0 % à Silverstone.

## Défaut méthodologique identifié après inspection du code

Le calcul construit une liste ne contenant que les points « frein actif ET décélération positive », puis applique le lissage et le jerk sur cette liste comprimée. Les points non actifs sont supprimés avant le calcul temporel. Cela peut rapprocher artificiellement deux points qui n'étaient pas consécutifs dans le signal d'origine et fausser le jerk. De plus, l'interpolation GPS extrapole aux extrémités, si bien que le nombre d'échantillons alignés égal au nombre d'échantillons vitesse ne prouve pas une couverture GPS temporelle complète. Enfin, les coordonnées GPS sont téléchargées mais ne servent pas à projeter la vitesse/décélération dans l'axe de la piste.

## Décision et suite

1. Rejeter le score de jerk issu de ce protocole pour établir une note de pilote.
2. Conserver les données brutes et les résultats comme trace expérimentale, sans les écraser.
3. Refaire le calcul sur la série temporelle complète, en conservant les périodes sans freinage et les discontinuités, avec détection explicite des événements de freinage.
4. Vérifier la couverture GPS sans extrapolation, puis contrôler la répétabilité des métriques entre tours et circuits.
5. Ne produire aucune note sur 60–100 et aucun gain/perte en secondes tant que la robustesse et la séparation avec la performance de freinage (caractéristique n°1) ne sont pas démontrées.

Les coefficients V4, les notes pilotes gelées, la caractéristique n°1, les pneus/trafic et la caractéristique qualifications restent inchangés.
