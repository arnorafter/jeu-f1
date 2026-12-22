# V166 — contrat de liaison entre V86 et le flux de mouvement

## Objectif
V166 pose un contrat strict entre une course V86 et un flux intra-tour issu du solveur de mouvement V161, converti par V165 en snapshots V158/V157.

## Contrôles effectués
- Exactement les 18 mêmes identifiants de voitures.
- Longueur de circuit identique à la distance de tour déclarée par V86 (tolérance maximale 0,5 m).
- Provenance de mouvement explicitement simulée ; aucune conversion en télémétrie réelle.
- Conservation du flux horodaté complet, sans reconstruire positions, vitesses, accélérateur ou frein depuis les temps de V86.

## Limite fondamentale — lien non causal
Le moteur V86 actuel ne calcule pas d'accélération, de freinage, de vitesse instantanée ni de distance parcourue au cours du tour. Il calcule un temps de tour et met à jour pneus, carburant et composants moteur en fin de tour. Les paramètres dynamiques de V161 sont fournis séparément.

V166 lie donc les deux résultats au même contexte de grille et de circuit, mais ne prétend pas que les deux horloges sont synchronisées ni que les états V161 résultent de la physique V86. Le statut retourné est explicitement `EXTERNAL_PARAMETERIZED_MOTION_NOT_NATIVE_V86_PHYSICS`.

La prochaine vraie étape de couplage nécessitera d'ajouter au modèle de course des états dynamiques physiques (force longitudinale, accélération/freinage, vitesse, distance, commandes) et une intégration à pas de temps. Aucune valeur manquante ne sera déduite des chronos de référence. Aucun paramètre gelé pneus/trafic, règlement ou coefficient n'est modifié ici.

## Tests
4 tests couvrent la liaison avec une grille de 18 voitures, le rejet d'une longueur de circuit incohérente, le refus de provenance usurpée et le rejet d'une grille incomplète.
