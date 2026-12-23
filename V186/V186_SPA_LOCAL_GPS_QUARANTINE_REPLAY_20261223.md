# V186 — correction locale du pas GPS de Spa et rejeu OLS 1 s
Date : 2026-12-23
Statut : AVANCÉE EXPLORATOIRE — performance freinage non validée

## Correction Spa
Le tour Spa Belgique sélectionné n°3 (pilote #11, tour 18) présentait un seul pas d'abscisse curviligne projetée négatif : -0,6544 m entre deux points GPS espacés de 0,16 s. Le tour entier n'est plus rejeté. Le segment GPS fautif et ses deux extrémités exactes sont mis en quarantaine : aucune distance n'est inventée, aucune interpolation ne traverse ce segment. Les fenêtres OLS qui dépendent de ces échantillons sont invalidées ; les autres fenêtres du tour restent exploitables. Le défaut est donc isolé localement, pas lissé ni corrigé par une trajectoire supposée.

## Protocole inchangé
- OLS local centré sur environ 1,0 s.
- Fenêtre valide 0,75–1,25 s ; aucun trou car_data interne >0,75 s.
- Synchronisation GPS/car_data sans extrapolation ; interpolation uniquement si gap GPS <=0,75 s.
- Allocation par delta d'abscisse curviligne GPS.
- Seuil unique 22,222222 m/s² ; règles de freinage moyen/fort inchangées.
- Aucun changement des paramètres gelés, notes ou coefficients V4.

## Résultats après exclusion locale
| Circuit | Tours conservés | Fort mesuré | Référence | Écart | Moyen mesuré | Référence | Écart |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bahreïn | 6/6 | 1 983,784 m | 2 131,468 m | -6,93 % | 2 677,067 m | 2 539,441 m | +5,42 % |
| Silverstone | 6/6 | 761,301 m | 724,039 m | +5,15 % | 2 576,606 m | 2 380,796 m | +8,22 % |
| Spa | 6/6 | 1 511,376 m | 1 508,767 m | +0,17 % | 3 238,863 m | 3 459,883 m | -6,39 % |
| TOTAL | 18/18 | 4 256,461 m | 4 364,274 m | -2,47 % | 8 492,536 m | 8 380,120 m | +1,34 % |

## Lecture
Le traitement local du défaut Spa permet de conserver les 18 tours et rapproche fortement les totaux globaux : erreur absolue de 2,47 % sur le fort et 1,34 % sur le moyen. Spa fort est à 0,17 % de sa référence. Les écarts restent néanmoins visibles par circuit, notamment Spa moyen (-6,39 %) et Silverstone moyen (+8,22 %). Les volumes agrégés seuls ne suffisent donc pas à valider la caractéristique.

La variante OLS 1 s reste le meilleur candidat exploré à ce stade ; cela ne prouve pas qu'elle reproduit le dérivateur historique V177/V178. Le pas GPS local quarantiné réduit la couverture utile et crée un décalage d'abscisse constant en aval de ce segment ; les distances locales suivantes restent conservées, mais la géométrie de projection séquentielle demeure un chantier distinct.

## Décision
- Avancée : anomalie Spa isolée localement, 18/18 tours rejoués, rapprochement global mesuré.
- Non validé : performance freinage.
- Prochaine étape : comparer les volumes par tour et les intervalles freinés, améliorer la projection séquentielle sur Spa, puis reproduire les résultats avec le pipeline exécuté depuis le dépôt.
- Ne pas passer à maîtrise freinage avant validation formelle de performance freinage.
