# V186 — Audit statistique des zones de freinage répétées

Date : 2026-12-23  
Statut : analyse exploratoire, aucun score de pilote ni coefficient chronométrique validé.

## Données effectivement analysées

Source : artefact `v186-braking-mastery-spatial-repeated-laps`, sessions OpenF1 Bahrain (9468), Silverstone (9554), Spa (9570).

- 60 couples circuit-pilote (20 numéros de pilotes OpenF1 × 3 circuits).
- 259 tours GPS exploitables.
- 2 149 événements de freinage géolocalisés.
- 474 zones répétées, chaque zone observée sur au moins 3 tours distincts selon le résultat exporté.
- Le jeu utilise 18 pilotes : les 20 numéros OpenF1 sont un échantillon de télémétrie externe, pas le roster du jeu. Aucune correspondance nominative n'est supposée.

## Dispersion mesurée par zone

Coefficient de variation (CV) fourni par l'analyse GPS, agrégé sur les zones de tous les pilotes :

| Circuit | Zones | CV vitesse au début médian | CV durée médian |
|---|---:|---:|---:|
| Bahreïn | 157 | 3,60 % | 9,56 % |
| Silverstone | 150 | 3,71 % | 18,16 % |
| Spa | 167 | 2,91 % | 11,38 % |
| Total | 474 | 3,40 % | 12,31 % |

La durée est particulièrement instable à Silverstone. Sur l'ensemble des zones, le CV de durée va de 1,30 % à 87,51 %. Plusieurs zones dépassent 60 %, alors que leur CV de vitesse d'entrée reste faible. Cela signale une sensibilité importante à la détection binaire du frein, à l'échantillonnage et/ou à des événements non comparables.

## Décision méthodologique

1. **Ne pas utiliser le CV de durée comme note directe de maîtrise.** Les fortes dispersions et les valeurs extrêmes montrent qu'il n'est pas suffisamment robuste.
2. **Ne pas assimiler répétabilité à qualité.** Un pilote peut répéter un freinage médiocre de façon constante.
3. **La vitesse d'entrée seule ne mesure pas la maîtrise.** Elle dépend du point de freinage, de la vitesse initiale, du virage et des conditions.
4. Le signal OpenF1 `brake` est binaire/quasi binaire dans les données déjà auditées. Il ne donne pas une pression de pédale analogique fiable.
5. Les zones GPS sont basées sur une fraction de distance parcourue reconstruite à partir du GPS ; elles ne sont pas encore des segments de virage précisément homologués.

## Étape suivante requise

Pour approcher la maîtrise, il faut reconstruire, pour chaque zone et chaque tour, une trajectoire vitesse-distance complète autour du freinage, puis mesurer des indicateurs de contrôle qui ne doublonnent pas la performance de freinage n°1 : stabilité de la décélération, absence de relâchements/ré-appuis parasites, cohérence du relâchement à l'approche du point de corde. Les indicateurs doivent être comparés uniquement dans des conditions compatibles et testés à plusieurs résolutions de lissage.

Tant que les canaux et l'échantillonnage ne permettent pas de mesurer ces phénomènes de manière stable, la caractéristique n°2 reste non validée. Les coefficients V4, les six caractéristiques gelées, les pneus/trafic et les autres blocs ne sont pas modifiés.
