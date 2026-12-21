# V144 — Australie : densification GPS réelle

- Circuit traité : Albert Park, Australie.
- Six tours secs de qualification 2024, six pilotes distincts.
- 150 positions par tour, prélevées parmi les enregistrements GPS OpenF1 originaux (pas d'interpolation synthétique).
- Les archives contiennent de 290 à 307 positions GPS et de 284 à 295 mesures car_data par tour sélectionné.
- Alignement sur le centerline TUMFTM V141, projection sur les portions détaillées V132 et allocation du temps par distance V140.
- Chaque ventilation est remise à l'échelle de la durée officielle du tour ; les diagnostics vérifient la conservation du temps.

Cette étape est une mesure de recherche. Elle ne modifie aucun chrono de production, coefficient, réglage, règle de course ni donnée de simulation. Les mesures de freinage et d'accélérateur seront croisées dans l'étape suivante avant de généraliser la méthode.


## Validation automatique
Le test V144 est inclus dans le workflow `V86 dependency regression` et vérifie les six tours, les 150 points GPS par tour, l'alignement géométrique et la conservation des durées officielles.

Le chargeur V144 vérifie l'intégrité gzip/JSON du bloc compressé et refuse tout contenu qu'il ne peut pas valider.

Les quatre fragments du jeu de données ont été vérifiés individuellement par empreinte Git avant assemblage et décompression gzip.

La sortie détaillée (résidu d'alignement, ventilation par catégorie et diagnostics par tour) est également publiée dans les logs CI pour permettre l'audit des mesures.

Le workflow affiche les diagnostics V144 dans les logs pour audit.
