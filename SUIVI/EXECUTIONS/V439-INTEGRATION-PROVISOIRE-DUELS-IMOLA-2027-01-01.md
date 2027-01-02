# V439 — intégration opérationnelle provisoire d'Imola dans les duels

Date : 1 janvier 2027

## Décision de compromis documentée
L'orthophoto régionale reste inaccessible depuis l'environnement de travail. Pour arrêter de bloquer toute progression du jeu sur une mesure centimétrique, Imola reçoit désormais un corridor latéral provisoire explicite, utilisable uniquement avec opt-in recherche/QA.

Les sources publiques disponibles ne donnent pas un profil station par station :
- Le guide technique de l'Autodromo / Visitare Imola annonce une largeur variable de 10 à 15 m.
- Les documents événementiels ELMS/WEC publient 9 m.
- Ces valeurs sont incompatibles entre elles et aucune ne décrit les deux bords localement sur chaque station.

Le jeu utilise donc provisoirement **9,0 m constants (4,5 m de chaque côté)** : c'est une enveloppe conservatrice de gameplay issue de la plus petite valeur publiée, et non une prétention de relevé topographique. Elle permet de tester les limites et les duels sans inventer des variations locales. Le statut est nommé `provisional_9m_uniform_corridor` et la note de qualité avertit explicitement que les limites de piste ne sont pas certifiées.

## Intégration
- `V394.load_track_geometry_v394("Imola", allow_unvalidated=True)` retourne maintenant la centreline Imola V396/V361 avec ce corridor provisoire.
- Le chargement par défaut reste bloqué : aucun opt-in implicite.
- `V395.run_track_aware_overtake_v395(..., allow_unvalidated_geometry=True)` peut maintenant exécuter un scénario de dépassement Imola sur la géométrie 2D et le contrôle continu des rectangles V404.
- La classification intérieur/extérieur reste celle de V393 à partir de la courbure et des offsets track-relative ; les contrôles de contact continus restent ceux de V404.
- Les tests V394 et V395 couvrent le chargement explicite et un passage complet du pipeline de dépassement Imola.
- V396 conserve la géométrie source Imola sans largeur (les mesures physiques non acquises ne sont pas réécrites comme des faits).

## Limites connues
- La largeur uniforme n'est pas le profil réel et ne permet pas de déclarer les limites de piste Imola homologuées.
- Le statut provisoire est visible et opt-in ; ne pas promouvoir en validation physique FIA.
- Le moteur ne doit pas interpréter ce corridor comme une mesure de kerbs ou de dégagements.

## Sources
- Autodromo Imola, guide technique : https://www.autodromoimola.it/downloads/Presentazione_MICE_Autodromo_2021_EN.pdf#page=4
- Visitare Imola : https://visitareimola.it/eng/enzo-e-dino-ferrari-racetrack/racetrack/?print=print
- European Le Mans Series, fiche circuit Imola : https://press.europeanlemansseries.com/assets/fileuploads/62/52/6252ba491ea35.pdf#page=16
- FIA WEC, fiche circuit Imola : https://press.fiawec.com/assets/fileuploads/66/32/663243237d658.pdf#page=21

## Résultat
Imola n'est plus totalement absent du pipeline de duels : il est exécutable en QA avec un corridor conservateur explicitement provisoire. La promotion production stricte reste suspendue à la validation des bords et à l'alignement télémétrique.