from pathlib import Path


def test_replay_handles_confirmed_overtakes_incidents_and_defended_duels():
    page = (Path(__file__).resolve().parents[1] / "V261" / "race.html").read_text(encoding="utf-8")
    for marker in (
        'id="duelReplay"', "showConfirmedOvertake(p.next_flash,rows)",
        "showIncidentReplay(p.next_flash,rows)", "showDefendedDuel(p.next_flash,rows)",
        'p.next_flash.kind==="OVERTAKE_CONFIRMED"',
        'p.next_flash.kind==="INCIDENT"',
        'p.next_flash.kind==="DUEL_DEFENDED"',
        "phase-incident", "phase-defended",
    ):
        assert marker in page


def test_replay_uses_live_driver_and_team_data():
    page = (Path(__file__).resolve().parents[1] / "V261" / "race.html").read_text(encoding="utf-8")
    assert "attacker.team" in page
    assert "defender.team" in page
    assert "facts.driver_names" in page
    assert "facts.attacker_id" in page
    assert "facts.defender_id" in page
