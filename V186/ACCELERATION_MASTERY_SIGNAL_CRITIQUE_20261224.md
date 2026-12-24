# Critère 6 — analyse critique du signal de maîtrise de l'accélérateur


## Analyse critique du signal — 24 décembre 2026

Relecture statique du détecteur officiel après la contre-vérification indépendante.

### Constats vérifiés dans le code
- La fenêtre d'événement commence au premier passage brut de l'accélérateur de moins de 20 % à au moins 20 %, puis s'arrête au premier échantillon médian (filtre de 3 points) atteignant 95 %.
- La forme intermédiaire de la commande n'intervient pas dans la sélection de l'événement ; elle n'est mesurée qu'après sélection via pente, inversions et dispersion.
- La validité GPS/car_data est contrôlée, mais aucun seuil maximal de résidu de projection GPS n'est appliqué directement à chaque événement.
- Le nombre d'événements par tour varie fortement ; il ne peut pas être utilisé comme score de performance pilote.
- Le rayon spatial de 100 m sert au regroupement exploratoire, pas à certifier que deux événements sont des situations de conduite homologues.

### Conséquence méthodologique
Le détecteur identifie une remise de gaz, mais ne mesure pas encore la qualité de son dosage. En particulier, une montée régulière et une montée hésitante peuvent toutes deux franchir les seuils 20 % puis 95 %. Il faut comparer la commande à une situation de conduite comparable (même zone, vitesse d'entrée, rapport, accélération longitudinale et état DRS), et non classer les pilotes sur la seule pente ou le nombre d'événements.

### Prochaine expérimentation recommandée
Conserver les seuils historiques comme détecteur de fenêtres, puis calculer séparément, sans score pilote :
1. le temps entre 20 % et 95 % ;
2. les baisses de commande supérieures à 2 points pendant la fenêtre ;
3. l'écart de commande par rapport à la médiane des passages homologues dans la même zone ;
4. la répétabilité de ces mesures sur plusieurs tours valides.

La comparaison inter-pilotes reste bloquée tant que la définition des passages homologues et le contrôle de résidu GPS par événement ne sont pas établis. Aucun coefficient ni conversion en secondes n'est autorisé à ce stade.

**Statut critère 6 inchangé : NON VALIDÉ.**
