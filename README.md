# jeu-f1

Projet de jeu de gestion et simulation de Formule 1.

## Référentiel technique officiel

Le seul référentiel actif pour le potentiel chronométrique statique des voitures est [le référentiel officiel moteur et châssis](SPECIFICATIONS/MOTEUR_CHASSIS_REFERENCE_UNIQUE.md). Le classeur approuvé reste la source de vérité.

Le raccordement de ce potentiel au moteur de course est implémenté dans [V92](V92/README_V92.md). V92 prépare la grille pour le moteur V91 sans modifier les règles sportives ni les effets dynamiques.

Les systèmes distincts de fiabilité/usure moteur, de modes moteur, de consommation, de pneus et de stratégie de course restent séparés de cette calibration statique.

## Prochain raccordement

Le chantier V98 documente le contrat de raccordement de la Safety Car à l'orchestration de saison, ainsi que les limites actuelles entre neutralisation physique V91 et contrôle de course V87 : [V98 — contrat de raccordement](V98/README_V98.md). Cette note est une spécification de travail, pas une fonctionnalité livrée.


## Référentiel central du chantier chronométrique des pilotes

Le document [État central — chronométrie des 18 pilotes](SUIVI/ETAT_CENTRAL_CHRONOMETRIE_18_PILOTES.md) recense les validations, blocages, branches et PR ouvertes. Il distingue les résultats intégrés à `main` des travaux exploratoires non fusionnés. Il fait foi pour éviter les confusions de versions.

## Suivi du projet

Consulter le [tableau de bord horaire](SUIVI/AVANCEMENT_HORAIRE.md) pour l'avancement, les deltas, les livraisons et les tests.

Consulter également le [tableau maître synchronisé des tâches du moteur de course 54 à 67](SUIVI/TABLEAU_MAITRE_COURSE_54_67.md), qui distingue les règles définies des fonctionnalités réellement implémentées et testées.

## Moteur de course événementiel

La livraison additive [V101](V101/README_V101.md) ajoute un point de décision Safety Car à chaque frontière de tour dans une copie du moteur V91. Sans source d'événements, le comportement statique V91 est préservé. Les décisions restent externes et aucune règle de neutralisation ou de relance non validée n'est inventée.


## Plan Safety Car raccordé à la course

La livraison additive [V102](V102/README_V102.md) transforme le plan de transitions V98 validé en état Safety Car actif à chaque frontière de tour du moteur V101. La régression globale GitHub Actions confirme **91 tests réussis** ([run 57](https://github.com/arnorafter/jeu-f1/actions/runs/50647487189)). Les limites physiques non couvertes (compression spatiale, vitesse de Safety Car et géométrie des relances) restent explicitement hors périmètre de cette livraison.


## Safety Car reliée au championnat

La version additive [V103](V103/README_V103.md) relie le résultat V102 à la classification V95 puis aux classements pilotes et constructeurs V96. Chaque Grand Prix conserve la préparation véhicule V92 et la validation pneus V94. La régression CI V103 doit terminer avant validation de cette livraison.


## Données de tableau de bord pour l'interface

La version additive [V104](V104/README_V104.md) expose un contrat JSON déterministe à partir des résultats V103 : classements de chaque GP, championnats pilotes/constructeurs, points, arrêts et événements Safety Car. Ce contrat prépare l'affichage dans la future interface sans recalculer les règles sportives.


## Première interface graphique de saison

La version additive [V105](V105/README_V105.md) ajoute une première interface web responsive pour consulter les championnats, le calendrier, les résultats et les événements Safety Car à partir du JSON V104. Elle est autonome, sans dépendance externe, et n'affiche aucune donnée fictive lorsqu'aucune saison n'est chargée.


## Application installable et hors ligne

La livraison additive [V106](V106/README_V106.md) transforme le tableau de bord en application web progressive : installation depuis le navigateur, icône dédiée, cache hors ligne et mémorisation locale du dernier championnat importé. Les ressources PWA sont hébergées à côté de l'interface V105.


## Classements détaillés par Grand Prix

L'interface [V105](V105/index.html) permet maintenant de déplier chaque Grand Prix et de consulter son classement complet de 18 voitures, les temps, les points et les informations Safety Car. L'amélioration est documentée dans [V107](V107/README_V107.md).


## Vue de gestion « Mon écurie »

L'interface [V105](V105/index.html) inclut désormais un écran interactif permettant de sélectionner une des six écuries et de consulter son rang, ses points, ses départs et les statistiques de ses pilotes. Voir [V108](V108/README_V108.md). Les données proviennent du championnat V104 ; aucune règle de gestion ou caractéristique de voiture n'est modifiée.


## Export du moteur vers l'interface

La version additive [V109](V109/README_V109.md) ajoute le pont d'export atomique entre un véritable résultat de saison V103 et le JSON V104 attendu par l'interface. L'export est validé avant publication et un fichier précédent reste intact si les données sont incohérentes.


## Point d'entrée applicatif de saison

La version additive [V110](V110/README_V110.md) réunit en un seul appel l'exécution d'une saison réellement configurée via V103 et sa publication JSON via V109. Elle ne fabrique pas les paramètres de course. Ce point d'entrée est destiné à être appelé par le futur service web.


## Service web et API du tableau de bord

La livraison additive [V111](V111/README_V111.md) ajoute un serveur web Python sans dépendance applicative, sert l'interface PWA et expose les routes de santé et de lecture du dernier export de championnat. L'interface V105 interroge désormais cette API au démarrage et le service worker ne met pas les réponses API en cache. Le blueprint [Render](render.yaml) décrit le service hébergé. Cette livraison est en lecture seule et n'inclut pas encore la création de partie ni le stockage durable.


### Déploiement Render — actif

Le service web F1 est déployé sur [https://jeu-f1-manager-j9um.onrender.com](https://jeu-f1-manager-j9um.onrender.com), avec l'écran de création à [Nouvelle partie](https://jeu-f1-manager-j9um.onrender.com/new-game). Il suit le dépôt privé `arnorafter/jeu-f1`, branche `main`, avec auto-déploiement activé. Render confirme les builds et déploiements réussis ainsi que les contrôles de santé `/api/health`. Le build restaure les dépendances historiques depuis l'archive versionnée via V116. Les routes de prévalidation du roster, des circuits et des plans moteur V117 sont servies par le même service. Aucune intervention humaine supplémentaire n'est attendue.


## Validation stricte de l'API du tableau de bord

La livraison additive [V112](V112/README_V112.md) renforce les contrôles du service V111 contre les payloads JSON mal structurés et les valeurs numériques non finies. Elle ne modifie aucun calcul de course ni aucune règle sportive.


## Création d'une nouvelle partie — V113

L'écran [Nouvelle partie](V113/README_V113.md) est accessible depuis le tableau de bord et la route `/new-game`. Il permet de nommer la saison, choisir l'écurie dirigée et conserver le calendrier validé de 18 manches. Le brouillon est sauvegardé localement dans le navigateur. La simulation n'est pas encore déclenchée : le prochain raccordement doit construire les plans GP complets à partir des données pilotes, voitures, réglages, pneus et Safety Car avant d'appeler V110/V103.


## Prévalidation de nouvelle partie — V114

L'écran V113 est raccordé au roster V53 officiel via [V114](V114/README_V114.md). Le service vérifie les 18 identités, les six écuries et le calendrier complet avant de conserver le brouillon. Le lancement moteur reste volontairement verrouillé tant que les données techniques de course manquantes ne sont pas présentes et vérifiées.


## Profils géométriques simplifiés — V115

[V115](V115/README_V115.md) ajoute les longueurs et répartitions géométriques des 18 circuits issues du classeur de calibration. Ces profils permettent de développer le moteur sans attendre la certification détaillée de chaque tracé. Ils sont explicitement marqués « géométrie seule » et ne sont pas présentés comme une calibration de course.


## Entrées du moteur V116

[V116](V116/README_V116.md) convertit les profils officiels V53 en objets pilote V51 et les géométries simplifiées V115 en profils de circuit V40. Le blueprint Render restaure désormais les dépendances historiques nécessaires au démarrage du moteur depuis l'archive versionnée, sans installer de dépendances applicatives tierces.


## Constructeur de plans de saison — V117

[V117](V117/README_V117.md) construit les objets `RaceCarV91` et `GrandPrixPlanV103` à partir d'entrées de course complètes et explicites. Il valide les 18 pilotes, le calendrier, les stratégies pneus et les plans Safety Car, puis permet de transmettre les plans à V110/V103. Les tests utilisent des valeurs synthétiques exclusivement comme fixtures ; aucune n'est activée comme défaut de jeu.


## Audit de préparation d'une nouvelle saison — V118

[V118](V118/README_V118.md) expose un audit de préparation sur l'écran Nouvelle partie et via `GET /api/new-game/readiness`. Il vérifie le roster, le calendrier, les profils pilote et la géométrie disponible, puis liste précisément les données encore manquantes pour générer une saison. Il n'ajoute aucun défaut synthétique et ne démarre pas la simulation. La régression intégrée compte désormais 168 tests réussis ([run 50661218242](https://github.com/arnorafter/jeu-f1/actions/runs/50661218242)).


## Lancement protégé d'une saison — V119

[V119](V119/README_V119.md) ajoute le point d'entrée qui transmet 18 plans explicitement fournis à V110/V103 et publie le championnat uniquement après vérification des 18 GP. Il refuse d'écraser une saison déjà publiée. Les tests de bout en bout utilisent des fixtures synthétiques uniquement ; l'écran reste bloqué tant que V118 ne confirme pas la disponibilité des calibrations de production.


## Potentiel statique moteur/châssis — V120

[V120](V120/README_V120.md) embarque les 18 profils de sollicitations normalisées du classeur approuvé du 19/12/2026, recalcule les 108 cellules moteur/châssis/voiture et les compare aux références du classeur. L'API `GET /api/new-game/car-potential?team=Ferrari` renvoie les 18 gains/pertes de l'écurie. Le potentiel statique est désormais disponible, mais ne remplace pas le chrono de base et n'intègre pas encore le pilote ni les réglages. La régression V120 vérifie les 108 cellules.


## Chronométrie pilote reliée au moteur — V330

La calibration figée V318 et les affinités V316 sont maintenant raccordées aux parcours de course V103 et V261 par V319. Le delta chronométrique est appliqué une fois au temps de base ; le gain d'affinité est transmis au moteur V91, qui conserve l'application en trois tiers égaux. Voir [V330](V330/README_V330.md) et le [comparatif chronométrique sur dix GP](V330/COMPARAISON_CHRONOMETRIQUE_10_GP_V330.md).

L'écran de Grand Prix en direct affiche le delta pilote, le gain d'affinité et l'impact net par tour. La validation finale de V330 dépend des workflows GitHub Actions V86 et V295/V296.
