# V381 — coordinateur de phases de dépassement

V381 construit une trajectoire latérale cible pour deux voitures à partir d'un
scénario explicitement renseigné en quatre phases contiguës : approche,
roulage côte à côte, sortie, retour vers la ligne cible. Les fenêtres temporelles
et les points de trajectoire sont fournis par l'appelant.

Les 16 autres flux sont conservés sans modification. La sortie est un run V377
compatible avec V380 pour le suivi temporel, puis V378 pour l'audit d'enveloppe.

V381 ne décide ni de la légalité ni de la réussite du dépassement. Il ne déduit
aucune dimension de voiture, largeur de piste, limite FIA, trajectoire idéale,
vitesse ou accélération. Aucun paramètre sportif gelé n'est modifié.

Validation : `PYTHONPATH=. python -m unittest V381.test_overtake_phase_coordinator_v381 -v`.
