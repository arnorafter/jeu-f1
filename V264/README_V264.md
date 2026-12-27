# V264 — inventaire détaillé des entrées V117

V264 expose les champs exacts attendus par le générateur de saison V117, pilote par pilote et Grand Prix par Grand Prix.

## But

- Distinguer les données déjà disponibles des champs qui n'ont pas encore de source approuvée.
- Expliquer les champs à produire pour chaque voiture et chaque manche.
- Montrer les blocages directement dans l'écran Nouvelle partie.
- Garder le lancement verrouillé tant que les entrées obligatoires et la politique Safety Car dynamique ne sont pas raccordées.

## Politique

Aucune valeur de démonstration ou valeur neutre non approuvée n'est injectée. La graine technique est la seule entrée de manche déclarée automatiquement assignable. Les chronos, carburants, pneus de départ, compétences de stand, variations de rythme, météo, pertes de voie des stands et stratégies restent soumis à leurs sources ou décisions validées. Les 18 nombres de tours sont disponibles via V272 ; la longueur géométrique V115 et la distance officielle publiée V272 restent deux champs distincts. Le carburant initial est calculé par V279 et injecté par V280 avant simulation, sans saisie manuelle.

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

## Intégration V272 dans le manifeste

Pour chacun des 18 GP, V264 expose désormais le nombre de tours sourcé V272, son année de référence, la distance officielle publiée et l'URL de source. Le compteur d'instances non résolues passe de 162 à 180. La distance officielle publiée est conservée séparément de la multiplication longueur géométrique × nombre de tours ; aucune valeur n'est fusionnée silencieusement. Le lancement reste verrouillé tant que les autres entrées V117 ne sont pas raccordées.


## Carburant automatique V279/V280

Le champ `initial_fuel_kg` est désormais auto-assignable : V280 fournit une valeur de construction strictement temporaire en mémoire, puis V279 la remplace pour chaque GP par la consommation maximale théorique V40 en mode Performance sur le nombre de tours V272, plus deux tours de réserve. Un contrôle bloque l'appel au moteur si une valeur temporaire subsiste. Le payload utilisateur n'est pas modifié.
