# V454 — reprise, correction des tests de géométrie et état des branches

Date : 2 janvier 2027, 09:50 Europe/Paris

## Contrôle des dépôts
- Dépôt : arnorafter/jeu-f1, branche par défaut main, HEAD lu : 123e3fcf6a6c266747da5ced9c3583d0ebda3df5.
- PR #242 : ouverte, brouillon, non fusionnée. Branche feature/v393-track-frame-duel-geometry, HEAD après corrections : 3dcbd098959fe1089b7b075aa8690896b5d6af0f.
- PR #244 : ouverte, brouillon, non fusionnée. Branche feature/v453-production-wheel-manifest-v395, HEAD 35ca91028825ff2f3f83718f2c51b1c66e05e673, base PR #242.
- Les deux branches sont divergentes (PR #244 a 7 commits en avance et 4 en retard par rapport à PR #242). Aucun merge, rebase ou changement de base n'a été effectué.

## V453 — résultat confirmé sur sa branche
- V453 raccorde le manifeste validé V450/V451 au pipeline V395, puis compare l'audit V452 au résultat géométrique de V395.
- PR #244, run 53274121682 : success, 28/28 tests, compilation réussie.
- Ces tests emploient des fixtures synthétiques QA pour les 18 voitures. V228 sur main confirme que les champs physiques de chaque voiture sont encore nulls faute de données approuvées. Le pipeline technique est raccordé, mais les dimensions réelles et sourcées ne sont pas établies ; aucune validation physique de production n'est revendiquée.
- Le run V453 53274410741 a échoué sur PR #242, car cette branche de base ne contient pas le module V453 qui est porté par la branche enfant PR #244. Ce résultat n'annule pas la CI verte du code V453 sur sa propre branche ; les branches doivent être réconciliées avant toute fusion.

## Corrections de tests de géométrie
- V401 : la fixture Hockenheim inclut des instants côte à côte sans séparation latérale, où V393 laisse correctement intérieur/extérieur non résolu. Le test exige maintenant une classification seulement pour les instants où la séparation latérale est effective. Son assertion d'acceptation a aussi été alignée sur la règle fail-closed de V395 : l'acceptation requiert une preuve de limites de piste vraie, et non une valeur inconnue.
- V405 : les probes Nürburgring appelaient V395 sans empattement ni voie, ce qui rendait le nombre de roues hors piste inconnu. Les tests injectent désormais des dimensions explicitement synthétiques QA (empattement 2,8 m, voie 1,6 m), sans les promouvoir comme valeurs de production.

## CI vérifiée
- V401 53274405308 : success, 9 tests puis 17 tests, compilation réussie.
- V403 53274470139 : success ; V403 5/5, V405 8/8, V415 4/4, régression V404/V402/V401/V393/V394/V395 31/31, compilation réussie.
- V413 53274410685 : success, tests d'acceptation continue et compilation réussis.
- V452 53274410538 : success.
- V86 53274410720 et V295/V296 53274410702 étaient encore en cours au dernier contrôle. Des échecs antérieurs V86/V295-V296 ont été relevés (dont une variable gap_before_by_id absente dans V261 et une assertion d'écran live « STOP et RELEASE »). Ils ne sont pas déclarés résolus et ne sont pas modifiés dans ce cycle, qui reste concentré sur la latéralité.

## Décision de progression
- Les tests de géométrie et de duels à deux voitures repassent au vert sur la branche PR #242 après correction des assertions QA.
- Le verrou de latéralité de production n'est pas clôturé : données physiques sourcées des 18 voitures manquantes, raccordement V453 à réconcilier entre branches, et validation de limites encore dépendante de ces dimensions.
- Avancement global maintenu à 87 %, delta 0 point. Aucun paramètre sportif, coefficient, circuit ou règle de course modifié. Aucun travail Safety Car/pénalités commencé.
- Aucun merge, déploiement, paiement ou activation de facturation.
