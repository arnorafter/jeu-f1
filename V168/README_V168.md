# V168 — bilan des forces longitudinales et liaison carburant V86

## Apport
V168 ajoute un intégrateur longitudinal fondé sur la deuxième loi de Newton. À chaque pas de temps, il calcule séparément :
- force motrice issue d'une commande accélérateur et d'une limite de force motrice fournie ;
- force de freinage issue d'une commande frein et d'une limite fournie ;
- traînée aérodynamique (densité d'air, surface de traînée et vitesse) ;
- résistance au roulement ;
- composante de pente ;
- force nette, accélération, vitesse et distance.

La masse instantanée vaut masse sèche fournie + masse de carburant lue dans le ledger V86 pour la voiture et le tour concernés. C'est le premier couplage causal réel avec un état physique V86 : la consommation de carburant influence l'inertie calculée à chaque frame.

## Frontière de validité
Les forces motrices et de freinage, masse sèche, surface de traînée et résistance au roulement sont des entrées explicites externes. V86 ne fournit pas de couple moteur ou de force aux roues. V40 ne fournit pas de force pneu longitudinale. V168 n'invente donc aucune conversion de santé moteur, usure pneu ou delta de temps en newtons.

Les commandes et l'horloge des frames sont également fournies. Le statut indique : V86_FUEL_MASS_LINKED; DRIVE_BRAKE_AND_RESISTANCE_PARAMETERS_EXTERNAL. Les valeurs de tests sont synthétiques et ne sont pas une calibration F1 réelle.

## Gouvernance
Aucun code V86/V40/V41 modifié. Aucun coefficient gelé, règle, valeur pilote, châssis/moteur, stratégie ou mécanique pneus/trafic n'est modifié. Pas de VSC.

## Tests
4 tests couvrent les 18 voitures, la variation de masse carburant V86, l'équilibre force/masse, le rejet de commandes accélérateur/frein simultanées, les frames incomplètes et le pas de temps irrégulier.
