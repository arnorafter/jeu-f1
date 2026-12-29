# V325 — récupération contrôlée des télémétries brutes

## Objectif
Récupérer à nouveau les fichiers bruts OpenF1 de la collecte V180, dont l'artefact temporaire d'origine n'est plus disponible, sans modifier la référence V183 broad.

## Périmètre
Le script V180 est réutilisé à l'identique : 12 cibles, six meilleurs tours valides par circuit, données car_data et GPS par fenêtres temporelles. L'inventaire de cette exécution est écrit dans V325/recovered_inventory_v325.json. Les fichiers bruts restent dans un artefact GitHub Actions temporaire (7 jours) et ne sont pas committés dans Git.

## Étape suivante
Relancer les contrôles V182 d'alignement GPS/centreline puis le moteur V183 uniquement pour les circuits qui passent les critères existants. Les géométries sources et seuils ne sont pas modifiés dans V325.

## Gouvernance
Aucune valeur V183 existante n'est écrasée. Aucun zéro, aucune interpolation, aucune imputation, aucune distance calculée à partir de la seule géométrie. Aucun score pilote, coefficient V4 ou règle sportive modifié.
