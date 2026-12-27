# V186 — contrôle rapide de la maîtrise du freinage

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## Résultat du contrôle de périmètre

Le moteur six caractéristiques existant ne calcule pas encore de mesure dédiée à la maîtrise du freinage. Sa logique de freinage classe les intervalles en freinage fort/moyen à partir de la décélération et du frein actif. Cette logique relève de la caractéristique 1, « performance freinage ». Aucun indicateur de modulation de pédale ou de qualité de relâchement n'est actuellement consommé par le moteur.

La maîtrise doit donc être isolée de la puissance : le pic de pression et la décélération ne sont pas utilisés comme score de maîtrise.

## Sonde expérimentale ajoutée

Fichiers :
- `V186/braking_mastery_probe_v186.py`
- `V186/test_braking_mastery_probe_v186.py`

Deux mesures exploratoires, calculées sur la trace de pression de frein d'un événement déjà identifié :
1. **Oscillation de pédale** : excès de variation totale par rapport à une montée puis descente monotone entre les niveaux extrêmes.
2. **Monotonie du relâchement** : proportion des pas de pression non croissants après le pic.

La sonde ne produit ni note pilote, ni coefficient, ni gain/perte de temps. Elle n'est pas branchée au moteur de course et ne modifie aucun paramètre gelé.

## Contrôle effectué

Tests de forme synthétique :
- une pression progressive (0 → 100 → 0) donne oscillation 0 et relâchement monotone 1 ;
- une trace avec corrections à pression maximale identique donne oscillation 0,25 et relâchement monotone 0,7143 ;
- les événements trop courts, hors plage 0–100 ou sans freinage sont rejetés.

Ces tests démontrent que la sonde distingue deux formes de commande à pic de frein identique. Ils ne constituent pas une validation sur télémétrie réelle.

## Ce qui reste nécessaire avant validation

1. Rejouer la sonde sur les 18 tours témoins et isoler les événements de freinage avec timestamps continus.
2. Comparer les indicateurs par pilote, circuit et événement, en gardant la performance de freinage n° 1 inchangée.
3. Vérifier la robustesse aux fréquences d'échantillonnage et aux trous de télémétrie.
4. Seulement après ce contrôle, décider si les deux indicateurs sont utiles, comment les agréger et comment les convertir en distance/temps selon la formule pilote déjà retenue.

## Garde-fous

Aucun changement des coefficients V4, des notes des 18 pilotes, des références V178, du seuil 22,222222 m/s², ni des systèmes pneus/trafic gelés. Les qualifications restent hors périmètre.

**Statut : sonde exploratoire et tests synthétiques réalisés ; validation télémétrique réelle et calibration chronométrique non réalisées.**
