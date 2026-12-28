# V282 — audit de la note tactique source des profils V51

Cette étape inspecte le schéma réellement embarqué de `DriverProfileV51` et les 18 profils officiels construits par V116. Elle publie les noms de champs correspondant à « tactique » et leurs notes, sans modifier les profils.

Le champ autoritaire doit être confirmé avant tout raccord au carburant. Le calcul validé à appliquer ensuite est : multiplicateur = `1 + (75 - note_tactique) / 100`. Une note de 75 laisse la consommation inchangée ; chaque point au-dessus réduit la consommation de 1 %, et chaque point en dessous l'augmente de 1 %.

Cette audit ne change ni les notes, ni les coefficients, ni la simulation. Il ne valide pas encore l'intégration du carburant de course.
