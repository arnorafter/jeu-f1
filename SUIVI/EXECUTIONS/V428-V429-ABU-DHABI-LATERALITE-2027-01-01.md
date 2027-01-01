# V428/V429 — Audit de latéralité Abu Dhabi — 1 janvier 2027

## Objectif
Vérifier que l'identification intérieur/extérieur reste cohérente pendant toute la phase de chevauchement de deux voitures, sans modifier les règles sportives ni les seuils de contact.

## Constat V428
Le même scénario synthétique V415, sur la fenêtre Abu Dhabi existante, a été rejoué à deux résolutions temporelles :
- Pas de 2,0 s : intérieur et extérieur classés comme attendu.
- Pas de 1,0 s : au moins une pose supplémentaire en chevauchement révèle une classification intérieur/extérieur différente pour les deux côtés.
- Dans les quatre cas, aucun overlap de carrosseries échantillonné, aucun intervalle V404 non résolu, et V413 accepte le scénario.

Conclusion : V413 prouve uniquement l'absence de contact sous son modèle interpolé. Il ne garantit pas la stabilité de la classification intérieur/extérieur pendant toute la phase de chevauchement. Le pas plus grossier masquait une transition de courbure.

## Correction additive V429
Ajout de `V429/stable_duel_side_v429.py` :
- vérifie toutes les frames où les voitures ont un chevauchement longitudinal ;
- refuse la classification si la direction du virage ou la voiture intérieure change pendant cette phase ;
- renvoie une raison explicite, sans attribuer de faute, priorité ou responsabilité ;
- ne change ni V393, ni V404, ni V413, ni le moteur de course.

Le test Abu Dhabi confirme :
- pas 2,0 s : classification stable acceptée ;
- pas 1,0 s : classification rejetée comme instable, pour intérieur comme extérieur.

## CI
GitHub Actions V428 run [53137015181](https://github.com/arnorafter/jeu-f1/actions/runs/53137015181) — **success**.
- Test V428 de sensibilité temporelle : réussi.
- Test V429 du garde-fou de stabilité : réussi.
- Régressions V415/V413/V404 : réussies (10 tests).
- Compilation `V393 V404 V413 V415 V428 V429` : réussie.

Tentatives précédentes conservées dans l'historique GitHub :
- run 53136784767 : première recherche de deux fenêtres, échec car la seconde fenêtre candidate ne satisfaisait pas la stabilité sur toute la phase de duel.
- run 53136837753 : recherche locale affinée, échec de classification sur la fenêtre candidate.
- run 53136898191 : audit de stabilité, échec initial révélant la transition masquée.
Ces échecs ont guidé le garde-fou V429 ; ils ne sont pas effacés ni présentés comme des validations.

## Limites restantes
- La seconde fenêtre de virage Abu Dhabi n'est pas certifiée : le candidat local supplémentaire n'est pas stable sur toute la phase de chevauchement.
- Le centreline V406 reste un candidat de recherche ; le profil local de largeur gauche/droite est absent. Les marges aux bords de piste restent inconnues.
- Les mouvements demeurent synthétiques ; aucune télémétrie réelle n'est introduite dans les probes.
- Aucun raccordement au moteur de course, aucune promotion production, aucun changement de règle sportive.
- Avancement global maintenu à 87 %, delta fonctionnel global +0 point.

## Commits
- V428/V429 et CI publiés sur `feature/v396-full-calendar-track-geometry`.
- PR #243 conservée en brouillon ; aucun merge ni déploiement.
