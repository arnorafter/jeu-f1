# V186 — audit de provenance V174 versus V178 et contrat d'allocation (diagnostic 14)

Date : 22/12/2026
Branche : `v186-reconstructed-six-feature-engine`
Périmètre : code historique V174, manifeste et validateur V178, moteur reconstruit V186.

## 1. Résultat de la recherche dans les sources

Le code V174 conservé (`V174/f1_six_feature_telemetry_exposure_v174.py`) confirme bien une médiane glissante centrée sur cinq échantillons de vitesse, suivie de `numpy.gradient` sur les timestamps réels. C'est une implémentation attestée de V174, mais pas une preuve de l'algorithme numérique utilisé pour produire les références V178.

Le README V178 et le manifeste V178 décrivent une méthode différente et plus précise :
- fenêtre de vitesse centrée d'environ une seconde ;
- fenêtre admise seulement si sa durée est comprise entre 0,75 et 1,25 s ;
- aucun trou interne supérieur à 0,75 s ;
- accélération lissée positive ;
- seuils de throttle distincts : 60 % pour la sortie, 95 % pour la relance ;
- fenêtre spatiale de 250 m après le virage lent précédent (rayon <80 m) et de 120 m après le virage moyen précédent (rayon 80–250 m).

Le code V174 ne peut donc pas être substitué silencieusement à V178.

## 2. Différences déterminantes V174 / V178

| Élément | V174 attesté dans le code | V178 documenté |
|---|---|---|
| Lissage vitesse | Médiane centrée 5 échantillons | Fenêtre centrée ~1 s, durée contrôlée |
| Accélération | `np.gradient` après médiane | Accélération lissée, implémentation exacte non retrouvée |
| Validité temporelle | `dt` entre 0,15 et 0,40 s | Fenêtres 0,75–1,25 s ; intervalles >0,75 s exclus |
| Sortie | Accélération ≥1 m/s², throttle ≥95 %, classe précédente lente | Accélération >0, throttle moyen ≥60 %, 250 m après virage lent |
| Relance | Accélération ≥1 m/s², throttle ≥95 %, classe précédente rapide | Accélération >0, throttle ≥95 %, 120 m après virage moyen |
| Ancrage | Dernière classe de courbe dans une mémoire temporelle de 2,5 s | Portion géométrique précédente et distance curviligne |
| Exclusivité | Fermeture de trous puis ordre FEATURE_KEYS | Priorité freinage → virage → accélération |
| Distance | Vitesse instantanée × dt | Intervalle partagé aux frontières physiques selon la distance mesurée |

Autre distinction importante : V174 utilise une courbure GPS et une mémoire d'événement de 2,5 secondes ; V178 utilise les catégories des portions géométriques et des fenêtres spatiales post-virage. Les deux versions ne décrivent donc pas la même segmentation.

## 3. Ce que les fichiers V178 permettent réellement d'affirmer

Le fichier `V178/f1_seven_circuit_event_validation_v178.py` est un validateur du manifeste de résultats, pas le générateur historique des intervalles. Le manifeste conserve les résultats et les règles textuelles, mais ne permet pas de retrouver à lui seul :
- l'implémentation exacte du lissage de l'accélération ;
- la synchronisation GPS/car_data ;
- la projection de chaque échantillon ou intervalle sur l'abscisse curviligne ;
- le partage d'un intervalle traversant plusieurs portions ;
- l'ordre précis d'agrégation des mesures aux événements.

Le diagnostic 13 est donc une piste de provenance V174, pas une reproduction V178. Ses distances positives hors masque géométrique ne doivent pas être comparées comme si elles étaient des volumes V178.

## 4. Contrat à respecter pour la prochaine reconstruction

La prochaine version doit séparer explicitement quatre étapes, sans mélanger leurs responsabilités :

1. **Signal temporel** : synchroniser les timestamps, calculer la vitesse lissée selon une méthode candidate clairement versionnée, dériver l'accélération et marquer les fenêtres temporelles invalides.
2. **Géométrie** : projeter GPS sur la centerline, calculer l'abscisse curviligne orientée et identifier les portions lentes/moyennes traversées.
3. **Événements spatiaux** : construire les fenêtres 250 m / 120 m à partir de la fin de la portion d'ancrage précédente dans le sens de parcours ; conserver séparément les candidats sortie et relance tant que leur arbitrage n'est pas prouvé.
4. **Allocation physique** : découper chaque intervalle aux frontières des portions, répartir sa distance selon la vitesse mesurée et affecter chaque sous-intervalle au plus une fois selon la priorité V178 freinage → virage → accélération.

Le moteur V186 actuel attend des étiquettes `geometry_class` et `post_corner_zone` déjà calculées et utilise un signal d'accélération fourni. Il ne réalise pas encore les étapes 1 à 3 ni le partage physique des intervalles. Il reste donc un noyau de classification provisoire, pas un moteur de reproduction.

## 5. Décision

- Conserver la médiane 5 V174 comme candidat historique documenté, sans la déclarer équivalente à V178.
- Ne pas choisir arbitrairement une méthode d'accélération pour faire correspondre les zéros Canada/Japon.
- Ne pas forcer de volume, de priorité sortie/relance ou de résultat par circuit.
- Implémenter et tester séparément la projection curviligne, la synchronisation et le partage des intervalles avant de recalculer les six volumes.
- Maintenir les références V178 intactes et les zéros Canada/Japon tels que publiés tant qu'aucune reproduction indépendante ne les invalide.

## Garde-fous

Aucun coefficient V4, note des 18 pilotes du jeu, temps pilote ou règle sportive n'est modifié. Les règles pneus restent gelées. Aucun calcul de performance pilote n'est lancé. Qualifications reste hors périmètre.

## État après diagnostic 14

La recherche a fermé une fausse piste : le lissage médiane-5 est prouvé pour V174, mais ne suffit pas à prouver V178. La priorité technique est désormais l'implémentation des étapes de synchronisation, projection curviligne et découpage physique, avant toute nouvelle calibration de seuils.
