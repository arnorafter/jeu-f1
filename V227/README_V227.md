# V227 — raccordement technique de la grille au mouvement et à la télémétrie

## Chaîne désormais raccordée

V227 relie, dans une seule exécution contrôlée, les éléments logiciels déjà présents :

1. **Grille officielle V224** : récupère les 18 pilotes et les six écuries.
2. **Piste V223** : charge le profil ordonné du Grand Prix demandé, issu des 1 350 portions archivées sur les 18 circuits.
3. **Mouvement V161** : fait avancer les 18 voitures sur une horloge commune et produit vitesse, accélérateur, frein et distance.
4. **Pont V160** : intègre les vitesses pour produire le progrès individuel et les compteurs de tours.
5. **Format V92** : convertit les échantillons en télémétrie intra-tour utilisable par le détecteur géométrique.

## Contrôles de sécurité des données

- Les 18 identifiants doivent être présents exactement une fois.
- Chaque voiture doit recevoir explicitement accélération maximale, freinage maximal, vitesse maximale, temps de réponse et état initial (vitesse, distance, erreur latérale).
- Aucun paramètre physique n'est dérivé des notes de pilote, des chronos ou des potentiels moteur/châssis.
- Les vitesses de piste V223 sont encore des références provisoires de répartition par catégorie. Leur utilisation nécessite donc l'option explicite `allow_provisional_track_profile=True`.
- Les données d'essai du test automatique sont synthétiques et ne sont pas une calibration du jeu.
- La sortie porte la provenance `SIMULATION_GENERATED`.

## Ce qui fonctionne et ce qui n'est pas encore validé

Le raccord logiciel complet V223 → V161 → V160 → V92 est maintenant testable et automatisé pour les 18 voitures. Cela ne transforme pas les paramètres de démonstration en données de production.

La simulation V91 par temps au tour reste distincte de la simulation cinématique V161. Il n'existe pas encore de contrat d'état partagé validé qui permettrait de fusionner ces deux modèles sans risque de compter deux fois le temps ou de modifier les règles sportives.

Les fenêtres de dépassement V92/V155 sont les consommateurs possibles des échantillons produits, mais une décision sportive exige encore des trajectoires latérales validées et une boucle de contrôle de course raccordée. V227 ne déclare donc aucun dépassement à lui seul.

## Travaux restant nécessaires avant activation sportive

1. Obtenir et valider des valeurs physiques traçables pour les 18 voitures.
2. Remplacer les enveloppes provisoires de vitesse des circuits par des profils validés.
3. Valider les trajectoires latérales, la largeur de piste et les collisions.
4. Raccorder le résultat géométrique V92/V155 au contrôle de course avec les règles déjà gelées.
5. Définir un contrat partagé V91/V161 avant de présenter la cinématique comme le moteur unique de course.

Aucune règle, pondération, note, coefficient ou version historique gelée n'est modifiée.


## Clarification de disponibilité — V91/V92/V103 indépendant de V161

Le rapport de disponibilité de V227 concerne exclusivement la session cinématique
optionnelle V161. Son statut `production_ready = false` ne doit pas être interprété
comme un blocage de la saison standard par temps au tour.

Le chemin de saison validé reste distinct : V117 construit les 18 plans explicites,
V225 raccorde la grille officielle à V91, puis V92/V103 appliquent le potentiel
statique V120 et orchestrent la saison. V224 expose ce chemin comme
`READY_V91_V92_V103_STATIC_PATH` et confirme que le mouvement intra-tour n'est
pas requis. Les valeurs physiques manquantes continuent donc de bloquer uniquement
l'exécution exploratoire V161 ; elles ne sont ni inventées ni exigées pour déclarer
disponible le moteur standard par tours.
