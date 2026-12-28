# V264 — inventaire détaillé des entrées V117

V264 expose les champs exacts attendus par le générateur de saison V117, pilote par pilote et Grand Prix par Grand Prix.

## But

- Distinguer les données déjà disponibles des champs qui n'ont pas encore de source approuvée.
- Expliquer les champs à produire pour chaque voiture et chaque manche.
- Montrer les blocages directement dans l'écran Nouvelle partie.
- Garder le lancement verrouillé tant que les entrées obligatoires et la politique Safety Car dynamique ne sont pas raccordées.

## Politique

Aucune valeur de démonstration ou valeur neutre non approuvée n'est injectée. La graine technique est la seule entrée de manche déclarée automatiquement assignable. Les chronos, carburants, pneus de départ, compétences de stand, variations de rythme, distances, météo, pertes de voie des stands et stratégies restent soumis à leurs sources ou décisions validées.

## API et interface

- GET `/api/new-game/input-manifest` retourne l'inventaire structuré.
- L'API réelle expose `GET /api/new-game/input-manifest` depuis le serveur V111.
- La page `/new-game` affiche maintenant le nombre de pilotes, équipes, GP, les champs bloquants et un détail dépliable par pilote et par GP.
- Cet affichage est consultatif : il ne remplit aucun champ, ne modifie pas le brouillon et ne lance aucune simulation.
- Le rapport ne lance aucune simulation.

## Tests

`python -m pytest -q V264/test_f1_v117_input_manifest_v264.py`

Le workflow V86 inclut ce test dans la régression intégrée.

## Distinction carburant essais / carburant course — V270

Le moteur V267 possède un calcul de charge de carburant pour les essais libres, basé sur 305 km et la marge de deux tours déjà retenue pour cette fonctionnalité. Cette charge ne peut pas être réutilisée comme carburant initial d'un Grand Prix : le nombre exact de tours et la consommation de course doivent être calculés par circuit et par voiture à partir des entrées approuvées. Le champ initial_fuel_kg du contrat V117 reste donc bloquant.


## V271 — disponibilité des longueurs de piste

Le référentiel V115 fournit une longueur géométrique pour chacun des 18 circuits, y compris Hockenheim et Nürburgring. V271 expose ces longueurs comme données de géométrie uniquement. Une longueur au tour ne détermine pas le nombre de tours ni la distance totale d'un Grand Prix. Le nombre de tours reste donc une entrée explicite, non inventée, du contrat V117.

### Valeurs géométriques affichées — intégration V115

Le manifeste joint maintenant à chaque GP la longueur du tour provenant du profil V115 validé. L'écran Nouvelle partie affiche cette valeur en km et précise qu'elle ne constitue pas une distance de course. Les autres champs restent sans valeur lorsqu'aucune source approuvée ne les fournit. Le raccordement ne modifie pas le payload V117 et ne débloque pas la simulation.

## V274 — Safety Car facultative en l'absence de déploiement

Le contrat V117 accepte explicitement `safety_car: null` lorsqu'aucun incident ne déclenche la Safety Car. V264 ne doit donc pas compter ces 18 valeurs nulles possibles comme des données obligatoires manquantes. Le manifeste les classe désormais `optional_no_deployment`, sans fournir d'horaire ni d'incident fictif. Lorsqu'un déploiement existe, les tours restent soumis à une politique dynamique validée. Le total passe de 198 à 180 occurrences réellement non résolues. Cette correction ne rend pas la saison prête à simuler.


## V275 — réutilisation des valeurs par défaut déjà définies par V91

Les 18 niveaux d'équipe des stands et les 18 variations de rythme ne sont plus comptés comme données manquantes lorsque l'entrée ne les fournit pas : V91 définit déjà `crew_skill=70` et `pace_variation_s=0.0` dans le dataclass `RaceCarV91`. V117 réutilise ces valeurs existantes uniquement en cas d'omission ; une valeur explicitement fournie garde la priorité. Le manifeste les classe `engine_default`, avec provenance et valeur visibles. Réduction supplémentaire de 36 occurrences : 144 restent non résolues. Les autres paramètres bloquants restent inchangés.


## Raccordement V272 — nombres de tours sourcés pour les 18 circuits

Le champ `race_laps` est désormais alimenté par V272 : nombre de tours de la dernière édition réelle de F1 disputée sur chaque tracé, avec année, distance officielle publiée et URL de source conservées dans le manifeste. Hockenheim (2019, 67 tours) et Nürburgring (2020, 60 tours) restent distincts. V117 reprend ce nombre uniquement lorsque `race_laps` est absent ; une valeur explicitement fournie continue d'être validée. La longueur géométrique V115 n'est jamais utilisée pour inventer un nombre de tours. Le manifeste passe de 144 à 126 occurrences non résolues. Le carburant reste bloquant : il n'est pas calculé dans cette livraison.


## V282 — calcul carburant de course par pilote

V119 calcule maintenant les charges initiales manquantes avant de lancer V110. Le calcul utilise les tours sourcés V272, la consommation V40 en mode Performance, la note `tactics` du profil V51 et la réserve validée de deux tours. La formule est appliquée au chargement initial et, dans V91, au carburant effectivement brûlé à chaque tour par chaque voiture. Une charge fournie explicitement est préservée ; le marqueur de construction de 0,1 kg n'existe que dans une copie mémoire privée et est remplacé avant simulation.

Le manifeste classe ces champs `launcher_calculation` et le total passe de 126 à 108 occurrences non résolues. Les autres blocages ne sont pas levés.


## Addendum V275 — chrono neutre par Grand Prix

Le chrono neutre `base_lap_time_s` est désormais un champ de manche, disponible pour chacun des 18 GP via V132/V275. Il ne s'agit pas d'un chrono individuel pilote : V92 applique ensuite le gain moteur/châssis V120 une seule fois. Les attributs pilotes restent gérés par le moteur existant ; aucun coefficient note→secondes n'est ajouté. Le manifeste ne compte plus ce champ parmi les occurrences non résolues : **90 restantes**.


## Inventaire pneus du week-end — raccordement V94

Le manifeste expose pour chacun des 18 pilotes l'inventaire validé V94 : 6 trains slicks, dont 2 réservés aux essais (4 au maximum en course), 3 intermédiaires et 3 pluie. Cette donnée décrit le stock disponible, pas une stratégie d'arrêt. V91 reste limité à la physique slick sèche ; les stocks intermédiaires/pluie ne sont pas déclarés utilisables en course tant que leur physique n'est pas intégrée. Le total des champs bloquants V264 reste inchangé.


## V285 — saisie et validation des stratégies pneus du joueur

L'écran V113 permet maintenant de saisir, pour les 18 GP et les trois pilotes de l'écurie dirigée, le composé slick de départ et les arrêts explicites (tour + composé). Le brouillon local conserve les fiches incomplètes ; seules les 54 fiches complètes sont transmises à `POST /api/new-game/validate-tyre-strategies`.

V285 contrôle les 54 stratégies à partir du roster V114 et des tours de course sourcés V272, en réutilisant les règles sportives V284/V94 : deux composés slicks au minimum, quatre trains slicks maximum en course, tours d'arrêt uniques et avant le dernier tour. La vérification ne lance aucune simulation.

Le statut du champ `pit_plans` reste bloquant dans le manifeste : les 15 pilotes des cinq écuries IA n'ont pas encore de fournisseur de stratégie de course, et les entrées météo / perte de voie des stands restent séparément non résolues. Le total de 90 occurrences non résolues est donc conservé sans fausse réduction.


## V287/V286 — résolution des stratégies pneus dans le manifeste — 28 décembre 2026

Les deux catégories précédemment comptées comme manquantes sont maintenant raccordées au parcours de lancement :
- **18 occurrences `starting_compound`** : les 3 pilotes de l'écurie joueur saisissent explicitement leurs choix pour chacun des 18 GP (54 décisions, V285) ; les 15 pilotes adverses reçoivent une décision déterministe V287, fondée sur les attributs publics V53, les tours sourcés V272 et une graine technique (270 décisions).
- **18 occurrences `pit_plans`** : V286 lie les 324 décisions aux 18 plans de course, crée les objets PitPlanV91 et revalide le stock et les règles avec V284/V94.

Le statut n'est pas présenté comme une valeur fixe disponible : le lancement exige toujours les 54 choix explicites du joueur. Les 36 occurrences sont reclassées comme entrées conditionnelles alimentées par le joueur et le fournisseur IA ; elles ne sont plus des dépendances de données absentes.

Le manifeste V264 passe donc de **90 à 54 occurrences réellement non résolues**. Les 54 restantes correspondent exactement à 18 températures d'air, 18 températures de piste et 18 pertes de temps dans la voie des stands. Aucune température météo, aucun coefficient de perte pit lane et aucune valeur physique ne sont inventés. Le compteur ne sera réduit davantage qu'après raccordement d'une source météo de course et d'une calibration pit lane approuvée.

Tests ajoutés pour vérifier les deux statuts de stratégie, les 36 occurrences résolues et le maintien des 54 blocages externes. La simulation reste non démarrée dans le manifeste.

## V290 — raccordement des 36 températures météo — 28 décembre 2026

Le référentiel V290 couvre maintenant les 18 sessions Race et est versionné dans `V290/race_weather_reference_v290.json`. La collecte GitHub Actions [run 52334428142](https://github.com/arnorafter/jeu-f1/actions/runs/52334428142) est terminée avec succès : 18/18 GP, 0 échec. Les données OpenF1 des éditions 2023+ sont complétées par les rapports officiels de course Pirelli (Hockenheim 2019) et Haas (Nürburgring 2020). Chaque paire conserve l'année, la session, le nombre d'observations, la méthode et l'URL source.

V264 charge le jeu de données vérifié et marque `air_temp_c` et `track_temp_c` comme disponibles pour chaque GP. Le nombre d'occurrences réellement non résolues passe de **54 à 18**. Les 18 occurrences restantes correspondent uniquement à `pit_lane_loss_s`. Le lancement reste verrouillé.


## V291 — intégration de l'évidence de voie des stands — 28 décembre 2026

Le manifeste V264 affiche désormais, pour chacun des 18 GP, l'évidence V291 (année, médiane du passage total, échantillon, provenance et URL). Pour 16 GP, il expose aussi le transit séparé du temps immobilisé ; pour Hockenheim 2019 et Nürburgring 2020, seule la durée totale officielle est disponible. La collecte est vérifiée par GitHub Actions [run 52337208323](https://github.com/arnorafter/jeu-f1/actions/runs/52337208323).

**Cette intégration ne clôt pas les 18 champs `pit_lane_loss_s`.** Le transit brut n'est pas la perte nette face au temps qu'aurait pris le même segment sur la piste. V91 ajoute `pit_lane_loss_s` et `tyre_change_s` séparément (`total_loss = pit_lane_loss_s + tyre_change_s`) : substituer le transit ou le passage total au champ de perte nette compterait incorrectement une durée et fausserait le chrono. Les deux GP allemands ne disposent en outre pas de la séparation transit/immobilisation dans les rapports FIA utilisés.

V264 conserve donc explicitement **18 occurrences non résolues** et n'injecte aucune valeur de substitution. Le détail V291 reste consultable par GP dans le manifeste, avec `usable_as_pit_lane_loss=false`. La clôture nécessite encore une mesure par circuit de la perte nette par rapport à la trajectoire normale, avec une méthode commune documentée et validée ; aucun paramètre sportif ou temps de changement de pneus n'est modifié.


## V292/V293 — evidence de perte aux stands — 28 décembre 2026

V292 calcule un diagnostic exploratoire à partir des tours d'entrée/sortie, de tours propres voisins et du temps immobilisé OpenF1 quand il existe. Les fenêtres Safety Car/VSC/drapeau rouge, arrêts anormalement longs et chronos aberrants sont écartés. Pour Hockenheim 2019 et Nürburgring 2020, Jolpica fournit les tours et temps de passage mais pas la durée immobilisée : seul un excès brut est conservé. Le résultat reste exploratoire, sans injection dans V91.

V293 ajoute un recoupement indépendant sur 16 circuits présents au calendrier 2025. Il reprend, pour chaque arrêt vert comptabilisé, la perte publiée par tours moins la durée immobilisée de ce même arrêt, puis calcule la médiane des valeurs ajustées. Les 16 valeurs et leurs échantillons sont épinglés dans `V293/reference_lap_pit_loss_2025_v293.json`, avec le snapshot, l'artefact, le hash, les URLs par GP et la licence CC BY-NC-SA 4.0. Les échantillons vont de 6 à 37 arrêts ; Australie (6) et Zandvoort (8) sont à lire avec prudence.

**État du contrat V264 : 16 candidats ajustés et 2 manches historiques sans séparation stationnaire ; 18 champs restent non approuvés et bloquants.** Aucun nombre n'est recopié dans `pit_lane_loss_s` : il faut encore valider la méthode et traiter les deux références historiques sans inventer leur temps immobilisé. V91 continue de séparer la perte de voie des stands et `tyre_change_s`.


V292 a également épinglé l'évidence historique brute des deux manches allemandes : Hockenheim 2019, excès apparié médian de 22,264 s sur 38 arrêts exploitables (passage total FIA médian 21,106 s, 73 arrêts) ; Nürburgring 2020, excès apparié médian de 24,850 s sur 23 arrêts exploitables (passage total FIA médian 22,700 s, 33 arrêts). Ces valeurs brutes incluent l'immobilisation et restent sensibles aux neutralisations/rythmes ; elles ne sont pas des pertes nettes. Les deux valeurs sont épinglées dans `V292/historical_gross_only_pit_loss_v292.json` avec l'artefact du run 52346929393.
