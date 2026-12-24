# V186 — ouverture du critère Qualifications

Date : 24 décembre 2026  
Branche : `v186-reconstructed-six-feature-engine`

## Décision de cadrage

Les six critères précédents sont acceptés par l'utilisateur comme base de conception du jeu. Les réserves d'audit télémétrique restent archivées, mais ne bloquent plus le passage aux qualifications. Les règles existantes des six critères ne sont pas recalibrées dans ce chantier.

## Objectif

Construire le calcul de performance en séance de qualifications pour les 18 pilotes et les six équipes du jeu, en séparant strictement :
- le potentiel pilote issu des caractéristiques déjà retenues ;
- le potentiel voiture déjà gelé ;
- les réglages de qualification issus du chapitre « Réglages » ;
- la variabilité de tour et les conditions de piste ;
- le classement final et l'écart chronométrique.

## Garde-fous

- Ne pas modifier les coefficients V4 ni les notes des 18 pilotes.
- Ne pas modifier les paramètres voiture/moteur gelés, pneus, trafic, ni le barème sportif.
- Ne pas introduire de bonus ou pénalité arbitraire pour forcer un classement.
- Ne pas utiliser les pilotes réels 2024 comme roster du jeu : ils servent uniquement de référence télémétrique.
- Ne pas modifier Render production ni fusionner vers main.
- Toute formule doit être explicite, déterministe à conditions identiques, testée, et conserver les résultats intermédiaires pour audit.

## Données et acquis réutilisables

- V180 dispose d'un inventaire de 72 tours de qualifications 2024 : 12 circuits × 6 pilotes distincts, avec flux car_data et GPS présents pour chaque tour.
- V182 a validé l'alignement GPS/géométrie sur 9 circuits supplémentaires ; 13 des 18 circuits disposent d'une base GPS/géométrie validée après dédoublonnage.
- V140 fournit un inventaire de 78 tours sélectionnés sur 13 circuits ; Abu Dhabi est rejeté géométriquement, Imola n'a pas de centreline suffisante, Zandvoort reste en avertissement. Ces limites doivent rester explicites.
- Les qualifications réelles servent à vérifier les ordres de grandeur, distributions et écarts, pas à recopier les pilotes ou à fixer arbitrairement les notes du jeu.

## Étapes de travail

1. Auditer le moteur actuel et localiser exactement l'entrée/sortie de la séance de qualification, les paramètres déjà implémentés et les tests existants.
2. Établir la formule de temps au tour de qualification : base circuit + voiture + pilote + réglages de qualification + variabilité contrôlée. Réutiliser les six critères déjà acceptés sans double comptage.
3. Définir la séquence de séance et le nombre de tentatives selon les règles sportives déjà validées ; si aucune règle n'existe dans le dépôt, documenter deux propositions avant de coder.
4. Écrire des tests unitaires couvrant déterminisme, ordre des pilotes, égalité des conditions, effet des réglages, absence de double comptage et invariance des paramètres gelés.
5. Simuler les 18 pilotes sur les circuits de référence, contrôler la dispersion des temps et vérifier que chaque équipe conserve une possibilité crédible de performance sans forçage.
6. Produire un rapport de validation et un commit sur la branche V186 uniquement.

## Première livraison

La première livraison doit être l'audit du moteur actuel et une carte des fichiers/fonctions à modifier. Aucun changement de formule ne doit être commité avant cet audit. Les changements seront limités au module Qualifications et à ses tests.

## Statut

**OUVERT — cadrage et audit du moteur à réaliser.**
