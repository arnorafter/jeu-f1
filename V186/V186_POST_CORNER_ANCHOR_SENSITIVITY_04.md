# V186 — sensibilité de la fenêtre post-virage au point d'ancrage (diagnostic 04)

Date : 22/12/2026
Source : classeur `Calcul_geometrie_portions_18_circuits_v1_3.xlsx`, onglet `Portions successives`.
Périmètre : Canada, Japon, Autriche. Calcul géométrique circulaire sur la longueur calculée de chaque tour, échantillonné à 1 m.

**Statut : test géométrique de sensibilité, pas une validation des événements télémétriques.**

## Question

La formulation V178 dit « après la portion précédente » mais ne précise pas explicitement, dans le texte conservé, si la fenêtre de 250 m / 120 m démarre au début ou à la fin de la portion d'ancrage. J'ai donc comparé les deux conventions, sans modifier les rayons, distances ni seuils.

- Sortie de virage : portions de type `Virage lent`, rayon médian <80 m, fenêtre 250 m.
- Relance : portions de type `Virage moyen`, rayon médian 80–250 m, fenêtre 120 m.
- Fenêtres circulaires : les distances sont calculées modulo la longueur du tour.
- Les fenêtres qui se chevauchent sont réunies en une union géométrique, sans compter deux fois un même mètre.

## Résultat : mètres géométriquement éligibles par tour

| Circuit | Sortie : ancrage fin | Sortie : ancrage début | Relance : ancrage fin | Relance : ancrage début |
|---|---:|---:|---:|---:|
| Canada | 1 870 m | 1 820 m | 1 987 m | 1 809 m |
| Japon | 2 254 m | 2 185 m | 2 984 m | 2 973 m |
| Autriche | 1 735 m | 1 789 m | 1 843 m | 1 757 m |

## Sensibilité observée

- L'ancrage début/fin change peu la fenêtre de sortie : de 50 à 69 m selon le circuit.
- Pour la relance, l'effet est plus marqué au Canada : 178 m de différence. Japon et Autriche sont proches (11 m et 86 m).
- Les fenêtres de relance et de sortie peuvent se recouvrir ; l'affectation finale doit respecter la priorité V178 et ne pas compter un intervalle deux fois.
- Ces valeurs sont des mètres géométriquement candidats par tour. Elles ne doivent pas être comparées directement aux volumes V178 cumulés sur six tours sans appliquer les conditions de signal, la couverture télémétrique et l'affectation exclusive.

## Décision de méthode

La convention la plus littérale à tester d'abord est le départ à la fin de la portion d'ancrage, puisque la spécification dit « après la portion ». Je la retiens uniquement comme **hypothèse de test** pour le prochain calcul, pas comme règle validée. Le journal d'événements devra aussi tester la convention début de portion et conserver les deux résultats jusqu'à comparaison sur les 18 tours.

## Étape suivante

Appliquer ces deux masques aux abscisses curvilignes de chaque échantillon car_data, puis calculer les moyennes temporelles de throttle et l'accélération lissée sur les intervalles traversant les fenêtres. Journaliser les exclusions dues aux trous temporels et à la priorité freinage/virage.

Aucun volume n'est promu. Aucun seuil V178, coefficient V4, note pilote ou règle sportive n'est modifié. Pas de calcul de secondes pilotes et pas de travail sur Qualifications.
