# V455 — règle simple de Safety Car en fin de course

V455 encode de façon isolée la règle validée par l'utilisateur :

- Une Safety Car déclenchée avant les trois derniers tours suit la procédure normale existante.
- Une Safety Car déclenchée pendant l'un des trois derniers tours provoque un drapeau rouge, puis une reprise de trois tours exactement.
- Cette reprise est déclenchée même si une ou plusieurs Safety Cars ont déjà eu lieu plus tôt dans la course.
- Si une nouvelle Safety Car intervient pendant les trois tours de reprise, la course se termine à la fin de ces trois tours. Elle ne repart pas pour trois tours supplémentaires.

Le module ne choisit pas quand un incident déclenche une Safety Car et ne remplace pas le moteur V101/V127. Il fournit la décision de procédure à raccorder au contrôle de course.

Tests : `python -m unittest discover -s V455 -p 'test_*.py' -v`.
