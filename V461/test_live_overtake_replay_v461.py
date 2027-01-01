from pathlib import Path


def test_live_race_page_has_cinematic_overtake_replay():
    page = (Path(__file__).resolve().parents[1] / "V261" / "race.html").read_text(encoding="utf-8")
    assert 'id="duelReplay"' in page
    assert 'id="duelAttacker"' in page
    assert 'id="duelDefender"' in page
    assert 'phase-approach' in page
    assert 'phase-attack' in page
    assert 'phase-pass' in page
    assert 'OVERTAKE_CONFIRMED' in page
    assert 'showConfirmedOvertake(p.next_flash,rows)' in page


def test_replay_uses_live_team_names_and_team_palette():
    page = (Path(__file__).resolve().parents[1] / "V261" / "race.html").read_text(encoding="utf-8")
    assert 'attacker.team' in page
    assert 'defender.team' in page
    assert 'palette' in page
