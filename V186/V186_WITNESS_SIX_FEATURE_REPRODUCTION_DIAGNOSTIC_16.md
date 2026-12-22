# V186 — confrontation initiale des six volumes sur les 18 tours témoins (diagnostic 16)

Date : 22/12/2026
Périmètre : Canada, Japon, Autriche ; 18 tours V178 retrouvés dans V180 ; géométrie du classeur source.

## Résultat

Le socle GPS/temps du diagnostic 15 permet maintenant de tester les portions et fenêtres sur des positions car_data synchronisées. La première reconstruction événementielle, sans forcer les résultats, **ne reproduit pas V178**.

Comparaison des six volumes cumulés sur les six tours de chaque circuit :

| Circuit | Caractéristique | Référence V178 (m) | Reconstruction exploratoire (m) |
|---|---|---:|---:|
| Canada | Freinage fort | 2 136 | 1 973 |
| Canada | Freinage moyen | 1 834 | 2 462 |
| Canada | Virage rapide | 5 356 | 5 371 |
| Canada | Virage lent | 2 269 | 1 849 |
| Canada | Sortie de virage | 0 | 7 034 |
| Canada | Relance | 5 985 | 4 815 |
| Japon | Freinage fort | 763 | 994 |
| Japon | Freinage moyen | 2 851 | 3 549 |
| Japon | Virage rapide | 7 373 | 7 327 |
| Japon | Virage lent | 2 734 | 2 366 |
| Japon | Sortie de virage | 0 | 7 308 |
| Japon | Relance | 3 576 | 4 949 |
| Autriche | Freinage fort | 1 223 | 1 335 |
| Autriche | Freinage moyen | 1 948 | 2 717 |
| Autriche | Virage rapide | 4 843 | 4 757 |
| Autriche | Virage lent | 2 154 | 1 764 |
| Autriche | Sortie de virage | 1 334 | 6 254 |
| Autriche | Relance | 5 030 | 4 816 |

La colonne exploratoire utilise médiane de vitesse sur cinq échantillons, dérivée numérique, freinage prioritaire, portions de virages rapides/lents et fenêtres géométriques 250/120 m. Pour les chevauchements sortie/relance, cette variante choisit la relance ; ce choix est uniquement une sonde, pas une règle retenue.

## Ce que le test établit

- Les volumes de virages rapides sont proches des références sur les trois circuits.
- Le freinage moyen et les virages lents restent trop éloignés.
- Les fenêtres sortie et relance se chevauchent fortement ; selon le circuit, plusieurs kilomètres de distance candidate se trouvent dans les deux fenêtres sur les six tours.
- Surtout, la reconstruction crée plusieurs kilomètres de « sortie » au Canada et au Japon alors que V178 référence zéro. La méthode d'affectation ou la définition exacte de l'événement n'est donc pas encore retrouvée.

## Décision

Aucun de ces volumes exploratoires n'est promu et aucun seuil n'est ajusté pour faire correspondre les chiffres. Le zéro V178 Canada/Japon est conservé comme référence, pas imposé artificiellement.

Prochaine étape : journaliser les intervalles témoins individuellement avec abscisse curviligne, portion active, ancrages précédents lent/moyen, accélération lissée, throttle moyen, frein actif et motif de priorité. Comparer les événements aux six agrégats V178 pour isoler l'étape exacte qui diverge avant de figer une règle.

Aucun coefficient V4, note des pilotes du jeu, temps pilote ou règle sportive n'est modifié. Qualifications reste hors périmètre.
