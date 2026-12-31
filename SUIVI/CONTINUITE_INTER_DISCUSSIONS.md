

## Audit des références de vitesse V359 — 31 décembre 2026

- V130 référence quatre vitesses globales : lente 139,15 km/h, moyenne 220 km/h, rapide 279,8 km/h et ligne droite 319,4 km/h. Le JSON indique qu'elles proviennent de la moyenne des vitesses de segments GPS estimées en V0 pour l'Australie et Zandvoort ; il ne contient pas les points GPS bruts, les effectifs d'échantillons, les affectations de portions ni le calcul d'agrégation reproductible.
- Les quatre valeurs sont réutilisées sur les 18 circuits. Elles restent donc des références de distribution provisoires, et non des profils empiriques propres à chaque circuit.
- V132 conserve les longueurs et rayons estimés de 1 350 portions. V223 affecte les vitesses de catégorie aux portions sans exploiter les rayons ; V161 interpole linéairement entre points successifs. Il manque une validation indépendante des transitions, freinages et profils de vitesse.
- V359 ajoute un audit reproductible des distances/nombres de portions par catégorie, des plages de rayons et des avertissements de qualité pour les 18 circuits. Il formalise les pièces nécessaires avant production : provenance et échantillons GPS traçables, calcul de référence reproductible, profils par circuit comparés à des mesures, modèle rayon/vitesse et transitions validés, résolution des avertissements géométriques.
- Aucune valeur V130, géométrie V132, ancre de qualification, coefficient, règle sportive ou donnée gelée n'est modifiée. V359 reste strictement diagnostic et marque explicitement les profils non prêts pour la production.
- Fichiers : `V359/f1_speed_reference_readiness_audit_v359.py`, tests et README V359 ; workflow `.github/workflows/v359-speed-reference-readiness-audit.yml`. Commit du workflow : `63448a045ebd4eaa67ed74d308fad0d5a59a4027`. Validation CI de V359 encore à confirmer au dernier contrôle.


## Audit des références de vitesse V359 — 31 décembre 2026

- V130 référence quatre vitesses globales : lente 139,15 km/h, moyenne 220 km/h, rapide 279,8 km/h et ligne droite 319,4 km/h. Le JSON indique qu'elles proviennent de la moyenne des vitesses de segments GPS estimées en V0 pour l'Australie et Zandvoort ; il ne contient pas les points GPS bruts, les effectifs d'échantillons, les affectations de portions ni le calcul d'agrégation reproductible.
- Les quatre valeurs sont réutilisées sur les 18 circuits. Elles restent donc des références de distribution provisoires, et non des profils empiriques propres à chaque circuit.
- V132 conserve les longueurs et rayons estimés de 1 350 portions. V223 affecte les vitesses de catégorie aux portions sans exploiter les rayons ; V161 interpole linéairement entre points successifs. Il manque une validation indépendante des transitions, freinages et profils de vitesse.
- V359 ajoute un audit reproductible des distances/nombres de portions par catégorie, des plages de rayons et des avertissements de qualité pour les 18 circuits. Il formalise les pièces nécessaires avant production : provenance et échantillons GPS traçables, calcul de référence reproductible, profils par circuit comparés à des mesures, modèle rayon/vitesse et transitions validés, résolution des avertissements géométriques.
- Aucune valeur V130, géométrie V132, ancre de qualification, coefficient, règle sportive ou donnée gelée n'est modifiée. V359 reste strictement diagnostic et marque explicitement les profils non prêts pour la production.
- Fichiers : `V359/f1_speed_reference_readiness_audit_v359.py`, tests et README V359 ; workflow `.github/workflows/v359-speed-reference-readiness-audit.yml`. Commit du workflow : `63448a045ebd4eaa67ed74d308fad0d5a59a4027`. Validation CI de V359 encore à confirmer au dernier contrôle.
