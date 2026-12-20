# V111 — service web de l'application F1

V111 ajoute un serveur Python standard-library, sans dépendance applicative
externe, qui sert directement la PWA V105 et expose les exports V104.

## Routes
- `GET /` et fichiers locaux : interface PWA V105, manifeste, icône et service worker.
- `GET /api/health` : état de santé du service.
- `GET /api/season` : dernier export V104 validé ; renvoie 404 si aucun championnat
  n'a été publié et 503 si le fichier est invalide.

Le service est volontairement en lecture seule : aucune route publique ne peut
modifier ou remplacer un championnat. Le fichier est déterminé par
`F1_SEASON_FILE`, par défaut `V111/data/season.json`. Le stockage local du
service Render est éphémère sans disque persistant configuré ; cette version
ne prétend donc pas assurer la conservation durable des parties.

## Lancement
`python V111/f1_web_service_v111.py`

Render fournit automatiquement `PORT`. Le fichier `render.yaml` décrit le
déploiement Python à partir de la racine du dépôt.

## Tests
`python -m pytest -q V111/test_f1_web_service_v111.py`

V111 héberge le tableau de bord et prépare son alimentation. L'interface de
création de partie, la construction des plans GP à partir de choix joueur,
l'écriture durable des sauvegardes et la simulation déclenchée par l'utilisateur
restent des étapes ultérieures.


## Validation renforcée (V112)

Le validateur d'API rejette maintenant explicitement les totaux NaN/Infinity,
les temps de course non finis, les lignes de classement mal formées et les
structures Safety Car incorrectes. Il ne modifie aucun calcul de course ni
aucune règle sportive. Les tests de non-régression couvrent ces entrées.
