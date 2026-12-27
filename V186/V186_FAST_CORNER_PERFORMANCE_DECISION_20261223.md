# V186 — décision critère 3 : performance en virage rapide

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Décision

**Classification des portions de virage rapide : VALIDÉE sur les 18 tours témoins.**  
**Mesure de performance pilote (temps gagné/perdu) : NON CALCULÉE à ce stade.**

Le critère désigne la capacité à conserver de la vitesse dans les portions géométriquement classées « virage rapide ». La mesure télémétrique pertinente est la vitesse dans ces portions ; l'accélération et l'accélérateur restent des variables de contrôle, pas des substituts à la vitesse.

## Preuve de classification

Comparaison des distances affectées à « fast_corner » sur les six tours de chaque circuit, diagnostic V186 n°16 :

| Circuit | Référence V178 | Reconstruction | Écart |
|---|---:|---:|---:|
| Canada | 5 355,6 m | 5 371 m | +0,29 % |
| Japon | 7 373,4 m | 7 327 m | -0,63 % |
| Autriche | 4 843,1 m | 4 757 m | -1,78 % |

Les trois écarts sont inférieurs à 2 %. Le diagnostic indépendant n°1 obtenait déjà des écarts compris entre -0,7 % et -0,1 % environ ; la géométrie et l'allocation des portions rapides sont donc cohérentes entre les rejeux.

## Règle retenue pour le moteur

1. Une portion est un virage rapide si son étiquette provient de la géométrie de référence V178 ; ne pas reclasser avec un seuil télémétrique improvisé.
2. La vitesse est mesurée sur les intervalles car_data synchronisés et projetés sur la portion.
3. Les intervalles sont affectés une seule fois ; priorité freinage puis virage puis accélération.
4. Ne pas utiliser le drapeau géométrique « traction présente » comme mesure de performance.
5. Ne pas modifier les coefficients V4, les notes des pilotes, ni les règles pneus/trafic.

## Limite explicite

La proximité des volumes valide l'identification et l'exposition des portions, pas encore une note de pilote ni une conversion en secondes. Pour établir cette dernière, il faudra comparer les vitesses sur des portions homologues et comparables, sans confondre vitesse absolue du circuit, voiture, conditions ou réglages. Aucun coefficient temps n'est inventé ici.

## Conclusion

La porte de classification du critère 3 est franchie sur les 18 tours témoins (Canada, Japon, Autriche). La prochaine caractéristique à traiter est le critère 4 : performance en virage lent.
