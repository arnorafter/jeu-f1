# V402/V403 — balayage temporel conservateur du duel Hockenheim — 1 janvier 2027

## Objectif

V401 validait cinq poses synchronisées. V402/V403 ajoutent un audit de chaque intervalle entre poses, afin de ne pas confondre « aucun chevauchement aux instants mesurés » avec « absence de contact pendant tout le déplacement ».

## Méthode V402

- Entrée : poses XY monde synchronisées de V393, issues du centreline réel de Hockenheim.
- Chaque voiture orientée est contenue dans un cercle circonscrit de rayon (0,5\sqrt{L^2+W^2}), quelle que soit son orientation.
- Pour chaque intervalle, le minimum de distance entre l'origine et le segment de déplacement relatif des centres est calculé.
- Si ce minimum dépasse la somme des deux rayons, l'intervalle est certifié sans contact sous l'hypothèse de mouvement relatif linéaire entre les poses.
- Sinon, l'intervalle reste « unresolved ». Il n'est jamais déclaré collision uniquement sur ce critère.
- Le résultat distingue les overlaps échantillonnés V393, les intervalles certifiés libres et les intervalles non résolus.

Il s'agit d'une borne conservative, pas d'un solveur exact de rectangles orientés en rotation ni d'une preuve sur une trajectoire courbe arbitraire entre les points.

## Résultat Hockenheim — intérieur avec marge

Scénario V401 `inside_pass_clearance`, cinq poses de 0 à 8 s, voitures de 4,5 m × 2,0 m.

| Intervalle | Distance minimale des centres relatifs | Somme des rayons | Statut |
|---|---:|---:|---|
| 0–2 s | 4,999 m | 4,924 m | Certifié libre |
| 2–4 s | 3,000 m | 4,924 m | Non résolu |
| 4–6 s | 2,916 m | 4,924 m | Non résolu |
| 6–8 s | 6,181 m | 4,924 m | Certifié libre |

Bilan :
- 0 chevauchement de rectangles aux cinq poses V393.
- 2 intervalles certifiés libres.
- 2 intervalles non résolus.
- Aucun intervalle non résolu n'est transformé en collision.
- Le scénario reste un candidat sans contact aux instants mesurés, mais **n'est pas certifié libre de collision sur toute la durée**.

Le contrôle négatif V401 `inside_pass` conserve un overlap échantillonné et reste rejeté. Les tests V402 vérifient également un croisement entre deux poses dont les extrémités ne se chevauchent pas : l'intervalle est signalé unresolved, pas faussement déclaré libre ou collision.

## CI

- V401 Hockenheim workflow run 53110564766 : success.
- V403 integration workflow run 53110565044 : success.
- V403 teste le candidat Hockenheim, les intervalles V402, le cas trop serré, les régressions V393/V394/V395 et la compilation.
- Le rapport est lié à la branche de travail ; PR #243 reste en brouillon.

## Limites et prochaine étape

1. Les intervalles non résolus doivent être raffinés avec des sous-échantillons issus du mouvement réellement intégré par le moteur, ou un solveur de collision continue à orientation variable.
2. Le modèle V402 suppose un déplacement relatif linéaire entre les poses. La courbure réelle, les changements d'orientation et l'accélération entre poses doivent être bornés pour une preuve complète.
3. Les largeurs/limites du circuit et le transfert des géométries restent à valider sur plusieurs secteurs de Hockenheim.
4. Aucun raccordement au moteur actif n'est revendiqué à ce stade.

Hockenheim reste un candidat de recherche ; le chargeur fail-closed ne l'accepte pas par défaut. Aucun changement de priorité, responsabilité, incident, pénalité ou Safety Car.
