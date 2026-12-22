# V161 — moteur de mouvement longitudinal synchronisé

## Objet
V161 introduit le premier solveur de mouvement longitudinal à horloge commune pour les 18 voitures. Il produit, à chaque pas de temps, la distance sur le tour, la vitesse, l'accélérateur et le freinage. Il ne déduit jamais ces données d'un chrono au tour.

## Entrées obligatoires
- Profil de piste sous forme de points distance/vitesse maximale, fermé sur la longueur réelle du circuit.
- Pour chaque voiture : accélération maximale, décélération maximale, vitesse maximale, constante de réponse et état initial.
- Pas de temps entre 0 et 0,25 seconde.

Ces entrées doivent être alimentées par des données de circuit et de voiture contrôlées. Les valeurs d'exemple des tests sont synthétiques et ne constituent aucune calibration F1.

## Modèle
- Prévision conservatrice de la prochaine limite de vitesse dans une fenêtre de 1 200 m.
- Limitation longitudinale par accélération et freinage propres à chaque voiture.
- Intégration de la distance par vitesse moyenne (trapezoïdale).
- Une horloge commune et exactement 18 états par frame.
- Sortie explicitement marquée SIMULATION_GENERATED.

## Raccordement
`to_v160_frames_v161` transforme les frames en entrée de V160. V160 intègre ensuite les distances et adapte les échantillons V92. Le détecteur V92 puis le résolveur V155 restent responsables de la validation géométrique du dépassement.

## Limites non masquées
V161 n'est pas encore une simulation latérale 2D : pas de trajectoires de largeur de piste, de collision, d'aspiration, de DRS, de transfert de charge, de grip par pneu, ni de géométrie de dépassement. Le profil de vitesse doit être fourni : les profils simplifiés V115 (pourcentages de catégories) ne suffisent pas à le générer. Les paramètres dynamiques doivent être calibrés avant toute validation sportive. Les tests prouvent le contrat numérique et la synchronisation, pas le réalisme d'une course.
