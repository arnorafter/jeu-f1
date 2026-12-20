# V139 — temps GPS par portion

V139 associe les horodatages des échantillons GPS aux portions produites par la projection V138. Les intervalles entre deux échantillons sont affectés à leur portion commune ou partagés à parts égales lorsqu'une frontière de portion est franchie. Le total alloué est contrôlé pour rester égal au temps écoulé observé.

- Accepte des secondes Unix ou des dates ISO-8601 avec fuseau explicite.
- Refuse les horodatages absents, non finis, non monotones ou de longueur incohérente.
- Conserve le nombre d'échantillons par portion et le temps cumulé attribué.
- Périmètre hors production : aucune calibration, aucun chrono de course, coefficient ou règle sportive n'est modifié.

Validation automatisée : test dédié ajouté à la régression V86 ; résultat CI à confirmer après le push.
