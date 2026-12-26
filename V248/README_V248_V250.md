# V248–V250 — recalibration large échelle des réglages 2027

Les anciens snapshots V238–V240 restent conservés sans modification. Les nouveaux fichiers sont les références candidates versionnées pour une échelle de jeu réellement exploitée.

- V248 : sec, 18 GP × 8 réglages = 144 valeurs.
- V249 : humide, 144 valeurs.
- V250 : détrempé, 144 valeurs.
- Total : 432 optima, tous entiers et bornés de 0 à 100.

## Méthode

Chaque réglage est calculé à partir d'un indicateur géométrique adapté (charge de virages, part de ligne droite, virages lents/moyens/rapides), normalisé séparément entre les 18 circuits. Les plages de conception sont volontairement larges et différenciées selon le réglage. Ce sont des points abstraits du jeu, pas des unités physiques ni des mesures télémétriques.

La météo applique ensuite des ajustements déterministes : davantage d'appui et de hauteur de caisse en pluie, moteur moins sollicité, suspension assouplie et différentiel réduit. Les modes moteur sont maintenus au minimum à 7 afin que la règle approuvée de différence de 7 points entre séances reste possible sans sortir de l'échelle.

## Séances moteur — V251

V251 crée 216 valeurs : 18 GP × 3 météos × 2 modes moteur × 2 séances. La règle approuvée reste identique : le mode course garde sa cible en course et vaut 7 points de moins en qualification ; le mode qualification garde sa cible en qualification et vaut 7 points de moins en course.

## Préservation

V238, V239, V240 et l'ancienne calibration V244 ne sont pas écrasés. Les nouveaux snapshots sont des fichiers séparés. Les six réglages non moteur conservent une cible identique en qualification et en course. Aucun optimum n'est exposé à l'interface joueur.
