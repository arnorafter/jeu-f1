# V387 — enveloppes rectangulaires orientées pour un duel à deux voitures

V387 ajoute un audit géométrique ciblé sur l'attaquant et le défenseur désignés.
Les dimensions de chaque voiture sont des entrées explicites. L'orientation est
estimée à partir des positions Frenet synchronisées, par différences finies
centrales (ou unilatérales aux extrémités). Le chevauchement est déterminé par
le théorème des axes séparateurs (SAT) appliqué aux deux rectangles orientés.

## Portée et limites

- Le calcul porte exclusivement sur la paire explicitement désignée ; il ne
  transforme pas les interactions à trois voitures ou plus en priorité.
- Les dimensions ne sont ni devinées ni recalibrées.
- Le repère reste le plan Frenet local. La courbure réelle de la piste, les
  données de lacet véhicule et les limites latérales de piste ne sont pas
  disponibles dans cette version et ne sont pas inventées.
- V387 est un audit de géométrie, pas un contrôleur de trajectoire ni un modèle
  de contact. Il ne remplace pas V378/V379/V380/V383 et ne modifie aucun résultat
  historique.
