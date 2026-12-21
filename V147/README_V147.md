# V147 — Australie : interpolation sur la centerline

V147 améliore l'affectation des échantillons car_data aux portions physiques. V146 utilisait la position GPS la plus proche dans le temps ; V147 interpole la progression le long de la centerline entre les deux positions GPS qui encadrent le milieu de chaque intervalle car_data.

- Les coordonnées GPS restent les positions originales complètes de V146.
- Seule la progression géométrique est interpolée ; les valeurs frein, accélérateur et vitesse car_data ne sont jamais interpolées.
- Le calcul respecte le sens de parcours, le bouclage ligne de départ/arrivée et les portions V132.
- Les intervalles car_data supérieurs à 0,75 s restent exclus.
- Freinage et traction restent des expositions superposées, jamais ajoutées au chrono.
- Le rapport expose les éventuelles petites corrections monotones appliquées à la progression GPS ; toute progression incohérente de plus de 500 m fait échouer le calcul.

Cette version sert à comparer la sensibilité de la ventilation par portion au choix du rattachement temporel. Aucun coefficient ou chrono de production n'est modifié.


Validation CI déclenchée depuis la PR #7 ; les diagnostics par pilote incluent les éventuels pas GPS corrigés pour garantir une progression monotone le long du tour.
