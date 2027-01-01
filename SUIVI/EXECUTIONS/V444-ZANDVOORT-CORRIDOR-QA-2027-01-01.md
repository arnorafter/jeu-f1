# V444 — Zandvoort : corridor QA provisoire et régression du duel extérieur

Date : 1 janvier 2027

## Travail
- Réutilisation exclusive de la centreline Zandvoort candidate déjà employée par V415 ; aucune coordonnée de piste n'est créée.
- Ajout d'un corridor QA de 10 m au total (5 m par côté), étiqueté explicitement comme hypothèse issue du registre FIA historique 2015.
- Cette valeur est antérieure à la reconstruction 2020/21 et n'est pas un relevé local. Elle ne certifie donc ni les bords modernes, ni les limites de piste.
- Réexécution du scénario de duel extérieur avec les mêmes dimensions de voiture et le gate V413 obligatoire, sur pas temporel de 0,5 s.

## Critères
- Le module refuse un tracé trop court ou insuffisamment échantillonné.
- Le test vérifie l'acceptation V413, zéro intervalle unresolved et les marges calculées dans le corridor QA.
- Le statut reste `provisional_10m_historical_reference_corridor_qa_only`, avec `production_track_limits_certified=false`.

## Limites
- Le test est une preuve synthétique reproductible, pas une trajectoire télémétrique réelle.
- Le corridor 10 m ne remplace pas un profil local gauche/droite 2021+.
- Abu Dhabi et Imola conservent leurs propres statuts provisoires ; aucun statut production n'est accordé à aucun des trois circuits.
- Aucun changement des règles sportives, des incidents, pénalités ou Safety Car.

## CI
V444 est ajouté au workflow V396 (unittest + compileall). Le résultat CI doit être vérifié avant de déclarer ce jalon vert.


## Complément V444 — verrouillage FIA du tracé actuel
- Métadonnées du tracé 2021+ verrouillées sur le plan FIA : 4 259 m, 14 virages, sens horaire, 72 tours.
- La polyline candidate V406 mesure 4 255,44 m, soit un écart de 3,56 m avec la longueur FIA ; le loader impose désormais un écart maximal de 5 m et exactement 118 stations uniques.
- La fiche FIA 2015 indique une largeur globale de 10 m, mais elle précède la refonte 2020/21 : elle reste une référence historique et ne devient pas un profil local de largeur du tracé actuel.
- La carte FIA actuelle identifie bien la longueur 4 259 m et les 14 virages ; elle ne fournit pas de largeur locale mesurée dans les données textuelles consultées.
