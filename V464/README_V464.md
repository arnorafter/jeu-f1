# V464 — entrée télémétrique synchronisée des duels live

V464 fournit une entrée explicite entre un collecteur de snapshots synchronisés
de 18 voitures et le moteur de résolution géométrique V155, puis le signal live
V462/V261.

## Fonctionnement
1. Le producteur transmet un snapshot horodaté contenant les 18 voitures.
2. V158 valide la synchronisation, les identifiants et la progression propre
   à chaque voiture.
3. V157 adapte les ticks sans inventer ni interpoler les échantillons manquants.
4. V155 résout le duel à partir des temps de franchissement à l'entrée et à la
   sortie d'une fenêtre approuvée.
5. V462 valide le résultat et V261 peut le publier dans la session live.

## Limite importante
V464 est un point d'entrée callable, pas une télémétrie que V101 produit déjà.
Le moteur V101 actuel ne fournit que des états de fin de tour et ne contient
pas de positions intra-tour synchronisées. Il faut donc un producteur externe
réel ou un simulateur intra-tour explicitement identifié avant que les scènes
de dépassement/défense s'activent automatiquement. Les tests utilisent des
données synthétiques et ne prouvent pas l'intégration à une course réelle.

Aucun dépassement, défense ou accrochage n'est déduit des écarts au classement.

Dernier correctif CI : installation explicite de pytest dans le workflow V464.
