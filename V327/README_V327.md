# V327 — traçabilité télémétrie OpenF1 au niveau des tours

V327 ajoute la traçabilité des 72 tours retenus par la récupération V325 : 12 circuits × 6 tours. Chaque tour conserve le pilote instrument 2024, le numéro de tour, la fenêtre temporelle et les nombres d'échantillons voiture/GPS.

Cette livraison facilite le contrôle des sources et la reprise circuit par circuit. Elle ne transforme pas les données auxiliaires en distances des six caractéristiques. La validation géométrique V182 et le calcul événementiel V183 restent obligatoires avant toute promotion.

Test : `python V327/test_openf1_lap_traceability_v327.py`.
