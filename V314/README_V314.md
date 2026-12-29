# V314 — raccordement contrôlé de la chronométrie pilote

V314 raccorde le delta chronométrique candidat V2 par tour au lancement d'un GP interactif V261.

## Fonctionnement
- Source des notes/coefficient : V304 (18 pilotes, six traits FP/FM/VR/VL/AP/AM ; R reste exclu).
- Source de l'exposition par circuit : matrice V311 calculée à partir des événements par tour V310.
- Pour chaque pilote et GP, V311 fournit `gp_cumulative_delta_s`, un delta candidat en secondes par tour.
- V314 ajoute ce delta une seule fois au `base_lap_time_s` de la voiture préparée, avant l'appel au moteur V101.
- Les effets voiture/châssis V92/V120 restent appliqués en amont et ne sont ni remplacés ni recalculés.

## Garde-fou indispensable
Les expositions V310 sont encore diagnostiques, pas des volumes événementiels définitivement validés. En conséquence, le raccordement live est **désactivé par défaut**. Il ne s'active que si le payload de lancement contient explicitement :

```python
payload["driver_chronometry_enabled"] = True
```

Le rapport de lancement et l'état de course exposent la version, le GP, la provenance, les 18 deltas et le caractère diagnostique. Aucun score pilote, coefficient V2, profil, circuit, moteur ou règle sportive n'est modifié. Ne pas considérer le mode opt-in comme une calibration finale ni comme une activation dans toutes les nouvelles parties.

## Tests
- 18 pilotes et 18 circuits : correspondance exacte pilote-GP.
- Delta appliqué une fois, par tour, dans `base_lap_time_s`.
- Différenciation des expositions selon le GP.
- Refus des grilles incomplètes, doublons, matrice invalide et GP inconnu.
- Test V261 : mode désactivé par défaut ; activation explicite visible dans le snapshot de la course.

Le workflow V86 inclut les tests V314 et V261, et se déclenche sur les modifications de V314. Attendre la CI avant de considérer le raccordement techniquement validé.
