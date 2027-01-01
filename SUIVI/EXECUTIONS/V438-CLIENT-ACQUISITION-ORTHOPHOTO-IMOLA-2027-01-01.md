# V438 — client d'acquisition orthophoto WMS Imola

## Travail réalisé
Création d'un outil Python standard-library pour récupérer les orthophotos RGB RER 2022 en tuiles géoréférencées :
- lecture de GetCapabilities pour relever le nom exact de couche publié ;
- requêtes WMS 1.1.1 GetMap en EPSG:4326 (ordre explicite longitude/latitude) ;
- découpage déterministe d'une emprise WGS84 en grille sans chevauchement ;
- contrôle du Content-Type et de la signature PNG ;
- écriture d'un world file PGW pour chaque tuile.

Source régionale : https://geoportale.regione.emilia-romagna.it/servizi/servizi-ogc/elenco-capabilities-dei-servizi-wms/cartografia-di-base/service-42
WMS RGB : https://servizigis.regione.emilia-romagna.it/wms/rer2022_rgb
Licence annoncée : CC BY 4.0.

## Tests
Quatre tests hors ligne vérifient la couverture de grille, le rejet d'emprise invalide, l'ordre de coordonnées WMS 1.1.1 et la production PNG+PGW avec une réponse simulée.

## Limites
L'environnement d'exécution de cette session ne résout pas le DNS de servizigis.regione.emilia-romagna.it ; GetCapabilities et GetMap n'ont donc pas pu être interrogés ici. Aucun raster réel n'a été téléchargé, aucune tuile n'a été inspectée, aucun bord d'asphalte n'a été tracé. L'outil prépare l'acquisition reproductible, mais ne certifie ni largeur ni marge latérale.

## Prochaine étape
Exécuter GetCapabilities, choisir le nom de couche réellement publié, puis télécharger l'emprise du circuit avec ce client. Après inspection des tuiles, tracer les deux bords d'asphalte et produire le profil stationnaire gauche/droite. Ne pas promouvoir Imola avant validation géométrique et tests de duels deux voitures.
