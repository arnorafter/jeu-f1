# V169 — audit des sources de force V40/V41 et contrat dimensionnel

## Conclusion de l'audit des sources originales

Les modules exacts ont été extraits en lecture seule de `F1_Race_Physics_V57_research_package.zip`. Le manifeste de contrôle est dans `source_audit_manifest_v169.json`. Les copies sources exactes et leur SHA-256 sont conservés sur la branche d'audit `v169-source-audit` dans `V169/source_audit/`.

Constats vérifiables :
- V40 expose usure, température, carburant consommé, delta de temps au tour, et indices de demande du circuit.
- V41 expose santé ICE/Turbo/MGU-K/ECU, usure par tour et indice de risque.
- V86 journalise masse carburant, composé, usure/température pneus, delta physique de temps et santé moteur.
- Aucun de ces modules ne fournit couple moteur, puissance, rapport de boîte, rayon de roue, coefficient de friction pneu, charge normale, force de freinage, masse sèche véhicule ou surface de traînée.

Les indices `traction_index` et `braking_index` décrivent une demande circuit, pas une capacité physique. Les deltas de temps V40 ne sont pas convertibles en newtons sans modèle dynamique et données spatiales supplémentaires. La santé moteur V41 n'est ni puissance ni couple. L'usure/température pneus V40 ne constitue pas un coefficient d'adhérence.

## Contrat dimensionnel livré

V169 définit une interface de preuve explicite :
- force motrice au contact : `F = T_wheel / r_effective` (N.m / m = N) ;
- limite longitudinale pneu : `F_max = mu * F_normal` (sans unité × N = N) ;
- force motrice exploitable : minimum des deux.

Cette interface ne lit pas les champs V40/V41 pour inventer les entrées absentes. Elle exige une preuve externe horodatée et sourcée. Les données de test sont marquées `TEST_FIXTURE` et restent inéligibles à la physique d'une course.

## Décision d'intégration

Aucune force moteur ou pneu n'est raccordée à V86 à ce stade. Il manque les grandeurs physiques et les lois de conversion. V168 reste le seul calcul de forces de la chaîne, avec paramètres externes explicites et masse carburant V86 réellement liée.

## Gouvernance
Aucun code V40/V41/V86 modifié. Aucun coefficient gelé, règle, note pilote, valeur moteur/châssis ou mécanique pneus/trafic modifié. Aucune conversion depuis un delta de temps au tour, un indice de santé ou un indice de demande.

## Tests
6 tests dédiés couvrent la matrice de disponibilité, les refus d'inférence, les conversions dimensionnelles, la limitation par adhérence, la provenance des fixtures et l'audit des champs V86.
