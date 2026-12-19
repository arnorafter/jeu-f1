# V88 — pont V86/V87 pour la Safety Car

## Fonction livrée
- Traduit un snapshot de classement V86 de fin de tour en états voiture V87.
- Exige un seul numéro de tour par snapshot, des identifiants uniques et des chronos non négatifs.
- Expose les transitions deploy, form_queue, call_in et restart du contrôleur V87.
- Ne fabrique ni positions spatiales, ni distances entre voitures, ni vitesse de Safety Car, ni voiture retirée absente du snapshot.

## Validation
5 tests unitaires V88 exécutés localement : 5 réussis, 0 échec. Les tests utilisent des snapshots minimaux compatibles avec le contrat des standings V86, pas le moteur V86 complet.

## Limites d'intégration
Le pont consomme des snapshots V86 mais n'est pas encore appelé depuis la boucle de simulation V86. Le dépôt ne contient pas les modules historiques importés par V86 (V40/V41/V50/V51 et leurs dépendances) ; le lancement autonome de la course V86 depuis ce dépôt n'est donc pas reproductible à ce stade. Il reste à brancher les transitions sur la boucle de course et à valider une simulation complète 18 voitures avec le paquet de dépendances source.

Aucune règle sportive, aucun coefficient validé, aucune pondération et aucune allocation pneus n'a été modifié. Aucun VSC n'est introduit.
