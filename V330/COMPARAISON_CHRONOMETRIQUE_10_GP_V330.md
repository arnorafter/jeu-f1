# V330 — comparaison chronométrique sur dix GP

## Périmètre et méthode

Comparaison déterministe des 18 pilotes sur les dix premiers GP du calendrier officiel, soit 180 couples pilote-circuit. Chaque ligne combine :
- le delta par tour des six caractéristiques V318 ;
- le gain/malus d'affinité du circuit V316 ;
- un delta de référence neutre égal à zéro.

Il s'agit d'une **comparaison chronométrique par tour**, pas d'une classification de dix courses complètes. Les nombres cumulés ci-dessous additionnent un delta de référence par circuit ; ils ne sont pas des temps de course ni des écarts de championnat. Les tours, stratégies, météo et événements de course ne sont pas simulés dans cette comparaison.

## Circuits retenus

Abu Dhabi, Mexico, Canada, Brazil, Australia, Silverstone, Monza, Imola, Espagne, Autriche.

## Résultat

- Pilote au meilleur delta cumulé : **Michael Schumacher**, −1,310277 s.
- Pilote au delta cumulé le plus élevé : **Fernando Alonso**, +0,518616 s.
- Écart cumulé sur les dix circuits : **1,828893 s**.
- Écart moyen par GP : **0,182889 s/GP**.
- Couverture : **18 pilotes × 10 GP = 180 lignes**.

| Rang | Pilote | Delta cumulé (s) | Chronométrie V318 (s) | Delta temps affinité V316 (s) |
|---:|---|---:|---:|---:|
| 1 | Michael Schumacher | −1,310277 | −1,310277 | 0,000000 |
| 2 | Jenson Button | −1,150482 | −0,850482 | −0,300000 |
| 3 | Juan Pablo Montoya | −1,077090 | −0,477090 | −0,600000 |
| 4 | Lewis Hamilton | −1,041293 | −1,341293 | +0,300000 |
| 5 | Nelson Piquet | −0,975143 | −0,825143 | −0,150000 |
| 6 | Sebastian Vettel | −0,935565 | −0,935565 | 0,000000 |
| 7 | Lando Norris | −0,876633 | −0,726633 | −0,150000 |
| 8 | Kimi Antonelli | −0,873932 | −1,023932 | +0,150000 |
| 9 | Alain Prost | −0,849963 | −1,299963 | +0,450000 |
| 10 | Nigel Mansell | −0,826187 | −0,676187 | −0,150000 |
| 11 | Mika Häkkinen | −0,755561 | −1,055561 | +0,300000 |
| 12 | Damon Hill | −0,652240 | −0,352240 | −0,300000 |
| 13 | Kimi Räikkönen | −0,361544 | −0,961544 | +0,600000 |
| 14 | Charles Leclerc | −0,260071 | −0,260071 | 0,000000 |
| 15 | Max Verstappen | −0,039186 | +0,260814 | −0,300000 |
| 16 | Ayrton Senna | +0,287961 | +0,437961 | −0,150000 |
| 17 | George Russell | +0,375785 | −0,074215 | +0,450000 |
| 18 | Fernando Alonso | +0,518616 | +0,668616 | −0,150000 |

## Lecture

Le classement des dix GP n'est pas le classement de saison complet : les affinités changent selon les circuits et la sélection est limitée aux dix premiers GP. Les contributions V318 et V316 restent séparées. La colonne affinité est exprimée en delta de temps (gain positif V316 converti en delta négatif) afin de vérifier qu'aucun effet n'est compté deux fois.

## Validation

Le calcul est produit par `run_driver_ten_gp_comparison_v330()`. Les tests contrôlent les 180 lignes, la décomposition chronométrie/affinité et le rejet d'une liste de GP incomplète ou dupliquée.
