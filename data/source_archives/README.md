# Archives sources F1 — données brutes

Les deux ZIP référencés dans `manifest.json` sont les archives brutes de référence du projet.

## Politique d'utilisation

- Conserver les ZIP originaux sans les modifier.
- Utiliser en priorité `TELEMETRIE_F1_RESULTATS.zip` pour les 12 qualifications 2024 où drivers, laps, car_data et location sont présents.
- Compléter avec les flux valides de `DONNEES_F1_COMPLETES_RESULTATS.zip` pour les autres séances et événements.
- Dédupliquer les flux par circuit, session, pilote et horodatage.
- Respecter les statuts d'erreur et d'absence; aucune mesure ne doit être inventée.
- Conserver les filtres, exclusions, couverture, provenance et checksums dans chaque résultat dérivé.
- Ces données historiques sont des références de calibration et de validation, jamais des événements figés d'une nouvelle partie.

## Emplacement Git attendu

Les archives doivent être déposées ici, sans renommage :

- `data/source_archives/DONNEES_F1_COMPLETES_RESULTATS.zip`
- `data/source_archives/TELEMETRIE_F1_RESULTATS.zip`

Le dépôt utilise Git LFS pour éviter d'ajouter près de 100 Mo de binaires à l'historique Git classique.

## État du transfert

Le manifeste de provenance est versionné dans GitHub. Les deux ZIP originaux sont retrouvés et accessibles dans la bibliothèque de fichiers du projet, et peuvent être lus pour les travaux de développement. **Leur contenu binaire n'est pas encore présent dans le dépôt GitHub** : le connecteur GitHub disponible dans cet environnement ne sait créer que des fichiers texte UTF-8 et ne fournit pas de transport de fichier binaire/Git LFS. Le manifeste ne doit donc jamais être interprété comme une preuve que les ZIP sont déjà stockés dans le dépôt.

Les SHA-256 et tailles exactes figurent dans `manifest.json`; ils servent à vérifier l'intégrité lors de leur futur dépôt. Les travaux de calibration peuvent néanmoins exploiter les originaux depuis la bibliothèque et versionner dans GitHub les scripts, audits et résultats dérivés.
