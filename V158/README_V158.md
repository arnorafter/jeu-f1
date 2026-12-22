# V158 — collecteur de snapshots intra-tour synchronisés

## But
V158 fournit le point d'entrée qui manque entre un moteur de course à pas de simulation et le contrat V157. À chaque instant de simulation, le runtime doit fournir un snapshot contenant les 18 voitures, avec leur distance réelle dans le tour, vitesse, accélérateur, frein et erreur latérale de projection.

## Garanties
- Un snapshot est accepté uniquement s'il contient exactement les 18 identifiants attendus.
- Les 18 mesures partagent le même horodatage : elles sont donc synchronisées.
- Les horodatages globaux doivent progresser strictement.
- La distance doit progresser pour chaque voiture au sein d'un même tour.
- Le retour à une petite distance au début du tour suivant est autorisé.
- Les données sont validées atomiquement : un snapshot invalide n'ajoute aucune voiture.
- La sortie est un ProgressStreamV157, consommable par V92 puis V155/V156.
- La provenance reste explicite : SIMULATION_GENERATED ou REAL_SYNCHRONIZED_TELEMETRY.

## Limite importante — raccordement V86 non encore réalisé
L'audit du fichier V86 montre que simulate_integrated_race_v86 calcule un temps de tour, un état physique et un classement après chaque tour. Il n'expose aucun pas de simulation intra-tour, aucune distance parcourue horodatée et aucune vitesse/commande instantanée. Le collecteur V158 ne peut donc pas être branché honnêtement à V86 sans ajouter d'abord un véritable producteur de sous-états au moteur de course.

V158 n'invente pas ces données et ne les reconstruit pas à partir des temps au tour. Tant que ce producteur n'existe pas, les dépassements V92/V155 restent testables avec des flux synthétiques explicites, mais ne sont pas une fonction active de la course V86.

## Tests
Tests unitaires sur grille 18 voitures : snapshots complets synchronisés, absence de voiture, horodatage non croissant, distance non croissante, remise à zéro au tour suivant, saut de tour et ensemble d'identifiants incorrect.
