# V446 — intégration du duel continu sur Imola

Date : 1 janvier 2027

## Base et gouvernance
- Branche de travail : `feature/v446-imola-continuous-duel`.
- Branche parente : `feature/v445-continuous-track-duel-gate`.
- SHA livré et testé : `ac4d8725ae02ae72da60c8a1443d998eec1fc4df`.
- La tête de `main` observée au début de cette exécution était `52df43f245cc4a9c145adf5e09768af49240fc1e`. Le travail V445/V446 est sur des branches dédiées non fusionnées ; aucune fusion dans main n'est revendiquée.

## Travail livré
- Nouveau test d'intégration `V446/test_imola_continuous_duel_v446.py`.
- Documentation `V446/README_V446.md`.
- Workflow `.github/workflows/v446-imola-continuous-duel.yml`.
- Le test vérifie le refus d'Imola sans option, puis l'exécution du pipeline V445 avec l'option explicite `allow_unvalidated_geometry=True`.
- Le statut `provisional_9m_uniform_corridor` reste visible et inchangé : ce test ne transforme pas le corridor provisoire en largeur mesurée ou certifiée.
- Aucun barème, coefficient, dimension de voiture, profil historique ou règle sportive modifié.

## Tests et correction
- Premier run V446 [53170026605](https://github.com/arnorafter/jeu-f1/actions/runs/53170026605) : échec du test ajouté uniquement parce qu'il attendait un attribut `checked_intervals` absent du contrat V413.
- Correction : assertion portée sur `swept_audit.intervals`, champ réellement exposé par V413. Aucun changement de production.
- Run final [53170056380](https://github.com/arnorafter/jeu-f1/actions/runs/53170056380), SHA testé `ac4d8725ae02ae72da60c8a1443d998eec1fc4df` : **success**.
- Tests V446 : 2/2 réussis.
- Régression V445 + V413 + V404 : 9/9 réussis.
- Compilation Python de V377/V393/V394/V395/V396/V404/V413/V445/V446 : réussie.

## Avancement
- Cumul global conservé à **87 %**, delta **+0 point** : cette livraison étend le contrôle QA à la géométrie provisoire d'Imola, mais ne clôt pas une fonctionnalité de production ni un jalon global mesuré.
- Prochaine tâche : élargir de façon explicite et bornée la matrice de circuits utilisables par le duel continu, en gardant les statuts de qualité distincts et les refus par défaut. Ne pas traiter les corridors provisoires comme des pistes certifiées.
- Aucune dépense, facturation ou moyen de paiement.
