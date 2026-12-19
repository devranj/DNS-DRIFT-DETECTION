
import csv
import json
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from src.validation.schemas import (
    DNSQueryEvent,
    SecurityEvent,
    ResolverEvent
)


# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_DIR = PROJECT_ROOT / "data/processed"
OUTPUT_DIR = INPUT_DIR / "validated"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------
# DATASET CONFIGURATION
# ---------------------------------------------------------

DATASETS = {
    "dns_queries": {
        "input": INPUT_DIR / "dns_queries.csv",
        "output": OUTPUT_DIR / "valid_dns_queries.csv",
        "schema": DNSQueryEvent
    },
    "security_events": {
        "input": INPUT_DIR / "security_events.csv",
        "output": OUTPUT_DIR / "valid_security_events.csv",
        "schema": SecurityEvent
    },
    "resolver_events": {
        "input": INPUT_DIR / "resolver_events.csv",
        "output": OUTPUT_DIR / "valid_resolver_events.csv",
        "schema": ResolverEvent
    }
}

ERROR_FILE = OUTPUT_DIR / "validation_errors.json"
REPORT_FILE = OUTPUT_DIR / "validation_report.json"


# ---------------------------------------------------------
# VALIDATE ONE DATASET
# ---------------------------------------------------------

def validate_dataset(dataset_name, config):

    input_file = config["input"]
    output_file = config["output"]
    schema = config["schema"]

    valid_records = []
    validation_errors = []

    total_records = 0

    if not input_file.exists():
        raise FileNotFoundError(
            f"Input dataset not found: {input_file}"
        )

    with input_file.open(
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row_number, row in enumerate(reader, start=2):

            total_records += 1

            try:

                # Convert empty CSV fields to None
                normalized_row = {
                    key: value if value != "" else None
                    for key, value in row.items()
                }

                validated_event = schema.model_validate(normalized_row)

                valid_records.append(
                    validated_event.model_dump(mode="json")
                )

            except ValidationError as exc:

                validation_errors.append({
                    "dataset": dataset_name,
                    "row_number": row_number,
                    "event_id": row.get("event_id"),
                    "source_line": row.get("source_line"),
                    "raw_record": row,
                    "errors": exc.errors(
                        include_url=False
                    )
                })

    # Write valid records, including a header if none passed.
    fields = list(schema.model_fields.keys())

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields
        )

        writer.writeheader()
        writer.writerows(valid_records)

    result = {
        "dataset": dataset_name,
        "input_file": str(input_file),
        "output_file": str(output_file),
        "total_records": total_records,
        "valid_records": len(valid_records),
        "invalid_records": len(validation_errors),
        "validation_success_rate": (
            round(
                len(valid_records) / total_records * 100,
                2
            )
            if total_records else 0
        )
    }

    return result, validation_errors


# ---------------------------------------------------------
# RUN COMPLETE VALIDATION PIPELINE
# ---------------------------------------------------------

def run_validation():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    dataset_results = {}
    all_errors = []

    total_records = 0
    total_valid = 0
    total_invalid = 0

    print("\n========== DNS DATA VALIDATION ==========")

    for dataset_name, config in DATASETS.items():

        result, errors = validate_dataset(
            dataset_name,
            config
        )

        dataset_results[dataset_name] = result
        all_errors.extend(errors)

        total_records += result["total_records"]
        total_valid += result["valid_records"]
        total_invalid += result["invalid_records"]

        print(f"\nDataset: {dataset_name}")
        print(f"Total records: {result['total_records']}")
        print(f"Valid records: {result['valid_records']}")
        print(f"Invalid records: {result['invalid_records']}")
        print(
            f"Success rate: "
            f"{result['validation_success_rate']}%"
        )

    # Save detailed validation errors.
    with ERROR_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_errors,
            file,
            indent=4
        )

    # Summarise validation error types.
    error_distribution = Counter()

    for record in all_errors:

        for error in record["errors"]:

            error_distribution[error["type"]] += 1

    # Generate consolidated report.
    report = {
        "total_records": total_records,
        "valid_records": total_valid,
        "invalid_records": total_invalid,
        "validation_success_rate": (
            round(total_valid / total_records * 100, 2)
            if total_records else 0
        ),
        "dataset_results": dataset_results,
        "error_type_distribution": dict(error_distribution),
        "outputs": {
            "directory": str(OUTPUT_DIR),
            "errors": str(ERROR_FILE)
        }
    }

    with REPORT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4
        )

    print("\n========== FINAL VALIDATION REPORT ==========")

    print(
        json.dumps(
            report,
            indent=4
        )
    )

    print("==============================================")

    return report


# ---------------------------------------------------------
# ENTRY POINT
# ---------------------------------------------------------

if __name__ == "__main__":

    run_validation()
