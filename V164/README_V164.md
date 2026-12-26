# V164 — raccordement du flux runtime V158 aux duels V92/V155

## Livraison

V164 ajoute un consommateur de flux runtime réel au-dessus des contrats existants :

`runtime snapshots → V158 recorder → V157 progress stream → V92 opportunity detection → V155 geometric resolution`

Le module ne génère ni vitesse, ni accélération, ni trajectoire, ni distance. Il prend un `ProgressStreamV157` produit par le collecteur V158 et conserve strictement sa provenance (`SIMULATION_GENERATED` ou `REAL_SYNCHRONIZED_TELEMETRY`).

## Garde-fous

- Grille exacte de 18 voitures et contexte pilote correspondant.
- Circuit identique entre flux et catalogue de fenêtres.
- Dépassement V155 évalué uniquement pour la paire et le tour détectés par V92.
- Une géométrie V155 est obligatoire pour chaque fenêtre V92 détectée.
- Aucun dépassement déclaré sans ordre de franchissement à l'entrée et à la sortie.
- Aucune donnée reconstruite depuis les classements ou temps au tour.
- Aucun changement des modules V86, V157, V158, V160, V161, V163, des règles sportives ou des paramètres gelés.

## Validation

Les tests créent des snapshots synthétiques explicites à 18 voitures afin de vérifier :
- dépassement confirmé ;
- position défendue ;
- absence d'opportunité V92 => absence de duel V155 ;
- cohérence du circuit et du contexte 18 voitures ;
- géométrie V155 manquante rejetée ;
- conservation de la provenance télémétrique.

Ces tests valident l'adaptateur et les contrats, pas une calibration empirique de dépassement.

## Limite restante : producteur de snapshots V86

Le moteur V86 actuel ne publie que des états par tour. Il n'expose pas encore les sous-états intra-tour (distance horodatée, vitesse, accélérateur, frein, erreur latérale). V164 ferme donc le raccordement côté consommateur : dès qu'un moteur runtime émettra des snapshots synchronisés valides, le flux sera exploitable par V92/V155 sans nouvel adaptateur.

Le prochain chantier moteur est de produire ces snapshots depuis un véritable pas de simulation de course. Les temps au tour V86 ne doivent jamais servir à les fabriquer.


## Correctif V188 — verrou de validation des fenêtres

Le consommateur V164 refuse désormais par défaut toute fenêtre dont le champ
`calibration_status` n'est pas exactement `EMPIRICALLY_VALIDATED`. Les 18
entrées actuelles du catalogue V92 portent `MODEL_ESTIMATE_NOT_EMPIRICAL` :
elles sont donc bloquées en mode course normal, même si leur booléen
`race_eligible` est à vrai. Ce booléen ne peut plus, à lui seul, promouvoir
une estimation au rang de fenêtre validée.

Le paramètre `allow_unvalidated_windows=True` est réservé aux tests et
explorations explicites ; il n'est pas activé par défaut. Les tests synthétiques
l'emploient uniquement pour continuer à vérifier le contrat géométrique.
Aucun gain relatif, seuil, note pilote ou résultat sportif n'est recalibré.

