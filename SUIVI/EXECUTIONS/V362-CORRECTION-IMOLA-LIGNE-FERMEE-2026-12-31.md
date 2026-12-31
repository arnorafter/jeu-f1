# V362 — complément correctif Imola — 31 décembre 2026

La première CI V362 (run 52985287329) a échoué sur trois tests positifs. Les logs ont identifié un défaut de validation : le LineString GeoJSON Imola est déjà fermé, avec son premier point répété à la fin ; V362 ajoutait une seconde fermeture et produisait un segment nul.

Correctifs :
- le validateur reconnaît les lignes explicitement fermées et ne rajoute pas de segment de fermeture ;
- les coordonnées Imola reprojetées conservent six décimales afin d'éviter l'écrasement de détails métriques par arrondi à trois décimales.

Commits : 2264c91843ab056f5b91acd74c6ecbe4474f2245 (précision) et fb80c5eab2017d02272e1ff1d7fb59b81b6cda89 (ligne fermée).

La validation CI des correctifs est en attente. PR #208 non fusionnée. Aucun profil V115, chrono, coefficient, physique ou règlement modifié. Avancement global 87 %.
