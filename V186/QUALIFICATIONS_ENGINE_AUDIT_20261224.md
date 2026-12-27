# V186 — audit initial du chantier Qualifications

Date : 24 décembre 2026

## Résultat de l'audit du dépôt

L'audit du dépôt V186 confirme qu'il existe déjà une base de données de référence pour les qualifications, mais pas encore de moteur de qualification du jeu raccordé au moteur de simulation.

### Éléments réutilisables

- `V180/telemetry_inventory_v180.json` : inventaire de 12 circuits et 72 tours de référence (six pilotes distincts par circuit), avec présence des flux GPS et car_data pour chaque tour. Les données 2024 sont des références de mesure, pas le roster des 18 pilotes du jeu.
- `V182/README_V182.md` : neuf circuits supplémentaires acceptés pour l'alignement GPS/géométrie ; 13 des 18 GP disposent d'une base validée après dédoublonnage. Abu Dhabi et Zandvoort sont rejetés ; Imola est exclu faute de géométrie suffisante.
- `V140/f1_qualifying_telemetry_inventory_v140.py` : inventaire de 13 circuits et 78 tours sélectionnés, avec météo, secteurs et qualité géométrique documentés. C'est un inventaire, pas une formule de qualification.
- `V186/reconstructed_six_feature_engine_v186.py` : classificateur télémétrique provisoire ; il ne calcule pas une séance de qualification ni un temps de qualification des 18 pilotes.

### Absence confirmée

Aucun module ou test de moteur de séance de qualification n'est présent dans les fichiers V186 identifiés. Le dépôt contient les outils de collecte, de sélection de tours et d'alignement des données réelles, mais pas encore la logique de simulation Q1/Q2/Q3, le nombre de tentatives, l'élimination, ni le classement de qualification du jeu.

## Décision de mise en œuvre

Ne pas inventer Q1/Q2/Q3 ni le nombre de tours. La prochaine livraison est une spécification de séance qui reprend uniquement les règles de qualification déjà décidées dans les échanges/projet. Les données V180/V182 serviront ensuite à vérifier les ordres de grandeur et les distributions, sans transférer les pilotes réels dans le jeu.

## Contrats techniques à respecter

1. Entrée : les 18 pilotes et les six équipes du jeu, leurs caractéristiques existantes, la voiture gelée et les réglages de qualification.
2. Sortie : temps par tentative, meilleur temps retenu, statut d'élimination si la règle existe, ordre final des 18 pilotes.
3. Déterminisme : mêmes entrées et mêmes conditions = mêmes temps, sauf composante de variabilité explicitement spécifiée et reproductible.
4. Audit : conserver les contributions pilote, voiture, réglages et conditions séparément ; aucune double comptabilisation d'une caractéristique.
5. Non-régression : les coefficients V4, les 18 fiches pilotes, pneus/trafic, barème et paramètres gelés restent inchangés.

## Statut

**Audit terminé : données de référence présentes ; moteur Qualifications absent ; chantier ouvert.** Aucune formule ni règle sportive n'a été inventée ou modifiée dans cette livraison.
