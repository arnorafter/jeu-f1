# V445 — contrat d'intégration des trois circuits de duel

Date : 1 janvier 2027

## But
Ajouter un test transversal qui charge réellement les trois profils déjà construits :
- Abu Dhabi via V442 ;
- Imola via V440 ;
- Zandvoort via V444.

## Vérifications ajoutées
- Chaque géométrie est chargée depuis son loader existant et possède une liste de stations non vide, strictement croissante.
- Les longueurs des profils de mouvement Abu Dhabi et Imola correspondent exactement à leur géométrie de duel.
- Les statuts de qualité restent distincts et provisoires : 12 m uniforme à Abu Dhabi, 9 m uniforme à Imola, 10 m historique QA uniquement à Zandvoort.
- Les métadonnées officielles (longueur, virages, tours) restent séparées des hypothèses de largeur.
- Aucun profil n'est promu en certification de limites de piste.

## Intégration continue
Le workflow V396 exécute maintenant le test V445 et compile le dossier V445. Résultat à confirmer dans GitHub Actions après le commit de cette intégration.

## Portée et limites
Ce jalon ferme un trou d'intégration entre les trois loaders ; il ne signifie pas que les corridors sont des relevés officiels, ni que les trois circuits sont intégrés au sélecteur graphique du jeu. Aucun changement de règles de course, d'incidents, de pénalités ou de Safety Car.
