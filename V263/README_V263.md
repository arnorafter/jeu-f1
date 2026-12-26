# V263 — séquence STOP / RELEASE reliée à l'arrêt réel

V263 raccorde les boutons d'arrêt au stand à l'événement de stand réellement exécuté par le moteur V101.

## Déroulement

1. Le joueur choisit un composé via la commande de course existante ; V101 programme l'arrêt à la fin du tour ciblé.
2. Lorsque la voiture du joueur atteint réellement la zone d'arrêt, V101 publie BOX_ARRIVAL et suspend son worker.
3. Le bouton STOP n'est alors disponible que parce que le repère de la zone d'arrêt est confirmé. La pression STOP libère le moteur pour effectuer le changement de pneus.
4. Après le changement, V101 publie SERVICE_COMPLETED. Le contrôleur valide le signal du mécanicien et n'autorise la reprise qu'après la pression sur RELEASE.
5. Le worker reprend ensuite la course. Les voitures adverses continuent d'utiliser le comportement automatique existant.

## Chronométrage et intégrité

- La perte dans la voie des stands et le temps de changement de pneus restent les deux durées calculées par le modèle de stand existant.
- Le total ajouté au chrono de course reste exactement leur somme ; l'attente des clics n'ajoute aucune seconde fictive.
- Sans callback de contrôle, V101 conserve son ancien comportement : la fonctionnalité est facultative et rétrocompatible.
- Aucun coefficient, barème, règle sportive, optimum caché ou donnée de calibration n'est modifié.
- Le contrôle ne fabrique pas d'arrêt : il attend un événement PitEvent réellement déclenché par le moteur.

## Validation

`python -m pytest -q V263/test_live_pit_stop_v263.py`

La régression intégrée V86 et l'audit GPS V198 doivent aussi réussir sur la pull request avant de considérer la livraison comme validée.