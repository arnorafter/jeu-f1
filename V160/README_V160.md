# V160 — pont cinématique physique vers la télémétrie intra-tour

## Ce que V160 raccorde
V160 reçoit des états instantanés synchronisés fournis par un solveur de mouvement véhicule :
- vitesse de chaque voiture ;
- accélérateur et frein ;
- erreur latérale de projection sur le tracé ;
- horodatage de session commun aux 18 voitures.

Il intègre la progression avec la règle trapézoïdale :
`distance += (vitesse_précédente + vitesse_courante) / 2 × Δt`.
La progression cumulée est convertie en compteur de tour individuel et distance dans le tour, puis adaptée au format consommé par V92. Les voitures peuvent donc franchir des tours à des instants différents.

## Garanties
- exactement 18 voitures par frame synchronisée ;
- horodatages strictement croissants et intervalle maximal de 0,75 s ;
- vitesses positives et commandes dans [0,100] ;
- accélérateur et frein non actifs simultanément dans un même échantillon ;
- compteur de tour individuel dérivé de la distance intégrée, jamais du classement ou du chrono de fin de tour ;
- provenance SIMULATION_GENERATED explicite ;
- aucun profil de vitesse, accélérateur, frein ou erreur latérale n'est inventé par ce pont.

## Limite de raccordement — importante
V160 est le pont cinématique et l'adaptateur vers V92. Il ne constitue pas encore le solveur de mouvement qui doit fournir les vitesses/commandes à chaque pas. L'audit V86 montre que V86 ne fournit que des temps et états physiques par tour ; V40/V41 y sont appelés une fois par tour. V115 ne fournit que longueur et pourcentages de catégories de portions, pas la géométrie locale ni les profils vitesse/accélération.

En conséquence, V160 est testable et opérationnel dès qu'un solveur de mouvement fournit les frames. Il n'est pas encore connecté à la boucle de course V86 et ne permet pas de déclarer les dépassements actifs dans le jeu. Il serait incorrect de fabriquer les vitesses à partir du chrono moyen ou de répartir arbitrairement la longueur du tour.

## Validation logicielle
La campagne CI V160 couvre l'intégration trapézoïdale, les compteurs individuels, le passage de ligne, les contrôles de cohérence et la conversion vers V92.

## Prochaine étape nécessaire
Développer le solveur longitudinal / latéral par pas de temps à partir de paramètres physiques de véhicule et de la géométrie détaillée du circuit, puis l'appeler depuis la course V86. Il faudra des entrées versionnées : masse, limites d'accélération/freinage, puissance/traction, adhérence, courbure et coordonnées du tracé. Les valeurs non présentes dans les sources ne doivent pas être devinées.

Les six caractéristiques directes de temps au tour, leurs coefficients gelés et les résultats antérieurs ne sont pas modifiés. Qualification reste bloquée tant que le couple attaque/défense/dépassement n'est pas validé.
