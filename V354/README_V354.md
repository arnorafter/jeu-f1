# V354 — readiness gate incidents et Safety Car

## Objet
V354 consolide les exigences approuvées et les capacités techniques déjà livrées avant toute activation de règles de production. Il ne crée aucun incident et ne choisit aucun coefficient.

## Périmètre déjà approuvé
- Tâche 59 : erreurs graduées, sorties de piste, tête-à-queue, abandon ; incidents spectaculaires rares.
- Tâche 60 : déclenchement de la Safety Car selon incidents/débris ; regroupement du peloton et baisse de température des pneus.
- Safety Car uniquement. VSC exclue.

## Capacités techniques existantes
- V126 : contrat d'injection d'observations et de décision SC, sans politique par défaut.
- V127 : contexte du tour précédent (classement, télémétrie physique, arrêts) transmis à une source d'incidents et une politique SC ; contrôle de synchronisation du drapeau SC avec les 18 lignes physiques.
- V87 : machine à états de contrôle de Safety Car (déploiement, file, rentrée, relance) en module isolé.
- V91/V101 : drapeau SC au niveau tour ; effets physiques déjà raccordés, mais pas de compression physique complète du peloton.
- V124 : 7 fenêtres SC physiques explicites sur 5 GP dans 16 sessions 2024 disponibles. Hockenheim et Nürburgring n'ont pas de session correspondante dans cette collecte OpenF1. Données de référence uniquement.
- V125 : scénarios aléatoires synthétiques réservés à la QA, jamais à la production.

## Bloquants de production
1. Taxonomie exploitable des erreurs/incidents et définition de « spectaculaire ».
2. Probabilités/fréquences ou conditions déterministes par type et contexte.
3. Niveaux de gravité et conséquences exactes : perte de temps, dégâts, abandon.
4. Règle de déclenchement SC à partir des incidents et débris.
5. Durée, conditions de rentrée et procédure de relance.
6. Mise en œuvre physique du regroupement, de la vitesse de file et de l'ordre de relance.

Aucune de ces valeurs ne doit être extrapolée des scénarios QA V125 ni des sept fenêtres historiques V124. Le petit échantillon 2024 n'est pas une calibration suffisante et ne fixe pas une probabilité de jeu.

## Livraison V354
Le module `incident_policy_readiness_v354.py` produit un rapport structuré et bloque explicitement la production tant que les exigences critiques ne sont pas spécifiées. Les tests vérifient que l'exclusion VSC et les interfaces existantes ne sont pas confondues avec une politique de production.

Tests :
```bash
PYTHONPATH=V354 python -m unittest discover -s V354 -p "test_*.py" -v
```
