# V444 — registre unifié des profils de circuits jouables — 1 janvier 2027

## Objectif
Fournir un point d'accès commun aux profils de gameplay déjà implémentés pour Abu Dhabi (V442) et Imola (V440), sans modifier leurs géométries, longueurs, calendriers, données de mouvement ni statuts de qualité.

## Modifications
- Ajout de `V444/gameplay_circuit_registry_v444.py`.
- Ajout de `V444/test_gameplay_circuit_registry_v444.py`.
- Le registre expose uniquement Abu Dhabi et Imola, normalise leur structure en un contrat commun et refuse explicitement les circuits sans profil chargé.
- Le workflow `.github/workflows/v396-full-calendar-track-geometry.yml` inclut désormais V444 dans les déclencheurs, les tests unitaires et compileall.
- Aucun ancien fichier, paramètre ou résultat n'a été remplacé.

## Vérification
- Branche de travail : `feature/v444-gameplay-circuit-registry`.
- Commits V444 : `9fb1937af2d77282dc21f02a272c4fd9ccf26ebe`, `0254b4febe799d6452ec4159be245f6a9183ab79`, `2d03368d80ac33866eb8bc21dcf8abd559b4781e`, `62525cf877f02f638576b44d38efb670c0f1e092`, `f068ad36dc56060ef7cdbe3ca01dc3a9eae9e770`.
- GitHub Actions V396 run [53206262882](https://github.com/arnorafter/jeu-f1/actions/runs/53206262882) : démarré, encore en cours au moment de ce relevé. Aucun résultat de test n'est annoncé avant la fin du run.
- Les quatre tests V444 couvrent la liste des profils, le chargement des deux circuits et le rejet fermé d'un circuit inconnu.

## Portée et limites
- Cette livraison fournit un registre Python commun ; elle ne prétend pas encore raccorder ce registre au menu graphique de sélection du GP ni à la boucle live V261.
- Les corridors de jeu existants conservent leurs statuts provisoires respectifs. Aucun statut de certification n'est modifié.
- Avancement global maintenu à 87 % jusqu'à validation CI et raccordement effectif au parcours de lancement.
- Aucun changement des règles sportives, coefficients, chronos, pneus, physique ou calendrier. Aucune dépense, facturation ou moyen de paiement.
