# V260 — commandes joueur prises en compte par tour

V260 ajoute au moteur V101 un callback facultatif appelé au début de chaque tour. Il reçoit uniquement les classements, le registre physique et les arrêts des tours déjà terminés.

Il peut renvoyer :
- `engine_modes` : mode moteur pour une voiture sur le tour qui commence ;
- `pit_compounds` : composé slick choisi pour un arrêt à la fin du tour indiqué.

Les anciennes utilisations de V101 restent compatibles : le callback est facultatif. Les calendriers d'arrêts et modes moteur déjà configurés restent inchangés si le callback ne fournit pas de remplacement.

Garde-fous :
- aucune donnée du tour courant ou futur n'est transmise au callback ;
- voiture inconnue, composé invalide, mode moteur invalide, directive non reconnue ou arrêt en double sont refusés ;
- la callback ne peut pas modifier la Safety Car ni inventer un événement météo ;
- les pneus humides restent désactivés.

**Limite :** ceci permet au moteur d'accepter des décisions de stratégie entre les tours, mais ne constitue pas encore une session web persistante qui attend les clics du joueur en direct. Le bouton STOP au repère du box et RELEASE au signal du mécanicien restent une étape séparée de l'animation et du contrôle des stands.

Tests : `python -m pytest -q V260/test_live_lap_control_v260.py`
