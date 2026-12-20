# V98 — chantier de raccordement Safety Car à l'orchestration de saison

## Statut
**Spécification technique en cours — aucune intégration V98 n'est déclarée livrée.**
Cette note documente le prochain raccordement utile à réaliser sur `main`. Elle ne change aucune règle sportive, aucun coefficient, aucune valeur validée et ne remplace aucune version historique.

## État vérifié dans le dépôt
- V87 fournit la machine à états de la Safety Car : déploiement, formation de file, décision explicite concernant les retardataires, rentrée et reprise.
- V89 adapte les compteurs individuels de tours et la progression fractionnaire au contrôleur.
- V91 produit des snapshots individuels à l'horloge du leader et expose `RaceControlSessionV91`.
- V91 utilise actuellement `RaceConfigV91.safety_car_laps` comme liste d'entrées statiques. Le drapeau Safety Car influe sur les conditions physiques de tour.
- V97 exécute V95/V93/V91 sur chaque Grand Prix, puis V96 agrège les classements. Il ne crée ni ne pilote de session Safety Car et ne journalise pas ses transitions.

## Objectif du prochain incrément de code
Créer une couche non destructive qui relie une session de contrôle à une manche de saison, sans prétendre à une neutralisation dynamique tant que le moteur ne permet pas de suspendre/reprendre proprement l'avancement des voitures.

### Contrat fonctionnel à respecter
1. Le plan Safety Car d'un GP doit être explicite et validé avant simulation ; aucune intervention aléatoire ni règle implicite.
2. Les événements doivent référencer un snapshot V91 authentique (18 voitures, compteurs individuels), pas des positions ou tours inventés.
3. Les transitions autorisées sont strictement celles de V87 : `GREEN → DEPLOYED → QUEUED → SC_IN_THIS_LAP → RESTARTED`.
4. La libération des retardataires reste une décision booléenne explicite fournie par le plan ou l'utilisateur du moteur ; aucun automatisme n'est ajouté.
5. Les événements doivent être ordonnés et conservés dans le résultat de manche et dans le journal de saison.
6. La validation doit refuser les tours hors distance, les transitions illégales, les doublons d'événements et les snapshots incomplets.
7. Le résultat doit distinguer clairement le drapeau Safety Car appliqué à la physique V91 et les transitions du contrôleur V87. Ne pas présenter le contrôle post-simulation comme une neutralisation physique en temps réel.
8. Aucun VSC, aucune géométrie de piste, aucune vitesse spatiale, aucune règle de dépassement ou procédure sportive nouvelle.

## Tests d'acceptation requis avant de déclarer le raccordement terminé
- GP sans Safety Car : résultat strictement identique au parcours V97 actuel.
- GP avec Safety Car : événements enregistrés dans l'ordre et associés aux snapshots V91 sélectionnés.
- Libération activée/désactivée : décision explicite conservée dans le journal.
- Rejet des séquences illégales, tours invalides et snapshots incomplets.
- Saison de 18 GP : aucun effet sur le nombre de classements, les points, les égalités, ni les totaux pilotes/constructeurs.
- Régression complète existante V86 à V97 inchangée et réussie dans GitHub Actions.

## Limite importante à résoudre avant une véritable Safety Car dynamique
Le moteur V91 calcule actuellement une manche complète à partir d'une liste statique de tours neutralisés. Le contrôleur V87 est appelé sur des snapshots déjà produits. Cela ne permet pas encore au contrôleur de déclencher, former, maintenir et lever la neutralisation au cours de la simulation, ni de modifier en direct l'ordre de course ou la reprise. Un vrai raccordement dynamique nécessitera un point de contrôle dans la boucle de simulation V91, avec conservation du déterminisme et sans changer les coefficients physiques validés.

## Gouvernance et prochaine action
Ne pas modifier V87/V91/V97 en place. Créer une nouvelle version additive V98 avec son module, ses tests et son journal. Première étape : exposer un point d'injection événementiel dans un moteur versionné, puis prouver le comportement sur une manche déterministe avant de le brancher à V97. Toute règle sportive manquante doit être demandée à validation plutôt que déduite.
