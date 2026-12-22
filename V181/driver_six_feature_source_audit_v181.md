# V181 — audit de la source des six caractéristiques pilotes

## Six coefficients V4 retrouvés

| Code | Caractéristique | Coefficient V4 |
|---|---|---:|
| FP | Freinage — performance | 0.0001268812288339789 |
| FM | Freinage — maîtrise | 0.0002399424392287812 |
| VR | Virages rapides | 0.00007414772727272728 |
| VL | Virages lents | 0.0005163842518237808 |
| AP | Accélération — performance | 0.0003967187099746298 |
| AM | Accélération — maîtrise | 0.0001288801883206473 |

Le classeur Optimisation_cumul_pilotes_V4.xlsx indique une optimisation linéaire minimax sur les cumuls des 18 pilotes et 18 GP. Les cumuls présents vont de -0,3494879714 s à +0,2839608108 s, soit une amplitude de 0,6334487822 s.

## Blocage de traçabilité avant calcul définitif

La source de profils V19 disponible contient 12 notes par pilote, dont Virages rapides et Virages lents. Elle ne fournit pas, dans l’onglet des 18 profils, les quatre notes distinctes FP, FM, AP et AM.

Le classeur V4 indique deux limites : affinité neutre à 50 % et expositions hors Australie encore estimées géométriquement. Il ne suffit donc pas, seul, à certifier une conversion définitive sur les 18 GP.

V179 Option B reste un brouillon exploratoire : les notes FP/FM/AP/AM qui y avaient été produites étaient provisoires et ne doivent pas être réutilisées comme notes officielles.

## Décision

- Conserver les six coefficients V4 comme référence retrouvée, sans les modifier.
- Ne pas fabriquer les quatre notes absentes à partir de notes de pilotage différentes.
- Ne pas publier de cumul pilote définitif tant que la table source des six caractéristiques et les expositions validées sur 18 GP ne sont pas raccordées.
- Poursuivre l’alignement GPS/centerline et la segmentation des volumes physiques indépendamment de ce blocage de notes.

Le passage à la caractéristique Qualifications reste conditionné à la validation complète des six caractéristiques chronométriques sur 18 pilotes et 18 GP.
