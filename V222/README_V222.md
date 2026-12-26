# V222 — audit de disponibilité des entrées physiques

## Objet
V222 consolide en un seul rapport les sources déjà présentes dans le dépôt pour
déterminer si le moteur de mouvement peut être alimenté avec des données
physiques validées. Il s'agit d'un audit en lecture seule : aucun paramètre de
voiture ou de circuit n'est créé, estimé ou calibré.

## Résultat de l'audit
- Grille du jeu : 6 équipes et 18 pilotes confirmés.
- Les six notes directes de chronométrage par pilote ne sont pas disponibles
  dans une source validée. Les 12 attributs généraux ne sont pas utilisés pour
  les reconstituer.
- Calendrier : les 18 circuits sont inventoriés.
- Géométrie candidate : 18 circuits dans le dossier V174, mais elle reste
  dérivée de géométrie et non validée comme physique de course.
- Centreline TUMFTM mesurée disponible : 12 circuits seulement.
- Télémétrie : 13 circuits continus, 3 agrégés uniquement et 2 sans télémétrie.
  Ces catégories ne signifient pas « prêt pour la simulation de course » ;
  les 18 circuits sont encore marqués non prêts dans le contrat source V171.
- Neuf entrées nécessaires au bilan des forces restent absentes des sources
  V40/V41 : couple aux roues, puissance moteur, rapport de boîte, rayon de roue,
  coefficient d'adhérence, charge normale, force de freinage, masse sèche et
  surface de traînée.
- V161 demeure un solveur paramétré : il lui faut les limites d'accélération,
  de freinage et de vitesse par voiture, ainsi qu'un profil de vitesse par
  circuit. Les exemples de test ne sont pas des calibrations.

## Décision
**Pas de raccordement empirique complet V91/V161 à ce stade.** La prochaine
action doit être la recherche et la validation de sources pour les entrées
manquantes. Les profils géométriques modélisés et les fixtures synthétiques
restent explicitement séparés des données mesurées.

## Gouvernance
Aucune règle sportive, pondération, coefficient gelé, valeur moteur/châssis,
note pilote, modèle de pneus, trafic, classement ou version historique n'est
modifié.

## Tests
`python -m unittest V222.test_f1_physical_input_readiness_audit_v222`
