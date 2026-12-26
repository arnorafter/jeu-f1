# V266 — choix et confidentialité des essais libres

- Le formulaire Nouvelle partie propose, pour chacune des trois séances, un programme technique, une orientation course/qualification, une charge d'essence (10/25/50/100 %) et un composé de pneus.
- L'API valide les trois choix indépendamment. L'orientation, le programme technique et le carburant sont explicitement privés ; le composé de pneus est public.
- Le contrat de classement accepte les données de chronométrage des 18 pilotes, trie les meilleurs temps, calcule les écarts et conserve les pilotes sans temps.
- Depuis V267, la page Nouvelle partie transmet chaque séance au moteur physique V40/V41 ; le classement complet est affiché automatiquement après chacune.
- Les choix privés ne figurent jamais dans la projection publique. Le composé de pneus reste visible.
- Les tests V266 couvrent la validation, les endpoints, la confidentialité, le tri, les écarts, les 18 pilotes et le nouveau raccordement UI.

Voir `V267/README_V267.md` pour le détail de la simulation physique, la référence carburant et les limites encore bloquantes.
