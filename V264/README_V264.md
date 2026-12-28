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


## V290 — adaptateur météo OpenF1 à session explicitement choisie

V290 permet désormais à V119 de compléter une paire météo absente si le payload de la manche contient explicitement `openf1_session_key`. Les médianes d'air et de piste sont calculées sur les observations finies de la session OpenF1 sélectionnée, avec provenance et intervalle temporel conservés. Une paire déjà saisie reste prioritaire ; une paire partielle ou une session sans observations complètes bloque. Aucun choix automatique de course ni fallback historique V123 n'est appliqué.

Cette livraison crée le raccord technique conditionnel, pas la résolution générale des 36 champs météo : les 18 clés de session ne sont pas encore produites par l'interface, et les deux manches allemandes ne sont pas couvertes par l'archive publique 2024. Les 18 champs de perte pit lane restent également bloquants. **Le compteur reste donc 54** et la saison n'est pas déclarée prête.



## V291 — composante de transit pit lane OpenF1 conditionnelle

V291 récupère les durées de voie des stands d'une session Race explicitement sélectionnée et calcule `median(lane_duration - stop_duration)`. Cette différence exclut l'immobilisation, car V91 ajoute déjà séparément le changement de pneus simulé. Le résultat n'est pas présenté comme une perte nette par rapport à un tour sur la piste. Les sessions sans les deux durées restent rejetées.

V119 transmet maintenant ce fournisseur à la préparation des plans. Les valeurs pit lane déjà saisies restent prioritaires. Comme pour V290, une clé de session doit être explicitement fournie ; les deux circuits allemands ne sont pas couverts par l'archive publique 2024. Le total V264 reste **54 champs bloquants** tant que les clés/sources des 18 GP ne sont pas raccordées et que les deux cas allemands ne sont pas résolus.


## V292 — sélection automatique des sessions OpenF1

V292 résout le meeting à partir du nom de GP, de l'alias de circuit OpenF1 et de l'année de référence V272 (ou de `openf1_reference_year`), puis sélectionne exactement une session Race. L'option explicite `openf1_auto_resolve: true` active ce chemin dans V119 pour V290 (météo) et V291 (transit pit lane). Les clés sont lues dans l'API ; elles ne sont pas codées en dur.

La résolution échoue volontairement en cas de meeting absent, annulé, ambigu, de session Race absente/ambiguë ou d'année antérieure à 2023. Hockenheim 2019 et Nürburgring 2020 restent donc à traiter avec une source historique distincte. Pour les autres circuits, la disponibilité effective de chaque session et de `stop_duration` doit encore être confirmée par la réponse OpenF1 ; le manifeste reste bloquant tant que les valeurs ne sont pas effectivement chargées dans le payload de partie.


## Actualisation météo V293 — 28/12/2026

Les 36 occurrences de températures (air et piste pour 18 GP) sont maintenant couvertes par V293, génération interne déterministe. Elles ne requièrent plus OpenF1 ni clé de session. Le manifeste classe ces champs comme disponibles par génération et conserve explicitement la provenance synthétique. Le nombre d'occurrences réellement non résolues passe de 54 à 18 : il reste les 18 champs de transit pit lane V291. Ce décompte ne déclare pas la physique pluie/intermédiaire intégrée et ne lève pas les autres blocages de disponibilité.


## V293 — températures de jeu reproductibles

Les températures d'air et de piste ne nécessitent plus de flux externe pour démarrer une partie : V293 génère une paire déterministe par GP à partir du nom de saison et d'enveloppes climatiques de conception. Les valeurs sont explicitement étiquetées comme données de simulation et non comme observations historiques. Les températures fournies explicitement restent prioritaires. Le manifeste V264 compte maintenant les 36 champs météo comme disponibles ; les **18 champs pit lane** restent bloquants.


## V294 — pooling multi-saison du transit pit lane

Le fournisseur V294 agrège les observations OpenF1 disponibles sur 2024–2026 pour chaque circuit, au lieu de dépendre d'une seule édition de référence. Il retient uniquement les passages avec `lane_duration` et `stop_duration` finis, un transit positif et une durée de voie dans la fenêtre normale documentée par le module. Il conserve les années ignorées et le nombre d'échantillons. Aucune valeur n'est fournie lorsqu'aucune observation valide n'existe. Hockenheim 2019 et Nürburgring 2020 restent à sourcer historiquement.
