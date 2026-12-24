# Critère 6 — décision de fiabilité et solution de sortie

Date : 24 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Verdict

**La mesure actuelle de maîtrise de l'accélérateur n'est pas fiable pour produire un score pilote ou un gain en secondes.** Elle ne doit pas être intégrée telle quelle au moteur de temps.

## Test de comparabilité effectué

Criblage sur 18 tours (6 Bahreïn, 6 Silverstone, 6 Spa), avec 98 événements candidats détectés. Les groupes ont été recherchés en faisant varier :
- rayon spatial : 100, 150 et 200 m ;
- tolérance de vitesse d'entrée : 10, 20 et 30 km/h ;
- rapport engagé identique ;
- valeur DRS identique.

Des groupes de trois tours ou plus apparaissent dans les trois circuits. Mais ce résultat n'est pas une preuve d'homologie : le regroupement utilise un événement-ancre (et non un clustering robuste), la valeur DRS brute n'a pas encore été décodée, et la projection indépendante simplifiée donne jusqu'à 15,75 m RMS sur un tour et jusqu'à 30,04 m d'erreur au point événementiel. Ces erreurs sont trop élevées pour certifier la position précise d'une remise de gaz.

Le nombre de groupes varie peu avec les rayons et tolérances testés ; cette stabilité apparente ne compense pas les défauts de projection et de sémantique du DRS. Les 98 événements ne peuvent donc pas être transformés en comparaison de qualité entre pilotes.

## Pourquoi le critère échoue aujourd'hui

1. La commande throttle est mesurée, mais la qualité de son dosage n'est pas isolée de la vitesse, du rapport, du DRS, de la géométrie et de la voiture.
2. La précision GPS locale ne passe pas un contrôle assez strict.
3. Les codes DRS sont utilisés comme valeurs brutes, sans interprétation confirmée dans cette analyse.
4. Le jeu doit distinguer les pilotes ; or les données 2024 proviennent de voitures différentes et ne permettent pas, à elles seules, d'attribuer les écarts observés au pilote.
5. Le pipeline indépendant n'est pas le script Python/SciPy de référence : ses résultats sont un diagnostic de faisabilité, pas une validation officielle.

## Décision recommandée

Ne pas retenir la mesure actuelle et ne pas inventer de coefficient ni de conversion chronométrique.

Deux solutions propres sont possibles :

### Option A — sortir ce critère du calcul chronométrique (recommandée)

Clore le critère 6 comme **non mesurable de façon fiable avec les données actuellement archivées**. Conserver la maîtrise accélération comme information descriptive / comportementale, sans score chronométrique. Les coefficients V4 et les autres caractéristiques restent inchangés tant que l'utilisateur n'a pas décidé explicitement de leur traitement. Cela permet de passer à la suite sans injecter une mesure douteuse.

### Option B — remplacer la définition par une mesure de stabilité de remise des gaz

Créer une nouvelle caractéristique distincte, fondée sur la variabilité de la commande throttle dans les fenêtres de remise des gaz, avec normalisation par vitesse, rapport, DRS et voiture, et répétition sur plusieurs tours. Elle devra être testée sur des données comparables et validée avant tout usage chronométrique. Cela nécessite une nouvelle définition et une validation dédiée ; ce n'est pas un remplacement automatique ni une conversion en secondes.

## Statut et garde-fous

**Critère 6 : NON VALIDÉ — mesure actuelle rejetée pour le calcul du temps.**

Aucun score pilote, classement ou gain en secondes n'est publié. Aucun coefficient V4, note pilote, règle gelée, paramètre pneus/trafic ou autre caractéristique n'a été modifié. Qualifications restent fermées jusqu'à décision explicite et clôture de la séquence des six caractéristiques.
