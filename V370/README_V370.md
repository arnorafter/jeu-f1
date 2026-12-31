# V370 — clôture prudente de l'audit géométrique d'Imola

Date : 31/12/2026  
Base : main après fusion V369, commit `fad1fe89f2085e04f4efd2feba87bbf659c6e528`.

## Conclusion géométrique

V370 consolide les constats V361 et V364–V369 sans toucher à la ligne active :

- La ligne centrale V361 mesure 4 907,09 m, contre 4 909 m sur la référence FIA 2025 (écart −1,91 m, soit −0,039 %).
- Le plus grand segment V361 mesure 427,28 m, à l'index 54, du chaînage 2 923,66 m au chaînage 3 350,94 m.
- Sa position correspond à la liaison après Acque Minerali vers l'approche de Variante Alta, et non au Tamburello.
- L'extraction OSM de la boucle GP fournit un segment correspondant de 402,663 m. Les extrémités V361 sont à 3,21 m et 0,57 m des positions OSM les plus proches ; les écarts de cap aux raccords OSM sont 0,594° et 4,816°.
- Conclusion : la représentation par une longue corde est fortement compatible avec une longue portion droite ou faiblement courbe. Aucune source ne fournit de points intermédiaires ; la courbure au milieu n'est pas certifiée. Aucun point ne doit être interpolé.

## Variante Bassa historique

- La relation OSM 9291096 contient trois ways distincts, IDs 176764793, 1025616646 et 1025616647, longueur cumulée 168,87 m, composante séparée de la boucle GP active.
- L'histoire officielle de l'Autodromo indique que la Variante Bassa a été construite en 1972.
- Une photographie d'archive décrite comme prise à l'été 1973 identifie explicitement le nouveau tracé de la Variante Bassa, « dernière chicane avant la ligne départ-arrivée », alors en cours d'achèvement. La fiche cite le numéro 36 d'Autosprint, 3–10 septembre 1973.
- Le point de géoréférence publié pour la catégorie Variante Bassa (44.3439 N, 11.7180389 E) tombe dans l'emprise de la composante OSM extraite. Cela confirme la correspondance du site historique, mais pas un appariement point par point de la géométrie actuelle OSM avec la totalité du tracé de 1973.
- La Nuova Variante Bassa est une intervention distincte de 2009, documentée par l'Autodromo pour l'homologation moto.

Décision : conserver les trois ways comme variante historique distincte ; ne pas les ajouter à la boucle GP active et ne pas leur attribuer une configuration exacte way par way.

## Décision de clôture

**L'audit géométrique d'Imola est clos avec limites explicites.** La géométrie V361 reste inchangée. La longueur, la continuité et la localisation du segment de 427,28 m sont recoupées ; la Variante Bassa est localisée historiquement sans surinterpréter sa forme exacte. Aucune modification de largeur, chronométrie, coefficient, physique, pneus ou règle sportive.

## Tests et exécution

```bash
PYTHONPATH=V367:V368:V369:V370 python -m unittest discover -s V370 -p 'test_*.py' -v
python V368/imola_cross_source_geometry_v368.py --output /tmp/imola_cross_source_audit_v368.json
python V369/imola_variante_bassa_classification_v369.py --input /tmp/imola_relation_audit_v367.json --output /tmp/imola_variante_bassa_v369.json
python V370/imola_geometry_closure_v370.py --cross-source /tmp/imola_cross_source_audit_v368.json --variante-bassa /tmp/imola_variante_bassa_v369.json
```

Le workflow V370 relance les tests V367–V370, extrait la relation OSM en direct, reconstruit les comparaisons V368/V369 et publie le JSON de clôture en artefact.

## Sources

- Autodromo Imola, [histoire officielle](https://www.autodromoimola.it/storia/)
- Autodromo Imola, [tracé officiel](https://www.autodromoimola.it/tracciato/)
- Wikimedia Commons, [catégorie Variante Bassa et point de géoréférence](https://commons.wikimedia.org/wiki/Category:Variante_Bassa_(Imola))
- Wikimedia Commons, [photographie d'archive de l'été 1973](https://commons.wikimedia.org/wiki/File:Imola_Circuit_-_Variante_Bassa_-_Summer_1973.jpg)
- FIA, carte officielle Imola 2025 : 4,909 km
