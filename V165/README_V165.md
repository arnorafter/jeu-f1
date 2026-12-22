# V165 — producteur de flux de mouvement intra-tour

## Objectif
V165 raccorde le moteur de mouvement à pas de temps V161 au collecteur synchronisé V158. Chaque frame commune de V161 devient un snapshot V158 contenant les 18 voitures, avec horodatage, distance dans le tour, vitesse, accélérateur, frein et erreur latérale.

## Fonctionnement
- Consomme uniquement les frames réellement émises par V161.
- Vérifie les 18 identifiants à chaque instant et conserve l'horodatage commun.
- Convertit le retour de la distance modulo circuit en incrément de numéro de tour lorsqu'un franchissement est observé.
- Enregistre atomiquement chaque snapshot via V158 et produit un ProgressStreamV157.
- La provenance reste SIMULATION_GENERATED ; V165 refuse de présenter les sorties V161 comme de la télémétrie réelle.

## Limite à ne pas masquer
V161 est un solveur de mouvement paramétré (profil de vitesse du circuit, accélération/freinage, vitesse maximale et temps de réponse). Ses résultats sont donc une simulation explicite, pas une télémétrie OpenF1 et pas encore le mouvement natif de V86. V86 ne publie aujourd'hui que des résultats physiques par tour ; ses chronos ne sont jamais utilisés pour fabriquer des positions intra-tour.

V165 ferme donc la chaîne producteur V161 → V158 → V157. Le flux peut ensuite alimenter V164 (V92/V155) avec sa provenance simulée clairement conservée. Le raccordement direct du pas de temps au moteur physique V86 reste un chantier distinct : il nécessitera que V86 expose ses propres états dynamiques au cours du tour, sans modifier les règles ni les coefficients gelés.

## Tests
5 tests couvrent la conversion synchronisée, les 18 voitures, le franchissement réel de ligne, le rejet d'une frame incomplète, le refus de provenance usurpée et le rejet d'un run vide.
