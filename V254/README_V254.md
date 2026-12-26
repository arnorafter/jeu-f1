# V254–V255 — décisions IA d'essais et fenêtres de pneus pluie

## V254 — IA des cinq écuries adverses
Chaque pilote adverse choisit trois programmes d'essais parmi les quatre programmes validés et huit valeurs de réglage 0–100. Les choix s'appuient sur la géométrie publique du circuit, le profil du pilote et un bruit déterministe. Le niveau « réglages » du pilote réduit l'amplitude des erreurs possibles : un pilote peut être précis ou se tromper nettement. Le moteur ne lit aucun optimum caché V238–V251. Les six paramètres non moteur restent une valeur commune ; les deux modes moteur restent séparés.

## V255 — fenêtres de pneus par portion
Plages approuvées :
- Sec : 0–20.
- Intermédiaire : 30–60.
- Pluie : 70–100.

Les intervalles 21–29 et 61–69 sont des transitions volontaires. À 25, sec et intermédiaire sont à égale distance de leur fenêtre ; à 65, intermédiaire et pluie sont à égale distance. Le modèle accepte un niveau d'eau différent pour chacune des portions V132 (ou quatre valeurs par catégorie de portion), puis calcule les distances pondérées par longueur. Il ne convertit pas encore ces écarts en secondes : aucun coefficient de chrono n'a été validé. La physique de course intermédiaire/pluie reste donc désactivée et bloquée dans V91/V101.

## API
- POST /api/new-game/ai-practice/plan : plan des cinq équipes adverses, 15 pilotes et trois séances chacun.
- POST /api/new-game/tyre-window : analyse des fenêtres pneus à partir d'un tableau par portion ou de quatre valeurs par catégorie.

## Tests
python -m pytest -q V254/test_ai_free_practice_agent_v254.py V255/test_wet_tyre_windows_v255.py
