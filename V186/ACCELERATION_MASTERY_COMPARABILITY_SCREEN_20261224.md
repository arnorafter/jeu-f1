# Critère 6 — premier écran de comparabilité des remises de gaz

Date : 24 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Objet

Poursuivre l'analyse du critère « maîtrise accélération » sans produire de score pilote ni de conversion chronométrique. Le but de cette étape est de vérifier si les événements détectés peuvent être comparés selon leur position sur le circuit, leur vitesse d'entrée, leur rapport et leur état DRS.

## Données et méthode

- 18 tours témoins : 6 à Bahreïn, 6 à Silverstone et 6 à Spa.
- Sources : flux GPS et car_data archivés dans `V186/braking_mastery_spatial_test/raw_location_and_car_data.json`, centerlines TUMFTM.
- Détection conservée : transition brute throttle <20 % vers ≥20 %, fin au premier échantillon médian (3 points) ≥95 %, durée de 0,2 à 3 s, frein nul sur toute la fenêtre, trous GPS ≤0,75 s.
- Réimplémentation JavaScript indépendante et allégée pour ce criblage : centerline sous-échantillonnée (un point sur quatre), alignement ICP avec quatre rotations initiales et huit itérations. Ce n'est pas l'exécution du script Python/SciPy de référence et ce résultat n'est pas un replay officiel.
- Les valeurs de rapport et de DRS sont les états échantillonnés au début de la remise de gaz.

## Résultats du criblage

| Circuit | Tours | Événements candidats | Vitesse d'entrée min–max (km/h) | Rapports représentés | DRS observé |
|---|---:|---:|---:|---|---|
| Bahreïn | 6 | 37 | 67–220 | 2 à 6 | code 8 : 37 |
| Silverstone | 6 | 28 | 88–242 | 3 à 6 | code 8 : 28 |
| Spa | 6 | 33 | 62–261 | 2 à 7 | code 9 : 33 |

- Couverture car_data synchronisée par tour : 97,67 % au minimum, jusqu'à 100 % dans ce criblage.
- L'ajustement spatial simplifié présente une erreur RMS maximale de 9,73 m sur les 18 tours. Cette précision ne suffit pas à certifier l'homologie événement par événement.
- Les vitesses d'entrée couvrent de larges plages et plusieurs rapports sont représentés sur chaque circuit. Le simple regroupement dans un rayon de 100 m ne garantit donc pas des conditions comparables.
- Le code DRS est constant à l'intérieur de chaque circuit dans cet échantillon. Il ne permet pas, à lui seul, de distinguer des états DRS réellement comparables entre circuits ; il faut décoder la sémantique des valeurs OpenF1 et examiner le contexte temporel.

## Conclusion

Ce premier écran confirme que les événements sont détectables, mais ne valide pas leur comparabilité. Il ne permet pas encore de mesurer la qualité de dosage de l'accélérateur ni de comparer les pilotes.

Le prochain calcul doit former des groupes de passages homologues sur un même circuit, en imposant simultanément :
1. une zone spatiale commune calculée sur la projection GPS ;
2. une tolérance de vitesse d'entrée explicitement testée (plusieurs sensibilités, sans fixer arbitrairement un seuil définitif) ;
3. le même rapport ou un groupe de rapports justifié ;
4. un état DRS décodé et identique ;
5. une erreur de projection GPS maximale contrôlée pour chaque événement ;
6. plusieurs tours distincts dans chaque groupe.

Les sensibilités de zone (100, 150 et 200 m) et de vitesse devront être comparées. Si aucun groupe ne contient assez de passages distincts, le résultat sera « données insuffisantes », sans assouplissement opportuniste des seuils.

**Statut du critère 6 : NON VALIDÉ.** Aucun score pilote, classement ou gain en secondes calculé. Aucun coefficient V4, note pilote ou paramètre gelé modifié.
