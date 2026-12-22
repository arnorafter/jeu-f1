import csv
import gzip
from pathlib import Path

from audit_openf1_raw_quality_v181 import stream_quality


def write_stream(path: Path, timestamps: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["date", "speed"])
        writer.writeheader()
        for timestamp in timestamps:
            writer.writerow({"date": timestamp, "speed": 100})


def test_large_gap_is_excluded_without_discarding_covered_intervals(tmp_path: Path) -> None:
    path = tmp_path / "stream.csv.gz"
    write_stream(path, [
        "2024-01-01T00:00:00+00:00",
        "2024-01-01T00:00:00.250000+00:00",
        "2024-01-01T00:00:00.500000+00:00",
        "2024-01-01T00:00:02.000000+00:00",
        "2024-01-01T00:00:02.250000+00:00",
    ])
    result = stream_quality(path)
    assert result["gaps_over_limit"] == 1
    assert result["coverage_pct"] == 33.333
    assert result["valid"] is False


def test_fully_covered_stream_passes(tmp_path: Path) -> None:
    path = tmp_path / "stream.csv.gz"
    stamps = [f"2024-01-01T00:00:{i // 4:02d}.{(i % 4) * 250000:06d}+00:00" for i in range(240)]
    write_stream(path, stamps)
    result = stream_quality(path)
    assert result["samples"] == 240
    assert result["coverage_pct"] == 100.0
    assert result["valid"] is True
