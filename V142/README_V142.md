# V142 — contrôle d'intégrité des centerlines

V142 contrôle la ressource géométrique TUMFTM importée en V141 avant son emploi dans une calibration multi-circuit.

Contrôles :
- unicité des circuits et cohérence du nombre de points déclaré ;
- coordonnées numériques et finies ;
- fermeture de chaque ligne centrale ;
- absence de segments de longueur nulle ;
- calcul de longueur fermée et bornes de pas entre points.

Le contrôle porte uniquement sur l'intégrité structurelle des 12 géométries importées. Il ne valide ni leur alignement GPS, ni leur correspondance avec les portions du classeur, ni une vitesse par portion. Le circuit absent de la ressource TUMFTM reste explicitement absent ; aucune géométrie n'est inventée.

Aucun chrono de production, coefficient, réglage ou règle sportive n'est modifié.
