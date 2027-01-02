# V458 — audit du raccordement cinématique réel V101 → V161 → V377 → V261

Date : 2 janvier 2027

## Verdict vérifié

Le raccordement complet n'est pas encore réalisé. V261 expose un point d'injection optionnel pour un provider, mais `_DEFAULT_DUEL_MOTION_SOURCE` vaut `None` par défaut. Aucun provider automatique n'est enregistré au démarrage d'une course. Les trajectoires publiées par V261 restent donc absentes en fonctionnement normal, même si les modules V161, V377 et les contrôles V393/V404/V452/V453 existent.

## Contrats de code constatés

1. **V101** exécute un appel de physique intégré par tour et publie des `RaceStandingV91` et `PhysicsLedgerV91` de fin de tour. Ses records ne contiennent pas de série intra-tour horodatée de vitesse, accélérateur, frein et progression.
2. **V160** intègre des frames synchronisées fournies par un solveur, sans en fabriquer. Son README confirme explicitement que le solveur source n'est pas raccordé à la course V101.
3. **V161** sait produire une série longitudinale à horloge commune, mais exige un profil local de limites de vitesse et, pour chacune des 18 voitures, accélération, freinage, vitesse maximale et état initial. Son README précise que ces entrées doivent être contrôlées et que les exemples de tests sont synthétiques.
4. **V377** exige des timelines latérales explicites et une limite de vitesse latérale par voiture. Il n'invente pas les trajectoires.
5. **V393/V404/V452/V453** peuvent analyser les trajectoires et dimensions fournies ; ils ne produisent pas le mouvement source.
6. **V261** appelle le provider optionnel à la frontière du tour, mais le provider doit déjà fournir un `MotionRunV161` et les 18 timelines latérales. Ce n'est pas un solveur intégré.

## Entrées manquantes pour une vraie activation

- Profil de vitesse local, stationné sur les centres de voie / géométrie des circuits et cohérent avec chaque configuration du jeu.
- Paramètres longitudinaux par voiture (accélération, freinage, vitesse maximale, réponse), dérivés d'un modèle de performance validé et non de coefficients arbitraires.
- Paramètres latéraux et contraintes de trajectoire/adhérence par voiture.
- État cinématique initial synchronisé des 18 voitures, puis alimentation à chaque pas de temps dans la boucle de course.
- Contrat de progression de la course et traitement des franchissements de ligne, arrêts, neutralisations et changements de stratégie au fil du mouvement.

Les chronos au tour, écarts de classement, notes moteur/châssis et fractions de progression ne sont pas des substituts acceptables à ces séries. Il est interdit de les convertir en accélérations, vitesses ou positions latérales fictives.

## Plan de raccordement fonctionnel

A. Définir et valider les profils de vitesse par circuit à partir de la géométrie existante et d'entrées de performance identifiées.
B. Construire le solveur longitudinal intégré à la boucle live, avec 18 voitures synchronisées et transitions de tour continues.
C. Alimenter V160 avec les frames du solveur, sans adapter des chronos de fin de tour.
D. Alimenter V377 avec des décisions de trajectoire issues de l'état de duel et de l'espace de piste ; aucun offset latéral fixe n'est une trajectoire de course.
E. Publier automatiquement le duel dans V261, puis soumettre chaque intervalle à V393/V404 et au contrôle de limite de piste disponible.
F. Tester les duels intérieur/extérieur, défense, côte-à-côte, abandon d'attaque, franchissement de ligne, pit lane et neutralisation dans la boucle de course réelle.

## Décision de validation

V457 reste une correction réussie du contrat provider (cohérence du numéro de tour). Elle ne vaut pas activation du solveur. Aucun duel réel ne doit être déclaré fonctionnel avant que le flux automatique ci-dessus soit exécuté par une course V101 et que les tests d'intégration démontrent une trajectoire intra-tour produite par le moteur.

Aucun coefficient sportif, dimension validée, barème ou règle utilisateur n'est modifié dans cet audit. Aucun résultat de test synthétique n'est promu en preuve runtime.
