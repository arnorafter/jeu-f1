#!/usr/bin/env python3
"""Extract the 18 V176/V177 braking witness windows from the original XLSX.

Usage:
  python V186/extract_v177_braking_windows.py /path/to/OpenF1_4_GP_2024_telemetrie.xlsx output.json

The XLSX is streamed from its worksheet XML; full worksheets are never loaded
into memory. Values are returned as strings exactly as stored in the worksheet.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import zipfile
from pathlib import Path

SPECS = {
    "Bahrain": ("xl/worksheets/sheet3.xml", [
        (16, "2024-03-01T16:38:38.918000+00:00", 89.165),
        (1, "2024-03-01T16:59:09.939000+00:00", 89.179),
        (63, "2024-03-01T16:58:54.111000+00:00", 89.485),
        (55, "2024-03-01T16:59:32.678000+00:00", 89.507),
        (11, "2024-03-01T16:59:39.962000+00:00", 89.537),
        (14, "2024-03-01T16:55:21.490000+00:00", 89.542),
    ]),
    "Silverstone": ("xl/worksheets/sheet17.xml", [
        (63, "2024-07-06T15:08:48.984000+00:00", 85.819),
        (44, "2024-07-06T15:08:37.366000+00:00", 85.990),
        (4, "2024-07-06T15:00:21.699000+00:00", 86.030),
        (1, "2024-07-06T15:08:25.755000+00:00", 86.203),
        (81, "2024-07-06T15:00:09.356000+00:00", 86.237),
        (27, "2024-07-06T15:08:16.833000+00:00", 86.338),
    ]),
    "Spa": ("xl/worksheets/sheet24.xml", [
        (1, "2024-07-27T14:51:26.347000+00:00", 113.159),
        (16, "2024-07-27T14:58:36.369000+00:00", 113.754),
        (11, "2024-07-27T14:51:14.858000+00:00", 113.765),
        (44, "2024-07-27T14:54:40.054000+00:00", 113.835),
        (4, "2024-07-27T14:54:59.817000+00:00", 113.981),
        (81, "2024-07-27T14:50:22.266000+00:00", 114.027),
    ]),
}
CELL_RE = re.compile(rb'<c r="([A-Z])\d+"[^>]*>(.*?)</c>')
VALUE_RE = re.compile(rb'<(?:v|t)>(.*?)</(?:v|t)>')


def cell_values(row: bytes) -> dict[str, str]:
    result = {}
    for match in CELL_RE.finditer(row):
        value = VALUE_RE.search(match.group(2))
        if value:
            result[match.group(1).decode()] = value.group(1).decode()
    return result


def extract(archive: zipfile.ZipFile, circuit: str, xml_path: str, laps: list):
    # Read the header row to map semantic column names to physical columns.
    with archive.open(xml_path) as stream:
        header_row = stream.read(200_000).split(b"</row>", 1)[0] + b"</row>"
    header_cells = cell_values(header_row)
    headers = {value: col for col, value in header_cells.items()}
    required = {"date", "driver_number", "speed", "brake", "throttle"}
    missing = required - headers.keys()
    if missing:
        raise ValueError(f"{circuit}: missing columns {sorted(missing)}")

    targets = []
    for index, (driver, start, duration) in enumerate(laps):
        start_dt = dt.datetime.fromisoformat(start)
        targets.append((driver, start_dt, start_dt + dt.timedelta(seconds=duration), index))

    output = [[] for _ in laps]
    date_col = headers["date"]
    driver_col = headers["driver_number"]
    prefix = laps[0][1][:10].encode()
    with archive.open(xml_path) as stream:
        buffer = b""
        while True:
            chunk = stream.read(4 * 1024 * 1024)
            if not chunk:
                break
            buffer += chunk
            rows = buffer.split(b"</row>")
            buffer = rows.pop()
            for row in rows:
                if prefix not in row:
                    continue
                values = cell_values(row)
                date_text, driver_text = values.get(date_col), values.get(driver_col)
                if not date_text or not driver_text:
                    continue
                try:
                    timestamp = dt.datetime.fromisoformat(date_text)
                    driver = int(float(driver_text))
                except (ValueError, TypeError):
                    continue
                for target_driver, start_dt, end_dt, index in targets:
                    if driver == target_driver and start_dt <= timestamp <= end_dt:
                        output[index].append({
                            name: values.get(column)
                            for name, column in headers.items()
                            if name in {"date", "driver_number", "speed", "brake",
                                        "throttle", "rpm", "n_gear", "drs"}
                        })

    return {
        "worksheet": xml_path,
        "columns": headers,
        "laps": [
            {
                "driver_number": laps[i][0],
                "date_start": laps[i][1],
                "lap_duration_s": laps[i][2],
                "sample_count": len(output[i]),
                "samples": output[i],
            }
            for i in range(len(laps))
        ],
    }


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    source, destination = map(Path, sys.argv[1:])
    result = {"source_file": source.name, "circuits": {}}
    with zipfile.ZipFile(source) as archive:
        for circuit, (xml_path, laps) in SPECS.items():
            extracted = extract(archive, circuit, xml_path, laps)
            if any(lap["sample_count"] == 0 for lap in extracted["laps"]):
                raise RuntimeError(f"{circuit}: at least one witness window is empty")
            result["circuits"][circuit] = extracted
            counts = [lap["sample_count"] for lap in extracted["laps"]]
            print(f"{circuit}: {len(counts)}/6 windows, {sum(counts)} samples: {counts}")
    destination.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote {destination}")


if __name__ == "__main__":
    main()
