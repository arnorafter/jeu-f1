# V314 — comparaison corrigée des contrats méthodologiques

Correction importante : la première rédaction de V314 présentait à tort le filtre « au moins 50 % des échantillons avec frein actif » comme un ajout de V183. Le contrat V311 documente déjà ce même seuil pour V178. Le manifeste V177 décrit également les fenêtres de freinage comme brake-active. V314 a donc été corrigé : le seuil de 50 % est commun aux trois versions.

Constats confirmés :
- V178 et V183 broad ont les mêmes seuils géométriques d'accélération : rayon <80 m, zone 250 m, accélération positive et accélérateur moyen >=60 % ; relance rayon 80–250 m, zone 120 m et accélérateur >=95 %.
- Le seuil de frein actif de 50 % est commun au contrat V177/V178/V183 selon les spécifications conservées.
- Les fenêtres de lissage (0,75–1,25 s) et l'écart maximal interne (0,75 s) sont communs.
- Les périmètres se recoupent sur Canada, Japon et Autriche.

Conséquence : le filtre de frein actif n'est pas une explication démontrée ni une différence contractuelle entre V178 et V183. Les écarts numériques restent à expliquer par le replay effectif : sélection exacte des tours et échantillons, synchronisation GPS/car_data, projection centreline, découpe des intervalles, lissage et implémentation précise des priorités. Le générateur historique V178 reste absent du dépôt, ce qui empêche une comparaison exécutable directe de ses étapes internes.

Aucun chrono pilote, aucune note, aucun coefficient et aucune règle de jeu ne sont calculés ou modifiés. V314 reste diagnostic.
