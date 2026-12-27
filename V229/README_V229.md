# V229 — réglages par circuit et vitesses réalistes

V229 répond au besoin de cohérence entre le tracé, les ailerons, les vitesses de pointe et les vitesses en virage.

## Réglages automatiques de départ
Les 18 circuits reçoivent une recommandation pour les 8 paramètres déjà validés :
- aileron avant et arrière : charge relative de 1 à 10 ;
- hauteur de caisse ;
- mode moteur course et qualification ;
- suspension ;
- répartition de freinage ;
- différentiel.

La recommandation tient compte de la proportion de lignes droites, virages lents, moyens et rapides issue de la géométrie V115. Exemple : Monza reçoit une faible charge d'aileron pour favoriser la vitesse de pointe ; Zandvoort reçoit une charge élevée pour privilégier l'appui dans les virages.

Il s'agit du réglage de départ automatique. Les trois séances d'essais libres et les retours du pilote/ingénieur restent nécessaires pour le peaufiner.

## Enveloppes de vitesse
Les 18 circuits disposent de plages cibles séparées pour :
- vitesse maximale en ligne droite, sans DRS ni aspiration : 292 à 355 km/h selon le profil ;
- virages lents : 105–150 km/h ;
- virages moyens : 155–215 km/h ;
- virages rapides : 210–280 km/h.

Les valeurs sont volontairement bornées à des ordres de grandeur crédibles pour une F1. Elles sont des objectifs de conception provisoires, pas des mesures GPS ni des performances déjà calibrées par voiture. Le moteur physique devra ensuite calculer la vitesse réellement atteinte en fonction de la puissance, de la traînée, de l'appui, de la masse, des pneus, du carburant et de la météo.

## Limites explicites
- Géométrie des 18 circuits issue de V115, qui est elle-même simplifiée.
- Pas de DRS, aspiration, vent ou dénivelé dans les plages de base.
- Les échelles d'ailerons sont relatives, pas des angles physiques.
- Aucun chiffre de performance n'est déduit des notes des pilotes.
- Aucune règle sportive, pondération ou caractéristique figée n'est modifiée.

## Test
`python -m unittest V229.test_f1_realistic_circuit_setup_speed_envelopes_v229 -v`


---

# V229 — intégration contrôlée des preuves physiques

V229 rend possible le remplissage réel du registre V228 sans jamais convertir les notes de jeu en grandeurs physiques.

## Fonctionnement
Chaque valeur doit être accompagnée de :
- l'identifiant exact d'une voiture officielle ;
- le champ et son unité exacte ;
- une valeur numérique finie dans une plage de contrôle ;
- une catégorie de source technique reconnue ;
- une référence documentaire et une date ;
- le statut explicite `approved`.

Les doublons, valeurs booléennes/NaN, unités erronées, sources non approuvées, identifiants inconnus et tentatives d'écrasement sont rejetés. Les tests synthétiques ne sont pas une source admissible. L'ingestion travaille sur une copie du registre et conserve la provenance champ par champ.

## États indépendants
La disponibilité des quatre entrées de mouvement et celle des neuf entrées de forces sont suivies séparément. « Prêt pour revue » ne signifie pas que les données sont automatiquement activées dans une course : la revue et le raccordement V161/V168 restent nécessaires.

## Limite documentaire constatée
Les publications publiques 2026 consultées décrivent des voitures d'une autre génération et d'autres spécifications que les écuries/pilotes du jeu. Elles ne sont donc pas injectées dans les voitures du jeu. Aucune valeur physique n'est ajoutée sans preuve applicable à la voiture concernée.

## Test
`python -m unittest V229.test_f1_validated_physical_evidence_v229 -v`

Aucune règle sportive, note, pondération, coefficient ou version antérieure n'est modifiée.


## V229 — durcissement de la traçabilité documentaire

L'ingestion refuse maintenant explicitement :
- les références vides ou génériques (`TBD`, `unknown`, `placeholder`, etc.) ;
- les URL de démonstration/réservées (`example.*`, `.invalid`, localhost) et les schémas non HTTP(S) ;
- les dates impossibles ou non canoniques (la date doit être un vrai jour calendrier au format exact `YYYY-MM-DD`).

Les références documentaires textuelles restent possibles pour les archives papier ou les documents identifiés par numéro et section. Les tests utilisent une référence fictive descriptive uniquement comme fixture : elle ne constitue pas une preuve technique ni une donnée de production.

Workflow dédié : `.github/workflows/v292-physical-evidence-validation.yml`. Il contrôle le registre des 18 voitures V224 et les garde-fous d'ingestion V229. Il ne valide ni n'injecte de valeur physique de production.
