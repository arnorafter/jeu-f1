# V451 — garde de types à l'entrée du manifeste de roues

Date : 2027-01-02, 08:04 Europe/Paris

## Constat
V450 valide les contraintes métier mais suppose que les objets reçus ont déjà les types attendus. Un payload mal formé (dimension booléenne/texte, élément non-record ou roster non séquence) peut provoquer une exception de type inattendue plutôt qu'un rejet explicite.

## Livraison additive
V451 ajoute un adaptateur strict avant V450 :
- vérifie que le roster et les enregistrements sont des séquences et non des chaînes ;
- refuse les identifiants de roster non textuels ;
- refuse les objets d'enregistrement d'un autre type ;
- refuse les dimensions booléennes ou non numériques et les valeurs non finies ;
- délègue ensuite toutes les règles métier inchangées à V450.

V450 n'est pas modifiée. Aucune dimension de voiture n'est inventée ou fournie. Les fixtures restent exclusivement synthétiques et QA.

## Validation
Workflow dédié : `.github/workflows/v451-strict-wheel-payload.yml`.
Il exécute les six tests V451, les six tests V450 et compile V450/V451. Résultat CI à confirmer après déclenchement ; aucun test local n'est revendiqué.

## Portée
Cette livraison améliore la robustesse du contrat d'entrée uniquement. Elle ne raccorde pas encore les données réelles au moteur V393/V395 et ne lève pas le verrou de latéralité.
