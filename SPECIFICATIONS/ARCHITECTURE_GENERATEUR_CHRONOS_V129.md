# Architecture de référence — générateur de chronos V130

**Statut : architecture fonctionnelle retenue — 20 décembre 2026.**
**Cette note complète les règles déjà figées ; elle ne les remplace pas.**

## Objectif
Calculer un chrono de qualification/rythme de référence propre à chaque circuit, puis appliquer séparément les contributions de la voiture, des réglages et du pilote. Le résultat doit être cohérent avec les performances observées en 2024 sur les **16 circuits disposant des références exploitables**, sans recopier les chronos historiques comme résultats de jeu.

## Chaîne de calcul obligatoire

1. **Chrono de base du circuit** : calculé à partir du découpage du tracé en portions et de leurs caractéristiques/temps. Le découpage historique du projet distingue les portions physiques (lignes droites, virages lents, moyens et rapides) et les expositions de freinage et de traction. Freinage et traction sont des expositions superposées, pas des portions physiques supplémentaires. Le chrono de base doit être produit indépendamment des notes d'écurie, réglages et pilotes.
2. **Correction moteur et châssis** : appliquer exclusivement le référentiel V120 figé. Point neutre 70 ; moteur = 0,04 s par point × poids normalisé du GP ; châssis = 0,02 s par point × poids normalisé du GP. Les contributions moteur et châssis sont additionnées. Convention V120 : valeur positive = temps gagné, valeur négative = temps perdu. Attention au signe lors de la conversion en chrono : un gain doit diminuer le temps final.
3. **Correction des réglages** : appliquer séparément les huit paramètres officiels et leurs règles/optima propres au GP. Ne pas intégrer les réglages dans V120 ni les compter deux fois.
4. **Correction du pilote** : appliquer séparément les caractéristiques validées du pilote. Ne pas intégrer le pilote dans V120 ni le compter deux fois.
5. **Chrono final** : somme algébrique cohérente des corrections au chrono de base, avec convention explicite et tests anti-double-comptage.

## Périmètre et validation
- La cible de comparaison est la réalité 2024 sur 16 circuits pour lesquels les références nécessaires existent. Les deux autres circuits du calendrier de 18 GP ne doivent pas être inventés ni bloquer le développement : conserver un statut de données manquantes/profil simplifié tant que les données ne sont pas établies.
- Les références historiques servent à calibrer et contrôler le modèle, pas à rejouer les chronos ou à fixer artificiellement le résultat d'une partie.
- Vérifier d'abord le chrono de base circuit par circuit, puis l'effet moteur/châssis seul, puis les réglages, puis le pilote, enfin la chaîne complète. Contrôler les six équipes et les 16 circuits.
- La proximité avec 2024 est un objectif de calibration à démontrer par les tests ; ne pas annoncer qu'elle est atteinte avant d'avoir produit les comparatifs.
- Ne pas réinventer de coefficients pour les notes moteur/châssis : les constantes 0,04 et 0,02 ainsi que les poids/notes V120 sont figés et ne peuvent être modifiés sans validation explicite.
- Les anciens coefficients exploratoires du modèle par portions ne sont pas automatiquement des coefficients approuvés pour V130. Les retrouver et les documenter comme source historique, puis vérifier leur statut et leur compatibilité avant tout usage. Ne jamais les substituer au référentiel V120.
- Ne pas mélanger le chrono de base, les gains/pertes moteur-châssis, les réglages, le pilote, les pneus dynamiques, le carburant, la météo, le trafic, la stratégie ou la fiabilité.

## Implémentation V130 livrée

- V130 calcule 16 chronos de base : meilleur tour de qualification 2024 − 1,000 s.
- Chaque chrono est réparti en quatre portions physiques exclusives (ligne droite, virages rapides, moyens et lents), avec une ventilation provisoire issue des profils GPS Australie/Zandvoort V0, normalisée pour que la somme des portions égale exactement le chrono de base.
- Freinage et traction restent des expositions superposées, non additionnelles.
- V120 est ensuite appliqué séparément : chrono après voiture = chrono de base − gain V120. Les constantes 0,04 et 0,02 sont inchangées.
- Hockenheim et Nürburgring restent sans ancre 2024 et ne reçoivent aucun chrono inventé.
- V131 expose ces résultats en lecture seule via `GET /api/new-game/base-chrono`.
- Les couches réglages et pilote ne sont pas encore raccordées. La ventilation des portions est provisoire et ne constitue pas encore une validation physique de chaque portion.

## Prochaine réalisation
Construire le générateur additif V130 à partir des données et calculs de portions déjà sauvegardés dans le projet ; relier V120 comme correction séparée ; ensuite brancher les couches réglages et pilote déjà définies. Aucun nouveau coefficient validé ne doit être inventé. Toute donnée absente doit rester explicitement absente et signalée, jamais remplacée par une valeur fictive.

## Sources de référence
- `SPECIFICATIONS/MOTEUR_CHASSIS_REFERENCE_UNIQUE.md` et `V120/car_potential_calibration_v120.json` : seules références autorisées pour les gains/pertes moteur-châssis.
- Les classeurs historiques de calibration par portions du projet : sources à retrouver et vérifier avant réutilisation.
