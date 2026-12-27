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


## Décision validée — caractéristique Tactique et consommation

La règle suivante est validée pour le jeu et doit être intégrée dans la prochaine version fonctionnelle du calcul carburant :

- Note de référence : **75**, sans bonus ni pénalité.
- Chaque point au-dessus de 75 réduit la consommation de **0,5 %**.
- Chaque point en dessous de 75 augmente la consommation de **0,5 %**.
- Exemples : 60 = +7,5 % ; 75 = 0 % ; 85 = −5 % ; 97 = −11 %.
- La correction s'applique à la consommation théorique du pilote et donc au carburant embarqué : en course, nombre de tours × consommation corrigée par tour, avec les deux tours de réserve déjà validés ; en qualifications, quantité correspondant exactement aux tours prévus, sans réserve de course.
- Le carburant économisé ou ajouté modifie le poids de la voiture et donc le chrono, selon l'hypothèse de calibration déjà retenue de **0,005 seconde par kilogramme et par tour**.
- La réserve de sécurité doit être calculée après correction et validée par des tests de simulation, y compris en mode moteur Performance et sous Safety Car. Aucun scénario ne doit provoquer une panne par sous-estimation.

Exemple indicatif déjà discuté : pour 60 tours et 1,5 kg/tour de référence, l'écart entre les notes 60 et 85 est de 12,5 % de consommation, soit environ 11,6 kg d'écart au départ et un gain estimatif de 0,029 s/tour (environ 1,7 s sur 60 tours), sous l'hypothèse d'une consommation régulière et d'un écart moyen de masse égal à la moitié de l'écart initial.

**Statut : règle sportive validée par l'utilisateur ; intégration dans le moteur et validation quantitative encore à réaliser.** Le coefficient de 0,5 % par point est désormais la règle retenue, pas une simple proposition. Ne pas modifier les règles carburant précédemment validées ni la réserve de deux tours.
