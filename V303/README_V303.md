# V303 — verrou de traçabilité des six caractéristiques pilote

V303 formalise la distinction entre les **12 notes générales du profil V51/V116** et les **six caractéristiques directement liées au chrono** du contrat source V171 :

- performance freinage (FP) ;
- maîtrise freinage (FM) ;
- performance virages rapides (VR) ;
- performance virages lents (VL) ;
- performance accélération (AP) ;
- maîtrise accélération (AM).

Le roster de référence V19 contient bien 18 pilotes, 12 notes chacun et 900 points par pilote. Ses classements contextuels sont explicitement qualifiés d'exploratoires. Le contrat V171 indique que les six notes directes ne sont ni présentes dans ce roster ni jointes aux 18 pilotes du jeu. Ces classements et les 12 notes générales ne peuvent donc pas être substitués aux six notes directes.

## Résultat de l'audit

- 18 pilotes officiels identifiés et rapprochés entre V114 et V171.
- 12 attributs généraux validés dans le roster.
- 6 notes directes au chrono toujours sans source approuvée.
- Couverture télémétrique documentaire : 13 circuits continus, 3 agrégés seulement, 2 sans télémétrie.
- Aucun rapprochement de pilotes 2024 vers les 18 pilotes du jeu.
- Aucune formule note→secondes calculée.
- Le classeur V4 retrouvé dans la Library est explicitement un travail de calibration non validé : il reprend 17 profils, laisse Damon Hill sans notes et teste une formule à partir de trois attributs généraux avec plusieurs coefficients exploratoires. Il ne constitue pas une source approuvée des six notes directes.
- La caractéristique « Qualifications » reste hors périmètre.

V303 expose driver_pace comme **manquant**, plutôt que comme simple développement, et conserve le verrou de lancement. La politique de production incidents/Safety Car reste elle aussi manquante.

## Validation

Commande de test : python -m pytest -q V303/test_driver_chronometric_evidence_v303.py

Aucune règle sportive, aucun coefficient gelé et aucun code de production de course ne sont modifiés. Le classeur V4 reste une pièce exploratoire non promue.
