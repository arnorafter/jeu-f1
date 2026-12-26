# V244 — branchement des vrais référentiels de réglages

V244 lit directement les trois snapshots JSON conservés dans le dépôt :
- V238 : sec ;
- V239 : humide ;
- V240 : détrempé.

Il valide la saison, l'ordre officiel des 18 GP, les huit paramètres, le statut
APPROVED et l'échelle 0–100. Il extrait ensuite uniquement les six paramètres
non moteur, soit 324 cibles partagées (18 GP × 3 météos × 6 paramètres).

Les deux paramètres moteur ne sont volontairement pas copiés depuis les
anciennes lignes ALL_SESSIONS. Ils doivent provenir d'un jeu séparé de 216
cibles approuvées (18 GP × 3 météos × 2 paramètres moteur × 2 séances).
Le validateur refuse une couverture incomplète, des doublons, des valeurs
provisoires et des valeurs identiques entre qualification et course.

Le calcul V244 combine les six valeurs réelles du snapshot avec cette
calibration moteur complète et délègue à V242 puis V237. Aucun optimum n'est
renvoyé au joueur.

Les nombres moteur employés dans les tests sont des fixtures synthétiques,
clairement marquées TEST ONLY. Ils ne constituent pas une calibration du jeu
et ne sont jamais chargés par le code de production.

V238/V239/V240 sont lus en lecture seule : V244 ne les réécrit pas et ne
modifie pas leurs règles annuelles historiques. Tant que les 216 valeurs
moteur ne sont pas calibrées et approuvées, le calcul réel échoue volontairement
au lieu de substituer des valeurs inventées.
