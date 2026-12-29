# V330 — intégration définitive des 18 circuits au moteur

V330 branche la décision V329 sur la sortie du calculateur V132/V133 et sur le précontrôle de nouvelle partie V114.

## Résultat intégré
- Les 18 GP du calendrier officiel sont contrôlés contre la décision V329.
- Chaque ligne de résultat chronométrique expose désormais `circuit_decision`, `accepted_for_gameplay`, la longueur de géométrie retenue et le statut des distances six caractéristiques.
- L'API de chronos détaillés expose `circuit_decision_version: V329`, `accepted_circuit_count: 18` et le registre complet des 18 décisions.
- Le précontrôle de nouvelle partie vérifie également les 18 décisions définitives.
- Les calculs V132, les ancres chronométriques, les segments et les gains moteur/châssis V120 sont conservés sans changement.
- Les neuf jeux de distances V183 restent gelés ; aucune distance manquante n'est inventée.

## Vérification
`python -m pytest -q V330/test_f1_final_circuit_integration_v330.py V133/test_f1_detailed_chrono_api_v133.py V115/test_f1_simplified_circuit_geometry_v115.py`

Le workflow V330 exécute ces tests sur chaque modification concernée.
