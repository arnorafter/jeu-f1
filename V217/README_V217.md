# V217 — registre des incidents observés au départ

## Périmètre livré

V217 fournit un registre strict pour les incidents de départ explicitement observés et transmis par une source externe. Chaque observation conserve un identifiant d'événement, un code source, un horodatage, les voitures concernées, la provenance et un détail textuel.

Le module :
- vérifie que le contexte de départ V210 couvre exactement les 18 voitures de la grille V187 ;
- refuse les identifiants d'événement dupliqués, les timestamps non numériques/non finis/négatifs, les codes ou sources vides et les voitures inconnues ;
- trie les observations par horodatage, puis par identifiant stable ;
- conserve les faits sans déduire une cause, une gravité, une responsabilité ou un effet sportif.

## Limite volontaire

La spécification approuvée de la tâche 54 mentionne des incidents possibles, mais aucune taxonomie exhaustive, probabilité de génération, matrice de conséquences ou pénalité associée n'a été validée. V217 ne génère donc aucun incident et n'applique ni pénalité, ni abandon, ni tour supplémentaire, ni neutralisation. Les champs libres restent des faits fournis par une source, pas des catégories réglementaires inventées.

Les règles déjà approuvées de V210 (tour de formation, séquence de départ, bandes de réaction, faux départ et pénalité) ne sont pas modifiées. V217 ne modifie pas V210/V211/V95.

## Tests

Les 13 cas de test couvrent l'enregistrement trié, la conservation de la grille, l'absence d'effet automatique, le registre vide, les identifiants dupliqués, les voitures inconnues, les horodatages invalides, les collections de voitures mal formées et le contrôle de couverture des 18 voitures.
