# Jeu F1 — tableau de bord

Dernier relevé vérifié : **20 décembre 2026 — 13h35 (Europe/Paris)**  
Branche : `main`.

## Avancement global

**66 % réalisés** — delta du dernier cycle : **+0 point**.

`🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩🟩░░░░░░░░`  
Vert = réalisé (#00D65A) · Bleu = en cours (#008CFF) · Jaune = à faire (#FFE600) · Orange = difficulté (#FF7900) · Rose = critique (#FF35A8).

Les pourcentages par bloc ne sont pas reproduits ici faute de ventilation vérifiée dans le dernier relevé consulté. Le 66 % est le dernier cumul publié ; il ne constitue pas un gain de l'heure.

## Dernière livraison technique

- V98 — orchestrateur Safety Car : [commit 528cf58](https://github.com/arnorafter/jeu-f1/commit/528cf584c9f95bd82d686f9da341192fbbd57458).
- 74 tests réussis sur 74 dans GitHub Actions.
- La Safety Car est encore à raccorder à la boucle physique de course ; le contrôle est actuellement enregistré après la simulation et la neutralisation physique demeure pilotée par un calendrier statique.

## Chantier en cours

V99 — rendre la Safety Car réellement active pendant la simulation, puis raccorder la mécanique aux Grands Prix et aux championnats, sans modifier les coefficients ni les règles sportives validées.

## Historique horaire

| Date/heure | Avancement | Delta | Livrable / preuve |
|---|---:|---:|---|
| 20/12/2026 13h35 | 66 % | +0 pt | V98, 74/74 tests, [commit](https://github.com/arnorafter/jeu-f1/commit/528cf584c9f95bd82d686f9da341192fbbd57458) |

Les relevés suivants doivent être ajoutés à la fin de ce tableau sans supprimer les entrées historiques.


## Relevé horaire — 20 décembre 2026, 14h35 (Europe/Paris)

**Cumul conservé : 66 %** · **Delta horaire : +0 point** (la nouvelle régression GitHub Actions est encore en file d'attente au moment du relevé).

`████████████████░░░░░░░░` — réalisé : 66 % (#00D65A) · en cours : V99 / raccordement SC (#008CFF) · non commencé : reste du projet (#FFE600). Aucun pointillé de delta n'est affiché : aucun point supplémentaire n'est encore acquis et prouvé par un test terminé. Difficulté actuelle : V91 ne propose pas de point d'injection dynamique dans sa boucle physique (#FF7900). Aucun blocage critique humain identifié (#FF35A8).

### Blocs et tâches documentées
- **Moteur / voiture :** V91 simulation physique par tour ; V92 potentiel véhicule ; V93 intégration voiture/course. Ces versions et leurs tests sont présentes dans le dépôt.
- **Safety Car / contrôle :** V87 machine d'état ; V89 pont de contrôle ; V98 orchestration post-simulation ; V99 adaptateur de calendriers explicites ajouté dans ce cycle. La boucle physique V91 reste statique : chantier non terminé.
- **Stratégie / week-ends :** V94 stratégie pneus et V95 classement ; intégration complète des week-ends non démontrée par les fichiers actuellement inventoriés.
- **Saison / interface :** V96 championnats et V97 orchestration multi-GP ; interface de gestion jouable non présente dans l'arborescence inventoriée.

**Pourcentages par bloc : non calculés.** Le dépôt ne contient pas encore de registre exhaustif de tâches avec dénominateurs et critères d'acceptation permettant de produire des ratios exacts. Aucun pourcentage estimatif n'est substitué à cette donnée manquante. Le cumul global de 66 % reste le dernier niveau de référence documenté, sans gain ajouté.

### Chantier réellement commencé
V99 — adaptateur déterministe qui convertit des intervalles Safety Car explicitement fournis en calendrier V91. Il fusionne les intervalles chevauchants ou adjacents, valide les limites de course et conserve les identifiants d'incident. **Ce n'est pas une Safety Car déclenchée en direct** et cela ne prétend pas résoudre la limite de V91.

### Commits de ce cycle
- [1907159](https://github.com/arnorafter/jeu-f1/commit/1907159d4be0d330171be71167c888377c339584) — module V99.
- [3bab503](https://github.com/arnorafter/jeu-f1/commit/3bab50371f07ba4d9ad1e0d9977da7a40b7a7202) — tests V99.
- [c859bfa](https://github.com/arnorafter/jeu-f1/commit/c859bfa0c61634adb9b3276ab34d637c07877ed9) — note de livraison V99.
- [5933fc1](https://github.com/arnorafter/jeu-f1/commit/5933fc1c7a35980e3599a77512c9bc7079f0ade3) — ajout de V99 à la régression GitHub Actions.

**Tests :** exécution GitHub Actions n°52, [run 50632138143](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143), déclenchée sur le commit 5933fc1 ; état observé à 14h35 : queued, résultat non encore disponible.

**Prochaine action :** attendre et vérifier la régression n°52. Si elle réussit, conserver le delta global à +0 tant qu'aucun ensemble de tâches de progression n'a été défini et validé ; poursuivre ensuite vers un point d'injection événementiel dans V91, sans recopier ni modifier silencieusement les règles physiques figées.

| Date/heure | Cumul | Delta | Chantier / preuve |
|---|---:|---:|---|
| 20/12/2026 14h35 | 66 % | +0 pt | V99 calendrier explicite ; commits 1907159, 3bab503, c859bfa, 5933fc1 ; Actions #52 en attente |

### Complément de vérification — 20 décembre 2026, 14h37 (Europe/Paris)

Le run GitHub Actions n°52 est maintenant terminé avec succès : **82 tests réussis**, en 1,04 s. Le commit testé est `5933fc1c7a35980e3599a77512c9bc7079f0ade3`. Voir [les résultats du run 52](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143) et [les logs du job de régression](https://github.com/arnorafter/jeu-f1/actions/runs/50632138143).

Cette réussite confirme l'intégration de la suite de tests V99 à la régression historique. Elle ne transforme pas l'adaptateur de calendrier en Safety Car dynamique ; le cumul reste donc **66 %** et le delta reste **+0 point**.
