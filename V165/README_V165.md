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


## Complément V375 — offset latéral signé
`record_motion_run_v165` accepte désormais le paramètre optionnel `lateral_profiles_by_car`. Lorsqu'il est fourni, il doit contenir exactement les 18 voitures et chaque profil doit avoir la même longueur de tour que le mouvement V161. L'offset signé évalué à la distance courante est copié dans `RuntimeCarStateV158.lateral_offset_m`, puis conservé dans les ticks V157.

Sans profils, le champ reste `None` : aucune position latérale n'est inventée. Le solveur longitudinal V161 reste inchangé. Les offsets doivent être fournis par une source de trajectoire validée ; ce pont ne choisit pas les trajectoires et ne certifie pas encore le sens de circulation des lignes centrales.
