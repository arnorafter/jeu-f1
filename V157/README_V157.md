# V157 — contrat de progression intra-tour par voiture

## But
Définir l'entrée manquante entre un moteur de course et le détecteur V92 / résolveur géométrique V155.

## Contrat
Chaque tick doit contenir : voiture, tour, horodatage de session, distance cumulée dans le tour, vitesse, accélérateur, frein et erreur de projection latérale. La grille déclarée contient exactement 18 identifiants uniques.

Le flux est validé avant conversion en `TelemetrySampleV92`. Les horodatages et distances doivent progresser strictement pour chaque voiture et chaque tour. Les données hors circuit, les identifiants inconnus et les valeurs invalides sont rejetés.

## Provenance
`SIMULATION_GENERATED` et `REAL_SYNCHRONIZED_TELEMETRY` restent distincts. La provenance n'est jamais déduite automatiquement.

## Limite importante — intégration runtime non terminée
V86 ne publie actuellement que des chronos et états physiques par tour ; il ne fournit pas de ticks intra-tour. V157 formalise et valide le contrat d'entrée, mais ne prétend pas produire ces ticks depuis V86. Une source de progression événementielle ou des mesures synchronisées réelles doivent encore alimenter ce contrat. Aucun temps de secteur ou mouvement géométrique n'est inventé.

V157 ne modifie aucune caractéristique pilote, coefficient gelé, règle sportive ni version antérieure. La Qualification reste hors périmètre.
