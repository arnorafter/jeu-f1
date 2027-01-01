# V440 — Abu Dhabi : validation complète des 16 virages et du tour

Date : 1 janvier 2027

## Objectif

Terminer la couverture QA du circuit Yas Marina GP 2021+ pour les duels à deux voitures, sans attendre un relevé des bordures au centimètre. La référence FIA confirme le tracé 2021+ à 16 virages et 5,281 km ; la centreline de travail V432 mesure 5 296,915 m (+0,301 %), écart conservé explicitement.

## Méthode

- Centreline OSM V432, 530 stations environ espacées de 10 m.
- Corridor V437 provisoire uniforme : 6 m de chaque côté (12 m nominal), QA seulement.
- Les 16 marqueurs de virage Track Atlas servent à localiser les fenêtres de test par fraction de tour. Ils ne sont pas assimilés à des apex FIA mesurés.
- Pour chaque virage, sélection d'une fenêtre locale de courbure stable, dans le sens gauche/droite annoncé par le marqueur, à moins de 160 m de celui-ci.
- Deux probes par virage : dépassement intérieur et extérieur, soit 32 probes.
- Chaque probe passe par V393 (rectangles orientés), V413 (balayage continu fail-closed) et V429 (stabilité intérieur/extérieur).
- Échantillonnage temporel de 0,5 s sur 8 secondes. Dimensions des voitures QA : 4,5 m × 2,0 m.

## Critères de réussite

Pour les 32 probes : zéro chevauchement de rectangles, zéro intervalle balayé non résolu, classification stable du côté intérieur et marges positives des deux voitures dans le corridor provisoire pendant les phases de chevauchement.

Le test de couverture contrôle également la boucle complète, les 16 marqueurs ordonnés et la présence du corridor sur toutes les stations.

## Limites

Ce résultat valide une matrice de scénarios synthétiques sur les 16 zones de virage et sur une centreline couvrant un tour complet. Il ne valide pas les trajectoires réelles, les apex FIA exacts, les limites asphaltées, les vibreurs, les dégagements, ni les pénalités de sortie de piste. Le profil de 12 m reste une approximation QA remplaçable.

Aucune règle sportive, aucun modèle de pénalité, aucun incident/Safety Car et aucun moteur de course ne sont modifiés.

## CI / livraison

Le workflow V396 exécute V440 et compile le module. La validation finale dépend du résultat GitHub Actions attaché au commit de cette mise à jour. PR #243 reste en brouillon ; aucun merge ni déploiement.
