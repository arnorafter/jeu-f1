# V463 — scènes dynamiques de duel et d'incident

V463 formalise la sélection des scènes de replay à partir d'événements déjà
confirmés :
- dépassement confirmé → scène OVERTAKE ;
- défense confirmée → scène DEFENCE ;
- incident COLLISION confirmé → scène CONTACT ;
- autres incidents → scène INCIDENT.

La scène CONTACT ne crée jamais un accrochage. Elle n'est affichée que si
l'événement V373 porte explicitement le type COLLISION. La politique V373
conserve son taux de collision de duel par défaut à zéro : pas de collision
artificielle injectée pour faire du spectacle.

Le rendu HTML V261 anime maintenant la défense confirmée et différencie un
contact confirmé d'un incident sans contact. Les tests V463 vérifient le
choix des scènes et l'absence d'invention d'issue sportive.
