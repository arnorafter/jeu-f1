# V313 — audit d'équilibrage chronométrique pilote × circuit

Date : 31/12/2026  
Branche : `audit/equilibrage-chronometrique-v313`  
Base : `feature/v329-v118-race-distance-contract-guard`

## 1. Audit des 18 pilotes × 18 GP

La matrice V311 applique V2 aux expositions V310, sans affinité pilote-circuit. Elle donne 324 lignes :
- Button P1 sur 18/18 GP ; Antonelli P18 sur 18/18.
- Prost P2 sur 18/18 ; Piquet P3-P4 ; Häkkinen P3-P5.
- Hill P8-P10 sur 18/18 ; Räikkönen P8-P13 sur 17/18 ; Russell P9-P13 sur 17/18.
- Cumul : Button -4,322210 s ; Antonelli +3,330188 s ; amplitude 7,652398 s (0,4251 s/GP).

Ce classement pilote isolé n'est pas le résultat complet d'une course (voiture, réglages, stratégie et incidents ne sont pas inclus), mais il met en évidence un biais de profil très net.

## 2. Affinités pilote-circuit : matrice V316 retrouvée et testée

La matrice V316 existe déjà dans le dépôt : 18 pilotes × 18 GP, soit 324 associations. Chaque pilote a exactement 3 circuits ultra-favoris, 3 favoris, 6 neutres, 3 peu appréciés et 3 détestés. Le barème validé est respectivement +0,30 ; +0,15 ; 0 ; -0,15 ; -0,30 seconde par tour, réparti en trois tiers égaux.

Le banc de test V311 n'appliquait pas cette matrice. Son application change fortement les classements GP par GP : avec les coefficients V2 et AP brut, Button passe de 18 victoires à 3 ; Prost 3 ; Piquet 3 ; Vettel 3 ; Schumacher 2 ; Button, Norris et plusieurs autres pilotes obtiennent des victoires. Aucun pilote ne gagne plus de 3 GP dans ce test. L'effet saisonnier net des affinités est nul par construction, car chaque pilote a une distribution symétrique de catégories ; elles diversifient donc les résultats GP sans corriger à elles seules l'écart de cumul chronométrique.

## 3. AP / AM

Le signal AP brut de V310 varie de 0 à 2,5 événements/tour, avec des zéros sur plusieurs circuits. Or V310 fournit séparément `slow_corner_exit_opportunities_per_lap`, de 3 à 16 selon le circuit.

Le test retient ce dernier comme proxy de gameplay pour AP (opportunités de remise des gaz après virage lent) et garde AM distinct comme maîtrise/gestion de l'accélération. Il s'agit d'un événement de simulation, pas d'une mesure au centimètre. Avec V2 + V316, ce proxy AP améliore la distribution des rangs et ramène l'amplitude cumulée à 4,843182 s, mais laisse encore des déséquilibres : Button gagne 3 GP, Prost 3, Alonso termine dernier 4 fois et certains pilotes restent sans victoire.

Décision de banc d'essai : AP = opportunités de sortie de virage lent ; AM = phases de maîtrise de l'accélération. Ne pas fusionner les deux variables. Le proxy est candidat, pas encore injecté dans le moteur.

## 4. Recalibrage exploratoire

Une recherche exploratoire a été exécutée avec :
- notes pilotes V304 inchangées ;
- neutralité 75 inchangée ;
- matrice d'affinités V316 appliquée ;
- proxy AP par sorties de virage lent, AM conservé ;
- six coefficients positifs, somme conservée à 0,009 s par point et événement.

Meilleur candidat exploratoire obtenu (arrondi à 9 décimales) :

| Trait | V2 actuel | Candidat V313 |
|---|---:|---:|
| FP | 0,001125 | 0,002183002 |
| FM | 0,000954 | 0,001785753 |
| VR | 0,000050 | 0,000183587 |
| VL | 0,002721 | 0,000320431 |
| AP | 0,002414 | 0,002147212 |
| AM | 0,001736 | 0,002380015 |
| **Somme** | **0,009000** | **0,009000000** |

Résultat du candidat sur 324 lignes : amplitude cumulée 3,917220 s, soit 0,2176 s/GP, à comparer à la cible historique annoncée de 0,199 s/GP. Répartition des victoires : Schumacher 3, Prost 3, Norris 3, Vettel 2, Piquet 2, Mansell 2, Button 1, Häkkinen 1, Hill 1 ; les autres pilotes n'ont pas de victoire. 17 pilotes sur 18 obtiennent au moins un podium. Aucun pilote ne gagne plus de 3 GP. Alonso reste le point faible (4 dernières places), à examiner au prochain passage de validation.

Ce candidat est nettement plus équilibré que V2 brut et que le simple remplacement AP avec V2, mais il provient d'une recherche exploratoire et n'a pas encore passé la validation complète du moteur. Il ne doit pas être présenté comme calibration définitive ni être injecté dans V304.

## 5. Réconciliation historique V2 — 0,199 s/GP

Le classeur `Optimisation_coefficients_v2_18_pilotes_18_circuits.xlsx` n'a pas été retrouvé dans la Library ni dans le dépôt. V304 conserve les moyennes historiques annoncées et la cible 0,199 s/GP, mais précise que le calculateur isolé ne les reproduit pas.

V310 est une matrice actuelle issue de V174 (11 circuits), V309 (5) et V308 (2), et non la matrice historique ayant servi à l'optimisation V2. La base V2 brute donne 0,4251 s/GP ; le candidat V313 donne 0,2176 s/GP. Ce dernier s'approche de la cible, sans la reproduire exactement. Le chiffre historique 0,199 reste donc une référence non reproduite, pas un résultat recalculé.

## 6. Statut et garde-fous

- Les notes, le barème V316, la neutralité 75, les règles sportives et les paramètres voiture/réglages restent inchangés.
- Le candidat de coefficients et le proxy AP sont des résultats de banc d'essai sur cette branche d'audit uniquement.
- Aucune modification du moteur de production ni de V304 n'a été effectuée.
- Avant intégration, il faut faire passer les 324 résultats dans les tests de course, contrôler les temps par circuit et vérifier notamment le cas Alonso, puis comparer la matrice de référence historique si elle est récupérée.

**Bilan : les quatre sujets ont été audités ensemble ; un candidat d'équilibrage concret est obtenu. La calibration de production reste volontairement inchangée jusqu'à validation des tests d'intégration.**


## 7. Contrôle final demandé — distribution des résultats

Le dernier recalcul utilise les coefficients affichés ci-dessus, avec un ajustement d'arrondi de +0,000000001 sur FP pour que leur somme soit exactement 0,009000000. La matrice V316 reste inchangée. Sur 18 GP, les comptes de positions sont cohérents : 54 podiums (3 × 18), 54 arrivées dans les trois dernières places (3 × 18) et 72 arrivées entre P9 et P12 (4 × 18).

| Pilote | Podiums (P1-P3) | Top 3 dernières places (P16-P18) | Dont P18 | Ventre mou (P9-P12) |
|---|---:|---:|---:|---:|
| Michael Schumacher | 4 | 2 | 0 | 2 |
| Alain Prost | 4 | 1 | 0 | 4 |
| Charles Leclerc | 3 | 3 | 1 | 5 |
| Ayrton Senna | 2 | 4 | 2 | 4 |
| Lewis Hamilton | 1 | 6 | 2 | 1 |
| Kimi Räikkönen | 4 | 2 | 0 | 5 |
| George Russell | 2 | 3 | 3 | 5 |
| Kimi Antonelli | 1 | 5 | 3 | 3 |
| Mika Häkkinen | 5 | 1 | 1 | 3 |
| Sebastian Vettel | 4 | 3 | 0 | 2 |
| Nelson Piquet | 3 | 2 | 0 | 4 |
| Jenson Button | 4 | 2 | 0 | 5 |
| Nigel Mansell | 3 | 3 | 1 | 6 |
| Damon Hill | 3 | 3 | 0 | 5 |
| Juan Pablo Montoya | 4 | 3 | 0 | 8 |
| Max Verstappen | 2 | 4 | 1 | 3 |
| Fernando Alonso | 2 | 5 | 4 | 2 |
| Lando Norris | 3 | 2 | 0 | 5 |
| **Total** | **54** | **54** | **18** | **72** |

### Diagnostic Alonso

Ses cinq résultats dans les trois dernières places sont : Canada P18, Monza P18, Japon P18, Belgique P16, Chine P18. Ils correspondent exactement à ses cinq affinités défavorables les plus marquées dans la matrice V316 : code +2 au Canada, Monza et Japon (détesté, pénalité de 0,30 s/tour), code +1 en Belgique et Chine (peu apprécié, pénalité de 0,15 s/tour).

Ses notes chronométriques contribuent également à cette sensibilité : FP 75 (neutre), FM 78 (point fort), VR 72, VL 74, AP 70 et AM 74. Il est donc en dessous de la neutralité sur quatre traits, dont AP. Avec le proxy AP, ces circuits appliquent respectivement 9, 3, 4,5, 12 et 10 opportunités de sortie de virage lent par tour. La combinaison des malus d'affinité et du score AP de 70 explique les cinq résultats bas ; il ne s'agit pas d'un bug de classement ou d'une erreur de comptage.

**Décision de contrôle :** ne pas retoucher les notes d'Alonso ni ses affinités validées pour masquer ce résultat. Ses quatre P18 sont un signal à surveiller, mais il garde deux podiums sur la saison. La distribution générale est nettement plus variée ; le candidat peut être soumis aux tests d'intégration avant gel, sans modification silencieuse des données historiques.
