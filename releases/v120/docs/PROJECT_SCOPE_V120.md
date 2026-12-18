# Jeu F1 — périmètre fonctionnel consolidé (V120)

## Composition sportive gelée
- 6 écuries, 18 pilotes, 3 pilotes par écurie : Ferrari, McLaren, Mercedes, Benetton, Williams, Red Bull.
- Motoristes : Ferrari, Honda, Mercedes, Honda, Renault, Renault respectivement.
- 18 circuits : Yas Marina, Mexico, Canada, Interlagos, Albert Park, Silverstone, Monza, Imola, Barcelona-Catalunya, Red Bull Ring, Hockenheimring, Nürburgring, Zandvoort, Suzuka, Spa-Francorchamps, Sakhir, Austin/COTA, Shanghai.
- Barème historique 10/6/4/3/2/1 pour les six premiers ; Safety Car et drapeau rouge, aucun VSC.

## Modules du moteur
1. Carrière/championnat : calendrier 18 GP, résultats pilotes et constructeurs, classements et progression.
2. Pilotes/IA : profils, tactiques, attaque/défense/conservation et états de course.
3. Voitures/motoristes : notes châssis/moteur, compatibilités gelées, poids et fiabilité.
4. Circuits/données : 18 circuits, références empiriques, télémétrie, géométrie, secteurs, événements et stands.
5. Week-end : 3 séances d'essais libres, qualification, grille, course et championnat.
6. Course : 18 voitures synchronisées, positions/écarts tour par tour, IA, pneus, carburant, météo, arrêts, SC et drapeau rouge.
7. Stratégie/ingénieur : rythme, pneus, arrêts, recommandations, fenêtres et replanification.
8. Interface/livraison : prototype Race Control ; garage, ingénieur, stratégie, résultats, packaging et recette à développer.

## Règles préservées
- Pondération voiture 10 %, réglages 45 %, pilote 45 %.
- Compatibilités châssis/moteur : Ferrari/Ferrari 90 %, Mercedes/Mercedes 85 %, McLaren/Honda 85 %, Benetton/Honda 82 %, Williams/Renault 85 %, Red Bull/Renault 80 %.
- Huit réglages officiels : ailerons avant/arrière, hauteur, moteur course/qualification, suspension, freins, différentiel.
- 3 séances FP, 3 tests chacune, plages répétées intersectées et 2 retours distincts du coéquipier.
- 3–6 s pour changement stationnaire pneus ; perte voie des stands distincte.
- Paramètres exploratoires non gelés sans validation.

## Gouvernance et limites
Les versions historiques ne sont jamais écrasées. Les données réelles sont des benchmarks descriptifs, pas des coefficients causaux. Aucune donnée manquante n'est interpolée. Restent ouverts : conversion notes→chronos, calibration voiture/réglages, usure causale pneus, carburant/fiabilité, trois circuits sans données de course, géométries, fenêtres DRS, stratégie avancée et interfaces connectées. Graphismes 3D, audio et multijoueur sont des phases distinctes.