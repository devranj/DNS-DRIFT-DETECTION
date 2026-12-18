<img width="8191" height="2258" alt="DNS Behavioral Anomaly Detection Pipeline-2026-12-18-180257" src="https://github.com/user-attachments/assets/e1c463d6-b1f9-4d0e-a5f3-b20cf8a83528" />

#Implementation End To End 
# Master Runbook: DNS Intelligence & Anomaly Detection – End-to-End MLOps Project

**Document purpose:** Complete project rebuild guide, operational runbook and technical interview reference.

**Project:** DNS Intelligence & Anomaly Detection  
**Data source:** Infoblox NIOS DNS logs  
**Cloud environment:** AWS EC2 – Ubuntu 24.04.5 LTS  
**Programming language:** Python 3.12  
**Machine learning:** Scikit-learn Isolation Forest  
**Experiment tracking:** MLflow 3.18.2  
**Metadata backend:** SQLite  
**Model serialization:** Joblib / MLflow model artifact

**Current implementation status:** Data ingestion, event classification, validation, feature engineering, model training, MLflow experiment tracking and browser UI access are implemented and demonstrated.

---

# PART 1 – PROJECT OBJECTIVE

## 1.1 Business problem

DNS infrastructure generates a large number of events. Identifying unusual DNS behaviour manually becomes difficult when query volumes increase.

Examples of behaviour worth investigating include:

- Unusually high DNS query volumes.
- A sudden increase in unique domain queries.
- Unusual DNS query-type distributions.
- Abnormal domain-name characteristics.
- Unusual activity from individual DNS clients.
- Potential DNS tunnelling indicators.

The objective is to develop a machine learning pipeline that processes DNS logs, extracts behavioural features and identifies unusual observations.

The model does not independently confirm malicious activity. Anomaly predictions must be investigated in their operational and security context.

## 1.2 Project architecture

```text
             Infoblox NIOS DNS Logs
                       |
                       v
                Raw Data Ingestion
                       |
                       v
                 Python Parser
                       |
                       v
               Event Classification
                 /      |      \
                /       |       \
           DNS Query  Security  Resolver
             Events    Events   Events
                \       |       /
                 \      |      /
                       v
               Pydantic Validation
                       |
                       v
                Feature Engineering
                       |
                       v
              Client Behaviour Features
                       |
                       v
               Isolation Forest
                       |
                       v
                Anomaly Scoring
                       |
                       v
                MLflow Tracking
                       |
              Parameters / Metrics
                 /       |       \
                /        |        \
             Runs     Artifacts   Models
                       |
                       v
                  MLflow UI
```

Future architecture:

```text
              MLflow Model Registry
                       |
                       v
                 Model Versioning
                       |
                       v
                 FastAPI Inference
                       |
                       v
                  Docker Image
                       |
                       v
                 Deployment
                       |
                       v
              Monitoring and Alerts
```

The second diagram represents planned engineering work, not the current implementation.

---

# PART 2 – INFRASTRUCTURE AND ENVIRONMENT

## 2.1 AWS infrastructure

The project was initially developed on an EC2 T2.large instance.

T2.large specifications:

- 2 vCPUs.
- 8 GiB RAM.

The instance was later changed during troubleshooting. The current public IP observed during the last successful MLflow session was:

`65.0.18.173`

Public IP addresses can change after stopping and restarting an EC2 instance unless an Elastic IP is associated.

Always verify the current public IP in the AWS Console.

## 2.2 Security group

For SSH access:

| Setting | Value |
|---|---|
| Protocol | TCP |
| Port | 22 |
| Source | Your public IP /32 |

For temporary direct MLflow UI access:

| Setting | Value |
|---|---|
| Protocol | TCP |
| Port | 5000 |
| Source | Your public IP /32 |

Do not expose the MLflow UI to `0.0.0.0/0`.

Remove the temporary port 5000 rule when the demonstration is complete.

MLflow UI does not automatically provide production-grade user authentication.

## 2.3 Connect from Windows CMD

```cmd
ssh -i "C:\Users\ranje\Desktop\DevopsProject.pem" ubuntu@YOUR_EC2_PUBLIC_IP
```

Replace `YOUR_EC2_PUBLIC_IP` with the current EC2 address.

**Security:** A screenshot previously exposed the original private SSH key. That key should be treated as compromised and replaced. Do not use or distribute the exposed key.

## 2.4 Project directory

```bash
cd ~/projects/dns-intelligence-mlops
```

## 2.5 Activate the Python environment

```bash
source venv/bin/activate
```

Expected prompt:

```text
(venv) ubuntu@ip-172-31-42-141:~/projects/dns-intelligence-mlops$
```

## 2.6 Verify the environment

```bash
python --version
pip --version
mlflow --version
```

Installed versions observed during implementation:

| Component | Version |
|---|---|
| Ubuntu | 24.04.5 LTS |
| Python | 3.12 |
| Pandas | 3.1.2 |
| NumPy | 2.5.5 |
| Pydantic | 2.14.4 |
| MLflow | 3.18.2 |

## 2.7 Requirements

The project requirements include:

```text
pandas
numpy
scikit-learn
mlflow
pydantic
fastapi
uvicorn
joblib
pyarrow
matplotlib
pytest
ruff
```

The actual environment's dependency versions should be captured in a lockfile or pinned requirements file for a fully reproducible rebuild.

If creating a fresh environment:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Create the environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Verify:

```bash
pip check
```

---

# PART 3 – PROJECT DIRECTORY STRUCTURE

The implementation uses this structure:

```text
dns-intelligence-mlops/
│
├── data/
│   ├── raw/
│   │   └── infoblox_dns.log
│   │
│   └── processed/
│       ├── dns_queries.csv
│       ├── security_events.csv
│       ├── resolver_events.csv
│       ├── parser_errors.json
│       ├── parser_report.json
│       │
│       ├── validated/
│       │   ├── valid_dns_queries.csv
│       │   ├── valid_security_events.csv
│       │   ├── valid_resolver_events.csv
│       │   ├── validation_errors.json
│       │   └── validation_report.json
│       │
│       ├── features/
│       │   ├── dns_client_features.csv
│       │   └── feature_engineering_report.json
│       │
│       └── predictions/
│           └── dns_anomaly_predictions.csv
│
├── mlflow_data/
│   └── mlflow.db
│
├── mlruns/
│
├── src/
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── parser.py
│   │   └── parser_v1.py
│   │
│   ├── validation/
│   │   ├── __init__.py
│   │   ├── schemas.py
│   │   └── validator.py
│   │
│   ├── features/
│   │   ├── __init__.py
│   │   └── feature_engineering.py
│   │
│   ├── training/
│   │   ├── __init__.py
│   │   ├── train.py
│   │   └── train.py.backup
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── dns_isolation_forest.joblib
│   │   └── training_report.json
│   │
│   ├── inference/
│   │   └── __init__.py
│   │
│   └── api/
│       └── __init__.py
│
└── requirements.txt
```

Important:

- `data/raw/infoblox_dns.log` is the original source dataset.
- `data/processed/` contains generated datasets and reports.
- `src/` contains application and ML source code.
- `src/models/` contains locally serialized model artifacts and reports.
- `mlflow_data/mlflow.db` contains MLflow metadata.
- `mlruns/` contains the local MLflow artifact directory observed in the experiment metadata.

Do not confuse the MLflow metadata database with the artifact store. They have different responsibilities.

---

# PART 4 – STAGE 1: DATA INGESTION AND PARSING

## 4.1 Objective

Convert unstructured Infoblox DNS logs into structured datasets.

Raw input:

```text
data/raw/infoblox_dns.log
```

Example record:

```text
2022-07-28T09:54:16-07:00 kam-infoblox820.example.local kam-infoblox820.example.local 10.219.126.20 named[32486]: client 10.11.10.10#57362 (www.linkedin.com): query: www.linkedin.com IN A +E (10.219.126.20)
```

## 4.2 Source code

```text
src/ingestion/parser.py
```

The parser uses regular expressions to identify structured DNS query records and other event categories.

Important implementation components:

- Query regular expressions.
- RFC 1918 response pattern.
- DNS format error pattern.
- Timestamp extraction.
- DNS query parsing.
- Non-query classification.
- CSV output generation.
- Parser error reporting.
- Classification count verification.

The parser was refined to classify all 7,220 source records, including resolver diagnostics such as recursion quota and recursion cache messages.

The complete working implementation is retained in `src/ingestion/parser.py`. Preserve that file when rebuilding from the existing project. The historical `parser_v1.py` is retained as an earlier version.

## 4.3 Run the parser

From the project root:

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

python -m py_compile src/ingestion/parser.py
python -m src.ingestion.parser
```

## 4.4 Inspect outputs

```bash
ls -lh data/processed/
```

```bash
cat data/processed/parser_report.json
```

```bash
head data/processed/dns_queries.csv
```

## 4.5 Expected classification results

| Event category | Records |
|---|---:|
| DNS queries | 5,965 |
| Security events | 735 |
| Resolver events | 520 |
| Unclassified | 0 |
| Total | 7,220 |

Classification check:

```text
5965 + 735 + 520 = 7220
```

Additional distribution:

Security events:

- RFC1918_RESPONSE: 735

Resolver events:

- SERVFAIL: 229
- REFUSED: 226
- CNAME_NAMESERVER: 20
- DNS_FORMAT_ERROR: 19
- FORMERR: 14
- LAME_SERVER: 9
- RECURSION_DIAGNOSTIC: 3

## 4.6 Interview explanation

**Why is parsing required?**

Raw logs contain unstructured text. The parser extracts fields such as timestamps, client IP addresses, DNS query names, query types and flags. This makes downstream validation and feature engineering possible.

**Why separate resolver events?**

Resolver errors and DNS query events have different meanings. Separating them prevents unrelated event formats from entering the same feature pipeline without an explicit design decision.

**Does SERVFAIL mean malicious activity?**

No. SERVFAIL is an operational DNS response. It can result from several resolver or upstream issues and does not independently establish malicious behaviour.

---

# PART 5 – STAGE 2: PYDANTIC DATA VALIDATION

## 5.1 Objective

Validate structured records before feature engineering.

Parsing identifies and extracts fields. Validation checks whether those fields conform to defined schemas and business rules.

## 5.2 Source files

```text
src/validation/schemas.py
src/validation/validator.py
```

## 5.3 Schema design

The implementation uses these Pydantic models:

- `BaseDNSEvent`
- `DNSQueryEvent`
- `SecurityEvent`
- `ResolverEvent`

Validation covers:

- Timestamp and timezone.
- IP address validity.
- DNS query names.
- DNS query types.
- Client port constraints.
- Required and optional fields.
- Allowed event types.
- Empty value normalization.

The implementation uses:

```python
from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress, field_validator
```

An important issue was discovered during execution: empty CSV values were represented as empty strings instead of `None`.

The validator was corrected to normalize empty values:

```python
normalized_row = {
    key: value if value != "" else None
    for key, value in row.items()
}

validated_event = schema.model_validate(normalized_row)
```

This avoided treating empty optional fields as invalid values.

## 5.4 Run validation

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

python -m py_compile src/validation/schemas.py
python -m py_compile src/validation/validator.py

python -m src.validation.validator
```

## 5.5 Inspect validation results

```bash
cat data/processed/validated/validation_report.json
```

```bash
cat data/processed/validated/validation_errors.json
```

## 5.6 Expected results

| Dataset | Total | Valid | Invalid |
|---|---:|---:|---:|
| DNS queries | 5,965 | 5,965 | 0 |
| Security events | 735 | 735 | 0 |
| Resolver events | 520 | 520 | 0 |
| Total | 7,220 | 7,220 | 0 |

Validation success: 100%.

This means all records passed the defined schemas. It does not prove the source data is semantically perfect or complete.

## 5.7 Interview explanation

**Why Pydantic?**

Pydantic provides structured schema enforcement and field-level validation. It helps prevent invalid data from entering the downstream ML pipeline.

**What happens when validation fails?**

Invalid records are captured separately with their validation errors. Valid records continue to downstream processing.

---

# PART 6 – STAGE 3: FEATURE ENGINEERING

## 6.1 Objective

Convert DNS query events into numerical client-behaviour observations.

The model should learn from measurable behaviour rather than arbitrary raw text.

## 6.2 Input

```text
data/processed/validated/valid_dns_queries.csv
```

## 6.3 Source code

```text
src/features/feature_engineering.py
```

## 6.4 Aggregation design

The implementation groups DNS queries by:

- Client IP.
- 10-second UTC time window.

One output row represents one client within one time window.

The project generated 205 feature observations from 5,965 DNS query records.

## 6.5 Features

| Feature | Description |
|---|---|
| query_count | Total queries in the window |
| unique_domains | Unique queried domains |
| unique_query_types | Number of distinct query types |
| average_domain_length | Average domain-name length |
| max_domain_length | Maximum domain-name length |
| average_subdomain_depth | Average DNS label count |
| domain_entropy | Mean character entropy of domain names |
| a_query_count | A query count |
| aaaa_query_count | AAAA query count |
| ptr_query_count | PTR query count |
| srv_query_count | SRV query count |
| ns_query_count | NS query count |
| soa_query_count | SOA query count |
| mx_query_count | MX query count |

There are 14 numerical model features.

The client IP and time window are retained for traceability, but excluded from the model input matrix.

## 6.6 Domain entropy

Shannon entropy is used to measure character distribution:

\[
H(X)=-\sum_i p(x_i)\log_2 p(x_i)
\]

Higher entropy can indicate unusual character distributions. It is not proof of DNS tunnelling.

## 6.7 Run feature engineering

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

python -m py_compile src/features/feature_engineering.py
python -m src.features.feature_engineering
```

## 6.8 Inspect output

```bash
head data/processed/features/dns_client_features.csv
```

```bash
cat data/processed/features/feature_engineering_report.json
```

## 6.9 Expected results

| Metric | Result |
|---|---:|
| Input DNS records | 5,965 |
| Unique clients | 11 |
| Feature observations | 205 |
| Aggregation window | 10 seconds |
| Numerical features | 14 |
| Missing feature values | 0 |

The query-type count features should add up to `query_count` in every observation.

## 6.10 Interview explanation

**Why aggregate into windows?**

A single DNS query is not sufficient to describe client behaviour. Aggregating queries over a time interval provides behavioural features such as volume, domain diversity and query-type distribution.

**Why not use the raw client IP as a feature?**

It is an identifier, not a behavioural measurement. It is retained to identify the client associated with an anomaly.

**Why use 10-second windows?**

We tested 10-, 30- and 60-second windows and selected 10 seconds for this initial experiment. The choice should be revisited with more representative operational data.

---

# PART 7 – STAGE 4: ISOLATION FOREST TRAINING

## 7.1 Objective

Train an unsupervised model to identify unusual DNS client-behaviour observations.

## 7.2 Source file

```text
src/training/train.py
```

The script:

1. Loads engineered features.
2. Selects the 14 numerical model inputs.
3. Checks for missing and infinite values.
4. Trains Isolation Forest.
5. Generates normal/anomaly predictions.
6. Calculates anomaly scores.
7. Saves the Joblib model.
8. Saves the prediction CSV.
9. Writes a training report.
10. Logs the experiment and artifacts to MLflow.

## 7.3 Model configuration

| Parameter | Value |
|---|---:|
| Algorithm | Isolation Forest |
| n_estimators | 200 |
| contamination | 0.05 |
| random_state | 42 |
| n_jobs | -1 |
| Observations | 205 |
| Features | 14 |
| Scaling | None |

Isolation Forest does not generally require standard feature scaling because it is tree-based.

## 7.4 Prediction interpretation

```python
predictions = model.predict(X)
```

- `1` means normal.
- `-1` means anomaly.

Anomaly score:

```python
anomaly_scores = -model.decision_function(X)
```

A higher score represents a more anomalous observation under this convention.

## 7.5 Run training

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

python -m py_compile src/training/train.py
python -m src.training.train
```

## 7.6 Inspect artifacts

```bash
ls -lh src/models/
```

```bash
cat src/models/training_report.json
```

```bash
head data/processed/predictions/dns_anomaly_predictions.csv
```

## 7.7 Expected results

| Metric | Result |
|---|---:|
| Observations | 205 |
| Normal | 194 |
| Anomalies | 11 |
| Anomaly percentage | 5.37% |
| Model size | Approximately 2.5 MB |

The observed anomaly percentage is close to the configured 5% contamination value.

## 7.8 Model evaluation limitation

The model was trained and scored on the same 205 observations.

There is no independent test dataset or verified attack-label dataset in the current implementation.

Therefore, do not claim:

- 95% accuracy.
- A measured precision value.
- A measured recall value.
- A measured F1 score.
- Confirmed attack-detection performance.

The current results demonstrate model training and anomaly scoring, not independently validated security effectiveness.

## 7.9 Interview explanation

**Why Isolation Forest?**

It supports unsupervised anomaly detection. It can identify unusual observations without requiring verified malicious and benign labels.

**What does contamination mean?**

It is an estimate of the proportion of outliers expected in the training data. It is not a measured attack rate.

**How does Isolation Forest work?**

It randomly selects features and split points. Unusual observations tend to be isolated using fewer splits, producing shorter path lengths.

---

# PART 8 – STAGE 5: MLFLOW EXPERIMENT TRACKING

## 8.1 Objective

Track model-training executions, parameters, metrics and artifacts.

MLflow provides experiment reproducibility and model lifecycle visibility.

## 8.2 Backend database

```text
mlflow_data/mlflow.db
```

Tracking URI:

```text
sqlite:///mlflow_data/mlflow.db
```

Experiment:

```text
DNS-Anomaly-Detection
```

Experiment ID:

```text
1
```

## 8.3 Configuration used in training

The training script configures MLflow using an absolute path to the project database.

Conceptually:

```python
MLFLOW_DIR = Path("mlflow_data")

TRACKING_URI = (
    f"sqlite:///{MLFLOW_DIR.resolve()}/mlflow.db"
)

EXPERIMENT_NAME = "DNS-Anomaly-Detection"
```

This avoids depending on an environment variable exported in a different terminal session.

## 8.4 What the training script logs

### Parameters

- Algorithm.
- n_estimators.
- contamination.
- random_state.
- Training observations.
- Number of features.
- Window size.
- Scaling configuration.

### Metrics

- Normal observations.
- Anomaly observations.
- Anomaly percentage.
- Mean anomaly score.
- Maximum anomaly score.
- Minimum anomaly score.

### Artifacts

- DNS anomaly predictions CSV.
- Feature metadata JSON.
- Training report JSON.
- Scikit-learn model artifact.

## 8.5 Important serialization fix

The first MLflow model logging attempt encountered a `skops` security restriction involving the Scikit-learn tree type.

The training script was updated to explicitly trust the locally generated tree type:

```python
skops_trusted_types=["sklearn.tree._tree.Tree"]
```

This is appropriate only for the locally created and trusted model artifact. Do not trust all types or load arbitrary untrusted serialized models.

A schema warning about integer feature columns was also observed. The current training features have no missing values, but input schema consistency should be addressed when implementing inference.

## 8.6 Run MLflow-integrated training

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

python -m src.training.train
```

## 8.7 Successful run

Observed run ID:

```text
1f58b28212074dc9b20f0e70157d346c
```

Status:

```text
FINISHED
```

Observed failed run:

```text
95601be75a7745c7b04da30904d14d8b
```

Status:

```text
FAILED
```

Both records are intentionally retained.

## 8.8 Verify MLflow database directly

```bash
python - <<'PY'
import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow_data/mlflow.db")
client = MlflowClient()

experiment = client.get_experiment_by_name(
    "DNS-Anomaly-Detection"
)

print("Experiment:", experiment)

runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    max_results=10
)

for run in runs:
    print("Run ID:", run.info.run_id)
    print("Status:", run.info.status)
    print("Parameters:", run.data.params)
    print("Metrics:", run.data.metrics)
PY
```

Expected successful run:

- FINISHED.
- 205 observations.
- 194 normal.
- 11 anomalies.
- 14 features.
- Isolation Forest with 200 estimators.

## 8.9 Interview explanation

**What is an MLflow experiment?**

A logical grouping of related model-training executions.

**What is a run?**

A single execution of a training script with recorded parameters, metrics and artifacts.

**Why log artifacts?**

They allow us to retrieve model files, predictions, reports and metadata associated with a particular run.

---

# PART 9 – STAGE 6: MLFLOW UI ON EC2

## 9.1 Connect to EC2

From Windows CMD:

```cmd
ssh -i "C:\path\to\NewKey.pem" ubuntu@YOUR_EC2_PUBLIC_IP
```

Use the replacement SSH key, not the previously exposed private key.

## 9.2 Activate the environment

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate
```

## 9.3 Start MLflow UI

The working MLflow configuration was:

```bash
mlflow ui \
  --backend-store-uri sqlite:///mlflow_data/mlflow.db \
  --host 0.0.0.0 \
  --port 5000 \
  --workers 1 \
  --allowed-hosts "YOUR_PUBLIC_IP:5000,127.0.0.1:5000,localhost:5000" \
  --cors-allowed-origins "http://YOUR_PUBLIC_IP:5000"
```

Replace `YOUR_PUBLIC_IP` with the current EC2 public IP.

The allowed-host and CORS settings are separate security controls.

- `--allowed-hosts` controls acceptable HTTP Host headers.
- `--cors-allowed-origins` controls acceptable browser origins.

## 9.4 Expected startup

```text
Application startup complete.
Uvicorn running on http://0.0.0.0:5000
```

## 9.5 Open the browser

```text
http://YOUR_PUBLIC_IP:5000
```

Navigate to:

```text
Model training
    |
    v
Experiments
    |
    v
DNS-Anomaly-Detection
    |
    v
Runs
```

## 9.6 What was fixed during UI troubleshooting

### Issue 1 – Invalid Host Header

Error:

```text
Invalid Host header - possible DNS rebinding attack detected
```

Resolution:

Add the public IP and local hostnames to `--allowed-hosts`.

### Issue 2 – Browser CORS error

Server message:

```text
Blocked cross-origin request from http://YOUR_PUBLIC_IP:5000
```

Resolution:

Add the browser origin to:

```text
--cors-allowed-origins
```

### Issue 3 – Invalid curl test

The experiments search API returned:

```text
Invalid value 0 for parameter 'max_results'
```

This was caused by using a GET request without the required search parameter. It did not indicate database corruption.

### Issue 4 – Runs page INTERNAL_ERROR

The backend logs showed 403 responses for browser API requests because CORS validation was blocking them.

After configuring the CORS origin, the Runs page loaded successfully.

### 9.7 Final verified UI state

The successful UI displayed two runs:

| Run | Status |
|---|---|
| DNS Isolation Forest Training | FINISHED |
| DNS Isolation Forest Training | FAILED |

Both runs were visible in the experiment.

Successful run duration shown in the UI was approximately 42.3 seconds. The failed run duration was approximately 8.9 seconds.

---

# PART 10 – COMPLETE REBUILD COMMAND SEQUENCE

Use this section when rerunning the project from an existing working checkout.

## 10.1 Connect

```cmd
ssh -i "C:\path\to\NewKey.pem" ubuntu@YOUR_EC2_PUBLIC_IP
```

## 10.2 Activate

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate
```

## 10.3 Verify dataset

```bash
wc -l data/raw/infoblox_dns.log
```

Expected:

```text
7220 data/raw/infoblox_dns.log
```

## 10.4 Run ingestion

```bash
python -m src.ingestion.parser
```

## 10.5 Run validation

```bash
python -m src.validation.validator
```

## 10.6 Run feature engineering

```bash
python -m src.features.feature_engineering
```

## 10.7 Run training and MLflow tracking

```bash
python -m src.training.train
```

## 10.8 Start MLflow UI

Open a separate Ubuntu session:

```bash
cd ~/projects/dns-intelligence-mlops
source venv/bin/activate

mlflow ui \
  --backend-store-uri sqlite:///mlflow_data/mlflow.db \
  --host 0.0.0.0 \
  --port 5000 \
  --workers 1 \
  --allowed-hosts "YOUR_PUBLIC_IP:5000,127.0.0.1:5000,localhost:5000" \
  --cors-allowed-origins "http://YOUR_PUBLIC_IP:5000"
```

## 10.9 Inspect experiment

Open:

```text
http://YOUR_PUBLIC_IP:5000
```

Select Model training → Experiments → DNS-Anomaly-Detection → Runs.

---

# PART 11 – OPERATIONAL TROUBLESHOOTING

## 11.1 SSH connection problems

Check:

- EC2 state.
- Public IPv4 address.
- Security Group inbound port 22.
- Private key path.
- Ubuntu username.
- Current public IP allowlist.

## 11.2 MLflow port already occupied

```bash
sudo ss -ltnp | grep ':5000'
```

Identify the process before stopping it.

## 11.3 MLflow process check

```bash
ps aux | grep '[m]lflow'
```

## 11.4 MLflow local health check

```bash
curl -I -H "Host: 127.0.0.1:5000" \
  http://127.0.0.1:5000/
```

## 11.5 Check memory

```bash
free -h
```

## 11.6 Check CPU

```bash
top
```

Press `q` to exit.

## 11.7 Check disk

```bash
df -h
```

## 11.8 Check top memory consumers

```bash
ps aux --sort=-%mem | head -10
```

## 11.9 Check top CPU consumers

```bash
ps aux --sort=-%cpu | head -10
```

## 11.10 T2 CPU credits

For T-series instances, check CloudWatch:

- CPUUtilization.
- CPUCreditBalance.
- CPUCreditUsage.
- CPUSurplusCreditBalance.

A zero CPU credit balance can affect performance when operating in Standard mode.

---

# PART 12 – INTERVIEW EXPLANATION

## 12.1 Two-minute project explanation

"I built a DNS anomaly detection MLOps pipeline using real Infoblox DNS log data on AWS EC2.

The first stage is data ingestion. I implemented a Python parser that converts raw DNS logs into structured DNS query, security and resolver event datasets.

The second stage is data validation. I use Pydantic schemas to validate IP addresses, timestamps, DNS query fields and event types.

The third stage is feature engineering. I aggregate DNS activity by client and 10-second time windows, producing 14 numerical behavioural features.

The fourth stage is machine learning. I use Scikit-learn Isolation Forest to identify unusual DNS client behaviour without requiring labelled attack data.

Finally, I integrated MLflow to track training experiments, parameters, metrics and model artifacts. The MLflow UI runs on EC2 and allows me to inspect successful and failed training runs.

The current implementation demonstrates the initial training and tracking lifecycle. The next stages are independent model evaluation, model registry, inference serving, Docker and automated deployment."

## 12.2 Key technical questions

**Why not use supervised learning?**

The current dataset has no verified attack labels. Unsupervised learning is appropriate for the initial anomaly-discovery stage.

**How do you prevent bad data from reaching training?**

Through parsing checks, event classification, Pydantic schema validation and numerical feature checks.

**How do you identify feature quality?**

We inspect feature distributions, validate missing and invalid values, compare aggregation behaviour and investigate whether features represent meaningful DNS behaviour.

**How do you handle false positives?**

Anomaly predictions require contextual investigation. We would review client behaviour, query patterns, resolver context and operational changes, then build a labelled feedback dataset for supervised evaluation.

**How do you reproduce a model run?**

We use the experiment's recorded parameters, metrics, artifacts, source code and data references. A fully reproducible release should also pin dependencies and version the dataset and source commit.

**What is the difference between MLflow Tracking and Model Registry?**

Tracking records training runs, parameters, metrics and artifacts. Registry manages named model versions and their lifecycle metadata.

**How do you deploy the model?**

The next implementation step is to retrieve a registered model version, load it into an inference service and expose predictions through FastAPI. Docker will package the service and its dependencies.

---

# PART 13 – IMPLEMENTATION STATUS

| Stage | Component | Current status |
|---|---|---|
| 1 | Raw DNS ingestion | Completed |
| 2 | Event classification | Completed |
| 3 | Pydantic validation | Completed |
| 4 | Feature engineering | Completed |
| 5 | Isolation Forest training | Completed |
| 6 | Local model serialization | Completed |
| 7 | Prediction generation | Completed |
| 8 | MLflow experiment tracking | Completed |
| 9 | MLflow artifact logging | Implemented |
| 10 | MLflow browser UI | Working |
| 11 | Model registry/versioning | Pending |
| 12 | Independent model evaluation | Pending |
| 13 | FastAPI inference | Pending |
| 14 | Docker packaging | Pending |
| 15 | CI/CD | Pending |
| 16 | Drift and operational monitoring | Pending |
| 17 | Production deployment | Pending |

---

# PART 14 – NEXT ENGINEERING PHASE

Recommended implementation order:

## Phase 1 – Model governance

- Register the trained Isolation Forest model.
- Create model versions.
- Record model lineage.
- Define candidate and approved model states.
- Add evaluation gates before promotion.

## Phase 2 – Model evaluation

- Establish an independent evaluation dataset.
- Generate controlled synthetic anomaly scenarios.
- Review anomaly predictions with domain context.
- Establish labelled ground truth where possible.
- Calculate precision, recall and F1 only when labels are available.

## Phase 3 – Inference API

- Create a FastAPI application.
- Load the selected registered model.
- Validate incoming numerical features.
- Return prediction and anomaly score.
- Include model version in the response.
- Add API tests and error handling.

## Phase 4 – Containerization

- Create a Dockerfile.
- Build the inference image.
- Test local container execution.
- Expose the API through a controlled port.
- Add health checks.

## Phase 5 – CI/CD

- Store source code in GitHub.
- Add unit tests.
- Add linting and dependency checks.
- Build Docker images automatically.
- Introduce controlled deployment workflows.

## Phase 6 – Monitoring

Monitor:

- Input data quality.
- Feature distribution.
- Anomaly percentage.
- Prediction latency.
- API error rate.
- Model drift.
- Model performance when verified labels become available.

Potential integrations include CloudWatch, Prometheus and Grafana.

---

# PART 15 – FINAL INTERVIEW POSITIONING

The strongest accurate description of the current project is:

"I implemented an initial end-to-end MLOps pipeline for DNS anomaly detection on AWS EC2. It covers raw log ingestion, event classification, schema validation, feature engineering, unsupervised model training, prediction generation and MLflow experiment tracking.

I demonstrated the training lifecycle through the MLflow UI, including experiment parameters, metrics, model artifacts and failed-run troubleshooting.

I am extending the project with model governance, independent evaluation, online inference, containerization and CI/CD."

Do not claim that the project is already a production security detection platform.

The distinction between a working prototype, a deployable model service and a production-grade MLOps platform is important in technical interviews.

---

# FINAL REBUILD CHECKLIST

Before demonstrating or rebuilding:

- [ ] EC2 instance is running.
- [ ] Current public IP is verified.
- [ ] SSH key is valid and not exposed.
- [ ] Security Group allows SSH from the current public IP.
- [ ] Project directory exists.
- [ ] Virtual environment is activated.
- [ ] Requirements are installed.
- [ ] Raw Infoblox dataset is available.
- [ ] Parser executes successfully.
- [ ] Classification totals equal 7,220.
- [ ] Validation succeeds.
- [ ] Feature dataset contains 205 observations.
- [ ] Feature matrix contains 14 numerical columns.
- [ ] Isolation Forest training completes.
- [ ] Model artifact is saved.
- [ ] Prediction CSV is generated.
- [ ] MLflow tracking database is available.
- [ ] Successful training run is visible.
- [ ] Model and report artifacts are accessible.
- [ ] MLflow UI is reachable.
- [ ] Temporary public port 5000 access is removed after the demonstration.

**End of master runbook.**
