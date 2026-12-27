# V185 — mapping dense car_data/GPS sur les portions V132

V185 applique le pipeline dense sur les 10 candidats V183.1 : 60 tours exacts V140, géométries V132 et centreline V141. L'alignement GPS est rigide (rotation + translation), sans changement d'échelle ni miroir. Le mapper V145 utilise la garde V271.3 : aucune interpolation au travers d'un trou GPS supérieur à 0,75 s.

Pour chaque tour, le rapport mesure la couverture temporelle effectivement projetable après exclusion des intervalles, la conservation du temps, les erreurs de projection, la couverture de portions et les expositions freinage/accélérateur/vitesse par portion. Le seuil de 94 % sert de porte de couverture ; les résultats restent de la recherche et ne remplacent pas V132.

Les tests sont conçus pour refuser une perte de temps, un mauvais alignement rigide, une portion non couverte ou une modification accidentelle des chronos/règles de production.


## Qualité des pédales — V185.1

La première exécution a détecté un échantillon brut hors domaine sur un tour du Canada (frein=104, accélérateur=104). Il n'est ni plafonné à 100 ni réinterprété : il est conservé dans le diagnostic et exclu des entrées du mapper. Les intervalles entre les échantillons valides restent soumis au plafond déjà validé de 0,75 s ; les pertes de temps sont comptabilisées. Le rapport distingue le nombre brut d'échantillons, le nombre valide et le nombre mis en quarantaine.


## Résultat V185.3 — dix circuits et 740 portions

- 10 circuits / 60 tours exacts traités ; 60/60 tours dépassent 94 % de couverture temporelle effective après exclusions.
- 740 portions V132 analysées. 717 sont renseignées sur 6/6 tours ; 23 sur 5/6 ; aucune portion ne tombe sous 5/6.
- Les 10 circuits passent les contrôles d'alignement rigide ; le profil est prêt pour une revue portion par portion, pas pour un remplacement automatique des vitesses V132.
- Un seul échantillon brut hors plage est mis en quarantaine (Canada, pilote 63, tour 19 : brake=104, throttle=104). Aucune valeur n'est plafonnée.
- Les erreurs de projection maximales nécessitent une revue avant calibration : Australie 28,507 m et Espagne 42,789 m. Elles ne sont pas masquées par le bon RMSE global.
- Le temps est conservé sur les 60 tours : temps alloué + temps explicitement exclu = durée car_data source.
- Profil complet (expositions par tour et par portion) : workflow V86 [run 52172542233](https://github.com/arnorafter/jeu-f1/actions/runs/52172542233), artefact 18000454905, conservation 30 jours. Résumé compact versionné dans dense_car_data_portion_exposure_v185_summary.json.
- V86 : 560 tests passés, 1 ignoré, 20 sous-tests passés ; audit V198 et publication des artefacts réussis.
