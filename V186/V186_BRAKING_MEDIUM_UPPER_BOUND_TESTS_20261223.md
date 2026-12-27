# V186 — essais de borne supérieure du freinage moyen

Date : 2026-12-23  
Statut : résultats mesurés sur données réelles ; réglage candidat, validation complète non acquise.

## Protocole

Rejeu GitHub Actions `51286551416` sur les 18 tours témoins V178 (6 Canada, 6 Japon, 6 Autriche), à partir de l'archive OpenF1 V180 vérifiée contre les sources brutes.

Le seuil de freinage fort reste strictement fixé à **22,222222 m/s²**. Trois règles de freinage moyen ont été comparées :
- référence actuelle : décélération positive sous 22,222222 ;
- essai borne supérieure 21 : freinage moyen si décélération positive et strictement inférieure à 21 ;
- essai borne supérieure 20 : freinage moyen si décélération positive et strictement inférieure à 20.

Dans les deux essais, la plage entre la borne testée et 22,222222 n'est affectée ni au moyen ni au fort. Aucun coefficient V4, aucune note pilote et aucune règle pneus/trafic ne sont modifiés.

## Résultats — freinage moyen

Distances cumulées sur les 6 tours du circuit :

| Circuit | Référence V178 (m) | Actuel sans borne (m) | Écart actuel | Borne 21 (m) | Écart 21 | Borne 20 (m) | Écart 20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canada | 1 833,672 | 2 091,601 | +14,07 % | 1 986,162 | +8,32 % | 1 873,627 | +2,18 % |
| Japon | 2 851,021 | 2 823,212 | −0,98 % | 2 730,249 | −4,24 % | 2 637,439 | −7,49 % |
| Autriche | 1 948,171 | 2 181,717 | +11,99 % | 2 042,422 | +4,84 % | 2 001,644 | +2,74 % |
| **Moyenne des écarts absolus** | — | — | **9,01 %** | — | **5,80 %** | — | **4,14 %** |

La borne supérieure 20 est la meilleure des deux variantes testées : écart absolu moyen 4,14 %, contre 5,80 % à 21 et 9,01 % sans borne.

## Contrôle — freinage fort

Le classement fort reste inchangé dans les deux essais, car son seuil reste 22,222222 m/s² :

| Circuit | Référence V178 (m) | Candidat V186 (m) | Écart |
|---|---:|---:|---:|
| Canada | 2 136,443 | 1 857,474 | −13,06 % |
| Japon | 763,015 | 984,957 | +29,09 % |
| Autriche | 1 223,181 | 1 080,240 | −11,69 % |

## Décision proposée

Retenir **20 m/s² comme borne supérieure candidate du freinage moyen** pour la suite des essais, car elle rapproche le mieux les volumes moyens des références sur les trois circuits. Ne pas la présenter comme validation finale du bloc freinage : le freinage fort conserve des écarts importants, en particulier au Japon (+29,09 %), et la plage 20–22,222222 m/s² reste volontairement non classée dans cette expérience.

La prochaine correction doit donc porter sur l'affectation/mesure du freinage fort et sur le traitement documenté de cette plage, sans déplacer le seuil fort ni toucher aux coefficients gelés.

## Traçabilité

- Branche : `v186-reconstructed-six-feature-engine`
- Run de rejeu : https://github.com/arnorafter/jeu-f1/actions/runs/51286551416
- Artifact : `v186-witness-feature-replay`, ID `17643471656`
- Données : archive V180 `ef674f9e218d89845bc9dfd392f3c8ed910c118112145e555044b79fe98e575f`
- Statut historique : reproduction exacte V178 non acquise ; ces valeurs sont une comparaison de rejeu V186 sur témoins réels, pas une prétention de reproduction complète.
