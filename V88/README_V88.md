# V88 — pont V86/V87 pour la Safety Car

## Fonction livrée
- Traduit un snapshot de classement V86 de fin de tour en états voiture V87.
- Exige un seul numéro de tour par snapshot, des identifiants uniques et des chronos non négatifs.
- Expose les transitions deploy, form_queue, call_in et restart du contrôleur V87.
- Ne fabrique ni positions spatiales, ni distances entre voitures, ni vitesse de Safety Car, ni voiture retirée absente du snapshot.

## Validation
5 tests V88 réussis. Le workflow GitHub Actions exécute désormais les tests V86 à V90 ensemble depuis un checkout vierge : 32 tests réussis.

## Limites d'intégration
V86 fournit actuellement un numéro de tour commun aux 18 voitures. V88 peut donc raccorder les snapshots au contrôle Safety Car, mais ne peut pas identifier de vrais retardataires. La progression individuelle des tours reste à ajouter au moteur V86 avant d'activer le scénario de libération des retardataires via V89.

Aucune règle sportive, aucun coefficient validé, aucune pondération et aucune allocation pneus n'a été modifié. Aucun VSC n'est introduit.
