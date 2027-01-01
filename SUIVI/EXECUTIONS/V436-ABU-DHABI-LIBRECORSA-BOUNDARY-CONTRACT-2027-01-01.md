# V436 — Contrat des frontières locales LibreCorsa pour Abu Dhabi

Date : 1 janvier 2027

## Résultat

V436 confirme, à partir du schéma et du code de construction publics de LibreCorsa, que le fichier `track_data.json` de Yas Marina expose les deux frontières de chaussée par station :

- `boundaries.left` et `boundaries.right` : points 3D dans le repère local du circuit, construits à partir de la ligne centrale et de la demi-largeur issue du maillage routier ;
- `boundaries.wallLeft` et `boundaries.wallRight` : lignes distinctes de murs/barrières, à ne pas confondre avec les bords de chaussée ;
- `boundaries.spacingM` : espacement des points de bord ;
- `samples[].p` : ligne centrale échantillonnée ; `metadata.modelOffset` participe au repère du modèle.

Références exactes dans `librecorsa/librecorsa` (branche `main`, examinée le 01/01/2027) :
- `src/lib/track-json.ts` : schéma du JSON ;
- `scripts/tracks/build_track.py` lignes 1971–1977 : génération des quatre lignes de bord ;
- `public/tracks/index.json` : entrée `yas_marina_gp`, layout GP 2021, 5 280,8 m, 16 virages, antihoraire ;
- `CREDITS.md` : modèle de circuit crédité à AdityaJainDXB sous CC BY-SA 4.0 ; éléments OSM sous ODbL.

## Ce que cela débloque

La méthode de comparaison peut désormais être définie sans ambiguïté :
1. comparer `samples[].p` au centreline OSM V432 par rééchantillonnage à longueur d'arc égale et recalage cyclique ;
2. appliquer la transformation seulement si la correspondance de forme passe les seuils ;
3. appliquer la même transformation aux frontières `left/right` ;
4. calculer les offsets gauche/droite et la largeur locale par station ;
5. garder les lignes de murs séparées et rejeter les données non finies, croisées ou discontinues.

## Limite bloquante conservée

L'URL publiée `https://librecorsa.org/tracks/yas_marina_gp/track_data.json` a été tentée mais le contenu réel n'a pas pu être récupéré avec les accès disponibles pendant cette exécution. Aucun échantillon de bord ni aucune largeur locale de ce circuit n'est donc calculé ou importé dans le dépôt du jeu.

Les tests V436 valident le contrat de données et le comportement fail-closed sur des géométries synthétiques uniquement. Ils ne constituent pas une validation des limites de piste réelles.

## Garde-fous

- Aucun 12 m constant ni largeur moyenne globale utilisé.
- Aucun transfert de la géométrie CHQ 2021 mise en quarantaine.
- Les distances aux murs ne remplacent jamais les bords de chaussée.
- Aucun changement du moteur, des règles sportives ou de la logique des duels.
- Aucun merge ni déploiement.
- Avancement global maintenu à 87 %.
