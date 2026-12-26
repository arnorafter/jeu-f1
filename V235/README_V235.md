# V235 — réglages conseillés visibles dans la création de partie

L'écran « Nouvelle partie » permet maintenant de choisir chacun des 18 Grands Prix et de consulter les huit réglages de départ recommandés par le profil du circuit : ailerons avant/arrière, hauteur de caisse, modes moteur course/qualification, suspension, freinage et différentiel.

Les repères de vitesse en ligne droite et dans les virages lents, moyens et rapides sont également affichés.

**Limite importante :** les recommandations V229 restent des bases de départ provisoires fondées sur la géométrie simplifiée. Elles sont présentées comme conseils pour préparer les essais libres ; cette livraison ne les applique pas encore au calcul des performances en course et ne modifie aucun coefficient ou règle validée.

## API

- `GET /api/new-game/setup-baselines` : les 18 profils dans l'ordre officiel.
- `GET /api/new-game/setup-baselines?gp=Monza` : un seul circuit.
- Un circuit inconnu renvoie HTTP 404.

## Vérification

`PYTHONPATH=V91:V92:V93:V94:V95:V96:V97:V111:V114:V115:V120:V130:V132:V229:V235 python -m unittest V235.test_circuit_setup_api_v235 -v`
