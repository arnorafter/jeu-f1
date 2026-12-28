# V291 — mesure du transit pit lane OpenF1

V91 additionne `RaceConfigV91.pit_lane_loss_s` et le temps de changement de pneus calculé par le moteur. V291 utilise donc :

`composante pit lane = lane_duration - stop_duration`

La session Race est fournie explicitement ou résolue par V292 lorsque `openf1_auto_resolve: true`. La médiane ne retient que les observations valides avec les deux durées. Si `stop_duration` manque, la manche reste bloquante.

La composante obtenue est un transit hors immobilisation, pas la perte nette par rapport à un tour sur piste. Les valeurs explicitement fournies gardent la priorité. Les années antérieures à 2023, dont Hockenheim 2019 et Nürburgring 2020, restent exclues.

Tests : `python -m pytest -q V291/test_openf1_pit_lane_source_v291.py`.
