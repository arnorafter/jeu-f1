# V351 — qualification météo documentée des références allemandes

Date : 31 décembre 2026
Périmètre : Hockenheim (référence V272 : Grand Prix d'Allemagne 2019) et Nürburgring (référence V272 : Grand Prix de l'Eifel 2020).

## Décision de méthode

Séparer deux usages qui ne doivent pas être confondus :

1. **Prior climatique générique pour une simulation future** : le scénario sec peut être le scénario de base, avec une possibilité non nulle d'épisode humide. Ne jamais fixer une météo sèche à 100 % ni transformer cette hypothèse en observation historique.
2. **Rejeu des éditions historiques V272** : utiliser les conditions documentées de la course concernée. Ne pas remplacer un événement humide avéré par le prior climatique sec.

## Hockenheim — Grand Prix d'Allemagne 2019

- La course du 28 juillet 2019 s'est déroulée dans des conditions humides presque jusqu'à la fin, puis la piste a séché.
- Les pilotes ont commencé en pneus pluie, sont passés aux intermédiaires, puis aux slicks ; de nouvelles averses ont entraîné des retours aux intermédiaires.
- Haas rapporte des températures de l'air de 21,0 à 22,1 °C et de piste de 23,9 à 27,3 °C sur l'événement.
- Source FIA : https://www.fia.com/news/f1-verstappen-wins-incident-packed-german-gp-mercedes-endures-disastrous-home-race
- Source Pirelli : https://press.pirelli.com/2019-german-grand-prix---race/
- Source équipe Haas (températures et résumé de course) : https://www.haasf1team.com/news/german-grand-prix-race-recap-0
- Source Formula 1 (prévision historique : 69 % de risque de pluie le dimanche) : https://www.formula1.com/nl-NL/latest/article/whats-the-weather-forecast-for-the-german-grand-prix.3o122o1DEiVAxwesQIFe9h

**Classification qualitative historique : humide et changeant, avec assèchement en fin de course.** Ce n'est pas un cas de course sèche.

## Nürburgring — Grand Prix de l'Eifel 2020

- La course du 11 octobre 2020 est rapportée comme principalement nuageuse, avec 8 °C d'air et 17 °C de piste par Haas.
- Le week-end était néanmoins froid et humide : la pluie et le brouillard ont empêché toute activité en piste le vendredi. Les prévisions officielles annonçaient 60 % de risque de pluie le dimanche.
- Source équipe Haas (conditions de course) : https://www.haasf1team.com/news/race-recap-eifel-grand-prix
- Source Formula 1 (prévision historique du week-end) : https://www.formula1.com/es-ES/latest/article/whats-the-weather-forecast-for-the-2020-eifel-grand-prix-at-the-nurburgring.2A2VuB8u6mKMRgU5G42Idu
- Source Formula 1 (pluie et brouillard du vendredi) : https://www.formula1.com/en/latest/article/bad-weather-at-the-nurburgring-prevents-any-running-in-first-practice-for.5HhZ8X5TxXWDJ148LI8lR3

**Classification qualitative historique de la course : principalement nuageuse, fraîche, sans pluie de course documentée dans le résumé consulté.** Le risque humide du week-end était élevé ; il ne faut pas l'attribuer automatiquement à la course du dimanche.

## Prior climatique

Les normales climatiques disponibles ne justifient pas de considérer ces sites comme systématiquement ensoleillés :
- Hockenheim : en juillet, probabilité d'un jour humide autour de 32 % ; en août, elle baisse d'environ 31 % à 26 % au fil du mois. Source : https://weatherspark.com/m/60964/7/Average-Weather-in-July-in-Hockenheim-Baden-W%C3%BCrttemberg-Germany et https://weatherspark.com/m/60964/8/Average-Weather-in-August-in-Hockenheim-Baden-W%C3%BCrttemberg-Germany
- Nürburgring : normales 1991–2020 autour de 13 jours pluvieux en juillet et 12 en août. Source : https://weatherandclimate.com/germany/nurburgring/july

Ces statistiques portent sur les jours du mois, pas directement sur la probabilité de pluie pendant une course. Elles appuient une base sèche possible avec risque humide significatif, pas une règle déterministe.

## Limites des données

La collecte V290 reste à 16/18 pour les observations numériques OpenF1/FastF1. Les deux références allemandes ne sont pas transformées en observations numériques synthétiques. Les températures rapportées par Haas sont des résumés d'équipe, pas des séries d'échantillons appariés permettant de calculer les médianes V290.

- Hockenheim 2019 : source narrative de pluie/assèchement et plages de température publiées.
- Nürburgring 2020 : source narrative de course principalement nuageuse et températures de course publiées ; risque de pluie élevé à l'échelle du week-end.
- Les classifications ci-dessus peuvent orienter les profils de scénario et les tests qualitatifs, mais ne complètent pas artificiellement les champs numériques V290.

## Garde-fous

Aucun coefficient V46, fenêtre V255, règle de pneus, chrono, usure ou moteur de production n'est modifié. Aucune valeur météo chiffrée n'est inventée. La météo réelle 16/18 reste la seule base numérique de collecte validée.
