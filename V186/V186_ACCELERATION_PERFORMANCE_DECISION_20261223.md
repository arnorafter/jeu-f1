# V186 — critère 5 : performance en accélération

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## 1. Objet

Mesurer l'effet de la caractéristique pilote « performance accélération » sur le temps au tour, sans la confondre avec :
- la maîtrise de l'accélération (critère 6) ;
- la performance de freinage ou les virages ;
- les coefficients V4 et les notes pilote gelés.

## 2. État des données vérifié

Le socle GPS/projection/synchronisation est validé sur les 18 tours témoins Canada, Japon et Autriche (diagnostic 15). Cela autorise l'analyse des intervalles synchronisés, mais ne valide pas leur affectation aux événements d'accélération.

La référence V178 définit deux familles candidates :
- sortie : accélération lissée positive, throttle moyen ≥60 %, dans les 250 m après la portion lente précédente (rayon <80 m) ;
- relance : accélération lissée positive, throttle ≥95 %, dans les 120 m après la portion moyenne précédente (rayon 80–250 m).

Les diagnostics 09 à 14 montrent :
- chevauchements spatiaux importants entre les deux masques ;
- reconstruction actuelle incompatible avec les zéros V178 en sortie de virage au Canada et au Japon ;
- médiane glissante 5 échantillons puis gradient attestée dans V174, mais non prouvée comme méthode V178 ;
- générateur historique V178 et arbitrage exact des chevauchements non retrouvés.

Les volumes V178 de référence sur les sept circuits restent conservés ; ils ne sont pas recalibrés.

## 3. Méthode de mesure de performance proposée

Une fois les intervalles admissibles établis et affectés sans ambiguïté :

1. Comparer les pilotes sur les mêmes portions d'accélération, circuit par circuit.
2. Utiliser les intervalles synchronisés et leurs distances GPS projetées.
3. Mesurer le temps réel parcouru sur chaque portion par intégration intervalle par intervalle : `dt = distance_intervalle / vitesse_moyenne_intervalle`.
4. Comparer ce temps à une référence commune construite sur les mêmes portions et les mêmes conditions d'échantillonnage.
5. Agréger les écarts de temps par pilote, en conservant les résultats par circuit et par type de portion.
6. Écarter les portions non comparables ; ne pas remplacer les données manquantes par une moyenne inventée.

Cette méthode produit directement un écart en secondes. Elle n'introduit aucun coefficient note→secondes et ne modifie pas V4.

## 4. Décision de validation

**CRITÈRE 5 NON VALIDÉ — conversion en secondes définie, mais calcul pilote bloqué.**

Il manque encore une classification V178 reproductible des intervalles sortie/relance. Choisir arbitrairement une priorité entre les masques ou une dérivée de vitesse donnerait un résultat artificiel. Aucun score pilote ni gain/perte en secondes n'est publié à ce stade.

## 5. Action technique obligatoire avant calcul

- reconstruire les événements sur abscisse curviligne avec les ancrages précédents ;
- conserver les deux masques et les distances aux deux ancres dans le journal d'audit ;
- tester la fenêtre temporelle centrée sur intervalle avec les méthodes d'accélération candidates, sans en déclarer une historique sans preuve ;
- documenter les cas de chevauchement et l'effet de chaque arbitrage ;
- comparer les six volumes V178 séparément sur les sept circuits de référence ;
- ne retenir aucune règle qui ne passe pas les contrôles de conservation de distance et de reproduction.

Aucun seuil 250 m / 120 m / 60 % / 95 %, aucune note pilote, aucun coefficient V4, aucune règle pneus/trafic gelée ne sont modifiés.

## 6. Suite séquentielle

Le critère 6 (maîtrise accélération) ne commence pas avant clôture du critère 5. Les règles de maîtrise devront mesurer la progressivité et la coordination de l'accélérateur, sans recompter la performance pure déjà mesurée ici.
