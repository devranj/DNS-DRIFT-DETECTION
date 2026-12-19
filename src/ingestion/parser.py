
import csv
import json
import re
from collections import Counter
from datetime import datetime
from ipaddress import ip_address
from pathlib import Path


# ---------------------------------------------------------
# PROJECT CONFIGURATION
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data/raw/infoblox_dns.log"
PROCESSED_DIR = PROJECT_ROOT / "data/processed"

QUERY_FILE = PROCESSED_DIR / "dns_queries.csv"
SECURITY_FILE = PROCESSED_DIR / "security_events.csv"
RESOLVER_FILE = PROCESSED_DIR / "resolver_events.csv"
ERROR_FILE = PROCESSED_DIR / "parser_errors.json"
REPORT_FILE = PROCESSED_DIR / "parser_report.json"


# ---------------------------------------------------------
# REGULAR EXPRESSIONS
# ---------------------------------------------------------

DNS_QUERY_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"\S+\s+\S+\s+"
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

CLIENT_PATTERN = re.compile(
    r"client\s+"
    r"(?P<ip>\d{1,3}(?:\.\d{1,3}){3})#"
    r"(?P<port>\d+)"
)

IP_PATTERN = re.compile(
    r"\b\d{1,3}(?:\.\d{1,3}){3}\b"
)


# ---------------------------------------------------------
# OUTPUT SCHEMAS
# ---------------------------------------------------------

QUERY_FIELDS = [
    "event_id",
    "timestamp",
    "client_ip",
    "client_port",
    "query_name",
    "query_type",
    "query_flags",
    "dns_server_ip",
    "destination_ip",
    "log_source",
    "source_line"
]

EVENT_FIELDS = [
    "event_id",
    "timestamp",
    "event_type",
    "client_ip",
    "client_port",
    "upstream_ip",
    "raw_record",
    "source_line"
]


# ---------------------------------------------------------
# TIMESTAMP EXTRACTION
# ---------------------------------------------------------

def extract_timestamp(line):
    match = re.match(r"^(\S+)", line)

    if not match:
        return None

    try:
        return datetime.fromisoformat(
            match.group(1)
        ).isoformat()

    except ValueError:
        return None


# ---------------------------------------------------------
# DNS QUERY PARSER
# ---------------------------------------------------------

def parse_dns_record(line, line_number):

    match = DNS_QUERY_PATTERN.match(line.strip())

    if not match:
        return None, "Not a DNS query record"

    record = match.groupdict()

    try:

        timestamp = datetime.fromisoformat(
            record["timestamp"]
        )

        client_ip = str(
            ip_address(record["client_ip"])
        )

        dns_server_ip = str(
            ip_address(record["server_ip"])
        )

        destination_ip = str(
            ip_address(record["destination_ip"])
        )

        client_port = int(record["client_port"])

        if not 0 <= client_port <= 65535:
            raise ValueError("Invalid client port")

        if record["display_name"] != record["query_name"]:
            raise ValueError("Query name mismatch")

        event = {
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
        }

        return event, None

    except (ValueError, TypeError) as exc:

        return None, str(exc)


# ---------------------------------------------------------
# NON-QUERY EVENT CLASSIFICATION
# ---------------------------------------------------------

def classify_non_query(line, line_number):

    lower_line = line.lower()

    event_type = None

    # Security-related event
    if "rfc 1918 response from internet" in lower_line:

        event_type = "RFC1918_RESPONSE"

    # DNS response validation error
    elif "dns format error" in lower_line:

        event_type = "DNS_FORMAT_ERROR"

    # Resolver response errors
    elif "servfail" in lower_line:

        event_type = "SERVFAIL"

    elif "refused" in lower_line:

        event_type = "REFUSED"

    elif "formerr" in lower_line:

        event_type = "FORMERR"

    # Nameserver configuration issue
    elif (
        "skipping nameserver" in lower_line
        and "is a cname" in lower_line
    ):

        event_type = "CNAME_NAMESERVER"

    # Resolver infrastructure issue
    elif "lame server resolving" in lower_line:

        event_type = "LAME_SERVER"

    # Resolver operational diagnostics
    elif (
        "recursion view" in lower_line
        or "recursion quota" in lower_line
        or "recursion clients per query" in lower_line
        or "recursion client quota" in lower_line
        or "recursion cache view" in lower_line
    ):

        event_type = "RECURSION_DIAGNOSTIC"

    # No supported event pattern matched
    if not event_type:
        return None

    client_ip = None
    client_port = None
    upstream_ip = None

    # Extract client information only when explicitly present.
    client_match = CLIENT_PATTERN.search(line)

    if client_match:

        try:

            client_ip = str(
                ip_address(client_match.group("ip"))
            )

            client_port = int(
                client_match.group("port")
            )

            if not 0 <= client_port <= 65535:
                client_ip = None
                client_port = None

        except ValueError:

            client_ip = None
            client_port = None

    # Extract a candidate upstream IP.
    # This field is a parsed candidate, not proof of origin.
    ip_matches = IP_PATTERN.findall(line)

    for candidate in reversed(ip_matches):

        try:

            upstream_ip = str(
                ip_address(candidate)
            )

            break

        except ValueError:

            continue

    event = {
        "event_id": f"event-{line_number}",
        "timestamp": extract_timestamp(line),
        "event_type": event_type,
        "client_ip": client_ip,
        "client_port": client_port,
        "upstream_ip": upstream_ip,
        "raw_record": line.strip(),
        "source_line": line_number
    }

    return event


# ---------------------------------------------------------
# CSV WRITER
# ---------------------------------------------------------

def write_csv(file_path, records, fields):

    with file_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(records)


# ---------------------------------------------------------
# MAIN INGESTION PIPELINE
# ---------------------------------------------------------

def run_parser():

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    dns_queries = []
    security_events = []
    resolver_events = []
    parser_errors = []

    total_lines = 0
    blank_lines = 0

    # Read raw Infoblox DNS logs.
    with INPUT_FILE.open(
        "r",
        encoding="utf-8",
        errors="replace"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            total_lines += 1

            line = line.strip()

            if not line:

                blank_lines += 1
                continue

            # Stage 1: Attempt DNS query parsing.
            query, error = parse_dns_record(
                line,
                line_number
            )

            if query:

                dns_queries.append(query)
                continue

            # Stage 2: Attempt non-query event classification.
            event = classify_non_query(
                line,
                line_number
            )

            if event:

                if event["event_type"] == "RFC1918_RESPONSE":

                    security_events.append(event)

                else:

                    resolver_events.append(event)

                continue

            # Stage 3: Quarantine unsupported records.
            parser_errors.append({
                "line_number": line_number,
                "raw_record": line,
                "error": error or "Unsupported event type"
            })

    # -----------------------------------------------------
    # SAVE PROCESSED DATA
    # -----------------------------------------------------

    write_csv(
        QUERY_FILE,
        dns_queries,
        QUERY_FIELDS
    )

    write_csv(
        SECURITY_FILE,
        security_events,
        EVENT_FIELDS
    )

    write_csv(
        RESOLVER_FILE,
        resolver_events,
        EVENT_FIELDS
    )

    with ERROR_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            parser_errors,
            file,
            indent=4
        )

    # -----------------------------------------------------
    # GENERATE STATISTICS
    # -----------------------------------------------------

    query_distribution = Counter(
        event["query_type"]
        for event in dns_queries
    )

    security_distribution = Counter(
        event["event_type"]
        for event in security_events
    )

    resolver_distribution = Counter(
        event["event_type"]
        for event in resolver_events
    )

    all_clients = {
        event["client_ip"]
        for event in dns_queries
    }

    all_clients.update(
        event["client_ip"]
        for event in security_events + resolver_events
        if event["client_ip"]
    )

    total_classified = (
        len(dns_queries)
        + len(security_events)
        + len(resolver_events)
    )

    report = {

        "input_file": str(INPUT_FILE),

        "total_lines": total_lines,

        "blank_lines": blank_lines,

        "dns_queries": len(dns_queries),

        "security_events": len(security_events),

        "resolver_events": len(resolver_events),

        "unclassified_records": len(parser_errors),

        "total_classified_records": total_classified,

        "classification_check": (
            total_classified + len(parser_errors)
            == total_lines - blank_lines
        ),

        "unique_clients": len(all_clients),

        "query_type_distribution": dict(
            query_distribution
        ),

        "security_event_distribution": dict(
            security_distribution
        ),

        "resolver_event_distribution": dict(
            resolver_distribution
        ),

        "outputs": {

            "dns_queries": str(QUERY_FILE),

            "security_events": str(SECURITY_FILE),

            "resolver_events": str(RESOLVER_FILE),

            "errors": str(ERROR_FILE)

        }
    }

    # Save parser report.
    with REPORT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    # -----------------------------------------------------
    # DISPLAY FINAL REPORT
    # -----------------------------------------------------

    print("\n========== DNS PARSER REPORT ==========")

    print(
        json.dumps(
            report,
            indent=4
        )
    )

    print("=======================================")


# ---------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    run_parser()
