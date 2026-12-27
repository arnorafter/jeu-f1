# V186 — extraction des 18 fenêtres historiques de freinage

Date : 2026-12-23  
Branche : `v186-reconstructed-six-feature-engine`

## Résultat de l'extraction

Le classeur `OpenF1_4_GP_2024_telemetrie.xlsx` a été relu directement depuis les XML internes du fichier XLSX. Cette méthode évite le chargement complet des feuilles par pandas/openpyxl.

Les 18 fenêtres correspondant aux 18 tours témoins V176/V177 ont été retrouvées :

| Circuit | Fenêtres | Échantillons extraits |
|---|---:|---:|
| Bahreïn | 6/6 | 2 063 |
| Silverstone | 6/6 | 1 947 |
| Spa | 6/6 | 2 536 |
| **Total** | **18/18** | **6 546** |

Détail des nombres d'échantillons par tour :

- Bahreïn : 335, 344, 344, 347, 349, 344.
- Silverstone : 322, 333, 320, 325, 322, 325.
- Spa : 420, 418, 417, 424, 430, 427.

Les colonnes date, numéro pilote, vitesse, frein, accélérateur, régime, rapport et DRS ont été conservées. Les colonnes physiques diffèrent selon les feuilles ; l'extraction est fondée sur les noms d'en-têtes et non sur une position identique supposée.

## Ce que cela établit

- Les trois circuits historiques sont extractibles depuis le classeur source.
- Les 18 intervalles temporels sont couverts par des échantillons car_data.
- L'obstacle lié à l'absence des flux bruts est définitivement levé.

## Ce que cela n'établit pas encore

Aucune nouvelle distance de freinage moyen/fort n'est revendiquée dans cette étape. Il reste à reproduire le lissage/dérivation historique, le critère brake-active, le classement au seuil unique de 22,222222 m/s² et l'allocation spatiale, puis à comparer tour par tour et globalement aux références V177 :

- freinage fort : 4 364,274 m ;
- freinage moyen : 8 380,120 m.

Le seuil reste inchangé. Les essais de borne 20 et 21 m/s² restent exploratoires et ne sont pas retenus. Aucun coefficient V4, note pilote, règle sportive ni paramètre pneus/trafic n'a été modifié.

## Prochaine étape

Reconstituer la dérivée de vitesse et les fenêtres temporelles sur ces 6 546 échantillons, en documentant explicitement les unités, les intervalles invalides et la règle de répartition de distance. Ne pas valider la caractéristique tant que les écarts par tour ne sont pas expliqués.
