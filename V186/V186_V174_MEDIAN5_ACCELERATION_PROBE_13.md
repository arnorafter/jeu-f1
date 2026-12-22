# V186 — récupération du lissage numérique V174 (diagnostic 13)

Date : 22/12/2026

## Découverte source

Le code source V174 contient une méthode explicite :
- conversion vitesse km/h en m/s ;
- médiane glissante centrée sur 5 échantillons de vitesse ;
- dérivée numérique `numpy.gradient(smoothed_speed, time_s)`.

Cela donne une piste concrète, plus précise que la description textuelle « accélération lissée » du README V178. Cependant, le code V178 conservé est un validateur de manifeste et ne prouve pas que le générateur V178 a réutilisé exactement cette implémentation.

## Application exploratoire aux 18 tours témoins

La méthode V174 median-5 puis gradient est appliquée aux flux car_data bruts V180. Intervalles >0,75 s exclus ; distance calculée par vitesse moyenne × durée. Les chiffres ci-dessous ne comportent PAS les masques géométriques 250/120 m et ne sont donc pas des volumes de caractéristiques.

| Circuit (6 tours) | Distance valide | Accélération positive + throttle ≥60 % | Accélération positive + throttle ≥95 % |
|---|---:|---:|---:|
| Canada | 25 739,3 m | 19 276,4 m | 17 797,4 m |
| Japon | 34 310,1 m | 23 306,0 m | 21 416,8 m |
| Autriche | 25 648,7 m | 18 938,5 m | 17 929,0 m |

## Conclusion

Cette méthode V174 reproduit une piste d'implémentation, mais ne résout pas à elle seule les zéros sortie V178 Canada/Japon : sans les fenêtres géométriques, les distances candidates restent massives. Il faut maintenant réappliquer exactement cette médiane à cinq échantillons DANS les masques V178 et inspecter les ancres/intervals. Ne pas confondre ce diagnostic avec les volumes V178.

## Gouvernance

Aucun seuil 250 m / 120 m / 60 % / 95 % modifié. Aucun coefficient V4, note pilote ou règle sportive touché. Aucun résultat pilote calculé. Qualifications non commencée.
