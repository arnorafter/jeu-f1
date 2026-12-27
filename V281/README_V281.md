# V281 — audit des 12 caractéristiques pilotes

Cette version mesure, sans modifier le jeu, si chaque note pilote de 60 à 100 produit un effet observable dans la décision de course.

L'audit compare pour chacun des 18 pilotes une note basse (60) et une note haute (97), en neutralisant uniquement la validation d'enveloppe pour l'expérience isolée, dans 160 situations identiques couvrant rythme, pneus, pluie, Safety Car, position, pression de course et marge carburant.

Il recense également les références de chaque caractéristique dans les fichiers Python suivis et dans l'archive runtime historique.

Résultat attendu : distinguer les caractéristiques qui agissent déjà sur les décisions, celles qui agissent sur la physique et celles qui sont seulement enregistrées sans effet. Aucune valeur ni règle sportive n'est modifiée par cet audit.

## Résultats de l'audit initial (18 pilotes × 160 situations)

- **Dépassement, défense, prise de risque, gestion des pneus, tactique, résistance à la pression** : effet mesuré dans le moteur de décision V51. Ces effets agissent principalement sur le choix ATTACK / DEFEND / PRESERVE / NORMAL ; ils ne constituent pas encore tous une mécanique géométrique de dépassement ou d'incident.
- **Réglages** : utilisé par l'IA des équipes rivales V254 pour réduire l'incertitude de ses estimations de réglage (rayon d'erreur dépendant de la note). Ce n'est pas encore un effet symétrique sur les retours du pilote de l'équipe du joueur.
- **Qualifications** : aucune référence de production trouvée ; le module V187 ne fait que transférer un classement qualificatif déjà calculé vers la grille.
- **Virages rapides, virages lents, pilotage sec, pilotage pluie** : présents dans le prototype archivé V52, dont les coefficients sont explicitement exploratoires. Ses consommateurs sont d'anciens prototypes/démos V54/V55 dans l'archive, pas le chemin de lancement actuel V280/V91.
- **Gestion des pneus** : en plus du choix de mode V51, la note est transmise directement au moteur physique V40/V41 par V86/V91 et V267.

V153/V154 restent des expériences d'observation et ne valident aucun coefficient de conversion note → secondes. Les coefficients V52 (dont 0,004 s par point) ne sont donc pas promus en production sans nouvel essai contrôlé.
