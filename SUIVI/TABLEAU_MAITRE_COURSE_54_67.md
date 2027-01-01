# Référentiel synchronisé — tâches moteur de course 54 à 67

**Date de synchronisation :** 24 décembre 2026, 15h41 (Europe/Paris)  
**Branche de référence :** `main`  
**Classeur source des tâches :** `Suivi_projet_F1_maj_16-12-2026_V25_2.xlsx`, onglet « Suivi global ».  
**Règle de lecture :** le statut « Fait » du classeur signifie que la mécanique est définie/validée ; il ne prouve pas que son code est livré. La colonne « État logiciel constaté » décrit séparément les preuves présentes dans `main`.

Ce document est une vue de synchronisation du tableau maître, pas un remplacement du classeur. Il ne modifie aucune règle sportive. Les statuts ne sont pas artificiellement promus.

| Tâche | Mécanique du tableau maître | Statut du classeur | État logiciel constaté sur main au 24/12 | Prochaine preuve de sortie |
|---:|---|---|---|---|
| 54 | Départ de course et grille | Non commencé | **Partiel — état actualisé sur la branche de travail au 30/12.** V187 fournit la grille de 18 voitures ; V207–V209 enregistrent et ordonnent les mouvements observés ; V210 formalise un tour de formation en ordre de grille, cinq feux rouges après 5 s de pré-départ bleu, extinction après un délai reproductible de 1 à 3 s, catégories de réaction et faux départ à +5 s ; V214 exécute un tour cinématique V212 à partir d'échantillons V161 explicites ; V216 orchestre le tour physique V91, vérifie l'égalité des durées par voiture à 1 µs, reprend les états physiques V91 et lance la course ; V217–V218 attachent les incidents externes observés sans effet sportif. **Limite bloquante restante :** V161/V212 et V91 restent deux modèles séparés à l'intérieur du tour ; aucune synchronisation causale à chaque pas de temps n'est livrée. V217/V218 ne génèrent ni ne sanctionnent les incidents. | Raccorder causalement la trajectoire de formation à la physique V91, ou obtenir une validation explicite de cette frontière de modèle ; ensuite valider les conséquences réglementaires des incidents si elles sont attendues. Ne pas inventer de vitesse, écart, probabilité ou sanction. |
| 55 | Moteur de simulation tour par tour | Fait — validé sur main | **Terminé et intégré** (b026d16ded0224108395fed3e66a6efdaa054a80). À l'arrivée du leader, chaque pilote poursuit jusqu'à son premier franchissement de ligne après cet instant. Classement par tours accomplis décroissants (70/69/68…), puis temps de franchissement croissant à tours égaux. Test déterministe reproduit le cas d'un pilote à 69 tours qui franchit avant un pilote à 70 : il reste classé derrière. Snapshots finaux vérifiés. PR #47 fusionnée. CI PR et main V86 : 334 passed, 1 skipped ; V125/V126/V127 également verts sur main. | Tâche close ; poursuivre avec la tâche 56 — dépassements et défense, en retrouvant les règles et calculs validés avant implémentation. |
| 56 | Dépassements et défense | Partiel — V188 intégré, CI post-fusion verte | **Verrou de calibration livré et confirmé.** V164 bloque les fenêtres V92 non marquées `EMPIRICALLY_VALIDATED`. CI post-fusion : run 51920126270 success (8 tests ciblés sur la tête V188). Audit confirmé : V86/V101 calculent un tour complet via `simulate_integrated_lap` et ne produisent pas de snapshots intra-tour ; V164 consomme un flux V158 mais ne le génère pas. Les 18 fenêtres V92 restent estimées/non empiriques. | Il faut une dynamique intra-tour approuvée et une source de télémétrie de course synchronisée pour créer le producteur natif, puis valider empiriquement les fenêtres avant tout raccordement au classement. Ne pas interpoler les chronos et ne pas inventer de coefficients. |
| 57 | DRS et aspiration | Fait (mécanique définie) | **Non validé en production.** Règle du classeur : DRS automatique sous une seconde en zone ; aspiration distincte. La présence d'un test/diagnostic isolé ne vaut pas intégration de production. | Retrouver les zones DRS validées par circuit et intégrer séparément DRS et aspiration, sans seuils supplémentaires. |
| 58 | Air sale et refroidissement | Fait (mécanique définie) | **Calibration/intégration à démontrer.** Effets attendus sur aérodynamique, pneus et refroidissement ; coefficients à calibrer selon le classeur. | Retrouver les coefficients approuvés et tester les trois effets sans double comptage. |
| 59 | Erreurs et incidents | Fait (mécanique définie) | **Contexte disponible, politique incomplète.** V127 transmet les journaux physiques au producteur d'incidents, mais exige une source d'incidents et une politique Safety Car externes. Aucune probabilité ni règle de déclenchement ne doit être inventée. | Retrouver les paramètres de génération validés, puis intégrer la source d'incidents à la frontière de tour et tester les cas gradués. |
| 60 | Safety Car | Fait (mécanique définie) | **Partiel.** Contrôle de phases et retardataires via V87/V89/V91 ; plan et orchestration V98/V102. La documentation V98 indique que les transitions sont enregistrées après simulation et que la neutralisation physique reste pilotée par calendrier statique. Pas de VSC. | Intégrer le plan validé dans la boucle physique, sans ajouter compression spatiale/vitesse SC non spécifiée. |
| 61 | Drapeau rouge | Fait (mécanique définie) | **Implémentation de bout en bout non prouvée dans l'audit actuel.** La mécanique définie inclut arrêt, retour stands, réparations/changement pneus selon règles, reprise ou arrêt définitif. | Localiser l'implémentation éventuelle et ses tests ; sinon créer un module additif basé sur les règles existantes. |
| 62 | Drapeaux bleus et pénalités | Fait (mécanique définie) | **Implémentation de bout en bout non prouvée dans l'audit actuel.** Les pénalités répertoriées sont 5/10 s, Drive Through, Stop & Go, recul grille et drapeau noir. | Localiser le registre et l'application des sanctions ; vérifier cumul, ordre d'application et classification finale. |
| 63 | Dégâts voiture | Fait (mécanique définie) | **Implémentation de bout en bout non prouvée dans l'audit actuel.** Niveaux léger/modéré/sévère ; aileron remplaçable ; dégâts sévères pouvant imposer l'abandon. | Localiser état, effets physiques, réparations et tests ; aucun taux d'incident ne sera inventé. |
| 64 | Arrêts aux stands et mécaniciens | Fait (mécanique définie) | **Partiel.** V86 sépare perte de voie des stands et changement de pneus et consomme des plans d'arrêts externes. La compétence mécaniciens influence le temps de changement dans les tests V86. La décision stratégique et son orchestration complète restent à prouver. | Raccorder le plan d'arrêt à la décision de course et tester l'effet des compétences, erreurs et temps de voie sans les fusionner. |
| 65 | Classement officiel et points après course | Non commencé dans le classeur | **Couche GP implémentée, intégration finale à vérifier.** V95 applique le barème gelé 10/6/4/3/2/1, les égalités chronométriques exactes et l'agrégation par équipe. V96 porte le championnat. Cela contredit le statut historique « Non commencé » du classeur, mais ne suffit pas à déclarer la tâche complète sans preuve d'intégration bout en bout sur course réelle. | Vérifier le chemin V93→V95→V96 avec 18 voitures, abandons, pénalités et résultat final. |
| 66 | Durée et rythme de course | Fait (à vérifier en test) | **À vérifier.** Le tableau maître vise environ 70 tours présentés en 10 à 15 minutes réelles. Les tests de régression cités utilisent notamment des courses synthétiques de 3 à 6 tours ; ils ne prouvent pas cette cible de durée. | Mesurer une course de 70 tours avec les 18 voitures et vérifier la durée réelle sans accélération graphique. |
| 67 | Rapport de course lisible | Non commencé | **Non prouvé comme livraison finale.** V104 expose des données de tableau de bord et V120 comporte des éléments de préparation de saison, mais aucun rapport final couvrant tous les éléments du tableau maître n'est validé ici. | Définir la sortie à partir des données authentiques de qualification, stratégies, résultats d'équipe et faits marquants ; tests de cohérence sur 18 voitures. |

## Dépendances et ordre de travail

1. Stabiliser la boucle de simulation V86/V91 et son contrat d'événements V101/V127 (tâche 55).
2. Compléter le départ/grille V187 (tâche 54) avec les paramètres validés retrouvés.
3. Intégrer les systèmes déjà définis 56–64 dans la boucle, dans leur ordre de dépendance ; conserver les règles et coefficients gelés.
4. Vérifier la classification V95/V96 (65), mesurer la durée réelle cible (66), puis produire le rapport final (67).
5. Aucun travail sur le moteur graphique avant validation complète des tâches de course.

## Contrôles de synchronisation

- Tête de `main` avant la présente synchronisation : `387429046a923a4c68cb3934d02b3829e7b9204b`.
- Correction de workflow apportée dans `fb2b71816a0692f6fe1df07543453a245a8ef37b` : ajout de `V187/**` au filtre `push.paths`, suppression du doublon `V187/**` dans `pull_request.paths`. Le test V187 reste inclus dans PYTHONPATH et la commande pytest.
- Le run V86 `51591357585` a deux tentatives en échec ; les logs sont indisponibles via l'API GitHub (BlobNotFound). Les 8 tests ciblés V187 sont consignés comme réussis dans le suivi antérieur ; aucune conclusion n'est tirée sur la cause de l'échec global.
- Les PR V183–V186 (#40–#46) restent des travaux exploratoires en brouillon/non fusionnés selon leur état consulté ; leurs résultats ne sont pas promus dans les règles ni dans la formule.
- Le lien du tableau de bord horaire reste dans le README principal.



## Contrôle horaire complémentaire — 24/12/2026 16h04 Europe/Paris

- Tête de `main` au moment de ce contrôle : `36df78a4a8621cf5428f9eb15a404b3829fc0343`.
- **Tâche 55 : inchangée, en cours.** Le test V127 de 70 tours × 18 voitures reste candidat dans la PR #47, ouverte et non fusionnée.
- Runs `51610596801` (push) et `51610604311` (PR) : échecs avant étapes ; le job PR `159521629232` indique `runner_id=0`, `steps=null`, logs absents. Aucune erreur de test Python n'a été exécutée/observée.
- Aucun statut logiciel n'est promu ; delta certifié +0 pt. Aucun changement de règle ni de code moteur. Le blocage reste l'absence d'attribution d'un runner GitHub ; prochaine preuve requise : exécution effective du test long puis régression V86 verte.


## Synchronisation après nouvelle tentative — 24/12/2026 16h15 Europe/Paris

- Tête de `main` avant ce relevé : `36df78a4a8621cf5428f9eb15a404b3829fc0343`.
- PR #47 : tête `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4`, ouverte en brouillon.
- Run `51611838980`, job recréé `159538562478` : échec avant la première étape, sans logs ni étapes (`steps=null`). La suite pytest n'a pas été exécutée. Le statut logiciel de la tâche 55 ne change pas.
- Archive runtime historique vérifiée présente (186 092 octets décodés, 147 entrées) ; cela n'apporte aucune preuve d'exécution.
- Aucun gain de progression, aucune fusion, aucun changement de règle ou de moteur. Ne pas modifier encore les labels de runner sans diagnostic nouveau.


## Ajout de robustesse — tâche 55 — 24/12/2026

- V127 vérifie désormais que chaque voiture est présente exactement une fois dans le classement et le registre physique du tour précédent, que les deux ensembles d'identifiants correspondent et que les événements de stand sont cohérents.
- Changement isolé sur la branche de travail, commit `6c0f554b7848668ecd1e4dbda3620473da25d60d`, PR #47 ouverte en brouillon.
- État : code renforcé ; validation d'exécution toujours en attente. Ne pas convertir ce changement en pourcentage de progression fonctionnelle avant test exécuté.


## Correction V127 — 24 décembre 2026, 16h41 Europe/Paris

- Reprise effectuée après relecture des trois documents de continuité et contrôle de la PR #47.
- Un défaut concret a été repéré dans le nouveau contrôle d'identité : au tour 1, le moteur fournit normalement des instantanés précédents vides, mais le contrôle exigeait déjà les 18 identifiants. Cela aurait rejeté toute course dès son premier tour.
- Correction appliquée sur `work/v127-70-lap-integration-qa`, commit `d4d419228a4f526c6fe59d6ca4b454826621b57a` : zéro voiture attendue dans les instantanés du tour 1 ; les 18 voitures sont exigées à partir du tour 2.
- Le test d'intégration existant couvre bien le premier tour vide et les tours suivants complets. Il n'a toutefois pas pu être exécuté : le run Actions `51617241777` se termine encore avant toute étape (`steps=null`, aucun log). Aucun résultat de test n'est revendiqué.
- PR #47 ouverte, non fusionnée. Aucun changement de règle sportive, coefficient, pondération ou visuel. Progression fonctionnelle certifiée : +0 pt tant que la régression n'a pas réellement tourné.
- Suite : obtenir une exécution réelle de la suite, puis poursuivre le raccordement des événements à la boucle physique.


## Durcissement des décisions Safety Car — 24 décembre 2026, 16hxx Europe/Paris

- Sur la branche de la PR #47, V127 valide maintenant aussi le format des références d'incidents renvoyées par la politique Safety Car : conteneur tuple obligatoire, identifiants non vides, chaînes de caractères et références uniques, puis contrôle d'appartenance aux incidents du tour courant.
- Deux tests ciblés ajoutés : rejet des références dupliquées et rejet d'un conteneur de type liste. Le test existant continue de couvrir la référence vers un incident inexistant.
- Commits : `eacf724e8a89945e55cf97b0178225af3240ca9d` (validation) et `106e912119eae67cbe3d6465a41a725e83482b75` (tests).
- PR #47 toujours ouverte, non fusionnée. Aucune exécution pytest observée pour le dernier commit ; aucun succès de test revendiqué. La progression fonctionnelle certifiée reste inchangée.
- Aucun paramètre sportif, coefficient, pondération ou règle de course modifié.
- Prochaine étape : obtenir un runner effectif, puis continuer le raccordement des décisions d'incident et Safety Car à la boucle physique.


## Durcissement V127 — 24 décembre 2026, 18h20 Europe/Paris

- V127 valide maintenant la structure des identifiants de voitures impliquées dans chaque incident : tuple obligatoire, chaînes non vides, identifiants uniques et voitures connues.
- Deux tests ciblés ajoutés : rejet d'une liste à la place du tuple et rejet d'une voiture dupliquée dans un même incident.
- Commits : `303e29d7a856f5a82b5c050d569bd0286388f487` (moteur) et `ef8713b54f531f913ad47f3ce9c3fcc8407738a1` (tests). PR #47 ouverte, non fusionnée.
- Aucun run de validation n'est encore associé au dernier commit ; aucun test n'est déclaré réussi. Progression fonctionnelle certifiée : +0 pt en attente d'exécution.
- Aucun changement de règle sportive, coefficient, pondération ou graphisme.


## Raccordement décision Safety Car → physique V127 — 24 décembre 2026, 18h25 Europe/Paris

- V127 ferme maintenant explicitement la boucle de contrôle : après la simulation V101, chaque tour doit présenter exactement une ligne de registre physique par voiture, et le drapeau Safety Car de chacune des 18 lignes doit être identique à la décision prise pour ce tour. Une désynchronisation fait échouer la course au lieu de produire un résultat incohérent.
- Test ciblé renforcé : la décision active du tour 3 doit apparaître sur les 18 lignes physiques du tour 3, et sur aucune autre ligne des cinq tours du scénario. Cela vérifie le passage effectif de la décision jusqu'au modèle physique V40/V41.
- Commits PR #47 : moteur `4e4f65d2a8c90cf41bf8fbc5e3cf552a80519dab`, test `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. PR ouverte, brouillon, non fusionnée.
- Aucun run CI associé au dernier commit à l'instant du contrôle ; test non déclaré réussi. Progression fonctionnelle certifiée : +0 pt en attente d'exécution.
- Aucune règle sportive, probabilité d'incident, durée Safety Car, pondération ou coefficient n'a été ajouté ou modifié.


## Synchronisation CI — 24 décembre 2026, 22h57 (Europe/Paris)

- Tête de `main` contrôlée avant mise à jour : `982a0ba2eccc8fcc493f94e3d7280d1e1f14d29a` ; PR #47 tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`, toujours ouverte en brouillon.
- Le workflow V86 est actif et sa configuration de branche PR fixe `runs-on: ubuntu-24.04` depuis le commit `efc6b468dc8449a613c2d4f7f533a68f67a6b7e4`.
- Les runs [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250) et [51633847516](https://github.com/arnorafter/jeu-f1/actions/runs/51633847516) sont en échec avant exécution : job terminé avec `runner_id=0`, `steps=[]`. Le test 70 tours × 18 voitures n'a pas été lancé ; aucun résultat pytest n'est revendiqué.
- Tâche 55 reste en cours. Aucun statut logiciel n'est promu et le delta certifié reste +0 point. Les tâches 54 et 56–67 ne sont pas démarrées dans ce cycle, conformément à l'ordre de dépendance.
- Action de sortie : obtenir un runner réellement attribué ou une reproduction locale complète, puis valider le test long et la régression avant fusion. Aucune règle sportive ni valeur validée n'est modifiée.


## Contrôle de synchronisation — 24 décembre 2026, 23h56 (Europe/Paris)

- Tête de `main` vérifiée : `62d65321d5741810e4a7cde031cb0c74c07b213e`.
- PR #47 toujours ouverte et en brouillon, tête `df1c85a17d2676c2e110f1c94199f9f6a52278ad`. La comparaison avec `main` montre 27 commits d'avance sur la branche de base de la PR ; ces commits portent uniquement sur les trois documents de suivi, sans modification moteur concurrente à intégrer.
- Dernier run vérifié : [51633851250](https://github.com/arnorafter/jeu-f1/actions/runs/51633851250), conclusion failure avant attribution du runner (`runner_id=0`, `steps=[]`). Le test long n'a pas démarré.
- **Tâche 55 : reste en cours / non validée.** Aucun statut des tâches 54 et 56–67 n'est modifié. Aucun changement de règle sportive, coefficient, pondération ou visuel.
- Prochaine preuve de sortie inchangée : exécution effective du test 70 tours × 18 voitures, puis régression V86 verte. Ne pas fusionner PR #47 avant ces preuves.


## Synchronisation de preuve — 25 décembre 2026, 07h53 (Europe/Paris)

- Tête de départ de `main` : `2982adc4708e5b4182150ac7c88e021e8ec93171`.
- Le fichier workflow V86 réellement présent sur `main` utilise `runs-on: ubuntu-latest`. L'indication `ubuntu-24.04` des relevés précédents ne doit pas être attribuée au workflow de `main` : elle concernait la configuration rapportée sur la branche de travail de la PR #47.
- PR #47 reste ouverte/en brouillon. Run `51633851250` : job terminé en échec, métadonnées sans étapes ni logs (`steps=null`, `logs_url=null`). Run `51633847516` : même constat. Aucun test de 70 tours × 18 voitures n'est considéré comme exécuté.
- **Tâche 55 : en cours, non validée.** Les statuts logiciels des tâches 54 et 56–67 restent inchangés. Aucun delta fonctionnel n'est certifié.
- Aucun paramètre sportif, coefficient, pondération ou règle validée modifié. Ne pas fusionner PR #47 avant exécution réelle du test long et régression V86 verte.


## Contrôle de synchronisation — 25 décembre 2026, 08h00 Europe/Paris

- Tête de main au début du contrôle : da4e9e6fb30275b168e6363e4701b5f2ffd0fc59.
- PR #47 : ouverte/en brouillon, tête 78d43ce45cadb4550b95054754eea08514c2a5fd, base enregistrée 7b4390cff37f31027c46ff374dc6dfff5490a0fb. Son diff est limité au workflow V86 et aux deux fichiers V127 (moteur et tests).
- Comparaison : main a 33 commits documentaires supplémentaires depuis la base de PR ; la branche PR est divergente et en retard de 39 commits par rapport à la tête actuelle de main. Les trois fichiers techniques de la PR ne sont pas modifiés dans ces commits documentaires. Aucune fusion/rebase n'est réalisée ici.
- Nouveau run 51743104853, job 159958430193 : échec pré-exécution, runner_id=0, labels ubuntu-24.04, aucune étape et aucun log exploitable. Le test 70 tours × 18 voitures n'a pas démarré.
- Le workflow V86 de main utilise ubuntu-latest, tandis que le workflow de la PR utilise ubuntu-24.04. Le changement de label sur la PR n'a pas supprimé l'absence de runner ; aucune cause racine n'est démontrée.
- **Tâche 55 : en cours, non validée.** Tâches 54 et 56–67 inchangées. Progression fonctionnelle certifiée : 71 %, delta +0 point. Aucun paramètre sportif ou règle validée modifié.
- Prochaine preuve de sortie : exécution effective du test long, puis régression V86 verte ; synchroniser la branche de PR avec la tête courante de main avant toute fusion.

 
## Preuve complémentaire tâche 55 — 25 décembre 2026, 08h18 (Europe/Paris)

- Le test d'acceptation 70 tours × 18 voitures est présent dans `V127/test_f1_incident_physical_context_v127.py`. Il contrôle 70 contextes, 18 voitures, 1 260 lignes de registre physique/décisions, 18 arrêts au tour 35, snapshots et état Safety Car. Présence du test ≠ exécution validée.
- Relance du run `51743104853` acceptée ; nouvel essai job `159968529378` terminé en échec avant la première étape : `steps=[]`, runner non attribué, logs indisponibles (BlobNotFound). Aucun test Python exécuté.
- Runner : PR #47 `ubuntu-24.04` ; workflow `main` `ubuntu-latest`. La relance n'a pas supprimé le problème. Clone local impossible dans l'environnement courant (résolution DNS github.com indisponible).
- **Tâche 55 : en cours / non validée.** Tâches 54 et 56–67 inchangées. Aucun delta fonctionnel certifié. Aucun changement de règle ou de code de production.


## Contrôle de reprise V127 — 25 décembre 2026, 08h28 (Europe/Paris)

- Tâche 55 : toujours en cours/non validée. Le test d'acceptation 70 tours × 18 voitures est présent sur la branche PR #47, mais aucune exécution n'est attestée : le job GitHub échoue avant runner, sans étape ni log.
- Revue statique du code V127 : les gardes d'identité voiture/snapshot, de références d'incidents et de décisions, ainsi que le contrôle final de propagation Safety Car dans le registre physique sont présents. Le test vérifie les 70 contextes, 1 260 lignes physiques/décisions et 18 arrêts au tour 35. Aucun défaut additionnel n'est prouvé par inspection seule.
- PR #47 : tête `78d43ce45cadb4550b95054754eea08514c2a5fd`, 14 commits d'avance et 45 de retard sur main ; les 45 commits de main depuis l'ancêtre commun concernent exclusivement les trois fichiers de suivi. Le diff PR reste limité à son workflow et aux deux fichiers V127.
- Ne pas promouvoir la tâche 55 ni fusionner la PR sans exécution effective du test long et régression V86 verte. Progression fonctionnelle certifiée inchangée : 71 %, delta +0 point. Aucun paramètre sportif modifié.


## Vérification après réalignement du runner — 25 décembre 2026, 08h31 (Europe/Paris)

- Workflow V86 de la PR #47 réaligné de `ubuntu-24.04` vers `ubuntu-latest`, identique au workflow de référence sur main. Commit PR : `593879079e35e0ab96623448a052ec929de989f5`.
- Deux nouveaux runs ont été créés : `51747870651` (push) et `51747875880` (pull_request). Tous deux échouent avant la première étape ; jobs `159973692783` et `159973708472`, `steps=null`, `logs_url=null`, runner non enregistré. Téléchargement de logs indisponible (BlobNotFound). Le changement de label n'a donc pas corrigé l'incident d'exécution.
- Cause racine non démontrée ; paramètres d'administration/permissions Actions non accessibles par la connexion. Ne pas répéter des retries identiques ni modifier les droits.
- **Tâche 55 : en cours/non validée.** Test 70 tours × 18 voitures toujours non exécuté. Progression globale certifiée 71 %, delta +0. Aucun paramètre sportif modifié. PR #47 reste ouverte en brouillon.


## Synchronisation de preuve — 25/12/2026 09h04 Europe/Paris

- Tête de départ de `main` : `5808229b3c8faf04d135d0e8a4ecbc06cef513f2`.
- PR #47 reste ouverte/en brouillon, tête `593879079e35e0ab96623448a052ec929de989f5`. Diff courant : uniquement les deux fichiers V127 (moteur +51/-1 ; tests +154/0). Ces changements ne sont pas présents sur `main`.
- Runs frais `51747870651` (push) et `51747875880` (pull_request) : jobs `159973692783` et `159973708472`, échec pré-exécution, `runner_id=0`, `steps=[]`. Le test 70 tours × 18 voitures n'a pas démarré.
- Le workflow V86 de `main` a un déclencheur manuel `workflow_dispatch`, mais aucune action de dispatch n'est exposée par la connexion disponible. Aucune exécution manuelle n'est prétendue.
- **Tâche 55 : en cours/non validée.** Tâches 54 et 56–67 inchangées. Progression certifiée 71 %, delta +0 point.
- Aucun code de production, règle sportive, coefficient, pondération ou visuel modifié. Aucune fusion de PR effectuée.
- Prochaine preuve de sortie : exécuter effectivement le test long, puis la régression V86 complète ; ne corriger que les défauts reproduits.


## Reprise test d'intégration après passage du dépôt en public — 26 décembre 2026, 08h50 Europe/Paris

- Dépôt public confirmé. Le runner GitHub hébergé est désormais effectivement attribué aux workflows de la branche PR #47 ; l'ancien blocage « aucun runner / aucune étape » ne s'applique plus à ces nouvelles exécutions.
- Première exécution réelle sur le commit PR `593879079e35e0ab96623448a052ec929de989f5`, run push `51747870651` : la suite complète V86/V127 s'est exécutée en 42,68 s : **332 réussis, 1 échoué, 1 ignoré**. Échec isolé dans `test_seventy_lap_18_car_loop_keeps_context_and_physics_synchronized`, assertion finale qui exigeait 70 tours complétés pour chacune des 18 voitures.
- Analyse : V101 fige le classement à l'horloge d'arrivée du leader ; les voitures encore sur le même tour peuvent légitimement afficher 69 tours complétés à cet instant. L'assertion du test, et non une règle de course ni le moteur, était trop stricte.
- Correctif limité au test V127 : contrôle désormais 69–70 tours, exige au moins une voiture à 70 tours, et vérifie séparément 18 arrêts, un arrêt par voiture et le composé Soft. Commit PR `431f6dc27d95132e0cf5943c1dc0eca38529001a`.
- Deux nouveaux runs sur ce commit : `51917802411` (push) et `51917806595` (pull_request). À l'instant du relevé, les deux runners ont passé checkout, setup Python, restauration de l'archive runtime et installation de pytest ; l'étape complète de tests est encore en cours. Aucun succès final n'est revendiqué.
- PR #47 reste ouverte/en brouillon. Aucun code moteur, règle sportive, coefficient, pondération ou visuel modifié. Tâche 55 non validée ; progression certifiée maintenue à 71 %, delta +0 jusqu'à résultat vert.
- Suite obligatoire : récupérer les conclusions et logs des deux runs 51917802411/51917806595 ; corriger uniquement tout échec reproductible, relancer jusqu'à V127 70×18 et régression V86 vertes. Ne pas fusionner ni démarrer les tâches dépendantes avant ces preuves.


## Validation réussie du test 70 tours × 18 voitures — 26 décembre 2026, 08h51 Europe/Paris

- Sur le commit PR `431f6dc27d95132e0cf5943c1dc0eca38529001a`, les deux exécutions complètes de la régression V86 ont terminé en succès :
  - push : [run 51917802411](https://github.com/arnorafter/jeu-f1/actions/runs/51917802411), **333 tests réussis, 1 ignoré, 0 échec**, 43,16 s ;
  - pull_request : [run 51917806595](https://github.com/arnorafter/jeu-f1/actions/runs/51917806595), **333 tests réussis, 1 ignoré, 0 échec**, 43,09 s.
- Le scénario d'acceptation V127 70 tours × 18 voitures fait partie de la commande pytest V86 et passe dans les deux exécutions. Il vérifie 70 contextes, 18 voitures, 1 260 lignes physiques et décisions, 18 arrêts au tour 35, les snapshots inter-tours et la cohérence de l'état Safety Car avec la physique. Un autre test V127 vérifie également une activation Safety Car sur un scénario court.
- L'échec initial du run `51747870651` était une assertion trop stricte sur les tours complétés à l'horloge d'arrivée du leader ; correction limitée au test. Aucun code moteur, aucune règle sportive, aucun coefficient ou pondération n'a été changé pour obtenir le vert.
- PR #47 demeure ouverte/en brouillon, tête `431f6dc27d95132e0cf5943c1dc0eca38529001a`, non fusionnée. Le diff reste limité aux deux fichiers V127 ; la branche est en avance de 16 commits et en retard de 57 commits documentaires sur main, sans autre fichier de code dans le diff. Le code de la PR n'est donc pas encore intégré à main.
- Tâche 55 : test d'intégration accepté sur la branche PR, intégration main en attente. Progression globale maintenue à 71 %, delta +0 point tant que le code n'est pas intégré et que l'état main n'est pas revérifié.
- Aucune tâche 54 ou 56–67 n'est démarrée dans ce cycle. Aucune fusion n'est effectuée. Prochaine étape avant tout développement dépendant : décider l'intégration de PR #47, puis vérifier le run déclenché sur main. Ne pas présenter ces tests synthétiques comme la validation des politiques de production d'incidents/Safety Car (tâche 59) ni de toutes les mécaniques 54–67.


## Classement final confirmé et intégration de la tâche 55 — 26 décembre 2026, 09h00 Europe/Paris

- Règle de clôture explicitée par l'utilisateur : lorsque le leader franchit la ligne après la distance prévue, chaque pilote poursuit son tour en cours et est classé à son premier franchissement de ligne à partir de cet instant. Le classement groupe d'abord les pilotes par tours accomplis décroissants (70 avant 69, 69 avant 68, etc.), puis départage ceux d'un même nombre de tours par leur temps de franchissement croissant.
- Défaut trouvé dans V101 : le moteur identifiait déjà le premier franchissement après l'arrivée du leader et sauvegardait l'état de la voiture à chaque ligne, mais triait seulement par temps. Cela pouvait placer un pilote à 69 tours devant un pilote à 70 tours si le premier franchissait la ligne plus tôt.
- Correctif V101 : tri final par `(-(finish_index + 1), snapshot.elapsed_s, car_id)`. Les snapshots finaux préservent les pneus, carburant, moteur, arrêts et mode de conduite au franchissement retenu ; les états des tours ultérieurs ne contaminent pas le résultat officiel.
- Test de régression ajouté : scénario déterministe 70/69/68 tours dans lequel CAR-03 termine son 69e tour avant que CAR-02 ne termine son 70e. Le test exige CAR-02 devant CAR-03 malgré son temps de franchissement plus tardif, CAR-03 devant CAR-04, tours décroissants dans tout le classement et temps croissant au sein de chaque groupe.
- Ancien test V101 ajusté : le moteur V101 ne doit plus reproduire le nombre de tours du classement figé de V91 ; la régression compare désormais l'ordre et les temps de franchissement, et vérifie que les 18 pilotes du scénario court terminent leur distance.
- PR #47 passée de brouillon à prête puis fusionnée en squash sur `main` : commit `b026d16ded0224108395fed3e66a6efdaa054a80`. Diff limité à V101 moteur + test, V127 contexte incident + tests. Aucun coefficient, règle sportive préexistante, pondération ou visuel modifié.
- CI sur la tête de PR `04eafa740c9763284f868bd46138fa44aa207b49` : push run `51918590926` et pull_request run `51918593214`, chacun **334 passed, 1 skipped**, zéro échec.
- CI après fusion sur main commit `b026d16ded0224108395fed3e66a6efdaa054a80` : V125 run `51918752173` vert ; V126 run `51918752219` vert ; V127 bridge run `51918752272` vert ; V86 run `51918752241` encore en cours à l'heure de ce relevé. La tâche 55 est intégrée ; clôture finale conditionnée à la fin verte du run V86 sur main.
- Aucun développement de tâche suivante lancé. Ne pas compter de gain fonctionnel global avant confirmation du run V86 sur main.

## Tâche 55 clôturée — classement et clôture de course — 26 décembre 2026, 09h02 Europe/Paris

- **Règle validée et implémentée :** l'arrivée du leader à la distance prévue déclenche la phase de clôture. Chaque pilote est classé à son premier franchissement de ligne à partir de cet instant ; le classement final trie d'abord les tours accomplis décroissants (70, puis 69, puis 68, etc.), puis le temps de franchissement croissant pour les pilotes à égalité de tours.
- Le cas déterminant est testé : CAR-03 termine 69 tours et franchit la ligne avant CAR-02 qui termine 70 tours ; CAR-02 reste devant. CAR-04 à 68 tours reste derrière le groupe à 69. Le test vérifie aussi le tri chronologique au sein de chaque groupe.
- Le moteur V101 conserve le snapshot exact à chaque ligne (temps, pneus, moteur, carburant, arrêts et mode) et utilise celui du franchissement final retenu ; les états de tours ultérieurs ne sont pas utilisés pour la classification officielle.
- PR #47 fusionnée sur main par squash : commit b026d16ded0224108395fed3e66a6efdaa054a80. Quatre fichiers modifiés : moteur V101, test V101, contrat de contexte V127 et tests V127. Aucune règle sportive validée, aucun coefficient/pondération ni code graphique modifié.
- Preuve CI avant fusion : runs push 51918590926 et pull_request 51918593214, chacun **334 passed, 1 skipped**, zéro échec.
- Preuve CI sur le commit fusionné b026d16ded0224108395fed3e66a6efdaa054a80 : V86 51918752241 **334 passed, 1 skipped** ; V125 51918752173 success ; V126 51918752219 success ; V127 bridge 51918752272 success. Tous les quatre workflows sont terminés verts sur main.
- **Tâche 55 : terminée et intégrée sur main.** Progression moteur mise à jour de 71 % à **76 %** (+5 points pour cette livraison majeure vérifiée). La tâche suivante est la 56 — dépassements et défense. Aucun développement de la tâche 56 n'a été commencé dans ce cycle.
- Les trois documents de référence ont été mis à jour ; le dernier commit documentaire sur main est celui du tableau maître. À la prochaine reprise, relire les trois documents et vérifier la tête actuelle de main avant toute modification.


### Livraison V188 — 26/12/2026

PR #48 fusionnée sur `main` (`7e5cceaf9f9c01166c4f13ffe08e690cca186a69`). V164 fail-closed sur les fenêtres non empiriquement validées ; les 18 estimations V92 sont bloquées. 8 tests V164 réussis sur la tête finale PR. Aucun paramètre sportif modifié. Tâche 56 toujours ouverte, progression globale 76 % (+0 point). CI post-fusion run `51920126270` à vérifier.


### Vérification complémentaire — 26 décembre 2026, 09h15 Europe/Paris

- `main` vérifiée à `902eb858a8adeb5027ef5105464d9007183d8838`.
- CI post-fusion V188 : run `51920126270`, succès ; PR : `51920046183` et `51920041711`, succès.
- Le producteur natif de snapshots intra-tour et la validation empirique des fenêtres restent absents. Tâche 56 maintenue partielle ; avancement global 76 %, delta +0.


## Suivi complémentaire tâche 56 — 26 décembre 2026, 09h30 Europe/Paris

- V189 intégré : PR #49 fusionnée, commit `c90121d442306bcc9790ebee2d33df237b80c2eb`. Collecteur d'événements OpenF1 historiques + pit/Race Control. CI `51921398734` : succès, 5 tests passés, 16 sessions de course 2024 récupérées sur 18 cibles ; Hockenheim et Nürburgring absents de la source.
- V190 en cours : PR #50 brouillon, branche `work/v190-overtake-telemetry-correlation`, tête `1d088f5e745d8da5836dc784d58471db59031b72`. Les 6 tests unitaires sont verts ; collecte réelle des données position/location/car_data autour de 3 événements par circuit en cours via run `51921943826`.
- Garde-fou : aucun événement n'est confirmé par le seul flux OpenF1 ; la position et la télémétrie sont des éléments de contexte. Les coordonnées location ne contiennent pas la position latérale. Aucun coefficient ou statut V92 modifié.
- Tâche 56 reste partielle ; 76 %, delta +0. Ne pas démarrer la tâche 57.


## Reprise tâche 56 — V190 et V191 intégrés, 18 circuits représentés — 26 décembre 2026, 09h50 Europe/Paris

- Vérification de l'état réel : V190 PR #50 fusionnée sur main, commit 1547a4485d8c3410dddcd8701f1291d42d6ab6f2. V191 PR #52 fusionnée sur main, commit db206aa22b54e5f46ebd74a24782ee7a29e223b5. PR #51 fermée car sa base était devenue obsolète ; son contenu a été repris dans la PR #52 propre, basée sur main.
- V190 : workflow complet 51923414425 terminé success, 8 tests passés, artefact 17902333794. Collecte OpenF1 2024 : 16 sessions, 48 candidats échantillonnés (3 par circuit couvert), 2 150 échantillons location et 2 158 car_data. Inspection de l'artefact : les 48 candidats ont les deux pilotes présents dans les flux position, location et car_data. Hockenheim et Nürburgring sont explicitement représentés comme absents de la source 2024, pas supprimés de la liste des cibles.
- V191 : complément public Jolpica pour Hockenheim (German GP 2019, hockenheimring) et Nürburgring (Eifel GP 2020, nurburgring). Workflow complet 51923414425 success, 8 tests passés, artefact 17902333794. Hockenheim : 73 lignes de tours, 78 arrêts, 100 inversions d'ordre candidates extraites. Nürburgring : 68 lignes de tours, 33 arrêts, 100 candidates extraites. Le collecteur applique une reprise avec backoff sur HTTP 429 et ne requiert aucun compte F1 ni service payant.
- Couverture de preuve : les 18 cibles du jeu sont maintenant représentées dans les inventaires V189/V190/V191 : 16 par OpenF1 2024 et les 2 circuits allemands par les classements Jolpica 2019/2020. Cette couverture n'est pas une validation géométrique complète : les données Jolpica sont des positions de fin de tour et des temps au tour, pas des coordonnées GPS ni du placement latéral. Aucun candidat n'est confirmé comme dépassement en piste.
- V92 reste verrouillé par V188 ; aucune fenêtre, aucun seuil, coefficient, gain chronométrique, pondération ou règle sportive n'a été modifié. Le producteur natif intra-tour V86/V101 reste à construire/valider. La tâche 56 reste donc partielle.
- Travail réalisé dans ce cycle : V190 intégré ; V191 intégré ; collecte historique des deux circuits allemands réussie ; 8 tests V191 verts sur le code final ; vérification des artefacts V190 et V191 ; les workflows de collecte V191 sont désormais déclenchés manuellement, tandis que les tests unitaires restent automatiques.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours en cours. Tâche 57 non démarrée.
- Prochaine étape : reprendre le producteur natif de snapshots intra-tour et la qualification géométrique/empirique des candidats, sans interpoler de télémétrie absente et sans modifier les règles validées.


### Correction de référence d'artefact — 26 décembre 2026

- V190 (workflow 51921943826) : artefact correct = 17902446818, URL https://github.com/arnorafter/jeu-f1/actions/runs/51921943826/artifacts/17902446818.
- V191 (workflow 51923414425) : artefact correct = 17902333794, URL https://github.com/arnorafter/jeu-f1/actions/runs/51923414425/artifacts/17902333794.
- Les deux collectes sont terminées avec succès. Cette correction rectifie uniquement la référence d'artefact V190 dans le relevé précédent ; elle ne change ni les résultats, ni les statuts, ni la progression.


## Reprise tâche 56 — V192 et V193 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : c0386a91be7c29c709e9dcb4017b4918de29b2e5. V192 PR #53 fusionnée (squash a66a2122b229845d7d1e3368851ed3ed5afec2b7) ; V193 PR #54 fusionnée (squash c0386a91be7c29c709e9dcb4017b4918de29b2e5).
- V192 : collecte complète vérifiée sur le run 51929022085, artefact 17905391329. Les 18 circuits sont conservés ; 48 candidats traités, 43 avec les deux tours retrouvés et 5 sans correspondance (3 au Japon, 2 au Brésil), 0 flux GPS classé clairsemé. Total : 33 331 échantillons location et 331 échantillons position. Les 43 événements représentent 86 flux pilote-tour, soit 71 tours pilote distincts après déduplication. Les flux position restent clairsemés (1 à 16 points par flux pilote-tour, médiane 3).
- V192 CI finale : run PR 51931203056, succès, 7 tests unitaires. La collecte réseau complète reste déclenchée manuellement pour éviter de répéter les appels OpenF1 à chaque mise à jour documentaire ; l'artefact de la collecte complète antérieure a été téléchargé et inspecté.
- V193 : run 51930959778, succès, artefact 17905611578. Tous les 18 circuits sont présents ; 12 centerlines existent dans V141 ; 11 circuits disposent à la fois de tours GPS appariés et d'une géométrie. 71 tours pilote distincts recensés ; 52 alignements géométriques effectués. Les 19 autres tours restent sans alignement faute de centerline pour Bahreïn, Grande-Bretagne, Belgique et Imola. Le Japon possède une géométrie, mais aucun de ses trois candidats V192 n'a de tour correspondant. Hockenheim et Nürburgring n'ont pas de séance OpenF1 dans la source 2024 et n'ont pas de centerline V141.
- V193 diagnostics : RMSE médiane 4,136 m (min 2,858 ; max 9,600), distance médiane par point médiane 2,796 m, P95 médian 8,162 m ; cohérence de direction 99,329–100 % ; progression signée estimée 0,964–1,042 tour ; ratio longueur GPS/centerline 94,072–108,184 % (médiane 98,835 %). Ces chiffres sont exclusivement géométriques et restent DIAGNOSTIC_ONLY : aucun dépassement n'est confirmé.
- Les coordonnées GPS ne donnent pas le placement latéral ; les flux position restent peu denses. Aucune classification automatique des passes, aucun seuil, aucune fenêtre, aucun gain, coefficient ou règle sportive n'a été ajouté ou modifié.
- Travail réalisé : V192 et V193 fusionnés sur main ; artefacts V192 et V193 inspectés ; tests V192 (7) et V193 (3) verts ; les 18 circuits sont maintenus dans les inventaires.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape de la tâche 56 : construire une comparaison événementielle des progressions longitudinales synchronisées des deux pilotes, puis croiser avec les arrêts et neutralisations. Ne pas déduire le placement latéral et ne confirmer aucun dépassement sans preuves suffisantes.


## Reprise tâche 56 — V194 et V195 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : 09fec2b2c5d9eadd54e85fb27636b0a46b20f90a. V194 PR #55 fusionnée (squash e1c9664b027889b3d141a01f9969c269a6c4c224) ; V195 PR #56 fusionnée (squash 09fec2b2c5d9eadd54e85fb27636b0a46b20f90a).
- V194 : run 51931731435 réussi, artefact 17905727310. Sur 48 candidats, 31 comparaisons longitudinales possibles, 12 sans géométrie V141, 5 sans tour apparié. Les 31 paires utilisent un horodatage GPS identique ; décalage échantillon/événement médian absolu 0,059 s, maximum 0,187 s. Écart longitudinal circulaire signé : -19,681 m à +40,228 m, médiane +4,511 m. Toutes les lignes restent pass_confirmed=false.
- V195 : run 51932125806 réussi, artefact 17905412907. Les 31 événements comparables sont encadrés par le dernier horodatage commun strictement avant et le premier strictement après l'événement. Chaque paire dispose de 297 à 504 horodatages communs sur le tour (médiane 360). Écart temporel absolu avant : médiane 0,120 s, max 0,366 s ; après : médiane 0,188 s, max 0,369 s.
- Résultat V195 : 30 cas sans changement de signe longitudinal ; 1 changement positif vers négatif ; 0 changement négatif vers positif. Le seul changement de signe est dans le sens opposé à celui attendu pour l'attaquant déclaré. Il reste non classé ; cela peut être une reprise de position, un événement source qui n'est pas un dépassement en piste ou une limite de projection. Aucun dépassement confirmé.
- Les flux GPS n'indiquent pas la position latérale ; les flux position restent clairsemés. Les contrôles stands, neutralisations, pénalités et abandon doivent encore être croisés. Aucune fenêtre temporelle fixe, aucun seuil, aucun coefficient, aucune règle sportive n'a été ajouté ou modifié.
- Travail réalisé : V194 et V195 fusionnés sur main ; artefacts inspectés ; tests V194 (3) et V195 (3) verts ; les 18 circuits restent dans le périmètre.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape : recouper les 31 événements avec les flux position, stands et race control, en commençant par l'unique changement de signe inverse (Espagne, pilote 55 / pilote 44), sans en tirer de conclusion automatique. Continuer à documenter les circuits sans centerline sans extrapoler de géométrie.


## Reprise tâche 56 — V196 et V197 fusionnés — 26 décembre 2026

- Main vérifiée avant cette mise à jour : ed708e5526aa92e2430e0a5117057104e47de34f. V196 PR #57 fusionnée (squash 5e290b6e24d533e7d5d175278256db0eea8ed5db) ; V197 PR #58 fusionnée (squash ed708e5526aa92e2430e0a5117057104e47de34f).
- V196 : run 51932792219 réussi, artefact 17905852727. Les 48 candidats ont été joints aux arrêts et messages Race Control de la séance complète. Les 48 paires ont au moins un arrêt aux stands dans le contexte complet ; le plus proche arrêt par pilote se trouve à 472,850–4 101,635 s de l'événement (médiane 1 723,430 s). 45/48 événements ont une mention Race Control d'au moins un pilote quelque part dans la séance ; seuls 2 ont une mention des deux. Ces mentions ne sont pas assimilées à un lien causal.
- Exemple Espagne 55/44 : les arrêts les plus proches sont à +1 234,684 s et +1 315,285 s ; le message le plus proche mentionnant les deux pilotes est à +1 599,105 s. Aucun de ces éléments n'est contemporain de l'événement.
- V197 : run 51933177372 réussi, artefact 17906073910. 48/48 candidats ont un snapshot de position commun aux deux pilotes à l'horodatage exact de l'événement ; l'attaquant est devant dans les 48 snapshots. 7 événements disposent d'un snapshot commun suivant : 5 montrent le défenseur repasser devant (0,035–2,643 s après), 2 conservent l'attaquant devant. Les 41 autres n'ont pas de snapshot commun postérieur dans la capture.
- Recoupement V197/V195 : 1 inversion concorde (Espagne 55/44) ; 2 inversions de rang ne sont pas détectées par la projection GPS (Australie 20/23, Abu Dhabi 63/10) ; 2 autres ne sont pas comparables faute de géométrie/tour (Bahreïn 4/11, Japon 44/81). Ces désaccords sont conservés sans arbitrage automatique.
- Tous les événements restent pass_confirmed=false. Le flux position donne des rangs, pas la position latérale ; les snapshots postérieurs ne couvrent que 7/48 événements. Aucun dépassement n'est déclaré confirmé.
- Travail réalisé : V196 et V197 fusionnés sur main ; artefacts inspectés ; tests V196 (3) et V197 (3) verts ; les 18 circuits restent dans le périmètre.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 toujours partielle ; tâche 57 non démarrée.
- Prochaine étape : investiguer les deux désaccords GPS/positions (Australie 20/23 et Abu Dhabi 63/10), vérifier la qualité d'alignement et les flux sources ; ne pas modifier les coefficients ou règles et ne pas confirmer automatiquement les événements.


## Correction post-fusion V198 — 26 décembre 2026, 11h24 Europe/Paris

- PR #59 fusionnée : commit c270f726d00c14ae012e613cbea3133cd099d66e. Main actuel vérifié : 4aa35b4bbe9290b4d7844c2bf3cf26aea4c47d88.
- Régression V86 post-fusion : run 51934165374 terminé avec succès ; **337 tests passés, 1 ignoré en 37,18 s**. Les étapes moteur/Safety Car/V92/V93 et audit V198 ont toutes réussi. Artefact V198 post-fusion : 17906678026.
- Audit V198 : 48/48 snapshots de position communs à l'horodatage candidat ; 35 comparaisons position/GPS possibles, 23 accords, 12 désaccords ; aucun dépassement confirmé.
- Avancement global maintenu à 76 %, delta +0 point. Tâche 56 partielle ; tâche 57 non démarrée. Aucun coefficient ou règlement sportif modifié.
- Prochaine action : traiter les 12 désaccords comme ambigus et investiguer la précision temporelle et géométrique avant toute utilisation pour le moteur.


## Complément d'audit tâche 56 — V198 à V200 — 26 décembre 2026

Les versions V198, V199 et V200 ajoutent des diagnostics sur les flux historiques ; elles ne livrent pas encore le producteur natif intra-tour du moteur.

- V198 compare 35 snapshots de position et GPS : 23 accords, 12 désaccords.
- V199 encadre les snapshots par les horodatages GPS communs : 23 accords, 11 désaccords stables, 1 bracket traversant un changement d'ordre longitudinal.
- V200 mesure la résolution temporelle : largeur des 35 brackets, médiane 0,320 s, P95 0,440 s, min 0,160 s, max 0,440 s. Les distributions d'accords et de désaccords se chevauchent ; aucun seuil temporel ne peut être retenu.
- CI V200 pré-fusion : run 51935454018 success, 5 tests unitaires, artefact 17907630182. PR #61 fusionnée sur main, commit 87da429f45c740643524bf2233bd13c1410da894.
- Ces audits ne fournissent pas de position latérale fiable ni de preuve suffisante pour confirmer un dépassement. Aucun candidat n'est promu ; aucun coefficient/règle sportive modifié.
- Statut tâche 56 inchangé : partiel. Le producteur natif de snapshots intra-tour V86/V101 reste le chantier structurant ; il doit s'appuyer sur des règles déjà approuvées et une télémétrie synchronisée, sans interpolation ni coefficient inventé.


## Complément tâche 56 — V201 — 26 décembre 2026

V201 ajoute le diagnostic des offsets latéraux signés sur les 31 événements comparables. L'audit conserve les 48 candidats et les 18 circuits ; 12 événements n'ont pas de centerline V141 et 5 n'ont pas de tour apparié. Les 31 événements exploitables totalisent 11 773 timestamps GPS communs.

À l'échantillon GPS commun le plus proche du timestamp candidat, les 31 paires se trouvent du même côté de la centerline. La différence latérale absolue médiane est 0,490 m (maximum 1,996 m), alors que la RMSE combinée des deux alignements indépendants est médiane 5,478 m et supérieure à cette différence pour chacun des 31 événements. Ce diagnostic ne permet donc pas d'établir la position côte à côte. Les 3 012 timestamps de signes latéraux opposés sur le tour complet ne sont pas des preuves contemporaines de l'événement.

- PR #62 fusionnée sur main, commit `c9f0d48ecc06a7446e844022606f4a00cf7ff2c0`.
- CI PR run `51936297270` success ; 5 tests unitaires ; artefact V201 `17906394826`.
- Aucun dépassement confirmé ; aucune interpolation, seuil, règle sportive ou coefficient modifié.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- Piste suivante : tester un alignement rigide commun aux deux pilotes d'une même séance, pour préserver leur position relative et réduire les erreurs de recalage indépendant.


## Complément d'audit tâche 56 — V202 — 26 décembre 2026

V202 applique une seule transformation rigide ICP aux nuages GPS bruts combinés des deux pilotes, puis projette séparément leurs trajectoires ordonnées. Cette méthode préserve la géométrie XY relative pendant le recalage.

- 31 événements calculés parmi 48 candidats conservés ; 12 circuits/événements sans centerline V141 et 5 sans correspondance de tour.
- Au timestamp GPS commun le plus proche du candidat, les 31 paires restent du même côté de la centerline.
- Différence latérale absolue médiane : 0,235 m, maximum 1,779 m ; V201 indépendant : médiane 0,490 m, maximum 1,996 m.
- RMSE partagée médiane : 3,842 m, maximum 9,118 m ; elle est plus faible que la RMSE combinée indépendante dans les 31 cas, mais dépasse encore la différence latérale mesurée pour chacun des 31 événements.
- PR #63 fusionnée sur main, commit `dbacd4656139770e42864e32f19f6e2c4968e2d1`. CI PR run `51936903145` success, 5 tests, artefact `17907374853`.
- Aucun dépassement confirmé ; aucun seuil, interpolation, règle sportive ou coefficient modifié.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- Piste suivante : calculer la distance GPS brute entre les deux voitures aux timestamps strictement communs, sans projection sur centerline, tout en conservant la réserve sur l'incertitude et l'absence de dimensions physiques validées.


## Complément d'audit tâche 56 — V203 — 26 décembre 2026

V203 calcule la distance euclidienne entre les deux points GPS bruts aux timestamps strictement communs, sans centerline ni alignement ICP.

- 43/48 candidats ont deux tours GPS appariés ; 5 restent sans tour. Les 43 sont mesurables, y compris les 12 événements sans géométrie V141.
- Distance au timestamp commun le plus proche : min 0,141 m ; médiane 7,852 m ; max 41,348 m. Décalage temporel absolu médian 0,065 s ; maximum 0,194 s.
- Sur les 31 cas V202, la distance brute concorde avec `hypot(écart longitudinal, différence latérale)` : écart absolu médian 0,001 m ; maximum 1,372 m.
- PR #64 fusionnée sur main, commit `f44b5da19375bdfd3230b4b96b0779b824ce2817`. CI run `51937252386` success, 5 tests, artefact `17907494649`.
- Cette distance est entre deux points GPS, pas entre carrosseries ; elle ne permet pas d'établir le chevauchement physique. Aucun dépassement confirmé, aucun seuil ou paramètre sportif modifié.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- Prochaine action : recouper les distances brutes et les changements de rang, puis examiner l'incertitude/quantification GPS. Pas de seuil sans validation.


## Complément d'audit tâche 56 — V204 — 26 décembre 2026

V204 croise les snapshots de classement V190 et les brackets de distance GPS brute V192.

- 48/48 candidats ont un snapshot de position commun à l'horodatage candidat.
- 7/48 ont un snapshot commun suivant ; 5 montrent le défenseur devant, 2 conservent l'ordre ; 41 ne disposent pas de snapshot postérieur.
- Les cinq inversions : Bahreïn 4/11, Japon 44/81, Australie 20/23, Espagne 55/44, Abu Dhabi 63/10. Le Japon n'a pas de tour GPS apparié.
- 43 candidats disposent de brackets GPS autour de l'événement : 86 distances, médiane 6,903 m. Six des sept snapshots suivants ont aussi un bracket GPS : 12 distances, médiane 6,700 m.
- PR #65 fusionnée sur main, commit `e6a7e1999045976784f2da768779a3eb6a3e1976`. CI run `51937685237` success, 5 tests, artefact `17908451180`.
- Aucun changement de rang n'est promu en dépassement confirmé. Aucun seuil, interpolation, règlement ou coefficient modifié.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- Prochaine action : étudier les cinq inversions et les sources de données correspondantes individuellement.


## Complément d'audit tâche 56 — V205 — 26 décembre 2026

V205 ajoute une expertise ciblée des cinq changements de rang relevés par V204, sans les requalifier en dépassements.

- PR #66 fusionnée sur main, commit `120a7c8e9aff0b1e8593e6e25ba1b37d295a51dd`.
- CI PR run `51938641379` : success ; 5 tests unitaires ; artefact V204 téléchargé ; audit V205 exécuté ; artefact `17908296737` publié.
- Le diagnostic mesure le délai vers le premier snapshot commun suivant et classe la disponibilité des brackets GPS événement/snapshot suivant. Il n'interpole aucune mesure et ne définit aucun seuil.
- Le cas Japon sans données GPS appariées demeure explicitement sans support GPS ; aucune donnée n'est imputée.
- Toutes les lignes gardent `pass_confirmed=false`. Aucun changement de règle sportive, coefficient, pondération ou calendrier.
- Tâche 56 toujours partielle ; avancement global 76 %, delta +0 point. Le producteur natif intra-tour reste à construire/valider.
- Suite : analyser les sources de chacun des cinq cas puis revenir au producteur natif de snapshots intra-tour.


## Addendum append-only — V206 et ordre de reprise — 26 décembre 2026

- V206 PR #69 fusionnée sur main, commit 4b3ff2ad6a7b145857828e917c9e085820c3d7c1. CI PR run 51939709094 : success, 22 tests passés (6 V206, 4 V168, 12 V86).
- La correction ajoute une affectation du numéro de tour par voiture dans chaque frame et associe chaque masse carburant à la ligne V86 exacte (car_id, lap). V168 reste inchangé ; ses équations de force sont conservées.
- Les paramètres physiques nécessaires aux forces restent externes. La livraison ne valide ni une calibration physique, ni un moteur de course entièrement couplé. Aucune règle sportive, coefficient, pondération, note pilote ou calendrier modifié.
- Avancement global maintenu à 76 %, delta +0 point ; tâche 56 partielle.
- L'ordre de reprise est celui du dernier fichier de continuité sur main : tâche 54 d'abord, avec recherche des paramètres de départ validés ; ne pas inventer timing, seuil, pénalité ou aléa. Tâche 56 ensuite ; tâche 57 non démarrée.


## Addendum append-only — contrôle tâche 54 — 26 décembre 2026

- Régression globale V86 dependency regression : run 51934165374, commit c270f726d00c14ae012e613cbea3133cd099d66e, success ; 337 tests passés et 1 ignoré en 37,18 s. La commande inclut explicitement le test V187 de grille 18 voitures.
- Cette preuve valide la régression de la grille V187, pas le départ complet. La spécification V69 décrit la tâche 54 comme formation de grille, envol et incidents possibles ; elle ne fournit pas les paramètres numériques nécessaires aux timings ou pénalités.
- Recherche dans les classeurs V69 et V25_2 : aucun seuil chiffré de réaction/faux départ, durée de feux ou pénalité de départ retrouvé. Les règles qualitatives déjà consignées restent inchangées.
- Tâche 54 partielle ; avancement global 76 %, delta +0 point. Ne pas inventer de valeurs par défaut. La tâche 56 reste après la tâche 54 dans l'ordre de reprise ; tâche 57 non démarrée.


## Addendum append-only — V207 départ — 26 décembre 2026

- V207 PR #71 fusionnée sur main, commit c52f01a5caa8101b073b82c094ea79b44acf822a. CI run 51940241954 : success, 16 tests passés en 0,04 s, V187 et V207 inclus.
- Le module enregistre les cinq feux, l'extinction observée, le délai variable, le statut déclaré du tour de formation et les mouvements des 18 voitures. Il détecte l'anticipation stricte avant extinction et mesure les réactions positives sans les classer.
- Aucun seuil de réaction, délai, pénalité, bonus ou probabilité d'incident ajouté. Les événements manquants restent manquants. Les tests utilisent des fixtures synthétiques.
- Tâche 54 reste partielle ; avancement global 76 %, delta +0 point. Les règles numériques manquantes doivent être retrouvées ou validées explicitement. La tâche 56 reste ensuite dans l'ordre de reprise ; tâche 57 non démarrée.


## Livraison V208 — validation stricte des horodatages du départ — 26 décembre 2026

- PR #72 fusionnée par squash sur `main` : commit `ed7dfb422b74e4f54c0c21f35fc7cd832df8e903`.
- CI PR run `51940789235` : conclusion `success`. Le job a exécuté les tests V208, V207 et V187 ; les trois suites se sont terminées avec succès.
- Le nouvel adaptateur refuse les booléens, les chaînes numériques, NaN et les valeurs infinies pour les horodatages des feux, de l'extinction et des mouvements. Il exige exactement cinq horodatages de feux et une correspondance voiture → mouvement ; `None` reste une mesure manquante.
- Le résultat validé est transmis à l'enregistreur de départ existant. Les règles d'interprétation de celui-ci et la grille des 18 voitures restent inchangées.
- Aucun délai, seuil de réaction, règle de départ tardif, bonus, pénalité ou probabilité d'incident n'est ajouté. Aucune règle sportive, note, coefficient, pondération ou calendrier modifié.
- La tâche départ reste partielle : les mesures sont désormais mieux contrôlées, mais la simulation du tour de formation et les critères validés de réaction/envol/incidents restent à terminer. Avancement global maintenu à 76 %, delta +0 point.
- Prochaine étape : poursuivre l'assemblage de la procédure de départ avec les seules règles disponibles, puis identifier précisément les paramètres manquants à faire valider. Ne pas inventer de valeurs.


## Livraison V209 — ordre observé des premiers mouvements au départ — 26 décembre 2026 — 12h29 Europe/Paris

- PR [#73](https://github.com/arnorafter/jeu-f1/pull/73) fusionnée par squash sur `main` : commit `1003a25584761f10ba583647bc316f82827f85fa`.
- CI finale : run [51941266820](https://github.com/arnorafter/jeu-f1/actions/runs/51941266820), conclusion `success`, **40 tests passés** en 0,07 s (V209 + V208 + V207 + V187).
- V209 calcule l'ordre chronologique des premiers mouvements horodatés pour les 18 voitures. Des timestamps identiques partagent le même rang de compétition (ex. 1, 1, 3) ; une mesure manquante reste sans rang.
- La détection d'anticipation V207 est conservée. V209 n'infère ni position sur la piste, ni places gagnées, ni envol bon/tardif ; aucun seuil, délai, bonus, pénalité ou incident n'est ajouté.
- La CI a d'abord révélé une fixture d'égalité incorrecte ; le cas de test a été corrigé puis la suite complète a réussi sur la tête finale de PR. Les échecs initiaux ne sont pas présentés comme des échecs du code livré.
- Tâche 54 toujours **partielle** : grille, enregistrement et contrôle des horodatages, puis ordre de mouvement observé sont disponibles. La simulation physique du tour de formation, les critères approuvés de réaction/envol et les incidents de départ ne sont pas livrés faute de paramètres validés retrouvés.
- Avancement global conservé à **76 %**, delta **+0 point**. Aucun règlement, coefficient, pondération, calibration, note pilote ou calendrier modifié.
- Prochaine étape : retrouver la spécification validée du tour de formation, de la réaction tardive, du mauvais envol et des incidents ; ne pas coder de seuil ni de pénalité par défaut.


## Mise à jour candidate tâche 54 — V210 — 26 décembre 2026

| Tâche | État logiciel constaté sur la branche candidate | Preuve / réserve |
|---:|---|---|
| 54 — Départ de course et grille | **Partiel, enrichi par V210** | PR [#74](https://github.com/arnorafter/jeu-f1/pull/74), branche `feature/v210-start-procedure`, CI [51942191139](https://github.com/arnorafter/jeu-f1/actions/runs/51942191139) : 35 tests passés. Plan de tour de formation d'un tour en ordre de grille, séquence bleue/rouge et extinction seedée, classement des réactions, faux départ à 5 s. Le tour n'est pas encore physiquement simulé dans la boucle moteur ; incidents aléatoires non activés. PR non fusionnée au relevé. |
- Les règles V210 ci-dessus sont celles explicitement validées le 26/12/2026 ; elles remplacent les mentions antérieures indiquant que les seuils et pénalités de départ restaient à faire valider.
- Le statut de la tâche reste partiel tant que la formation physique et les incidents de départ ne sont pas raccordés/testés. Avancement global conservé à 76 %, delta +0 point.


## Rectificatif — intégration V210 sur main — 26 décembre 2026

- PR [#74](https://github.com/arnorafter/jeu-f1/pull/74) fusionnée par squash : commit `af0b516038481a7ee6cb0d3437e510e35600a23d`.
- CI post-fusion [run 51942308619](https://github.com/arnorafter/jeu-f1/actions/runs/51942308619) : success, **35 tests passés** en 0,08 s.
- V210 est maintenant présent sur `main`. Les paramètres approuvés sont intégrés et testés.
- Réserve inchangée : le tour de formation est représenté par un plan d'un tour, mais sa trajectoire physique n'est pas encore raccordée à la boucle de course ; incidents aléatoires non activés. Tâche 54 partielle ; avancement global 76 %, delta +0 point.


### Précision de périmètre V210 — application de la pénalité — 26 décembre 2026

V210 détecte le faux départ et calcule une pénalité de 5,0 secondes par voiture concernée dans son rapport de départ. Cette valeur n'est pas encore raccordée au classement officiel final V95 : il ne faut donc pas prétendre qu'elle modifie déjà le résultat de course. Le raccordement au registre central des pénalités et à la classification finale reste une sous-tâche de la tâche 54, à tester sur une course complète. Les autres limites (trajectoire physique du tour de formation et incidents) demeurent inchangées.


## Livraison V211 — raccordement du faux départ au classement officiel — 26 décembre 2026

- PR [#75](https://github.com/arnorafter/jeu-f1/pull/75) fusionnée par squash sur `main` : commit [feb4349d44806cbbd779ff012189433e8fc0a81f](https://github.com/arnorafter/jeu-f1/commit/feb4349d44806cbbd779ff012189433e8fc0a81f).
- Fichiers V211 confirmés sur main : `V211/f1_start_penalty_classification_v211.py`, tests et README, plus workflow `.github/workflows/v211-start-penalty-classification.yml`.
- CI de la PR [run 51942951023](https://github.com/arnorafter/jeu-f1/actions/runs/51942951023) : success, **47 tests passés** en 0,10 s (V95, V187, V209, V210 et V211). Le workflow post-merge n'a pas fourni de run associé au commit de fusion lors du contrôle ; ne pas le présenter comme post-merge vérifié.
- V211 applique exactement +5,0 s au temps final des voitures signalées en faux départ, recalcule l'ordre et les écarts, puis appelle le classement V95 inchangé. Le barème 10/6/4/3/2/1 et le partage en cas d'égalité restent inchangés. Les traces tour par tour et le ledger physique restent inchangés.
- Limite : V211 est un pont de classification pour un résultat V93 déjà simulé. Il n'orchestre pas encore la séquence V210 dans V103 ; le tour de formation n'est toujours pas simulé physiquement dans la boucle de course. Les flux V161/V167 ne sont pas une physique causalement synchronisée avec V86/V91 et ne sont pas utilisés comme substitut.
- Tâche 54 toujours **partielle**. Avancement global conservé à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 après clôture de la tâche 54.



## Livraison V212 — noyau cinématique du tour de formation — 26 décembre 2026

- PR [#76](https://github.com/arnorafter/jeu-f1/pull/76) fusionnée par squash sur `main` : commit [fe61e0efbfd68ddaa321b3af351a1f3f7e7e6daa](https://github.com/arnorafter/jeu-f1/commit/fe61e0efbfd68ddaa321b3af351a1f3f7e7e6daa).
- Fichiers présents sur `main` : `V212/f1_formation_lap_kinematics_v212.py`, tests, README et workflow `.github/workflows/v212-formation-lap-kinematics.yml`.
- CI de la PR [run 51944100509](https://github.com/arnorafter/jeu-f1/actions/runs/51944100509) : success, **9 tests passés**. Le contrôle initial avait détecté une erreur de syntaxe ; elle a été corrigée, puis la tête finale de PR a passé les 9 tests.
- V212 simule la progression cinématique d'un tour pour exactement 18 voitures, avec ordre de grille conservé, 17 écarts adjacents explicitement fournis, vitesses échantillonnées par voiture, pas de temps et durée maximale explicites. Le poursuivant ne peut pas dépasser son prédécesseur. Les temps de franchissement sont interpolés dans le pas de temps.
- Chaque voiture parcourt une longueur de circuit complète depuis son emplacement de grille. Aucun espacement, vitesse, longueur de circuit, consommation, réglage ou paramètre sportif n'est inventé : ces valeurs sont des entrées obligatoires.
- **Limite majeure conservée honnêtement :** V212 est un noyau cinématique isolé. Il n'est pas encore raccordé à l'état interne ni à la boucle historique V86/V91/V103, et ne transmet donc pas encore le carburant, les pneus ou l'état moteur au départ V210. La tâche 54 n'est pas clôturée.
- V210, V211, V95 et les moteurs historiques restent inchangés. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.
- Avancement global maintenu à **76 %**, delta **+0 point** : livraison technique utile, mais pas encore intégration complète du tour de formation dans la course réelle.
- Prochaine étape : construire l'adaptateur entre le modèle de véhicule du moteur de course et V212, en identifiant les vrais champs d'état à préserver et sans substituer de paramètres arbitraires. Vérifier ensuite une course complète avant de clore la tâche 54.


## Correctif V213 — validation géométrique de la grille — 26 décembre 2026 — 13h02 Europe/Paris

- Branche candidate : `feature/v213-v212-grid-geometry-guard`, créée depuis `main` au commit `4e8def3b786edc6d9e11ed407b6da2e2ab53af98`.
- V212 rejetait les espacements non positifs, mais n'empêchait pas que leur somme atteigne ou dépasse la longueur du circuit. Dans ce cas, une cible de franchissement pouvait être égale ou antérieure à la position initiale d'une voiture, provoquant un tour impossible à terminer.
- Correctif additif : validation `sum(grid_gaps_m) < track_length_m` avant la simulation. Aucun espacement, longueur de circuit, vitesse ou paramètre sportif n'est créé ou modifié.
- Deux tests de régression couvrent les cas égal et supérieur à la longueur de circuit. Le test existant du cas nominal et les huit autres tests V212 sont conservés.
- V210, V211, V91, V95, le calendrier, les coefficients et les règles validées restent inchangés.
- CI à confirmer sur la PR avant toute qualification de succès. Pas de hausse de progression annoncée : tâche 54 partielle, cumul 76 %, delta +0 point.
- Prochaine étape après validation : reprendre l'adaptateur physique en respectant les limites de données du moteur V91 ; ne pas assimiler les chronos moyens à une télémétrie instantanée.


### Correctif de fixture V213 après premier run CI — 26 décembre 2026 — 13h04 Europe/Paris

- Premier run PR #77 : GitHub Actions [run 51944962462](https://github.com/arnorafter/jeu-f1/actions/runs/51944962462), échec de la suite V212 : **9 tests réussis, 1 échec**.
- Analyse du log : le premier cas du nouveau test utilisait des espacements totalisant 220 m sur un circuit de 1 000 m ; la fixture n'était donc pas invalide et l'attente de rejet était incorrecte. Le second cas (170 m sur 170 m) était correctement construit.
- Correction limitée au test : le premier cas utilise maintenant une longueur de 219 m pour tester strictement le dépassement ; le second conserve l'égalité. Le code de production n'a pas été modifié après ce run.
- Nouveau run CI à attendre. La PR reste ouverte ; aucune fusion ni validation n'est annoncée à ce stade. Progression 76 %, delta +0 point.


### Livraison V213 fusionnée — 26 décembre 2026 — 13h05 Europe/Paris

- PR [#77](https://github.com/arnorafter/jeu-f1/pull/77) fusionnée par squash sur `main` : commit [99bcd5b43faaed5de3fc2700597fcf5b833cb329](https://github.com/arnorafter/jeu-f1/commit/99bcd5b43faaed5de3fc2700597fcf5b833cb329).
- Correctif présent sur `main` : V212 rejette désormais les grilles dont la somme des 17 espacements est égale ou supérieure à la longueur du circuit.
- CI PR [run 51945022175](https://github.com/arnorafter/jeu-f1/actions/runs/51945022175) : conclusion `success`, **10/10 tests V212 réussis** en 0,009 s. Le premier run [51944962462](https://github.com/arnorafter/jeu-f1/actions/runs/51944962462) avait échoué à cause d'une fixture erronée ; la fixture a été corrigée et le nouveau run est vert.
- Contrôle post-fusion : PR #77 fermée et fusionnée ; code, tests, README et les deux suivis sont présents sur `main`. Aucun run `push` associé au commit de fusion n'était retourné au contrôle ; la preuve CI annoncée reste donc celle de la PR.
- Aucun paramètre sportif, vitesse, espacement, longueur de circuit, carburant, pneu, état moteur, coefficient ou règle validée n'a été changé. V210, V211, V91 et V95 restent intacts.
- Tâche 54 toujours partielle ; progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc commencé ; tâche 56 reste après clôture de la tâche 54.
- Prochaine étape : concevoir l'adaptateur de formation à partir des états réels V91. Le moteur fournit des chronos de tour moyens et les états de carburant/pneus/moteur par fin de tour, mais pas de vitesses instantanées ni de restauration complète de l'état de pneu. Ne pas simuler le raccordement par des vitesses ou états inventés.


## Livraison V214 — pont tour de formation → départ — 26 décembre 2026 — 13h10 Europe/Paris

- PR [#78](https://github.com/arnorafter/jeu-f1/pull/78) fusionnée sur `main` par squash : commit [29aa5df55e8c387e19e28e5f883750619fadbbd6](https://github.com/arnorafter/jeu-f1/commit/29aa5df55e8c387e19e28e5f883750619fadbbd6).
- Nouveau module `V214/f1_formation_start_bridge_v214.py` : prend un run V161 synchronisé fourni explicitement, contrôle les 18 IDs, l'ordre de grille, la longueur de circuit indépendante, la cadence et les vitesses positives ; transmet les échantillons de vitesse réels à V212 avec les 17 espacements fournis ; n'appelle V210 qu'après achèvement du tour.
- V210 conserve les feux, les catégories de réaction et la pénalité approuvée de 5 s pour faux départ. V212 conserve l'ordre des 18 voitures et ses contrôles de durée/géométrie.
- CI PR [run 51945604264](https://github.com/arnorafter/jeu-f1/actions/runs/51945604264) : **7 tests passés** en 0,11 s. Un premier run [51945480803](https://github.com/arnorafter/jeu-f1/actions/runs/51945480803) a échoué car le workflow n'incluait pas les chemins PYTHONPATH V207–V209 ; la CI a ensuite révélé un test de longueur qui comparait le run à sa propre longueur au lieu d'une longueur de référence indépendante. Les deux points ont été corrigés ; le run final est vert.
- Limite critique explicitement conservée dans README V214 : le profil V161 est un mouvement paramétré fourni séparément ; le pont ne couple pas causalement l'état carburant/pneus/moteur de V91. V91 expose une physique par tour, pas encore l'API temporelle nécessaire pour reprendre/restaurer cet état après le tour de formation. Il serait faux d'annoncer l'intégration complète à V91 ou la clôture de la tâche 54.
- Aucun paramètre sportif, coefficient, note, réglage, calendrier ou version historique n'a été remplacé. V210/V211/V212/V213 restent intacts ; V214 est additif.
- Tâche 54 : enrichie mais toujours partielle. Progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.
- Prochaine priorité technique : faire évoluer V91 avec un contrat explicite de snapshot/restauration temporelle de l'état pneu, carburant et moteur, puis exécuter une formation et la course sur une même continuité d'état. Ne pas reconstruire ces états à partir des chronos moyens ni d'un mouvement V161 indépendant.


## Livraison V215 — continuité d'état physique V91 entre segments — 26 décembre 2026 — 13h24 Europe/Paris

- PR [#79](https://github.com/arnorafter/jeu-f1/pull/79) fusionnée par squash sur main : commit [a664b26ede93b4b995c548f5d463303a3841b802](https://github.com/arnorafter/jeu-f1/commit/a664b26ede93b4b995c548f5d463303a3841b802).
- Nouveau contrat RacePhysicsSnapshotV215 : copie profonde des objets réels TyreState V40 et EngineState V41, plus carburant, horloge cumulée, dernier tour, arrêts, mode, temps de franchissement et composés déjà utilisés. Le snapshot est associé à un identifiant voiture et ne peut pas être restauré sur une autre voiture.
- V91 accepte désormais un snapshot initial par voiture et restitue 18 snapshots finaux. Les champs start_lap et end_lap permettent de découper une course en segments tout en conservant race_laps et l'index global du tour pour les décisions IA. Ces champs ont été ajoutés en fin de configuration pour préserver l'ordre des paramètres positionnels existants.
- Test de référence V215 : une course V91 complète de 4 tours est comparée à la même course coupée après le premier tour, avec capture puis restauration des 18 états. Les ledgers physiques, décisions, arrêts, classement final et états finaux sont identiques. Les copies profondes des objets pneus/moteur et le rejet d'un snapshot attribué à une autre voiture sont aussi testés.
- CI PR V215 [run 51946834255](https://github.com/arnorafter/jeu-f1/actions/runs/51946834255) : **341 tests réussis, 1 ignoré** en 37,43 s. Régression V211 [run 51946834145](https://github.com/arnorafter/jeu-f1/actions/runs/51946834145) : **47 tests réussis**. Contrôles post-fusion main : V86 run 51947010667 et V211 run 51947010537, tous deux success.
- Première régression détectée : les workflows V211 puis V125/V126/V127 n'avaient pas encore V215 dans leur PYTHONPATH. Les erreurs d'import ont été identifiées dans les logs, sans être masquées, puis corrigées dans le PR #80 ci-dessous.
- Limite conservée : V215 assure la continuité carburant/pneus/moteur à chaque frontière de tour dans V91. Il ne convertit pas les temps moyens en vitesse instantanée et ne raccorde pas encore causalement les vitesses V161/V212/V214 à la physique V91. Ne pas déclarer la tâche 54 terminée.
- Aucun règlement, seuil de départ, pénalité, coefficient, pondération, note, réglage, calibration ou calendrier gelé n'a été modifié. Tâche 54 toujours partielle ; progression globale maintenue à **76 %**, delta **+0 point**. Aucun autre bloc démarré ; tâche 56 reste après clôture de la tâche 54.


## Correctif CI V215 — dépendances des workflows V125 à V127 — 26 décembre 2026 — 13h24 Europe/Paris

- PR [#80](https://github.com/arnorafter/jeu-f1/pull/80) fusionnée par squash sur main : commit [9d9643c9a71cc6ccdda742c789e5c203888d592d](https://github.com/arnorafter/jeu-f1/commit/9d9643c9a71cc6ccdda742c789e5c203888d592d).
- Ajout de V215 aux chemins d'import et aux filtres de déclenchement des workflows V125, V126 et V127. Ces trois workflows exécutent désormais aussi leurs tests sur la tête d'une pull request, au lieu de ne vérifier que main.
- CI PR #80 : V125 **10 tests réussis** (4 V124 + 6 V125), V126 **13 tests réussis**, V127 **35 tests réussis**. Contrôles post-fusion main 51947249272 (V125), 51947249255 (V126) et 51947249316 (V127) : tous success.
- La chaîne de dépendances V91 → V215 est donc couverte par les workflows V86/V91, V211, V125, V126 et V127. Les échecs initiaux liés au chemin d'import sont corrigés et les exécutions finales sont vertes.
- Aucun code métier ni paramètre sportif modifié dans ce correctif. Avancement global maintenu à **76 %**, delta **+0 point** ; tâche 54 partielle.

### Prochaine action — V216

Composer explicitement la séquence V214 de formation/départ avec les snapshots V215 : capturer l'état V91 au terme du tour de formation, ne libérer la procédure V210 qu'après validation V214, puis reprendre V91 au tour global suivant. Garder distinctes les données cinématiques V161/V212 et la physique par tour V91 tant qu'une synchronisation temporelle réelle n'existe pas. Tester une course complète de 18 voitures avant toute clôture de la tâche 54.



## Livraison V216 — vérification sur main — 26 décembre 2026

- PR #81 fusionnée par squash ; commit main : `8ec307b953c7cb85a125a695acce3150569c4090`.
- V216 orchestre le tour de formation physique V91, la validation de mouvement V214/V212, le départ V210, la reprise des snapshots V215 et la course complète V91, puis le classement V211/V95.
- CI après fusion : V86 run 51948804180 **347 passed, 1 skipped** ; V211 run 51948804209 **47 passed** ; V127 run 51948804167 **35 passed** ; V125 run 51948804264 success ; V126 run 51948804232 success.
- Le test V216 vérifie la grille de 18 voitures, la continuité d'état physique, le départ et le classement, le rejet des durées incohérentes et le rejet d'une longueur de circuit divergente.
- Limite : V91 et V161/V212 ne sont pas synchronisés causalement à chaque pas de temps durant le tour ; V216 contrôle les durées à la frontière et transfère le snapshot physique réel. Tâche 54 non clôturée.
- Aucun changement des règles gelées. Avancement global maintenu à 76 %, delta +0 point ; ne pas démarrer la tâche 56.



## État courant de la tâche 54 après V216/V217 — 26 décembre 2026

- **Code intégré sur main :** V187 grille officielle 18 voitures ; V207 enregistrement des événements et cinq feux ; V208 validation stricte des timestamps ; V209 ordre des premiers mouvements ; V210 règles validées de formation et départ ; V211 pénalité de faux départ raccordée à V95 ; V212 noyau cinématique de formation ; V214 pont formation/départ ; V215 snapshots physiques ; V216 orchestration formation/course ; V217 registre de faits d'incidents.
- **Preuve V216 :** 18 voitures passent par un tour physique V91 et un tour cinématique V212 ; leurs temps sont comparés à 1e-6 s. Les snapshots réels V91 (pneus, carburant, moteur) sont restaurés avant la course complète. Le chrono officiel repart à zéro après la formation. V210/V211/V95 traitent le départ et le classement.
- **Preuve V217 :** observations externes contrôlées et triées, avec ID, code, timestamp, voitures affectées et provenance. Aucun incident n'est inventé.
- **CI post-fusion V217 :** commit `39b143c018414ada730fd172ed88d46b70ff7dc0`, run V86 [51949499367](https://github.com/arnorafter/jeu-f1/actions/runs/51949499367), **360 tests passés, 1 ignoré**.
- **Limites non closes :** V91 et V161/V212 ne partagent pas encore une intégration causale à chaque pas de temps à l'intérieur du tour ; les incidents ne disposent pas d'une taxonomie, de probabilités ni de conséquences approuvées. Le registre V217 ne constitue pas un générateur ou une politique de sanctions. Le mauvais envol ne doit pas recevoir de perte de distance chiffrée sans modèle validé.
- **Statut :** tâche 54 partielle ; tâche 56 reste gelée jusqu'à clôture de la tâche 54. Progression globale 76 %, delta +0 pt.



## Livraison V218 — rattachement du registre à la course — 26 décembre 2026

- PR #83 fusionnée sur main : `5dd97b7c1d507883e14721dc828089eebe027392`.
- V218 exécute V216 puis associe les observations V217 au résultat de la procédure de départ réelle de cette simulation.
- Les tests PR #83 confirment **363 tests passés, 1 ignoré** (run 51949798107). Le contrôle post-fusion main run 51950005502 était encore en cours au moment de ce relevé.
- Le test d'intégration compare la classification et les pénalités de V218 à V216 seul : les observations d'incident ne changent aucun résultat sportif.
- Tâche 54 partielle ; aucune probabilité ni conséquence d'incident validée. Progression 76 %, delta +0 pt ; tâche 56 non reprise.



## Vérification post-fusion V218 — 26 décembre 2026

- Le run post-fusion main [51950005502](https://github.com/arnorafter/jeu-f1/actions/runs/51950005502), sur le commit de fusion V218 `5dd97b7c1d507883e14721dc828089eebe027392`, est terminé avec succès.
- Résultat : **363 tests réussis, 1 ignoré** en 35,12 s.
- La régression V86 exécute désormais les tests V216, V217 et V218 dans le même ensemble. Les tests de V218 confirment que le registre d'incidents est attaché au résultat de course sans altérer la classification ni les pénalités.
- Tâche 54 reste partielle ; progression globale 76 %, delta +0 pt.


## Livraison V219 — vérification post-fusion

- PR #84 fusionnée sur main ; commit `d4e08ea297ba75c56f727668966b923974b7d33d`.
- V219 prévalide les observations avant toute simulation V216/V218. Les entrées invalides sont rejetées sans lancer la course ; les entrées valides sont normalisées puis déléguées au pipeline existant.
- Régression V86 étendue à V219. CI post-fusion main run [51951937233](https://github.com/arnorafter/jeu-f1/actions/runs/51951937233) : success ; toutes les étapes sont vertes.
- Aucun paramètre ni résultat sportif modifié. Tâche 54 partielle ; tâche 56 non démarrée ; progression globale 76 %, delta +0 pt.


## V466 — pont latéral explicite vers le résolveur existant (1 janvier 2027)

- Livraison additive V466 : V261 transmet automatiquement à V464/V155 les snapshots uniquement si les 18 voitures fournissent chacune un offset latéral explicite, signé et fini.
- En l'absence d'offset, le transfert est refusé proprement ; aucune classification intérieur/extérieur ou réussite de dépassement n'est inventée.
- Le calculateur V155/V462 reste inchangé. Aucun coefficient ou règle sportive recalculé.
- Limite à traiter : le flux natif V373 ne fournit toujours pas `lateral_offset_m`. La passerelle est raccordée, mais la géométrie latérale live n'est pas encore active sur les snapshots natifs.
- V466 run 53212917441 : échec initial de collecte dû au PYTHONPATH incomplet ; workflow corrigé, run 53212957540 en attente de résultat. Régressions V86/V373/V460 en cours sur le commit V261.
- **Statut tâche 56 : toujours ouverte. Avancement global : 87 %, delta +0** jusqu'à validation CI et production native de la télémétrie latérale. Aucun merge/déploiement.


### Complément de validation V466 — CI ciblée verte

- V466 run 53212957540 : **success**, 9 tests passés (4 tests V466 + 5 régressions V464), 0,15 s.
- Le run 53212917441 est conservé comme échec initial de collecte dû au PYTHONPATH ; le workflow corrigé est vert.
- V460 run 53212992544 : success. V373 run 53212992399 et V86 run 53212992410 : en cours au moment du relevé.
- Cette preuve valide le raccordement conditionnel et le refus propre des snapshots sans données latérales. Elle ne prouve pas encore que V373 produit les offsets latéraux : tâche 56 toujours ouverte, géométrie latérale live non clôturée.
- Avancement global maintenu à 87 %, delta +0. Aucun merge ni déploiement.
