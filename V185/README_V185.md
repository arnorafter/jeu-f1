# V185 — mapping dense car_data/GPS sur les portions V132

V185 applique le pipeline dense sur les 10 candidats V183.1 : 60 tours exacts V140, géométries V132 et centreline V141. L'alignement GPS est rigide (rotation + translation), sans changement d'échelle ni miroir. Le mapper V145 utilise la garde V271.3 : aucune interpolation au travers d'un trou GPS supérieur à 0,75 s.

Pour chaque tour, le rapport mesure la couverture temporelle effectivement projetable après exclusion des intervalles, la conservation du temps, les erreurs de projection, la couverture de portions et les expositions freinage/accélérateur/vitesse par portion. Le seuil de 94 % sert de porte de couverture ; les résultats restent de la recherche et ne remplacent pas V132.

Les tests sont conçus pour refuser une perte de temps, un mauvais alignement rigide, une portion non couverte ou une modification accidentelle des chronos/règles de production.


## Qualité des pédales — V185.1

La première exécution a détecté un échantillon brut hors domaine sur un tour du Canada (frein=104, accélérateur=104). Il n'est ni plafonné à 100 ni réinterprété : il est conservé dans le diagnostic et exclu des entrées du mapper. Les intervalles entre les échantillons valides restent soumis au plafond déjà validé de 0,75 s ; les pertes de temps sont comptabilisées. Le rapport distingue le nombre brut d'échantillons, le nombre valide et le nombre mis en quarantaine.
