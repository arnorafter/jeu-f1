# V276 — lancement de saison avec carburant par Grand Prix

V276 relie le calcul V275 au vrai chemin d'exécution de saison V110/V103 et à l'export V109.

## Entrées obligatoires
- `season` : toutes les entrées V117 explicites, ou les entrées V257 si l'IA rivale est activée ;
- `race_fuel` : exactement 18 manches dans l'ordre officiel ;
- pour chaque manche, une réserve explicite pour chacun des 18 pilotes et un mode moteur explicite pour chacun des tours de chacun des pilotes.

## Exécution
1. Prépare les plans avec V117, ou V257 si les cinq équipes rivales IA sont activées.
2. Applique V275 : carburant propre à chaque pilote/GP et programme moteur par tour dans la configuration V91.
3. Exécute les 18 GP par V110/V103 : moteur physique V91, Safety Car, classement V95 et championnat V96.
4. Publie le tableau de saison par V109 uniquement après réussite complète.
5. Vérifie les 18 manches et les 18 classements de 18 pilotes.

Aucune course n'est lancée sans appel explicite avec un payload complet. Un tableau existant n'est jamais écrasé.

## Limites
Aucun nombre de tours, mode moteur, réserve, distance, stratégie de pneus ou valeur de performance n'est inventé. Les entrées V117/V257 et toutes les règles sportives restent inchangées.
