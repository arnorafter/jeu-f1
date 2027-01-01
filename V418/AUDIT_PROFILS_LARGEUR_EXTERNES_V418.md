# V418 — audit des profils de largeur externes — 1 janvier 2027

## Objectif
Trouver des profils locaux gauche/droite utilisables par V393 pour lever le blocage de certification des limites de piste sur Abu Dhabi, Zandvoort et Imola. Aucun chiffre global de largeur ne doit être extrapolé en profil stationnaire.

## Source candidate TUMFTM
Dépôt : https://github.com/TUMFTM/racetrack-database
README : https://github.com/TUMFTM/racetrack-database/blob/master/README.md
Licence déclarée du dépôt : LGPL-3.0. Les centrelines sont dérivées d'OpenStreetMap ; attribution OSM/ODbL et obligations de redistribution des dérivés à examiner avant toute incorporation. Le README précise que les largeurs sont extraites d'images satellite par traitement d'image et que la qualité varie fortement selon la localisation.
Format annoncé : x_m, y_m, w_tr_right_m, w_tr_left_m.

### Présence de fichiers
- Yas Marina : tracks/YasMarina.csv présent (1110 points).
- Zandvoort : tracks/Zandvoort.csv présent (864 points), mais le dépôt le classe comme tracé DTM ; la configuration et l'équivalence avec la configuration F1 doivent être vérifiées.
- Imola : aucun fichier correspondant dans le dépôt.

### Vérification géométrique initiale (non validante)
Comparaison exploratoire des deux CSV avec les centrelines V406, reprojetées en mètres, par rééchantillonnage uniforme à 300 points et recherche du meilleur décalage circulaire, sens de parcours et transformation de similarité (rotation + translation + échelle).

| Circuit | Points TUM | Échelle ajustée | Erreur RMS après recalage |
|---|---:|---:|---:|
| Yas Marina | 1110 | 0,96996 | 24,08 m |
| Zandvoort | 864 | 0,99424 | 11,99 m |

Ces résidus sont trop importants pour transférer les largeurs vers V406. Cette comparaison est un premier filtre et non un ICP complet ni une preuve que les tracés sont différents ; elle interdit simplement de considérer les correspondances comme acquises. Aucun CSV TUM n'est copié dans le dépôt du jeu et aucune largeur n'est injectée dans V393.

## Source Imola officielle
Le dossier presse FIA WEC/ELMS indique une largeur globale de 9 m pour Imola, mais pas de profil local gauche/droite :
- https://press.fiawec.com/assets/fileuploads/64/2a/642a9e394534c.pdf#page=19
- https://press.europeanlemans.com/assets/fileuploads/62/52/6252ba491ea35.pdf#page=16

Cette donnée globale ne peut pas être utilisée comme largeur constante pour calculer des marges de bord à chaque station.

## Décision V418
- Yas Marina : source locale candidate identifiée, transfert refusé tant que le recalage et la correspondance de configuration ne sont pas validés.
- Zandvoort : source locale candidate identifiée, transfert refusé tant que le recalage et la configuration DTM/F1 ne sont pas validés.
- Imola : seule une largeur globale de 9 m est repérée ; profil local non trouvé.
- V393 doit continuer à renvoyer des marges de bord inconnues tant qu'un profil local complet, cohérent et traçable n'est pas fourni.
- Aucun changement des règles sportives, dimensions de voitures, calcul de collision, priorités, responsabilité, incidents, pénalités ou Safety Car.
- Aucun circuit promu production ; PR #243 reste en brouillon ; aucun merge ni déploiement.

## Suite technique
1. Effectuer un recalage non rigide/ICP contrôlé des deux candidats TUM, puis comparer les résidus locaux et les écarts de longueur.
2. Vérifier la configuration exacte des deux tracés et la cohérence du sens de parcours avant de transférer les largeurs.
3. Rechercher une source géospatiale locale documentée pour Imola ; à défaut, garder le blocage de limite de piste.
4. Ajouter des tests qui rejettent tout profil incomplet, inversé, décalé ou non aligné.

**Avancement global maintenu à 87 % (delta fonctionnel global +0 point)** : découverte et audit de sources, sans preuve suffisante pour activer les limites de piste.

## Addendum V419 — contradiction sur la largeur d'Imola — 1 janvier 2027

Une vérification complémentaire de la documentation du circuit révèle que la valeur ELMS/FIA « 9 m » ne doit surtout pas être interprétée comme une largeur constante :

- La page officielle de l'Autodromo confirme le tracé voiture et les évolutions du circuit, mais ne publie pas de profil local chiffré exploitable : https://www.autodromoimola.it/en/track/.
- Visitare Imola (présentation du circuit) indique une largeur comprise entre 10 et 15 m : https://visitareimola.it/eng/enzo-e-dino-ferrari-racetrack/racetrack/?print=print.
- Le guide presse ELMS/FIA WEC indique « Track width: 9 m » : https://press.fiawec.com/assets/fileuploads/64/2a/642a9e394534c.pdf#page=19. Cette fiche donne une caractéristique globale et ne précise ni méthode de mesure, ni station, ni variation locale.

Les chiffres ne sont donc pas directement conciliables en un profil stationnaire. La valeur de 9 m reste une donnée publiée par le guide ELMS/FIA, mais elle est contredite par une description du circuit donnant une plage de 10 à 15 m. Aucune des deux sources ne fournit les largeurs gauche/droite à chaque abscisse curviligne.

### Décision corrigée pour le jeu
- Interdit : considérer 9 m comme largeur réelle constante d'Imola, ou l'utiliser pour calculer des marges de bord certifiées.
- Autorisé pour QA seulement : conserver 9 m comme scénario synthétique uniforme de sensibilité, explicitement étiqueté ASSUMED_TEST_WIDTH_NOT_TRACK_PROFILE. Ce scénario ne certifie pas les limites de piste et ne peut pas faire passer V393 en statut production.
- Référence descriptive provisoire : noter que des sources publiques rapportent des valeurs différentes (9 m global ELMS/FIA ; plage 10–15 m Visitare Imola). Ne pas interpoler arbitrairement entre ces valeurs.
- Verrou de production : obtenir un profil géoréférencé local gauche/droite correspondant exactement à la configuration automobile V406, avec stations, sens de parcours, date/version et provenance vérifiables. Sinon, marges de bord = inconnues et statut fail-closed.

Cette correction renforce le refus d'extrapoler une largeur globale en largeur constante. Aucun profil n'est importé et aucun code de collision ou de responsabilité n'est modifié. Avancement global maintenu à 87 %.
