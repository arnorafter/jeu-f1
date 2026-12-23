# V186 — décision de clôture du diagnostic freinage (2026-12-23)

## Décision

**La caractéristique « performance freinage » n'est pas validée et ne peut pas être déclarée terminée sur les preuves actuellement disponibles.** Aucun résultat ne sera promu artificiellement pour satisfaire une tolérance.

## Résultats vérifiés

Le rejeu GitHub Actions `51286551416` porte sur 18 tours témoins réels (six Canada, six Japon, six Autriche), comparés aux agrégats V178 :

| Circuit | Freinage moyen V178 | Candidat borne max 20 | Écart | Freinage fort V178 | Candidat fort | Écart |
|---|---:|---:|---:|---:|---:|---:|
| Canada | 1 833,672 m | 1 873,627 m | +2,18 % | 2 136,443 m | 1 857,474 m | −13,06 % |
| Japon | 2 851,021 m | 2 637,439 m | −7,49 % | 763,015 m | 984,957 m | +29,09 % |
| Autriche | 1 948,171 m | 2 001,644 m | +2,74 % | 1 223,181 m | 1 080,240 m | −11,69 % |

La borne supérieure 20 m/s² est la meilleure des variantes 20/21 testées pour le volume de freinage moyen (écart absolu moyen 4,14 %). C'est un candidat de diagnostic, pas une règle validée. La bande [20 ; 22,222222[ m/s² reste non affectée dans cet essai. Le freinage fort conserve un écart absolu moyen important et un écart Japon de +29,09 %.

## Cause racine qui empêche la validation

1. La référence V177 définit le seuil fort/moyen comme le 75e percentile des décélérations positives dans les fenêtres où le frein est actif, mais les flux car_data bruts des 18 tours d'origine (Bahreïn, Silverstone, Spa) ne sont pas présents dans les sources retrouvées. Les agrégats du classeur ne permettent pas de recalculer ce percentile.
2. Le code V186 calcule actuellement une pente OLS locale sur la fenêtre centrée. Le document historique précise la fenêtre et les critères de validité, mais pas la formule numérique exacte de dérivation utilisée pour V177/V178.
3. Les expériences antérieures montrent que la pente OLS écrase le freinage fort ; la dérivée numérique suivie d'une moyenne centrée surestime le freinage moyen. Aucune des deux méthodes n'est une reproduction démontrée.
4. Les essais de borne supérieure 20/21 améliorent seulement le volume moyen. Ils ne corrigent pas le volume fort et laissent une plage non classée. Les adopter comme résultat final reviendrait à masquer l'écart, pas à le résoudre.

## Décisions conservatoires

- Seuil historique fort : **22,222222 m/s², inchangé**.
- Coefficients V4, notes des 18 pilotes et règles sportives : inchangés.
- Pneus et trafic : bloc gelé, inchangé.
- Qualifications : non commencées.
- Borne 20 : conservée uniquement comme variante expérimentale, non promue en règle.
- Aucun volume ni résultat exploratoire n'est marqué comme validé.

## Conditions objectives de levée du blocage

La validation requiert les fichiers car_data horodatés exacts des 18 tours V177 (Bahreïn, Silverstone, Spa) ou le générateur historique complet qui a produit le percentile et les intervalles, puis une reproduction indépendante du signal, des fenêtres, de l'association frein actif/décélération et de l'allocation spatiale. En attendant ces éléments, il est impossible de certifier la fidélité historique de la caractéristique sans inventer des données ou changer la définition.

## Vérification GitHub

- Branche : `v186-reconstructed-six-feature-engine`.
- Rejeu de comparaison des bornes : [run 51286551416](https://github.com/arnorafter/jeu-f1/actions/runs/51286551416), succès.
- Tests unitaires de la branche après le rapport précédent : [run 51287122845](https://github.com/arnorafter/jeu-f1/actions/runs/51287122845), succès.
- Rapport détaillé de la comparaison moyen : [V186_BRAKING_MEDIUM_UPPER_BOUND_TESTS_20261223.md](V186_BRAKING_MEDIUM_UPPER_BOUND_TESTS_20261223.md).

**Statut final de ce diagnostic : BLOQUÉ PAR LES SOURCES HISTORIQUES MANQUANTES ET LA FORMULE DE DÉRIVATION NON RETROUVÉE.** La caractéristique performance freinage reste ouverte ; ne pas passer à maîtrise freinage ni aux qualifications.
