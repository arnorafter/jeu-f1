# V386 — raccordement des moteurs validés

V386 compose les modules d'origine sans les recopier ni les modifier :

- V385 : exécution physique et audit du scénario.
- V55 : contrôle de proximité et d'ordre de course ; il appelle les moteurs V52 et V54 d'origine.
- V52 : rythme de course, décisions de conduite et pénalité d'air sale.
- V54 : calcul d'issue du duel attaque/défense.
- V44 : état du pneu et perte de temps attribuable au graining.

## Conservation des sources

Les modules V51, V52, V54, V55 et V44 sont chargés directement depuis
F1_Race_Physics_V57_research_package.zip/F1_V52_work via zipimport.
Aucune formule n'est réécrite, aucun fichier historique n'est écrasé.

## Ordre de traitement

1. V385 vérifie d'abord la manœuvre géométrique et longitudinale.
2. Si et seulement si V385 accepte la manœuvre, V386 transmet l'événement externe à V55.
3. V55 exécute V52 et appelle le résolveur V54 ; les gains de duel restent ceux fournis par la source d'événement.
4. V44 calcule séparément la composante graining.
5. Seule la perte graining_loss_s est ajoutée au classement/chrono V52 : l'usure ordinaire, le cliff et les pertes thermiques ne sont pas ajoutés une seconde fois.

Les champs de fenêtre, d'écart maximal et de gain relatif restent des entrées obligatoires fournies par l'appelant. V386 ne fabrique aucune opportunité ni aucun gain.

## Limite de périmètre

Cette chaîne V52/V55 est le simulateur historique de recherche. Elle n'est pas branchée
automatiquement sur les chemins actifs V103/V261. Le rythme V318/V319 déjà présent
dans ces chemins ne doit jamais être réappliqué par V386. Le branchement de cette
architecture à la course active devra se faire via un adaptateur distinct qui
reçoit les écarts et chronos déjà calculés, sans double comptage.

Les coefficients historiques V52/V54/V44 sont conservés tels quels et reconnus
comme validés par le propriétaire du projet ; aucune nouvelle calibration n'est faite.


## Correction V386.1 — propagation temporelle du graining

Le chrono cumulé d'un classement après le tour où le graining est apparu doit conserver cette perte sur tous les tours suivants. La correction distingue donc :
- `elapsed_s` : perte cumulée ajoutée au tour de l'événement et à chaque tour ultérieur ;
- `last_lap_s` : perte ajoutée uniquement au tour où le graining est constaté ;
- les tours antérieurs à l'événement : inchangés.

Le test de régression couvre trois tours et vérifie que la perte n'est ni oubliée aux tours suivants ni répétée dans le temps au tour. La chaîne physique V385 et le raccord V52/V54/V44 restent inchangés sur le plan des coefficients.
