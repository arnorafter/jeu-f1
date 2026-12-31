# V373 — chapitre sportif : incidents, pénalités et direction de course

Date de consolidation : 31 décembre 2026  
Statut : moteur raccordé à la course live V261, seuils numériques gelés pour la calibration de jeu, CI d'intégration en cours de validation.  
Principe : génération reproductible à seed identique ; aucun incident ne dépend d'une décision cachée ou d'une donnée future.

## 1. Probabilités de base

Les probabilités sont des taux de jeu par voiture et par tour, et non des statistiques revendiquées sur la F1 réelle.

| Événement | Probabilité de base / voiture / tour |
|---|---:|
| Erreur de pilotage sans sortie | 0,180 % |
| Sortie de piste | 0,065 % |
| Tête-à-queue | 0,010 % |
| Défaillance mécanique | 0,0035 % |
| Contact en lutte rapprochée | 0,010 % par paire admissible |

Les événements individuels sont mutuellement exclusifs par voiture et par tour. Un seul contact au maximum est généré par tour. Les accidents spectaculaires restent donc rares.

### Modificateurs de risque

Le taux de base est multiplié par les facteurs suivants, puis plafonné entre 0,50 et 3,50 :

| Facteur | Seuil | Multiplicateur |
|---|---|---:|
| Usure pneus | ≥ 75 % | × 1,45 |
| Usure pneus critique | ≥ 88 % | × 2,00 |
| Risque moteur | ≥ 0,60 | × 1,35 |
| Risque moteur critique | ≥ 0,80 | × 1,80 |
| Pluie | ≥ 0,40 | × (1 + 0,75 × intensité) |
| Trafic | ≥ 0,60 | × 1,30 |
| Compétence équipe | référence 70/100 | × (1 + (70 − note) × 0,003) |
| Variabilité de rythme | toute valeur | × (1 + min(0,50 ; variabilité × 0,10)) |

Les intensités météo, trafic, usure et risque moteur sont bornés dans [0 ; 1]. Une météo pluvieuse augmente le risque mais ne déclenche jamais à elle seule un drapeau rouge.

## 2. Conséquences des incidents

| Événement | Perte immédiate | Dommage persistant | Abandon |
|---|---:|---:|---:|
| Erreur corrigée | 1,5 à 3,5 s | Aucun | Aucun |
| Sortie de piste | 3 à 7 s | Aucun | Aucun |
| Tête-à-queue | 8 à 15 s | +0,25 s/tour pendant 2 tours | 2 % × facteur de risque |
| Collision | 10 à 25 s | +0,75 s/tour pendant 4 tours | 12 % ; carambolage rare : 1,5 % des collisions, deux abandons |
| Défaillance mécanique | 12 à 30 s | +0,80 s/tour pendant 4 tours | 18 % × facteur de risque |

Les effets sont appliqués dans la boucle physique V373 : perte de temps sur le tour courant, dommage sur les tours suivants, retrait effectif des voitures abandonnées et disqualifiées des tours suivants, classement final DNF/DSQ. Les voitures retirées ne continuent pas à participer à la simulation. Les dommages persistants peuvent être réparés au prochain passage aux stands ; aucune réparation n'est effectuée en piste. Sans passage aux stands, le dommage dure pendant le nombre de tours indiqué.

## 3. Détection des luttes et responsabilité

- Une paire n'est admissible à un contact que si les voitures sont adjacentes au classement chronométrique et séparées de **0,65 s maximum**.
- Un écart chronométrique seul ne constitue jamais une preuve de faute.
- Sans faute causale observée : incident de course, aucune pénalité de collision.
- Une erreur de pilotage observée sur le même tour et impliquant un des deux pilotes peut établir la responsabilité.
- Un pilote fautif : Drive-through.
- Deux fautes causales : torts partagés, 10 secondes à chacun.
- Si une faute provoque l'abandon de l'adversaire, la sanction du pilote responsable est aggravée d'un niveau jusqu'au Stop & Go de 10 secondes. En torts partagés, l'aggravation est évaluée séparément pour chaque pilote ; le pilote qui abandonne lui-même n'est pas aggravé pour son propre abandon.
- Un carambolage déclenchant le rouge est classé très grave ; chaque pilote dont la faute causale est établie reçoit un Stop & Go de 10 secondes.
- Le contact et les dommages restent enregistrés même lorsqu'aucune faute n'est établie.

**Limite instrumentale explicite :** le moteur de course V261 expose actuellement des écarts au tour, pas une télémétrie latérale continue ni les positions exactes à l'apex. Le seuil 0,65 s est donc un proxy de lutte rapprochée, pas une mesure de chevauchement intérieur/extérieur. Le moteur n'attribue pas une faute de trajectoire ou de non-respect de l'espace sur la seule base de ce proxy. Les fonctions de règle V372 sur zigzag et espace en virage restent disponibles, mais leur déclenchement automatique exige le futur flux de télémétrie intra-tour V157/V164 et des fenêtres géométriques validées pour le circuit.

## 4. Drapeaux et neutralisation

| Situation | Drapeau / décision |
|---|---|
| Erreur corrigée, sans danger persistant | Vert |
| Sortie localisée | Jaune local |
| Tête-à-queue | Double jaune + Safety Car |
| Collision | Double jaune + Safety Car |
| Défaillance avec abandon / voiture immobilisée | Double jaune + Safety Car |
| Carambolage à deux abandons | Rouge |

- Jaune local : perte de temps du pilote impliqué ; pas de Safety Car.
- Safety Car : 2 tours de dégagement pour spin / défaillance avec abandon, 3 tours pour collision. Un nouvel incident important prolonge la fenêtre jusqu'à sa résolution.
- Sous Safety Car, les écarts sont réellement comprimés : **35 % de l'écart antérieur est conservé par tour de neutralisation**, avec un intervalle chronométrique minimal de **0,25 s** entre voitures en piste. Aucun dépassement sur piste n'est possible sous Safety Car ; un changement de position résultant d'un passage aux stands reste possible.
- Retrait de la Safety Car dès que la fenêtre de dégagement est terminée ; aucune durée minimale supplémentaire.
- Reprise en piste derrière la Safety Car.
- La grille de départ et la grille de reprise après rouge conservent l'ordre des positions avec un intervalle chronométrique simulé de 0,25 s.
- Le drapeau rouge suspend le tour de course : ce tour n'est pas consommé. Les voitures concernées abandonnent, puis le même tour reprend par départ arrêté sur la grille.
- La pluie seule ne produit jamais de drapeau rouge.

## 5. Distance de course et fin sous Safety Car

- Si la reprise derrière Safety Car intervient avec moins de 3 tours programmés restant, la cible devient le tour de reprise + 3 : trois tours verts après la reprise.
- Cette extension de trois tours n'est accordée qu'une fois.
- Si une autre Safety Car est active à la cible après utilisation de l'extension, la cible est retenue tour par tour jusqu'au retrait de la Safety Car ; la course se termine ensuite sur un tour vert. Aucun deuxième bloc de trois tours n'est ajouté.
- Il est donc impossible de recevoir le drapeau à damier sous Safety Car.

## 6. Pénalités et commissaires

| Gravité | Sanction | Effet de course |
|---|---|---|
| Légère | Avertissement | Compteur pilote |
| Modérée | 5 secondes | Prochain arrêt aux stands, sinon temps final |
| Sérieuse | 10 secondes | Prochain arrêt aux stands, sinon temps final |
| Grave | Drive-through | Passage simulé, perte de 20 s |
| Très grave | Stop & Go de 10 s | Passage simulé, perte de 10 s |

- Trois avertissements cumulés déclenchent 5 secondes. Le compteur ne se remet pas à zéro pendant le Grand Prix ; chaque nouveau groupe de trois avertissements déclenche une nouvelle pénalité de 5 secondes.
- Les pénalités de temps de 5/10 secondes sont ajoutées au prochain passage aux stands si disponible, sinon au temps final.
- Drive-through et Stop & Go sont purgés au plus tard au troisième tour vert après notification. Le moteur les exécute comme un passage de pénalité distinct, sans changement de pneus combiné.
- Safety Car et drapeau rouge suspendent le compteur des tours verts.
- Une pénalité de passage encore non purgée à l'arrivée entraîne la disqualification.
- Les pénalités se cumulent.

## 7. Enquêtes et décisions des commissaires

- Faits causaux établis (un ou deux responsables identifiés) : décision immédiate.
- Collision sans faute immédiatement démontrable : enquête d'un tour.
- Carambolage déclenchant un drapeau rouge sans faute immédiatement démontrable : enquête complexe de deux tours maximum.
- À l'échéance, la décision par défaut est « incident de course » sans pénalité si aucune faute causale supplémentaire n'est établie.
- Toute enquête affiche immédiatement « INCIDENT UNDER INVESTIGATION », puis un bandeau de décision avec les pilotes, le résultat, le motif et les sanctions éventuelles.
- Les décisions sont définitives et sans appel. Une enquête encore ouverte à l'arrivée est clôturée comme incident de course sans pénalité si aucune faute n'a été démontrée.

## 8. Historique et affichage client

La page de course V261 affiche maintenant :
- un bandeau temporaire de direction de course pour incident, pénalité, Safety Car, jaune local, double jaune et drapeau rouge ;
- un panneau permanent avec l'état du drapeau, Safety Car, drapeau rouge et motif courant ;
- l'historique des incidents ;
- les avertissements et pénalités en cours ;
- l'historique permanent des sanctions émises, purgées, ajoutées au temps final ou transformées en disqualification ;
- l'état FINISHED / RETIRED / DISQUALIFIED dans le classement.

Les bandeaux disparaissent après 6,5 secondes ; les historiques restent visibles dans la page et dans l'état de session.

## 9. Intégration technique

- `V373/incident_policy_v373.py` : taux, modificateurs, classification, drapeaux, sanctions et compression Safety Car.
- `V373/incident_enabled_race_engine_v373.py` : boucle physique, dommages, abandon, disqualification, drapeau rouge, reprise et distance de course dynamique.
- `V261/live_race_session_v261.py` : génération des incidents à partir du dernier tour terminé, application des pénalités, historique et diffusion à l'interface.
- `V261/race.html` : panneau de direction de course, bandeaux et historiques.
- Les versions historiques V101, V261 et V354 restent intactes sur `main`; les intégrations V373 sont additives dans la branche de livraison.

## 10. Conditions de clôture

La clôture de production exige le succès de la CI V373 sur :
1. tests numériques déterministes ;
2. vraie course 18 voitures ;
3. pause drapeau rouge et reprise sur grille ;
4. abandon physique et classement DNF ;
5. Safety Car, compression, reprise et extension unique ;
6. interface HTTP et bandeaux ;
7. non-régression V261/V111.

Aucun statut de clôture complète n'est revendiqué tant que la dernière exécution CI n'a pas confirmé ces tests sur le dernier commit.
