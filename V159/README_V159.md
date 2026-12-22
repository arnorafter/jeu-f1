# V159 — intégration de bout en bout du duel géométrique

## Objet
V159 ajoute une régression d'intégration explicite sur la chaîne :
V158 (snapshots synchronisés de 18 voitures) → V157 (flux intra-tour) →
V92 (détection au point d'entrée) → V155 (résolution par ordre de passage
à l'entrée et à la sortie).

## Scénarios testés
- Dépassement géométrique complété : la voiture initialement derrière franchit
  la sortie avant la voiture initialement devant.
- Défense réussie : l'ordre d'entrée est conservé à la sortie.
- Les 18 voitures sont présentes à chaque snapshot et partagent le même temps.
- Les échantillons sont générés explicitement pour le test et portent la
  provenance SIMULATION_GENERATED.

## Portée et limites
Ces scénarios sont des fixtures synthétiques déterministes. Ils valident le
raccord logiciel entre collecteur, flux, détecteur et arbitre géométrique ;
ils ne constituent ni une simulation physique complète, ni une validation
sur données GPS, ni une preuve de fréquence réaliste des dépassements.
V86 ne produit toujours pas les sous-états intra-tour nécessaires. Le
raccordement au moteur de course réel reste une étape séparée.

Les gains de dépassement conservent le statut MODEL_ESTIMATE_NOT_EMPIRICAL.
Aucune caractéristique pilote gelée ni aucun coefficient de temps au tour
n'est modifié. Qualification reste hors périmètre.
