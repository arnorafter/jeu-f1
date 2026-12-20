# V106 — application web progressive

V106 ajoute au tableau de bord V105 :
- manifeste PWA pour installation depuis un navigateur compatible ;
- icône dédiée ;
- cache hors ligne de l'interface via service worker ;
- mémorisation locale du dernier championnat importé ;
- restauration automatique au retour ;
- suppression locale des données par le bouton Réinitialiser.

Les résultats restent importés depuis V104 : cette étape ne prétend pas encore
synchroniser les résultats avec le moteur ni générer automatiquement une saison.
Le service worker nécessite un hébergement HTTPS (ou localhost).

Tests : `python -m unittest V106.test_f1_pwa_v106`.
