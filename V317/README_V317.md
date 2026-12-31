# V317 — proposition de rééquilibrage Antonelli / Hamilton

Date : 31/12/2026
Branche : `audit/recalibrage-antonelli-hamilton-v317`
Base : `audit/equilibrage-chronometrique-v313`

## 1. Objet

Rééquilibrer uniquement Kimi Antonelli et Lewis Hamilton après le contrôle V313.
Les 16 autres profils, les coefficients candidats V313, la neutralité 75, les affinités V316 et les expositions de circuits V310 sont inchangés.

Le total de points du profil est conservé à 525 pour chacun des deux pilotes (six caractéristiques chronométriques + R).

## 2. Notes proposées

| Caractéristique | Hamilton V304 | Hamilton V317 | Antonelli V304 | Antonelli V317 |
|---|---:|---:|---:|---:|
| FP | 78 | 78 | 70 | 70 |
| FM | 78 | 78 | 70 | 70 |
| VR | 78 | 78 | 75 | 75 |
| VL | 75 | 70 | 70 | 70 |
| AP | 72 | 71 | 82 | 82 |
| AM | 69 | 83 | 73 | 83 |
| R | 75 | 67 | 85 | 75 |
| **Total** | **525** | **525** | **525** | **525** |

Hamilton : VL -5, AP -1, AM +14, R -8.
Antonelli : AM +10, R -10.
Les deux profils restent distincts ; les notes R restent séparées du calcul chronométrique.

## 3. Méthode de recalcul

- Coefficients candidats V313 : FP 0.002183002, FM 0.001785753, VR 0.000183587, VL 0.000320431, AP 0.002147212, AM 0.002380015.
- Somme des coefficients : 0.009000000.
- Neutralité : 75.
- AP : opportunités de sortie de virage lent par tour (proxy V310).
- AM : exposition AM V310, maintenue distincte.
- Affinité pilote-circuit V316 : contribution de temps `-BARÈME[code]`, soit +0.30 s/tour de pénalité pour un circuit détesté et -0.30 s/tour de gain pour un ultra-favori.
- Classement comparatif calculé sur les 18 pilotes et les 18 GP à partir de la somme des contributions chronométriques par GP et de l'affinité.

## 4. Résultats du contrôle comparatif

| Pilote | Victoires avant | Victoires V317 | Podiums avant | Podiums V317 | P16-P18 avant | P16-P18 V317 |
|---|---:|---:|---:|---:|---:|---:|
| Lewis Hamilton | 0 | **2** | 1 | **5** | 6 | **0** |
| Kimi Antonelli | 0 | **2** | 1 | **4** | 5 | **2** |

La somme des victoires reste 18 sur 18 GP. Les comptes de podiums restent 54 au total et les comptes P16-P18 restent 54 au total. Les deux objectifs de correction sont atteints sans modifier les autres notes.

## 5. Statut

**Proposition analytique V317 — à valider.**
Cette proposition est enregistrée sur une branche d'audit séparée. Elle ne modifie ni V304, ni le moteur de production, ni les notes officielles actuellement validées. Les résultats sont ceux du banc de calcul comparatif V310/V313/V316 ; les tests d'intégration du moteur de course restent à exécuter avant toute intégration ou gel définitif.
