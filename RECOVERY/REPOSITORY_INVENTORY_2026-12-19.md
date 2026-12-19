# F1 Management Game — dépôt de référence

Dernière vérification : 2026-12-19

## Structure actuellement présente sur `main`

- `F1_Race_Physics_V57_research_package.zip` — archive de recherche déjà versionnée (186 092 octets).
- `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx` — classeur de suivi.
- `V86/` — moteur intégré physique 18 voitures, démonstration, rapports et tests.
- `V87/` — contrôle de la Safety Car.
- `V88/` — pont entre les snapshots V86 et le contrôleur V87.
- `V89/` — extension du pont pour snapshots avec compteurs de tours individuels.
- `RECOVERY/` — notes de récupération et résultats des tests historiques.

## État de validation documenté

- Suite historique ciblée V39/V40/V41/V50/V51/V52/V53 : 91 tests réussis.
- V87 : 5 tests réussis.
- V88 : 5 tests réussis.
- V89 : 5 tests réussis.
- Total ciblé : 106 tests réussis, aucun échec dans les exécutions séparées documentées.

Attention : les tests V87/V88/V89 ont été exécutés localement dans leurs dossiers respectifs ; ce total ne constitue pas encore une validation par un clean checkout complet du dépôt.

## Limites techniques encore ouvertes

1. V86 produit un numéro de tour commun au snapshot. Il ne fournit pas encore un compteur de tours réellement individuel par voiture.
2. V89 accepte des compteurs individuels et teste le traitement des retardataires, mais le test synthétique ne prouve pas encore une intégration réelle depuis V86.
3. V86 est limité au sec ; les pneus intermédiaires/pluie ne sont pas raccordés.
4. La compression du peloton, la neutralisation chronométrique complète et le redémarrage Safety Car restent à intégrer au moteur de course.
5. Les dépassements géométriques, trajectoires et collisions ne sont pas simulés.

## Prochaine étape de développement

Créer une nouvelle version additive du moteur qui expose des snapshots de course compatibles avec le cycle Safety Car complet, sans modifier V86 ni les règles gelées. Ajouter des tests d'intégration qui partent du moteur de course, et non de snapshots fabriqués à la main. Le suivi des tours retardataires devra être alimenté par un état de course explicite et vérifiable, pas déduit arbitrairement d'un écart de temps.

## Règles de gouvernance

Ne pas modifier les règles sportives, les notes validées, les paramètres châssis/moteur, les compatibilités, le ballast, les pondérations ou les coefficients validés. Toute nouvelle expérimentation doit être isolée dans une version nouvelle et clairement étiquetée.
