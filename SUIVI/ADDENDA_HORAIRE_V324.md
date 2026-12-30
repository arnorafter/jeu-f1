# Addendum horaire V324 — 30 décembre 2026, 23h00 (Europe/Paris)

- Dépôt contrôlé : `arnorafter/jeu-f1`. Branche de continuité `feature/v302-readiness-chrono-audit`, HEAD `3b7cc14d6f4f12d613728e828f024db7c71cb4bc`. Branche de référence `main`, HEAD `925799f8b631d02aad2c64978b6ee7054daabe3b`.
- Droits GitHub push/admin confirmés ; worktree local non exposé. Modifications faites sur une branche dédiée.
- Défaut V316 : `matrix={}` déclenchait un fallback silencieux ; les matrices injectées partielles n'étaient pas validées intégralement.
- V324 valide les 18 pilotes officiels, les 18 GP par pilote et les codes entiers du barème. Les données versionnées, le barème et les 324 associations ne changent pas.
- Trois tests ajoutés : matrice vide, ligne incomplète, code booléen. La suite V316 est ajoutée au workflow ciblé.
- Tests locaux non exécutés : absence de worktree Python local via le connecteur. CI distante à confirmer après publication.
- Aucun déploiement, paiement, activation de facturation ou modification de moyen de paiement. Avancement global maintenu à 82 %.
- Étape suivante : contrôler la CI V322/V316 et poursuivre l'audit du raccord live V261 ; ne pas activer V314 tant que les expositions V310 restent diagnostiques.
