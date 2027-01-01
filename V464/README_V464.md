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
V373 fournit maintenant des segments longitudinaux synthétiques à pas de 0,5 s,
avec un watermark temporel global ; V261 les collecte et les expose dans la
session live au fur et à mesure. Ces données peuvent alimenter V158/V157, mais
V261 ne les transmet pas encore à V464 pour résoudre des duels : il manque les
fenêtres de dépassement approuvées par circuit. Les tests synthétiques valident
le contrat et le raccordement du flux, pas une télémétrie latérale réelle.

Aucun dépassement, défense ou accrochage n'est déduit des écarts au classement.

Dernier correctif CI : installation explicite de pytest dans le workflow V464.
