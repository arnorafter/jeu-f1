# V186 — critère 6 : audit événementiel réel de la maîtrise de l'accélération

Date : 23 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## 1. Données et contrôle

Source : `V186/braking_mastery_spatial_test/raw_location_and_car_data.json`, 18 tours témoins (6 Bahreïn, 6 Silverstone, 6 Spa), car_data et GPS réels.

- 6 546 échantillons car_data au total (2 063 / 1 947 / 2 536 par circuit).
- 350 points GPS pour Bahreïn_16 dans l'exemple contrôlé ; les séries GPS et car_data sont horodatées.
- Les signaux throttle comportent des valeurs intermédiaires, contrairement au signal brake quasi binaire.

## 2. Sonde événementielle exploratoire

Une sonde volontairement simple a détecté une remise de gaz candidate lorsque :
- le throttle passe de moins de 20 % à au moins 20 % ;
- le frein est inactif sur les deux échantillons de transition ;
- la progression reste monotone jusqu'à atteindre 95 % ;
- durée observée entre 0,2 et 3 secondes ;
- hausse totale d'au moins 50 points.

Les intervalles supérieurs à 0,75 s ont été exclus. Les positions GPS les plus proches dans le temps ont été associées à titre de contrôle temporel, sans projection sur la centerline.

| Circuit | Tours | Remises de gaz candidates | Pente médiane throttle |
|---|---:|---:|---:|
| Bahreïn | 6 | 33 | 55,66 points/s |
| Silverstone | 6 | 40 | 83,62 points/s |
| Spa | 6 | 41 | 50,66 points/s |
| **Total** | **18** | **114** | — |

Écart temporel maximal entre les bornes d'événements et le point GPS le plus proche : 0,228 s. Ces associations temporelles ne constituent pas une validation de position curviligne.

## 3. Ce que ce test démontre — et ne démontre pas

**Démontré :**
- les données throttle sont suffisamment riches pour détecter des transitions et des rampes ;
- la détection candidate fonctionne sur les 18 tours ;
- 114 événements peuvent être inspectés individuellement ;
- les séries temporelles réelles sont exploitables pour une étape de géométrie/synchronisation.

**Non démontré :**
- que les événements correspondent tous à des sorties de virage comparables ;
- que la pente brute mesure la maîtrise plutôt que la demande de puissance, le rapport, la vitesse, le tracé ou les conditions ;
- que les écarts entre circuits reflètent des différences de pilote ;
- qu'un classement pilote est stable entre tours et circuits.

La forte différence entre les médianes de circuit (50,66 à 83,62 points/s) montre précisément qu'une comparaison brute inter-circuits serait biaisée. Les valeurs extrêmes montrent aussi qu'une pente simple peut être sensible à l'espacement des échantillons.

## 4. Méthode nécessaire pour valider la caractéristique

1. Projeter GPS et car_data sur la centerline, sans extrapolation, en utilisant le pipeline géométrique V186 déjà audité.
2. Délimiter les fenêtres de remise des gaz sur des portions spatiales homologues.
3. Calculer progressivité, inversions/relâchements et stabilité sur le signal complet horodaté.
4. Contrôler rapport engagé, frein résiduel, vitesse d'entrée, DRS et conditions.
5. Tester plusieurs lissages, puis la répétabilité intra-pilote et la séparation inter-pilotes sur mêmes portions.
6. Écarter toute mesure qui récompense seulement une accélération plus forte ou plus précoce : cela appartient au critère 5.

Aucune note sur 100, aucun classement des pilotes du jeu et aucune conversion en secondes ne sont calculés.

## 5. État de clôture proposé

**Critère 6 : méthode candidate et faisabilité du signal établies ; validation pilote non acquise.**

Deux clôtures possibles sont présentées à l'utilisateur :
- clôture technique provisoire : conserver le signal, la sonde et les résultats comme base instrumentée, sans score pilote ; le critère est déclaré « défini, non calibré » ;
- poursuivre la validation : projection GPS, événements homologues, neutralisation des facteurs externes et tests de robustesse avant toute validation.

Aucun coefficient V4, score pilote gelé, paramètre voiture, règle pneus/trafic ou règle sportive n'a été modifié.
