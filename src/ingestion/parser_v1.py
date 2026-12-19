
import csv
import json
import re
from collections import Counter
from datetime import datetime
from ipaddress import ip_address
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data/raw/infoblox_dns.log"
OUTPUT_FILE = PROJECT_ROOT / "data/processed/valid_events.csv"
QUARANTINE_FILE = PROJECT_ROOT / "data/processed/parser_errors.json"
REPORT_FILE = PROJECT_ROOT / "data/processed/parser_report.json"


# Match BIND-style DNS query records in Infoblox logs.
DNS_QUERY_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"\S+\s+"
    r"\S+\s+"
    r"(?P<server_ip>\S+)\s+"
    r"named(?:\[\d+\])?:\s+"
    r"client\s+"
    r"(?P<client_ip>\d{1,3}(?:\.\d{1,3}){3})#"
    r"(?P<client_port>\d+)\s+"
    r"\((?P<display_name>[^)]*)\):\s+"
    r"query:\s+"
    r"(?P<query_name>\S+)\s+"
    r"IN\s+"
    r"(?P<query_type>[A-Z0-9]+)\s+"
    r"(?P<query_flags>\S+)\s+"
    r"\((?P<destination_ip>[^)]+)\)"
)


def parse_dns_record(line: str, line_number: int):
    """
    Parse one Infoblox NIOS BIND-style DNS query log record.
    """

    match = DNS_QUERY_PATTERN.match(line.strip())

    if not match:
        return None, "Unsupported or unrecognized log format"

    record = match.groupdict()

    try:
        # Validate timestamp.
        timestamp = datetime.fromisoformat(record["timestamp"])

        # Validate IP addresses.
        client_ip = str(ip_address(record["client_ip"]))
        dns_server_ip = str(ip_address(record["server_ip"]))

        destination_ip = str(
            ip_address(record["destination_ip"])
        )

        client_port = int(record["client_port"])

        if not 0 <= client_port <= 65535:
            raise ValueError("Invalid client port")

        # Ensure the extracted query name agrees with the
        # name shown in parentheses.
        if record["display_name"] != record["query_name"]:
            raise ValueError("Query name mismatch")

        return {
            "event_id": f"dns-{line_number}",
            "timestamp": timestamp.isoformat(),
            "client_ip": client_ip,
            "client_port": client_port,
            "query_name": record["query_name"].lower(),
            "query_type": record["query_type"],
            "query_flags": record["query_flags"],
            "dns_server_ip": dns_server_ip,
            "destination_ip": destination_ip,
            "log_source": "named",
            "source_line": line_number
        }, None

    except (ValueError, TypeError) as exc:
        return None, str(exc)


def run_parser():

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    valid_events = []
    quarantined_records = []

    total_lines = 0

    with INPUT_FILE.open("r", encoding="utf-8", errors="replace") as file:

        for line_number, line in enumerate(file, start=1):

            total_lines += 1

            if not line.strip():
                continue

            event, error = parse_dns_record(line, line_number)

            if event:
                valid_events.append(event)
            else:
                quarantined_records.append({
                    "line_number": line_number,
                    "raw_record": line.strip(),
                    "error": error
                })

    # Save valid events.
    if valid_events:

        with OUTPUT_FILE.open(
            "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=valid_events[0].keys()
            )

            writer.writeheader()
            writer.writerows(valid_events)

    # Save unsupported or invalid records.
    with QUARANTINE_FILE.open("w", encoding="utf-8") as file:
        json.dump(quarantined_records, file, indent=4)

    # Generate parsing statistics.
    query_types = Counter(
        event["query_type"] for event in valid_events
    )

    client_ips = {
        event["client_ip"] for event in valid_events
    }

    report = {
        "input_file": str(INPUT_FILE),
        "total_lines": total_lines,
        "valid_events": len(valid_events),
        "quarantined_records": len(quarantined_records),
        "unique_clients": len(client_ips),
        "query_type_distribution": dict(query_types),
        "output_file": str(OUTPUT_FILE),
        "quarantine_file": str(QUARANTINE_FILE)
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== DNS PARSER REPORT ==========")
    print(json.dumps(report, indent=4))
    print("=======================================")


if __name__ == "__main__":
    run_parser()
