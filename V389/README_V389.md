# V389 — rejet des flux à un seul échantillon

V389 ferme un cas limite de l'audit orienté V387 : son helper historique
retournait un cap arbitraire (1, 0) quand un flux ne contenait qu'un seul
échantillon. Aucune direction ne peut être déduite d'une seule position.

Le nouvel entry point V389 exige au moins deux positions pour l'attaquant et
le défenseur avant d'appeler l'audit V387. Les versions V387/V388 ne sont pas
modifiées et leurs résultats historiques sont conservés.

Ce correctif ne prétend pas résoudre la courbure réelle, le lacet, la largeur
de piste ou le contrôle de trajectoire. Il ne modifie aucun paramètre sportif.
