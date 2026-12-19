
import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
import sklearn

from sklearn.ensemble import IsolationForest


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

INPUT_FILE = Path("data/processed/features/dns_client_features.csv")

MODEL_DIR = Path("src/models")
MODEL_FILE = MODEL_DIR / "dns_isolation_forest.joblib"
REPORT_FILE = MODEL_DIR / "training_report.json"

PREDICTION_DIR = Path("data/processed/predictions")
PREDICTION_FILE = PREDICTION_DIR / "dns_anomaly_predictions.csv"

MLFLOW_DIR = Path("mlflow_data")
TRACKING_URI = f"sqlite:///{MLFLOW_DIR.resolve()}/mlflow.db"

EXPERIMENT_NAME = "DNS-Anomaly-Detection"


# --------------------------------------------------
# 2. MODEL PARAMETERS
# --------------------------------------------------

N_ESTIMATORS = 200
CONTAMINATION = 0.05
RANDOM_STATE = 42

FEATURE_COLUMNS = [
    "query_count",
    "unique_domains",
    "unique_query_types",
    "average_domain_length",
    "max_domain_length",
    "average_subdomain_depth",
    "domain_entropy",
    "a_query_count",
    "aaaa_query_count",
    "ptr_query_count",
    "srv_query_count",
    "ns_query_count",
    "soa_query_count",
    "mx_query_count",
]


# --------------------------------------------------
# 3. MODEL TRAINING
# --------------------------------------------------

def train_model():

    print("Starting DNS anomaly detection training...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    df = pd.read_csv(INPUT_FILE)

    print("Loaded observations:", len(df))

    missing_columns = [
        column for column in FEATURE_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing features: {missing_columns}")

    X = df[FEATURE_COLUMNS].copy()

    X = X.apply(pd.to_numeric, errors="raise")

    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("Invalid numerical values detected.")

    if len(X) < 2:
        raise ValueError("Insufficient observations.")

    print("Model features:", len(FEATURE_COLUMNS))

    # --------------------------------------------------
    # 4. CONFIGURE MLFLOW
    # --------------------------------------------------

    MLFLOW_DIR.mkdir(parents=True, exist_ok=True)

    mlflow.set_tracking_uri(TRACKING_URI)

    mlflow.set_experiment(EXPERIMENT_NAME)

    print("MLflow tracking URI:", mlflow.get_tracking_uri())
    print("MLflow experiment:", EXPERIMENT_NAME)

    # --------------------------------------------------
    # 5. START MLFLOW RUN
    # --------------------------------------------------

    with mlflow.start_run(run_name="dns-isolation-forest-training") as run:

        print("\nMLflow Run ID:", run.info.run_id)

        model = IsolationForest(
            n_estimators=N_ESTIMATORS,
            contamination=CONTAMINATION,
            random_state=RANDOM_STATE,
            n_jobs=-1,
        )

        print("\nTraining Isolation Forest...")

        model.fit(X)

        predictions = model.predict(X)

        anomaly_scores = -model.decision_function(X)

        # --------------------------------------------------
        # 6. GENERATE PREDICTIONS
        # --------------------------------------------------

        results = df.copy()

        results["anomaly_prediction"] = predictions
        results["anomaly_score"] = anomaly_scores

        results["anomaly_status"] = results[
            "anomaly_prediction"
        ].map({
            1: "NORMAL",
            -1: "ANOMALY",
        })

        results = results.sort_values(
            "anomaly_score",
            ascending=False
        )

        # --------------------------------------------------
        # 7. CALCULATE TRAINING METRICS
        # --------------------------------------------------

        anomaly_count = int((predictions == -1).sum())
        normal_count = int((predictions == 1).sum())

        anomaly_percentage = (
            anomaly_count / len(X)
        ) * 100

        # --------------------------------------------------
        # 8. LOG PARAMETERS TO MLFLOW
        # --------------------------------------------------

        mlflow.log_params({
            "algorithm": "IsolationForest",
            "n_estimators": N_ESTIMATORS,
            "contamination": CONTAMINATION,
            "random_state": RANDOM_STATE,
            "training_observations": len(X),
            "number_of_features": len(FEATURE_COLUMNS),
            "window_size": "10s",
            "scaling": "None",
        })

        # --------------------------------------------------
        # 9. LOG METRICS TO MLFLOW
        # --------------------------------------------------

        mlflow.log_metrics({
            "normal_observations": normal_count,
            "anomaly_observations": anomaly_count,
            "anomaly_percentage": anomaly_percentage,
            "mean_anomaly_score": float(np.mean(anomaly_scores)),
            "max_anomaly_score": float(np.max(anomaly_scores)),
            "min_anomaly_score": float(np.min(anomaly_scores)),
        })

        # --------------------------------------------------
        # 10. SAVE LOCAL MODEL
        # --------------------------------------------------

        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        PREDICTION_DIR.mkdir(parents=True, exist_ok=True)

        model_artifact = {
            "model": model,
            "feature_columns": FEATURE_COLUMNS,
            "algorithm": "IsolationForest",
            "sklearn_version": sklearn.__version__,
        }

        joblib.dump(model_artifact, MODEL_FILE)

        results.to_csv(PREDICTION_FILE, index=False)

        # --------------------------------------------------
        # 11. GENERATE TRAINING REPORT
        # --------------------------------------------------

        report = {
            "algorithm": "IsolationForest",
            "training_observations": len(X),
            "number_of_features": len(FEATURE_COLUMNS),
            "feature_columns": FEATURE_COLUMNS,
            "n_estimators": N_ESTIMATORS,
            "contamination": CONTAMINATION,
            "random_state": RANDOM_STATE,
            "normal_observations": normal_count,
            "anomaly_observations": anomaly_count,
            "anomaly_percentage": round(anomaly_percentage, 2),
            "sklearn_version": sklearn.__version__,
            "mlflow_run_id": run.info.run_id,
            "model_file": str(MODEL_FILE),
            "prediction_file": str(PREDICTION_FILE),
        }

        with open(REPORT_FILE, "w") as file:
            json.dump(report, file, indent=4)

        # --------------------------------------------------
        # 12. LOG MODEL AND ARTIFACTS TO MLFLOW
        # --------------------------------------------------

        mlflow.log_artifact(str(REPORT_FILE))

        mlflow.log_artifact(str(PREDICTION_FILE))

        mlflow.log_dict(
            {"feature_columns": FEATURE_COLUMNS},
            "feature_metadata.json"
        )

        mlflow.sklearn.log_model(
            sk_model=model,
            name="dns-isolation-forest",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
            input_example=X.head(5),
        )

        # --------------------------------------------------
        # 13. DISPLAY RESULTS
        # --------------------------------------------------

        print("\nMODEL TRAINING COMPLETED")

        print("Training observations:", len(X))
        print("Normal observations:", normal_count)
        print("Anomalies detected:", anomaly_count)
        print("Anomaly percentage:", round(anomaly_percentage, 2), "%")

        print("\nTop 10 anomalies:")

        print(
            results[
                [
                    "client_ip",
                    "time_window",
                    "query_count",
                    "unique_domains",
                    "anomaly_score",
                    "anomaly_status",
                ]
            ].head(10).to_string(index=False)
        )

        print("\nMLflow Run ID:", run.info.run_id)
        print("Local model:", MODEL_FILE)
        print("Predictions:", PREDICTION_FILE)
        print("Training report:", REPORT_FILE)


if __name__ == "__main__":
    train_model()

