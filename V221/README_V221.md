# V221 — contrat de durée exacte pour V161

## Défaut traité

V161 calcule le nombre d'itérations avec `int(duration_s / dt_s)`. Si la durée demandée n'est pas un multiple exact du pas, la dernière fraction est silencieusement abandonnée : par exemple, 1,01 s avec un pas de 0,1 s produit une horloge finale à 1,0 s.

## Correctif additif

V221 enveloppe V161 sans modifier son code historique. Il refuse toute durée non représentable par un nombre entier de pas, vérifie les 18 identifiants avant simulation, puis contrôle le nombre de frames, l'horodatage final, la cadence et la présence exacte des 18 voitures dans chaque frame.

## Portée et limites

- Aucun paramètre d'accélération, de freinage, de vitesse, de réponse ou de piste n'est ajouté ou recalibré.
- Aucun chrono, résultat ou règle sportive n'est modifié.
- V221 ne prétend pas coupler la physique par tour V91 à V161. Il sécurise uniquement le contrat de durée de l'horloge cinématique, préalable nécessaire à une future synchronisation.
- Les durées non divisibles sont refusées plutôt que corrigées ou arrondies silencieusement.

## Tests

Tests dédiés : horizon exact, horizon tronqué, pas supérieur à la borne V161, durée non positive, booléen interdit et grille incomplète.


## Intégration dans la consolidation

V221 est maintenant inclus dans la régression V86 de la branche feature/v276-race-fuel-season-launcher. Le contrat s'applique au point de génération des runs V161 : il refuse toute durée non multiple du pas de temps et vérifie l'horloge finale ainsi que les 18 véhicules. V214 continue de recevoir un MotionRun déjà construit ; il ne fabrique pas lui-même les trajectoires. Aucun paramètre physique ou sportif n'est modifié.
