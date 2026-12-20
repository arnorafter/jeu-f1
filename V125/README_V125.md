# V125 — scénarios Safety Car synthétiques pour la QA moteur

## Frontière historique / jeu

Les événements OpenF1 extraits par V124 restent des observations historiques
en lecture seule dans data/openf1-safety-car-reference-v124.json. Ils ne sont
jamais rejoués comme événements d'une partie, et V125 ne fournit aucun
convertisseur de ces tours historiques vers V98/V102/V103.

Les fréquences, tours de déploiement, tours de rentrée et durées observés
peuvent servir à des comparaisons agrégées ultérieures. Ils ne constituent
ni des probabilités de jeu ni des règles de déclenchement.

## QA moteur synthétique

Le module f1_safety_car_plan_bridge_v125.py crée des scénarios Safety Car
synthétiques et reproductibles à partir d'une graine. Les scénarios varient
d'une graine à l'autre et sont exécutés dans V102 sur les 18 voitures afin
de vérifier le chemin physique déjà pris en charge.

L'échantillonnage uniforme est uniquement un générateur de fixtures de test.
Ce n'est pas une calibration historique, un modèle de fréquence, un réglage
de production ou une fonction appelée par le constructeur de saison.

Le test valide notamment :
- la reproductibilité d'une graine identique ;
- la variation entre graines différentes ;
- l'exécution sur 18 voitures et la conservation des traces physiques ;
- l'absence de mutation de la configuration source ;
- le rejet des courses trop courtes pour les transitions V98 ;
- le fait que la libération des retardataires n'est pas présentée comme un
  comportement physique déjà implémenté.

## Comportement de production restant à concevoir

Un moteur d'incidents autonome devra décider pendant la course si un incident
déclenche une Safety Car, selon l'état de la course et des règles propres au
jeu qui restent à définir et valider. Les historiques pourront comparer des
distributions agrégées, jamais imposer un incident ou un tour à une partie.

V102 active actuellement le drapeau Safety Car dans les effets déjà existants.
La compression du peloton, la vitesse propre de la Safety Car, la géométrie
des dépassements et le réordonnancement physique au restart restent à développer.

## Vérification

Workflow : .github/workflows/v125-safety-car-engine-bridge.yml

- V124 extraction : 4 tests réussis.
- V125 QA moteur : 6 tests réussis, dont une course de 18 voitures exécutée
  sur 20 tours (360 lignes de journal physique).
- GitHub Actions : run 50670829727, conclusion success.
