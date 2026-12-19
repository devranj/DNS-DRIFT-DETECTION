
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


# Project paths
INPUT_FILE = Path("data/processed/validated/valid_dns_queries.csv")
OUTPUT_DIR = Path("data/processed/features")
OUTPUT_FILE = OUTPUT_DIR / "dns_client_features.csv"

# Aggregation interval
WINDOW_SIZE = "10s"

# DNS query types to track individually
QUERY_TYPES = ["A", "AAAA", "PTR", "SRV", "NS", "SOA", "MX"]


def calculate_domain_entropy(domain):
    """
    Calculate Shannon entropy of characters in a DNS query name.

    Higher entropy can indicate random-looking domain names.
    It is a behavioural signal, not proof of malicious activity.
    """
    if not isinstance(domain, str) or not domain:
        return 0.0

    probabilities = [
        count / len(domain)
        for count in pd.Series(list(domain)).value_counts()
    ]

    return -sum(p * math.log2(p) for p in probabilities)


def calculate_domain_depth(domain):
    """
    Count the number of labels in a DNS query name.

    Example:
    api.example.com -> 3
    """
    if not isinstance(domain, str) or not domain:
        return 0

    return len([label for label in domain.rstrip(".").split(".") if label])


def engineer_features():
    print("Starting DNS feature engineering...")

    # Check input
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Input dataset not found: {INPUT_FILE}")

    # Load validated DNS events
    df = pd.read_csv(INPUT_FILE)

    print(f"Loaded DNS events: {len(df)}")

    # Normalize timestamps to UTC
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="raise"
    )

    # Normalize DNS query names
    df["query_name"] = (
        df["query_name"]
        .astype(str)
        .str.lower()
        .str.rstrip(".")
    )

    # Remove rows without essential feature fields
    df = df.dropna(subset=["client_ip", "timestamp", "query_name", "query_type"])

    # Create fixed UTC time windows
    df["time_window"] = df["timestamp"].dt.floor(WINDOW_SIZE)

    # Calculate domain-level attributes for each event
    df["domain_length"] = df["query_name"].str.len()
    df["domain_depth"] = df["query_name"].apply(calculate_domain_depth)
    df["domain_entropy"] = df["query_name"].apply(calculate_domain_entropy)

    # Group events by client and time window
    grouped = df.groupby(["client_ip", "time_window"], sort=True)

    # Base behavioural features
    features = grouped.agg(
        query_count=("query_name", "size"),
        unique_domains=("query_name", "nunique"),
        unique_query_types=("query_type", "nunique"),
        average_domain_length=("domain_length", "mean"),
        max_domain_length=("domain_length", "max"),
        average_subdomain_depth=("domain_depth", "mean"),
        domain_entropy=("domain_entropy", "mean"),
    )

    # Query-type counts
    query_type_counts = pd.crosstab(
        [df["client_ip"], df["time_window"]],
        df["query_type"]
    )

    # Ensure every expected query type has a column
    query_type_counts = query_type_counts.reindex(
        columns=QUERY_TYPES,
        fill_value=0
    )

    query_type_counts.columns = [
        f"{query_type.lower()}_query_count"
        for query_type in query_type_counts.columns
    ]

    # Combine behavioural and query-type features
    features = features.join(query_type_counts)

    # Add dataset identifiers
    features = features.reset_index()

    # Round floating-point features for readability
    float_columns = features.select_dtypes(
        include=["float"]
    ).columns

    features[float_columns] = features[float_columns].round(4)

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Save feature dataset
    features.to_csv(OUTPUT_FILE, index=False)

    # Generate feature-engineering report
    report = {
        "input_records": int(len(df)),
        "feature_rows": int(len(features)),
        "unique_clients": int(df["client_ip"].nunique()),
        "window_size": WINDOW_SIZE,
        "feature_columns": list(features.columns),
        "feature_count": int(len(features.columns) - 2),
        "output_file": str(OUTPUT_FILE),
    }

    report_file = OUTPUT_DIR / "feature_engineering_report.json"

    with open(report_file, "w") as file:
        json.dump(report, file, indent=4)

    print("\nFeature engineering completed.")
    print(f"Input records: {len(df)}")
    print(f"Generated feature rows: {len(features)}")
    print(f"Number of model features: {len(features.columns) - 2}")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Report: {report_file}")

    print("\nFeature preview:")
    print(features.head(10).to_string(index=False))


if __name__ == "__main__":
    engineer_features()
