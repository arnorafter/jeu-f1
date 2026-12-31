# V372 — règlement sportif : incidents, drapeaux, Safety Car et commissaires

Date de consolidation : 31 décembre 2026  
Statut : règles qualitatives approuvées, première traduction exécutable additive.  
Source : décisions explicites prises avec l'utilisateur dans la conversation du 31/12/2026.

## 1. Drapeaux et neutralisation

| Classe de danger déjà qualifiée | Signal | Safety Car | Effet |
|---|---|---:|---|
| Aucun danger actif | Vert | Non | Course normale |
| Danger limité et localisé | Jaune localisé | Non | Ralentissement et dépassement interdit dans le secteur |
| Danger important | Double jaune | Oui, automatique | Neutralisation et regroupement |
| Arrêt complet requis pour protéger les pilotes ou permettre les secours | Rouge | Non (course arrêtée) | Arrêt de course |

- La pluie, même forte, ne déclenche pas à elle seule un drapeau rouge : les pilotes peuvent continuer à se battre sous la pluie.
- Un accident grave, des débris importants ou des dommages aux infrastructures ne déclenchent le rouge que si l'arrêt complet est nécessaire pour la sécurité ou les secours.
- Petits débris hors trajectoire / danger local limité : jaune local.
- Débris importants ou dangereux sur la trajectoire : double jaune + Safety Car.
- Voiture immobilisée hors trajectoire et sans danger : jaune local. Voiture immobilisée sur la trajectoire ou danger important : double jaune + Safety Car.
- Voiture accidentée encore mobile : elle peut rejoindre les stands sous jaune local si elle peut le faire sans danger ; sinon la classe de danger commande la neutralisation.

La classe de danger est une entrée qualifiée par l'observation de course. V372 n'invente pas de seuil de distance, de vitesse, de taille de débris ou de temps d'intervention.

## 2. Safety Car

- La Safety Car reste en piste jusqu'à résolution de l'incident et sécurisation de la piste ; aucune durée minimale artificielle.
- Dépassement interdit derrière la Safety Car, sauf repositionnement explicitement autorisé par la Direction de course.
- La reprise après Safety Car se fait derrière la Safety Car.
- Si la relance intervient avec moins de 3 tours restant avant la distance prévue, la course est prolongée pour assurer 3 tours de course verte après cette relance. Exemple sur 60 tours : relance au tour 58 → arrivée cible au tour 61 ; tour 59 → 62 ; tour 60 → 63.
- Cette prolongation ne peut être accordée qu'une fois. Une nouvelle Safety Car pendant la prolongation ne déclenche pas une nouvelle prolongation de 3 tours.
- La course ne doit pas se terminer sous Safety Car.

**Cas limite encore bloquant :** si une deuxième Safety Car est toujours active au moment où la cible de prolongation unique est atteinte, les règles « pas d'arrivée sous Safety Car » et « pas de deuxième prolongation » entrent en tension. Aucun départage (par exemple drapeau rouge, attente, ou autre procédure) n'a été validé. V372 expose les deux contraintes, mais n'invente pas de solution ; le cas reste fermé pour la production.

## 3. Drapeau rouge

- Le rouge interrompt la course lorsque l'arrêt complet est requis pour la sécurité ou les secours.
- La reprise après drapeau rouge est un nouveau départ arrêté sur la grille.
- La météo seule, y compris la pluie, n'est pas un motif de drapeau rouge.

## 4. Conduite et batailles en piste

- Défense : un seul changement de trajectoire défensif. Le retour vers la trajectoire normale reste possible s'il ne met pas l'adversaire en danger.
- Interdiction de zigzaguer.
- Interdiction de changer de trajectoire au freinage pour bloquer un adversaire déjà engagé.
- Virage : si l'attaquant intérieur est significativement engagé avant le point de corde, le pilote extérieur doit lui laisser un espace de course utilisable.
- Laisser de l'espace ne signifie pas céder la position ; les deux pilotes peuvent rester côte à côte.
- Le pilote intérieur ne doit pas tasser le pilote extérieur ni le pousser hors piste. Les deux pilotes doivent respecter l'espace de l'autre.
- Aucun pilote ne peut forcer volontairement son adversaire hors piste.
- Après une sortie, le pilote qui rejoint la piste doit éviter de gêner ou mettre en danger les voitures déjà présentes, quitte à perdre des positions.
- Un dépassement acquis hors piste doit être rendu dans les 2 tours suivant la notification de la décision. Sinon : pénalité de 5 secondes.

## 5. Responsabilité des collisions

La Direction de course automatique classe chaque collision dans l'une des catégories :
- Pilote A responsable / pilote B victime ;
- Pilote B responsable / pilote A victime ;
- torts partagés ;
- incident de course si aucune faute causale ne peut être établie.

Les preuves à examiner sont : position relative, trajectoire, engagement du dépassement, freinage, changement de ligne, espace laissé, sortie forcée, réintégration en piste et évitabilité. Le moteur V372 reçoit les infractions causales classifiées par le module d'observation et produit la responsabilité. Il ne prétend pas déduire une faute à partir de données brutes sans seuils validés.

En cas de torts partagés, chaque pilote reçoit une évaluation et une sanction individuelle. Si une faute provoque l'abandon de l'adversaire, une aggravation peut être prise en compte ; aucun supplément chiffré n'a été approuvé. Le champ d'aggravation est donc signalé pour revue dans la classification de gravité.

## 6. Barème des pénalités

| Gravité | Sanction |
|---|---|
| Légère | Avertissement |
| Modérée | 5 secondes |
| Sérieuse | 10 secondes |
| Grave | Drive-through |
| Très grave | Stop & Go de 10 secondes |

- 3 avertissements pour conduite dangereuse déclenchent une pénalité de 5 secondes. Aucun mécanisme de remise à zéro après cette pénalité n'est inventé.
- Les pénalités se cumulent.
- Les pénalités de 5 ou 10 secondes sont purgées au prochain passage aux stands si cela est possible ; sinon elles sont ajoutées au temps final. Le Stop & Go est une obligation de passage aux stands, pas une pénalité à ajouter au cumul des secondes finales.
- Drive-through et Stop & Go doivent être effectués dans les 3 tours verts suivant la notification.
- Safety Car et drapeau rouge suspendent ce délai ; il reprend à la reprise de la course.
- Le non-respect du délai entraîne la disqualification.
- Une faute ayant provoqué l'abandon d'un adversaire peut entraîner une aggravation, sans montant additionnel chiffré à ce stade.

## 7. Pannes, réparations, immobilisation

- Une panne n'entraîne pas automatiquement l'abandon : le pilote peut ralentir, rejoindre les stands en sécurité, tenter une réparation et repartir si le problème est résolu.
- Les réparations sont réalisées uniquement aux stands.
- Si la voiture ne peut pas rejoindre les stands ou ne peut plus circuler en sécurité, le pilote abandonne et immobilise la voiture dans une zone sécurisée si elle peut y accéder.
- La localisation et le danger de la voiture déterminent le drapeau, selon la section 1.

## 8. Enquêtes, notifications et historique

- Toute collision affiche immédiatement « INCIDENT UNDER INVESTIGATION ».
- Décision immédiate si les faits sont évidents ; enquête standard d'un tour, deux tours maximum si elle est complexe.
- La décision officielle affiche les voitures concernées, les responsabilités, le motif et la pénalité.
- Chaque avertissement est signalé immédiatement avec le pilote, le motif et le nombre d'avertissements déjà reçus.
- Les bandeaux sont temporaires ; les décisions doivent rester dans l'historique permanent de la Direction de course. V372 fournit un enregistrement append-only en mémoire et le formateur des bandeaux ; le raccord à la persistance/UI réelle du jeu reste à intégrer.
- Les décisions sont définitives et sans appel.

## 9. Traduction logicielle et limites

Les modules `incident_safety_car_rules_v372.py` et `incident_operations_v372.py` implémentent les tables de décision, le barème, le cumul des seules pénalités de temps, le délai de retour de position, les délais d'enquête (0/1/2 tours), les règles de trajectoire, l'espace en virage, les opérations de panne et les formats de notification. Les seuils de télémétrie non validés sont représentés par des entrées déjà qualifiées, et non par des nombres arbitraires. Le rendu effectif des bandeaux et la persistance durable de l'historique dans l'interface/stockage du jeu ne sont pas encore raccordés.

Non définis par les décisions actuelles : catalogue exhaustif et probabilités de chaque type d'incident, seuil numérique de l'engagement à l'intérieur, seuils physiques de gravité/débris, seuils d'évitabilité, montant précis d'aggravation après abandon, remise à zéro des avertissements après pénalité, et procédure du cas limite de Safety Car pendant la prolongation unique. Ces points restent des portes de validation avant activation complète en production.

V354 reste inchangé et conserve son statut de readiness bloqué tant que ces entrées ne sont pas définies et intégrées.
