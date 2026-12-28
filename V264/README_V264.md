# V264 — inventaire détaillé des entrées V117

V264 expose les champs exacts attendus par le générateur de saison V117, pilote par pilote et Grand Prix par Grand Prix.

## But

- Distinguer les données déjà disponibles des champs qui n'ont pas encore de source approuvée.
- Expliquer les champs à produire pour chaque voiture et chaque manche.
- Montrer les blocages directement dans l'écran Nouvelle partie.
- Garder le lancement verrouillé tant que les entrées obligatoires et la politique Safety Car dynamique ne sont pas raccordées.

## Politique

Aucune valeur de démonstration ou valeur neutre non approuvée n'est injectée. Les chronos neutres par circuit sont maintenant issus de V132 (1 350 portions, 18 ancres) ; V92 applique ensuite le potentiel V120 une seule fois. La graine technique reste la seule entrée de manche déclarée automatiquement assignable. Les chronos neutres des 18 circuits sont disponibles via V132 ; aucune fiche technique externe des voitures n'est nécessaire pour cette couche, et les notes pilote sont déjà consommées par le moteur. Les carburants, pneus de départ, compétences de stand, variations de rythme, nombres de tours, météo, pertes de voie des stands et stratégies restent soumis à leurs sources ou décisions validées.

## API et interface

- GET `/api/new-game/input-manifest` retourne l'inventaire structuré.
- L'API réelle expose `GET /api/new-game/input-manifest` depuis le serveur V111.
- La page `/new-game` affiche maintenant le nombre de pilotes, équipes, GP, les champs bloquants et un détail dépliable par pilote et par GP.
- Cet affichage est consultatif : il ne remplit aucun champ, ne modifie pas le brouillon et ne lance aucune simulation.
- Le rapport ne lance aucune simulation.

## Tests

`python -m pytest -q V264/test_f1_v117_input_manifest_v264.py`

Le workflow V86 inclut ce test dans la régression intégrée.

## Distinction carburant essais / carburant course — V270

Le moteur V267 possède un calcul de charge de carburant pour les essais libres, basé sur 305 km et la marge de deux tours déjà retenue pour cette fonctionnalité. Cette charge ne peut pas être réutilisée comme carburant initial d'un Grand Prix : le nombre exact de tours et la consommation de course doivent être calculés par circuit et par voiture à partir des entrées approuvées. Le champ initial_fuel_kg du contrat V117 reste donc bloquant.


## V271 — disponibilité des longueurs de piste

Le référentiel V115 fournit une longueur géométrique pour chacun des 18 circuits, y compris Hockenheim et Nürburgring. V271 expose ces longueurs comme données de géométrie uniquement. Une longueur au tour ne détermine pas le nombre de tours ni la distance totale d'un Grand Prix. Le nombre de tours reste donc une entrée explicite, non inventée, du contrat V117.

### Valeurs géométriques affichées — intégration V115

Le manifeste joint maintenant à chaque GP la longueur du tour provenant du profil V115 validé. L'écran Nouvelle partie affiche cette valeur en km et précise qu'elle ne constitue pas une distance de course. Les autres champs restent sans valeur lorsqu'aucune source approuvée ne les fournit. Le raccordement ne modifie pas le payload V117 et ne débloque pas la simulation.

## V275 — chronos neutres des 18 circuits

Le champ `base_lap_time_s` est désormais fourni au niveau du Grand Prix par V132, et non plus demandé séparément pour chaque pilote. V117 affecte le chrono propre au circuit à chacune des 18 voitures de la manche. V92/V120 applique ensuite le potentiel moteur/châssis une seule fois, aussi bien dans la chaîne saison V103 que dans la course interactive V261. Hockenheim et Nürburgring sont inclus.

Les vitesses de catégorie V132 restent provisoires et leurs réserves géométriques restent visibles. Cette livraison ne modifie aucun coefficient, aucune pondération et aucune règle sportive. Les autres champs V117 non résolus continuent de bloquer le lancement complet de saison.
