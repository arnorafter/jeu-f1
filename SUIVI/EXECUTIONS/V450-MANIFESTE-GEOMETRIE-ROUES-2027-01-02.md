# V450 — contrat de manifeste des dimensions de roues sourcées

Date : 2027-01-02, 04:57 Europe/Paris

## Priorité et constat
V449 confirme que V393 ne peut compter les roues hors piste sans empattement et voie explicites pour les 18 voitures. La recherche dans le dépôt n'a révélé aucun manifeste existant contenant ces valeurs avec provenance exploitable. Les valeurs de fixtures V395 (4,5 m / 2,0 m) sont synthétiques et ne doivent pas être promues en données de production.

## Livraison additive
V450 ajoute un contrat de manifeste qui :
- exige exactement 18 identifiants de roster distincts ;
- exige exactement un enregistrement par voiture, sans doublon ni identifiant inconnu ;
- exige empattement et voie d'essieu finis et strictement positifs ;
- exige émetteur, fichier source, date/révision, spécification véhicule, licence et SHA-256 ;
- restitue deux mappings dans l'ordre du roster, prêts à être passés à V393.

Aucune dimension réelle n'est fournie ou inventée. Les valeurs présentes dans les tests sont exclusivement des fixtures synthétiques QA.

## Tests
Le workflow V450 dédié exécute six tests unitaires et compile le module. Le résultat CI doit être vérifié avant de considérer V450 validée. Aucun test local n'est revendiqué dans cet environnement.

## Limites et suite
V450 ne raccorde pas encore le manifeste à V393/V395 et ne lève pas le verrou de latéralité. La suite exige d'acquérir les fiches techniques traçables des 18 voitures, puis de brancher le manifeste accepté aux appels V393/V395. Tant que les données réelles manquent, l'acceptation du dépassement reste fail-closed.

Aucune règle sportive, dimension réelle, largeur de circuit, coefficient, calibration ou version antérieure n'a été modifiée.
