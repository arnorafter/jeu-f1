# V364 — référence de longueur officielle et correction du diagnostic Imola

Date : 31/12/2026  
Base : V363 fusionnée, main `b5dbbb21a5fa7a643ffb8d7c58219402b7dd3156`.

## Résultat Imola

- Source V361 : 84 points, ligne explicitement fermée.
- Longueur de la polyligne projetée : **4 907,09 m**.
- Référence FIA 2025 : **4,909 km**, soit 4 909 m.
- Écart : **−1,91 m (−0,039 %)**, inférieur au garde-fou V364 de 0,1 %.
- Densité : le tracé reste clairsemé ; le plus long segment mesure 427,28 m.
- Avec le percentile nearest-rank utilisé par V364, le P95 correct est **241,52 m**. La valeur 213,71 m du premier rapport V363 provenait d'un index percentile arrondi vers le bas ; elle est corrigée ici, sans effacer l'historique.

La proximité de longueur ne prouve pas la précision topographique : un tracé peut avoir la bonne longueur totale tout en ayant des segments très longs et une géométrie locale insuffisante.

## Sources
- FIA, carte officielle Imola 2025, version 3 publiée le 15/05/2025 : longueur de ligne centrale 4,909 km.
- Source GeoJSON Imola V361, commit `fec8e4b0ea38e180342e675081fdc8e0d8f29ee6`, projetée en UTM 32N dans le package V361.

## Livrables
- Audit générique longueur de polyligne / référence.
- Six tests unitaires incluant percentile nearest-rank, ligne ouverte, mismatch et données invalides.
- Aucune modification du tracé V361, des largeurs, de V115, des chronos, de la physique ou des règles.
