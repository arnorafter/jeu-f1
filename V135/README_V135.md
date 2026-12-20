# V135 — pilote d'alignement GPS vers portions (Austin/COTA)

Un premier circuit a été aligné entre la télémétrie OpenF1 et les 1 102 points du centreline TUMFTM Austin.

- Six meilleurs tours propres de qualification 2024, sur piste sèche.
- 100 échantillons de position utilisés pour l'ajustement de forme ; erreur quadratique moyenne de 6,7 m.
- Le tour commence au point 6 du centreline. La séquence des portions V132 commence au point 1080 : elle traverse donc la ligne départ/arrivée et doit être traitée circulairement, pas comme une liste commençant au départ.
- La progression est calculée en intégrant la vitesse `car_data` entre les horodatages `location`, puis projetée sur les points/portions.
- Les médianes de vitesse observées par catégorie sont comparées aux vitesses provisoires V132. Les différences sont importantes, surtout pour les virages rapides et les lignes droites.
- Les temps par catégorie sont renormalisés sur le même ancrage parfait (92,330 − 1,000 = 91,330 s) pour comparer uniquement leur répartition.

**Statut : pilote COTA uniquement, non production.** Aucun coefficient V132 ni moteur/châssis n'est changé. Il faut répéter sur les 12 autres circuits bruts, contrôler les alignements, puis valider sur des circuits laissés de côté avant toute adoption.
