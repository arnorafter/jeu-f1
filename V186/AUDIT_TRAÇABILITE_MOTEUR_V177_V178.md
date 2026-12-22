# V186 — audit de traçabilité du moteur de segmentation V177/V178

**Date : 22 décembre 2026**  
**Statut : audit documentaire et code source — aucune nouvelle mesure publiée**

## Question contrôlée

Retrouver dans le dépôt le code de calcul qui a produit les volumes événementiels de référence V178, afin de reproduire les résultats Canada, Japon et Autriche avant toute extension.

## Sources effectivement retrouvées

### V145 à V147 — allocation physique des signaux aux portions

Les branches historiques suivantes existent sur GitHub :
- `test/v145-australia-brake-throttle`
- `test/v146-australia-full-location`
- `test/v147-australia-centerline-interpolation`
- `test/run-existing-v147-exact-portion`

Le code V145 `f1_brake_throttle_portion_analysis_v145.py` :
- synchronise les échantillons car_data et GPS par horodatage ;
- interpole la position GPS à l'instant de l'échantillon ;
- projette sur les segments de centerline ;
- découpe un intervalle traversant plusieurs portions selon la distance parcourue ;
- alloue chaque intervalle une seule fois ;
- exclut les intervalles télémétriques trop longs (seuil par défaut 0,75 s).

V147 réutilise cette allocation sur les six tours de référence australiens, avec toutes les positions GPS et tous les échantillons car_data originaux. Ce code produit des expositions physiques par portion (temps de frein, accélérateur, vitesse), mais **pas** les six catégories événementielles V177/V178. Il ne constitue donc pas à lui seul le moteur de calcul recherché.

### V177 — code présent, mais uniquement validateur

Le fichier `V177/f1_event_based_six_features_v177.py` est un auditeur de manifeste JSON. Il contrôle :
- les trois circuits et 18 tours attendus ;
- le seuil de 22,222222 m/s² ;
- la cohérence des six catégories ;
- les contrôles RMSE/couverture ;
- les règles de gouvernance.

Il ne lit aucune télémétrie brute, ne construit aucune fenêtre temporelle, ne projette aucun GPS et ne calcule aucun volume. Le vrai moteur de calcul V177 n'est donc pas présent dans le dépôt à ce chemin.

Le manifeste V177 décrit cependant la méthode de référence :
- fenêtre centrée d'environ 1 seconde, durée admise 0,75–1,25 s, aucun trou interne >0,75 s ;
- frein actif si au moins 50 % des échantillons ont brake >0 ;
- séparation freinage fort/moyen au 75e percentile des décélérations positives frein actif, seuil gelé 22,222222 m/s² ;
- portions virage rapide/lent déterminées par la géométrie ;
- accélération sortie de virage : accélération positive et hausse d'accélérateur ≥10 points dans la zone géométrique V174 associée à un rayon <50 m ;
- relance : accélération positive et accélérateur ≥95 % dans la zone associée à un rayon de 50 à 100 m ;
- priorité d'allocation freinage → virage → accélération et partage des intervalles traversant plusieurs portions selon la distance mesurée par vitesse.

La documentation V177 indique explicitement que la définition de sortie de virage était insuffisante, notamment à Silverstone (15,967 m sur six tours). Cette limite était connue avant V178.

### V178 — validateur, pas moteur

Le fichier `V178/f1_seven_circuit_event_validation_v178.py` valide un JSON déjà calculé. Il ne reproduit pas les volumes. Le README et le manifeste V178 décrivent la méthode élargie :
- sortie de virage : accélération positive, accélérateur moyen ≥60 %, dans les 250 m après la portion de virage lent précédente (rayon <80 m) ;
- relance : accélération positive, accélérateur ≥95 %, dans les 120 m après la portion de virage moyen précédente (rayon 80–250 m) ;
- fenêtre centrée, contrôle des trous et priorité d'allocation identiques dans leur principe à V177.

## Comparaison au prototype V183

Le script `V183/v183_event_definition_comparison.py` contient un calcul exploratoire complet. Il reconstruit les événements à partir des flux GPS/car_data et compare deux définitions (strict V177 et large V178). Il n'est pas le moteur original V177/V178 retrouvé : c'est un prototype ultérieur.

Les résultats consignés dans `V183/v183_reproduction_gate.json` confirment l'échec de reproduction des distances d'accélération sur les trois témoins :
- Canada : sortie 2 788 m contre 0 m ; relance 9 639 m contre 5 984,688 m.
- Japon : sortie 4 093 m contre 0 m ; relance 11 647 m contre 3 575,656 m.
- Autriche : sortie 2 186 m contre 1 333,795 m ; relance 10 849 m contre 5 029,746 m.

Les couples pilote/tour et le classeur géométrique ont été contrôlés identiques selon le README V183. Les écarts ne peuvent donc pas être attribués à une sélection différente de ces échantillons ou à un autre classeur ; la divergence reste dans la méthode d'affectation, les fenêtres, les zones post-virage et/ou la projection temporelle.

## Conclusion et action requise

1. Ne pas déclarer V183 reproductible.
2. Ne pas publier les volumes exploratoires des six circuits supplémentaires.
3. Ne pas recalculer les secondes pilotes, notes ou coefficients V4.
4. Retrouver la source exacte ayant généré les manifestes V177/V178 (historique de commits, artefacts de workflow, fichiers locaux de calcul ou pièces jointes de travail). Si elle est irrécupérable, reconstruire une implémentation explicitement nouvelle à partir des spécifications écrites, puis la valider sur les références — sans la présenter comme le code historique.
5. Qualifications reste non commencée.

## Contrôle CI V185 distinct

Le run V185 `51158527688` a échoué avant les tests : import de `openpyxl` manquant dans le workflow. Le workflow a été corrigé pour installer `openpyxl` (commit `9d6a22f0c2e3d563cd52fe9c6fa8d2736e110b8a`). Il faut attendre et vérifier le nouveau run avant de conclure sur la validité V185.

## Périmètre de cet audit

Aucun fichier de données source n'a été modifié. Aucun résultat expérimental n'a été promu, aucun PR fusionné, aucun paramètre gelé modifié.


## Recherche historique complémentaire — branches et PR retrouvées (22/12/2026)

La recherche a été étendue aux 51 branches distantes, à l'historique des commits des répertoires V177/V178 et aux diffs des PR fusionnées.

### Branche et PR V177

- Branche historique retrouvée : `v177-event-based-braking-acceleration`.
- PR #32 : https://github.com/arnorafter/jeu-f1/pull/32 — fusionnée le 22/12/2026.
- Commit de tête historique de la PR : `0c107685d1c655609856128a463abc2129788421`.
- Fichiers V177 effectivement présents dans la PR : workflow CI, README, CSV de résultats, manifeste JSON, script Python de validation et tests.
- Le script `f1_event_based_six_features_v177.py` (blob `ad9d218ca7ee51148c22f83a1947d51108f6dcd9`) ne fait que valider un manifeste JSON : il ne lit aucune source télémétrique et ne calcule aucun événement.
- L'historique du dossier V177 contient cinq commits, tous intitulés « segment braking by measured deceleration and audit six features ». Aucun de ces commits n'ajoute de moteur de calcul. Le diff complet de la PR #32 confirme l'absence de ce moteur.

### Branche et PR V178

- Branche historique retrouvée : `v178-seven-circuit-event-validation`.
- PR #33 : https://github.com/arnorafter/jeu-f1/pull/33 — fusionnée le 22/12/2026.
- Commit de tête historique : `414f8c751ba1be91e203cf18374305834c45b623`.
- L'historique du dossier V178 comporte des commits de validation des 42 enregistrements source, des chemins de provenance, des volumes réconciliés et de la documentation des zones d'accélération.
- Le script Python V178 présent est un validateur du JSON. Le diff de la PR #33 ne contient pas de programme de calcul événementiel.

### Code candidat retrouvé, mais non équivalent

Le script `V174/f1_six_feature_telemetry_exposure_v174.py` (blob `c4029ac50aa5609ce5392f4ddde0336294a3a2c2`) contient une véritable fonction de classification `classify_feature_masks` et un pipeline de traitement GPS/car_data. Mais ses règles diffèrent matériellement de V177/V178 : seuils d'accélération (-15/-4 m/s²), courbure mesurée, seuil de vitesse 160 km/h, accélérateur ≥95 %, mémoire de virage précédente sur 2,5 s et fermeture des trous de 0,45 s. Ce code ne peut donc pas être substitué au calcul V177/V178 ni expliquer ses résultats.

V145 fournit une autre partie réutilisable — projection et allocation des intervalles télémétriques aux portions physiques — mais pas les règles événementielles V177/V178.

## Conclusion renforcée

La branche historique et les PR originales ont bien été retrouvées. En revanche, le moteur qui a généré les résultats V177/V178 **n'a jamais été commité dans ces PR/répertoires** (au vu de leurs diffs et de l'historique de fichiers contrôlés). Il n'est donc pas possible de récupérer un fichier source historique inexistant dans le dépôt. Les seuls éléments récupérables sont les données de référence, leurs manifestes, les définitions écrites et des briques algorithmiques antérieures ou postérieures non équivalentes.

Prochaine action techniquement honnête : reconstruire un moteur versionné à partir de la spécification et le faire reproduire les volumes de référence par circuit et catégorie, en ajoutant des tests de non-régression. Tant que les références ne sont pas reproduites, cette reconstruction reste expérimentale et ne doit pas être présentée comme l'algorithme historique original.
