# V282 — audit de la note tactique source des profils V51

Cette étape inspecte le schéma réellement embarqué de `DriverProfileV51` et les 18 profils officiels construits par V116. Elle publie les noms de champs correspondant à « tactique » et leurs notes, sans modifier les profils.

Le champ autoritaire doit être confirmé avant tout raccord au carburant. Le calcul validé à appliquer ensuite est : multiplicateur = `1 + (75 - note_tactique) / 100`. Une note de 75 laisse la consommation inchangée ; chaque point au-dessus réduit la consommation de 1 %, et chaque point en dessous l'augmente de 1 %.

Cette audit ne change ni les notes, ni les coefficients, ni la simulation. Il ne valide pas encore l'intégration du carburant de course.


## Règle de correction tactique — helper pur

Le module expose maintenant `tactic_fuel_multiplier_v282` : `1 + (75 - note) / 100`. Les notes 60, 75 et 100 donnent respectivement 1,15, 1,00 et 0,75. Le helper refuse les notes hors de 60..100, les booléens et les types non entiers. `adjusted_fuel_burn_v282` vérifie également une consommation de base positive et finie. Ces helpers sont testés mais ne sont pas encore raccordés au calcul V91 ni au lancement V117 ; aucune entrée carburant n'est donc résolue à ce stade.
