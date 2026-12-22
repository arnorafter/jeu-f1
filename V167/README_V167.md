# V167 — fondation du runtime cinématique à pas de temps

## Livré
V167 exécute la course V86 et enrichit le flux cinématique V161 avec :
- accélération longitudinale calculée par différence finie entre deux vitesses successives ;
- distance absolue reconstruite par intégration trapézoïdale des vitesses fournies, sur les horodatages du flux de mouvement ;
- compteur de tours franchis calculé depuis cette distance absolue ;
- contrôles stricts de grille (18 identifiants identiques à V86), circuit, horodatages, valeurs finies et commandes.

Le résultat expose, pour chaque voiture et chaque frame : distance, vitesse, accélération, accélérateur, frein, erreur latérale et tours complétés.

## Limite importante — pas encore un couplage causal V86
V86 continue de calculer ses temps au tour et ses états pneus/carburant/moteur au niveau du tour. V161 fournit toujours le mouvement à partir d’un profil de vitesse de piste et de paramètres dynamiques explicites. V167 ne transforme pas les deltas de V40/V41 en forces ou accélérations : aucune loi validée ne permet de le faire aujourd’hui.

Les deux horloges restent donc indépendantes (INDEPENDENT_PARAMETERIZED_MOTION_CLOCK) et le résultat porte explicitement NO_CAUSAL_V86_FORCE_TYRE_OR_ENGINE_COUPLING. Aucun chrono V86 n’est utilisé pour reconstruire une trajectoire ou une vitesse. Les paramètres V161 utilisés en test sont des fixtures synthétiques, pas une calibration F1 réelle.

## Ce que V167 ne modifie pas
Aucun code V86/V40/V41 modifié. Aucun règlement, coefficient, note pilote, valeur châssis/moteur, modèle pneus/trafic ou stratégie gelée modifié. Pas de VSC.

## Tests
4 tests dédiés : grille complète, accélération calculée depuis les vitesses, rejet d’une frame incomplète et rejet d’une horloge non monotone.
