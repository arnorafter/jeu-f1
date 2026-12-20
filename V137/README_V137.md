# V137 — moteur réutilisable d'alignement GPS vers portions

V137 transforme le pilote COTA en outil reproductible pour traiter les autres circuits.

Fonctions :
- alignement 2D d'un chemin GPS vers un centerline fermé, avec recherche de l'offset circulaire, du sens, du miroir et d'une transformation de similitude ;
- mapping des indices de points aux portions, avec contrôle strict des trous et chevauchements, y compris les portions qui traversent la ligne départ/arrivée ;
- intégration des vitesses `car_data` entre les horodatages `location`, attribution du temps par catégorie et réconciliation exacte avec la durée du tour.

V137 est un outil d'analyse hors production. Il ne remplace pas les vitesses V132 et ne modifie aucun coefficient ou règle de jeu.
