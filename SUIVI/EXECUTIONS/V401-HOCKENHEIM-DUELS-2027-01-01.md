# V401 — Hockenheim : intégration géométrique des duels à deux voitures — 1 janvier 2027

## Statut

Hockenheim est le premier des cinq circuits bloqués à passer :
1. le contrôle de six tours qualifying secs et indépendants ;
2. le contrôle du centreline TUMFTM et de sa longueur ;
3. le chargement explicite de ses 914 points et largeurs gauche/droite dans V394 en mode recherche ;
4. l'audit V393/V395 d'un duel à deux voitures avec limites de piste.

Le statut reste `candidate_duel_geometry_passed_pending_runtime_validation`, jamais `accepted_for_pilot`. Le chargeur V394 refuse toujours Hockenheim par défaut ; le test doit demander explicitement `allow_unvalidated=True`.

## Résultats GPS et source

Six tours secs de six pilotes distincts issus de la qualification 2019 sont alignés sur le centreline TUMFTM :
- 914 points de centreline et largeurs droite/gauche disponibles ;
- RMSE maximal 2,567 m ;
- couverture minimale 99,015 % ;
- cohérence directionnelle 100 % ;
- longueur TUMFTM 4 569,202 m, longueur GPS 4 565,444 m, delta -0,082 %.
- Un tour candidat (pilote 16, tour 2) est exclu au seuil de couverture (94,639 % < 95 %). Le tour suivant d'un autre pilote (55, tour 11) est retenu ; les six tours indépendants finaux passent.

## Tests duel V393/V395

Les tests V401 utilisent un flux V377 synthétique synchronisé à 18 voitures et cinq instants, avec dimensions véhicule explicites (4,5 m × 2,0 m). Ils ne sont pas présentés comme une course réelle ; ils valident le comportement géométrique du pipeline sur le vrai centreline Hockenheim.

### Intérieur avec marge
- Scénario `inside_pass_clearance`, décalage intérieur explicite de 3,0 m.
- 0 chevauchement de rectangles sur 5 instants ; `contact_free=True`, `candidate_accepted=True`.
- Les deux voitures restent dans les limites sur les 5 instants.
- Marge minimale de carrosserie à la limite : attaquant 2,101 m, défenseur 5,326 m.
- Marge minimale de séparation SAT : +0,890 m.
- Dans les instants côte à côte en virage à gauche, C00 est correctement identifié intérieur et C01 extérieur.

### Extérieur avec marge
- Scénario `outside_pass_clearance`, décalage extérieur de 3,0 m.
- Test réussi : 0 chevauchement, voitures dans les limites et classement inversé correct en virage à gauche (C01 intérieur, C00 extérieur).

### Contrôle négatif — intérieur trop serré
- Scénario historique `inside_pass`, décalage de 2,0 m.
- Le détecteur trouve un chevauchement de carrosseries à l'instant 4 s ; marge SAT -0,073 m.
- `contact_free=False` et `candidate_accepted=False`, alors que les deux voitures restent à l'intérieur des limites.
- Cette comparaison démontre que le contrôle ne valide pas aveuglément tous les scénarios : il rejette bien le placement trop serré et accepte les variantes avec marge.

## Code et CI

- Données : `V393/track_data/tumftm_centerlines_v393.json` — statut Hockenheim mis à jour en candidat duel validé, toujours bloqué en mode production.
- Nouveau scénario de validation : `inside_pass_clearance` et `outside_pass_clearance` dans `V384/overtake_scenario_library_v384.py`.
- Tests : `V401/test_hockenheim_duel_geometry_v401.py`.
- Workflow : `.github/workflows/v401-hockenheim-duel-geometry.yml`.
- CI V401 run 53109155400 : success (tests intérieur/extérieur, détection du cas serré et régressions V393/V394/V395).
- Régression V384/V385 run 53108964964 : success après mise à jour des tests du catalogue de scénarios.

## Limites — pas encore production-ready

- Le test V401 utilise un scénario synthétique à cinq instants, pas des trajectoires réelles de course.
- Il ne certifie pas les collisions entre les cinq instants ; une validation continue/swept du duel reste nécessaire.
- Il faut répéter les tests sur plusieurs courbes, changements de courbure, freinages, dépassements des deux côtés et marges de piste variables.
- Le pipeline n'est pas encore raccordé au moteur de course actif.
- Hockenheim reste explicitement refusé par défaut dans V394 jusqu'à validation runtime et revue finale.
- Aucun incident, pénalité, responsabilité ou règle de priorité n'est décidé.

Prochaine étape : étendre les tests Hockenheim à plusieurs segments du tracé et au contrôle continu entre échantillons, puis appliquer le même pipeline au Nürburgring conditionnel.
