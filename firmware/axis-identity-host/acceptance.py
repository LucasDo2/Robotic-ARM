"""Offline identity comparison only. An empty issue list means synthetic agreement."""
import csv
from pathlib import Path

SITES = ("base", "shoulder", "elbow", "forearm", "wrist-input-5", "wrist-input-6")
LOCATIONS = ("motor_site", "home_site", "min_site", "max_site", "node_site")


def design():
    with Path(__file__).with_name("matrix.csv").open(newline="", encoding="ascii") as stream:
        rows = list(csv.DictReader(stream))
    if [r["label"] for r in rows] != [f"J{i}" for i in range(1, 7)]:
        raise ValueError("Expected six ordered design channels")
    result = {}
    for i, (site, row) in enumerate(zip(SITES, rows), 1):
        if row.pop("proposed_site") != site or row.pop("physical_status") != "UNVERIFIED" or row["compiled_id"] != str(i):
            raise ValueError("Unexpected design status or ID")
        row["compiled_id"] = i
        row.update(dict.fromkeys(LOCATIONS, site))
        result[site] = row
    return result


def compare(observations):
    """Each record needs a separately observed site. Never join by label or ID."""
    expected = design()
    issues, seen, ids = [], set(), set()
    for index, record in enumerate(observations, 1):
        if not isinstance(record, dict):
            issues.append(f"row {index} invalid")
            continue
        site = record.get("observed_site")
        if type(site) is not str or site not in expected:
            issues.append(f"row {index} missing or unknown observed_site")
            continue
        if site in seen:
            issues.append(f"{site} duplicate site")
        seen.add(site)
        node = record.get("compiled_id")
        if type(node) is int:
            if node in ids:
                issues.append(f"{site} duplicate compiled_id {node}")
            ids.add(node)
        for key, value in expected[site].items():
            actual = record.get(key)
            if type(actual) is not type(value) or actual != value:
                issues.append(f"{site} {key} expected {value!r}, observed {actual!r}")
    return issues + [f"{site} missing record" for site in expected if site not in seen]

