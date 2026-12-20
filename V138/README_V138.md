# V138 — projection des échantillons GPS vers les portions

V138 complète V137 : après l'alignement géométrique du tracé GPS, chaque échantillon GPS est transformé dans le repère du circuit puis projeté sur le segment de centerline le plus proche. La projection renvoie l'indice de portion et les erreurs géométriques moyenne/maximale, sans masquer les mauvais alignements.

- Réutilise exactement la transformation V137 (miroir, rotation, échelle, translation).
- Traite le segment de fermeture du circuit.
- Affecte chaque point à une portion avec le mapping strict V137 ; trous et chevauchements sont refusés.
- Expose les distances d'écart pour filtrer les alignements de mauvaise qualité.
- Recherche hors production uniquement : aucun chrono, coefficient, réglage ou règle sportive n'est modifié.

Validation dédiée prévue : 4 tests couvrant projection, transformation, erreur élevée et entrées invalides.
