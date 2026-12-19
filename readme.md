<img width="8191" height="2258" alt="DNS Behavioral Anomaly Detection Pipeline-2026-12-18-180257" src="https://github.com/user-attachments/assets/e1c463d6-b1f9-4d0e-a5f3-b20cf8a83528" />

You're right. The handbook needs to capture the **actual engineering journey**, including the problems we encountered, why the initial implementation failed, how we diagnosed each issue, what we changed, and how we verified the fix.

I am restructuring it around the real project rather than a generic MLOps lifecycle.

The most important additions are:

1. **Model engineering:** feature design, Isolation Forest internals, contamination, anomaly scoring, model serialization, evaluation limitations and inference consistency.
2. **Deployment history:** the actual EC2, Python, IAM, S3, DVC, GitHub and MLflow configuration.
3. **Troubleshooting knowledge base:** the parser classification issues, 501 resolver validation failures, MLflow serialization failure, MLflow host/CORS errors, DVC and Git integration issues, and their resolutions.
4. **Interview explanations:** why each component was selected, what alternatives exist, why a particular decision was made and how to defend it.
5. **Rebuild and deployment instructions:** commands, configuration, validation checkpoints, expected outputs, rollback considerations and security controls.
6. **Implementation status:** a strict separation between completed work, verified work and remaining deployment tasks.

The handbook below preserves the actual results and does not represent planned FastAPI or AWS container deployment as completed.

# **DNS Intelligence & Anomaly Detection — Master Engineering Runbook**

# DNS INTELLIGENCE & ANOMALY DETECTION

## Master MLOps Engineering, Troubleshooting, Rebuild, Deployment and Interview Handbook

**Project:** DNS Drift Detection / DNS Intelligence\
**Repository:** `https://github.com/devranj/DNS-DRIFT-DETECTION`\
**Original development environment:** AWS EC2 — Ubuntu 24.04.5 LTS\
**Local development target:** Windows + Visual Studio Code\
**Python:** 3.12\
**Data source:** Infoblox NIOS DNS logs\
**ML framework:** Scikit-learn\
**Algorithm:** Isolation Forest\
**Experiment tracking:** MLflow 3.18.2\
**Data/model versioning:** DVC 3.67.1\
**Artifact storage:** AWS S3\
**Source control:** Git and GitHub\
**Future inference:** FastAPI\
**Future containerization:** Docker\
**Future cloud deployment:** AWS ECS/EKS

---

# DOCUMENT CONTROL AND IMPLEMENTATION STATUS

This handbook records the implementation and troubleshooting history of the DNS Intelligence project.

It is divided into three states:

- **Implemented and verified:** Functionality that was built and successfully executed.
- **Pending implementation:** Functionality that has been identified but not yet built and tested.
- **Production target:** The architecture and operational procedures intended for the final deployment.

Do not interpret a proposed architecture or example command as evidence that a component is running.

## Current implementation status

| Component                       | Status                |
| ------------------------------- | --------------------- |
| AWS EC2 development environment | Implemented           |
| Python virtual environment      | Implemented           |
| Infoblox DNS log ingestion      | Verified              |
| DNS log parsing                 | Verified              |
| Event classification            | Verified              |
| Pydantic validation             | Verified              |
| Feature engineering             | Verified              |
| Isolation Forest training       | Verified              |
| Local model serialization       | Verified              |
| Prediction generation           | Verified              |
| MLflow tracking                 | Verified              |
| MLflow UI                       | Successfully accessed |
| DVC initialization              | Implemented           |
| DVC data/model tracking         | Verified              |
| AWS S3 DVC remote               | Verified              |
| EC2 IAM role authentication     | Verified              |
| DVC push to S3                  | Verified              |
| GitHub integration              | Verified              |
| Pull request merge to main      | Verified              |
| Reproducible DVC pipeline       | Pending               |
| Independent model evaluation    | Pending               |
| MLflow model registry workflow  | Pending               |
| FastAPI inference               | Pending               |
| Docker packaging                | Pending               |
| CI/CD                           | Pending               |
| AWS inference deployment        | Pending               |
| Production monitoring           | Pending               |

# PART 1 — BUSINESS PROBLEM AND SOLUTION

## 1.1 Business problem

Enterprise DNS infrastructure produces a large volume of DNS activity.

An Infoblox NIOS environment can generate logs containing:

- DNS client addresses.
- Requested domain names.
- DNS query types.
- Query timestamps.
- DNS server information.
- Resolver errors.
- Security-related DNS events.

Manually reviewing these logs makes it difficult to identify unusual client behaviour and changes in DNS activity.

Examples of behaviour worth investigating:

- A client suddenly issuing an unusually high number of queries.
- A client querying a large number of unique domains.
- Unusual domain-name characteristics.
- Significant changes in query-type distribution.
- DNS activity that differs from the client's normal behavioural pattern.

The project aims to create a repeatable ML-based workflow that converts DNS logs into client-level behavioural features and identifies unusual observations.

An anomaly is an investigation signal, not a confirmed security incident.

## 1.2 Solution statement

"We developed a DNS intelligence and anomaly detection workflow using Infoblox DNS logs. The platform parses and classifies DNS records, validates the data, extracts client-level behavioural features and uses an unsupervised Isolation Forest model to identify unusual DNS activity.

We integrated MLflow for experiment tracking and DVC with AWS S3 for data and model artifact versioning. The next phase is to establish a reproducible pipeline, model registry, inference API, containerization and controlled AWS deployment."

## 1.3 Why this is an MLOps project

A machine learning project is not complete when the model is trained.

An MLOps implementation needs to address:

1. Data ingestion.
2. Data quality.
3. Feature engineering.
4. Model training.
5. Model evaluation.
6. Experiment tracking.
7. Artifact versioning.
8. Reproducibility.
9. Model serving.
10. Deployment.
11. Monitoring.
12. Retraining and governance.

The project currently demonstrates the first eight areas partially or fully, with reproducible pipeline execution and independent model evaluation still outstanding.

---

# PART 2 — COMPLETE SYSTEM ARCHITECTURE

## 2.1 Current implementation architecture

```
                 INFOBLOX NIOS
                  DNS LOG DATA
                       |
                       v
                RAW DNS LOG FILE
                       |
                       v
               PYTHON INGESTION
                       |
                       v
                  DNS PARSER
                       |
            +----------+----------+
            |          |          |
            v          v          v
        DNS QUERY  SECURITY   RESOLVER
         EVENTS     EVENTS     EVENTS
            |          |          |
            +----------+----------+
                       |
                       v
              PYDANTIC VALIDATION
                       |
                       v
              VALIDATED DNS DATA
                       |
                       v
               FEATURE ENGINEERING
                       |
                       v
             CLIENT TIME-WINDOW DATA
                       |
                       v
              ISOLATION FOREST
                       |
              +--------+--------+
              |        |        |
              v        v        v
            MODEL  PREDICTIONS REPORT
              |        |        |
              +--------+--------+
                       |
                       v
                MLFLOW TRACKING
```

### Supporting MLOps services

```
GitHub
  |
  +-- Source code
  +-- Requirements
  +-- DVC metadata
  |
  v
DVC
  |
  v
AWS S3
  |
  +-- Raw DNS dataset
  +-- Feature dataset
  +-- Trained model
```

## 2.2 Target production architecture

```
                 DNS LOG SOURCES
                       |
                       v
                DATA INGESTION
                       |
                       v
                DATA VALIDATION
                       |
                       v
               FEATURE ENGINEERING
                       |
                       v
                MODEL EVALUATION
                       |
                       v
                 MODEL REGISTRY
                       |
                       v
                FASTAPI INFERENCE
                       |
                       v
                  DOCKER IMAGE
                       |
                       v
                  AMAZON ECR
                       |
                       v
                  AMAZON ECS
                       |
                       v
                INFERENCE SERVICE
                       |
              +--------+--------+
              |                 |
              v                 v
          MONITORING        ALERTING
```

Supporting services:

| Service    | Responsibility                            |
| ---------- | ----------------------------------------- |
| GitHub     | Source control                            |
| DVC        | Data and model versioning                 |
| AWS S3     | Artifact storage                          |
| MLflow     | Experiment and model lifecycle            |
| AWS IAM    | Authentication and authorization          |
| FastAPI    | Model inference                           |
| Docker     | Application packaging                     |
| Amazon ECR | Container image storage                   |
| Amazon ECS | Container orchestration                   |
| CloudWatch | Infrastructure and application monitoring |
| CI/CD      | Automated build, testing and deployment   |

The target architecture is not yet fully implemented.

---

# PART 3 — DEVELOPMENT ENVIRONMENT

## 3.1 Original AWS environment

The project was developed on an Ubuntu EC2 instance.

| Parameter           | Value                                          |
| ------------------- | ---------------------------------------------- |
| OS                  | Ubuntu 24.04.5 LTS                             |
| User                | ubuntu                                         |
| Project path        | `/home/ubuntu/projects/dns-intelligence-mlops` |
| Python              | 3.12                                           |
| Virtual environment | venv                                           |
| Pandas              | 3.1.2                                          |
| NumPy               | 2.5.5                                          |
| Pydantic            | 2.14.4                                         |
| MLflow              | 3.18.2                                         |
| DVC                 | 3.67.1                                         |

These are observed versions from the development environment, not a guarantee that a fresh installation of unpinned dependencies will reproduce the same versions.

## 3.2 Project activation

Every time you open a new EC2 terminal:

```
cd ~/projects/dns-intelligence-mlops

source venv/bin/activate
```

Expected prompt:

```
(venv) ubuntu@ip-...:~/projects/dns-intelligence-mlops$
```

Confirm:

```
pwd
python --version
pip list
```

Important: Run relative project commands from the project root.

For example:

```
python src/training/train.py
```

assumes the current working directory is the project root.

## 3.3 Fresh Ubuntu environment setup

For a new machine:

```
sudo apt update

sudo apt install -y \
    python3 \
    python3-venv \
    python3-pip \
    git \
    curl \
    unzip
```

Clone:

```
mkdir -p ~/projects

cd ~/projects

git clone https://github.com/devranj/DNS-DRIFT-DETECTION.git

cd DNS-DRIFT-DETECTION
```

Create environment:

```
python3 -m venv venv

source venv/bin/activate

python -m pip install --upgrade pip

pip install -r requirements.txt
```

Verify:

```
python --version

mlflow --version

dvc version
```

## 3.4 Local Windows and VS Code setup

On the Windows machine:

```
cd $HOME\Projects

git clone https://github.com/devranj/DNS-DRIFT-DETECTION.git

cd DNS-DRIFT-DETECTION

code .
```

Create the virtual environment:

```
python -m venv venv

.\venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt
```

Select the project interpreter:

1. Open VS Code.
2. Press `Ctrl + Shift + P`.
3. Search for `Python: Select Interpreter`.
4. Select the interpreter under `venv`.

Verify:

```
python --version

dvc version

mlflow --version
```

### Important local setup distinction

The Git repository contains source code and DVC metadata. It does not automatically contain the actual large DVC-managed artifacts.

After configuring approved AWS authentication:

```
aws sts get-caller-identity

dvc pull
```

The local AWS identity needs access to the configured S3 bucket and DVC prefix.

Do not copy EC2 IAM credentials or permanent AWS keys into the Windows project.

---

# PART 4 — GITHUB SOURCE CONTROL AND PROJECT INTEGRATION

## 4.1 Repository

```
https://github.com/devranj/DNS-DRIFT-DETECTION
```

The repository originally contained an existing README and project history.

The MLOps work was integrated through a separate branch instead of directly modifying main.

## 4.2 Branching workflow

Branch:

```
mlops-integration
```

Commit:

```
125033f
Add end-to-end DNS anomaly detection MLOps implementation
```

Pull request:

```
#1
```

Merge commit:

```
8930f98
```

The merge was confirmed on main.

## 4.3 Actual Git workflow

Create branch:

```
git switch -c mlops-integration
```

Stage:

```
git add .
```

Commit:

```
git commit -m "Add end-to-end DNS anomaly detection MLOps implementation"
```

Push:

```
git push -u origin mlops-integration
```

Create a pull request into main.

After merging:

```
git fetch origin

git switch main

git pull origin main

git log -1 --oneline

git status
```

Verified merge result:

```
8930f98 Merge pull request #1 from devranj/mlops-integration
```

## 4.4 GitHub authentication issue

### Observed issue

During the first push, Git prompted:

```
Username for 'https://github.com':
Password for 'https://Ranjeet-Kumar@github.com':
```

### Resolution

GitHub account passwords are not accepted as HTTPS Git passwords.

A Personal Access Token can be used for HTTPS authentication.

The required repository permission for the push was:

`Contents: Read and write`

The push completed successfully.

### Interview explanation

"We developed the implementation on a feature branch, pushed the branch to GitHub and merged through a pull request. This maintained the original repository history and provided a controlled integration process."

## 4.5 Repository security

The DVC configuration exposes the S3 bucket and prefix name.

This is not an AWS credential, but it reveals infrastructure information.

The repository was initially public. The project was advised to be made private before publishing security-related implementation details.

Before future publication:

- Confirm repository visibility.
- Confirm no AWS credentials are committed.
- Confirm raw logs are not committed.
- Confirm model binaries are DVC-managed.
- Review `.gitignore`.
- Review `.dvc/config`.
- Keep S3 public access blocked.

The earlier secret checks did not constitute a comprehensive security scan.

---

# PART 5 — DATASET AND DATA INGESTION

## 5.1 Source dataset

File:

```
data/raw/infoblox_dns.log
```

The raw dataset contained 7,220 records.

Example:

```
2022-07-28T09:54:16-07:00 kam-infoblox820.example.local kam-infoblox820.example.local 10.219.126.20 named[32486]: client 10.11.10.10#57362 (www.linkedin.com): query: www.linkedin.com IN A +E (10.219.126.20)
```

## 5.2 Parser source code

```
src/ingestion/parser.py
```

Important functions:

| Function               | Purpose                          |
| ---------------------- | -------------------------------- |
| `extract_timestamp()`  | Extract timestamp                |
| `parse_dns_record()`   | Parse query records              |
| `classify_non_query()` | Classify non-query records       |
| `write_csv()`          | Write structured output          |
| `run_parser()`         | Run ingestion and classification |

## 5.3 Parser implementation

The parser uses regular expressions to extract the fields from the Infoblox log format.

Extracted information includes:

- Timestamp.
- DNS client IP.
- Client port.
- Requested domain.
- DNS query type.
- Query flags.
- DNS server details.
- Other IP candidates.

It also separates non-query records into operational and security-related event categories.

## 5.4 Important distinction: Query flags

The raw log may contain values such as:

```
+E
+ED
```

These are query flags in the source log format.

They must not be treated as DNS response codes.

## 5.5 Parser outputs

```
data/processed/dns_queries.csv

data/processed/security_events.csv

data/processed/resolver_events.csv

data/processed/parser_errors.json

data/processed/parser_report.json
```

## 5.6 Actual parser results

| Classification  | Records |
| --------------- | ------- |
| DNS queries     | 5,965   |
| Security events | 735     |
| Resolver events | 520     |
| Unclassified    | 0       |
| Total           | 7,220   |

Security event classification:

| Type             | Count |
| ---------------- | ----- |
| RFC1918_RESPONSE | 735   |

Resolver event classification:

| Type                 | Count |
| -------------------- | ----- |
| SERVFAIL             | 229   |
| REFUSED              | 226   |
| CNAME_NAMESERVER     | 20    |
| DNS_FORMAT_ERROR     | 19    |
| FORMERR              | 14    |
| LAME_SERVER          | 9     |
| RECURSION_DIAGNOSTIC | 3     |
| Total                | 520   |

Unique clients:

11. \

The parser's classification check returned true.

## 5.7 Execute parser

```
python src/ingestion/parser.py
```

Inspect report:

```
cat data/processed/parser_report.json
```

Inspect output:

```
head data/processed/dns_queries.csv

head data/processed/security_events.csv

head data/processed/resolver_events.csv
```

## 5.8 Troubleshooting: Parser classification failures

### Problem observed

The initial parser did not classify all 7,220 records.

There were 1,255 records initially identified as non-query or unclassified.

### Investigation

We examined the records and separated legitimate event types from actual parsing errors.

The important categories included:

- RFC1918-related response records.
- SERVFAIL.
- REFUSED.
- FORMERR.
- DNS format errors.
- CNAME nameserver records.
- Lame server records.
- Recursion diagnostics.

### Specific issue: Recursion diagnostics

The parser initially did not correctly recognize recursion diagnostic messages, including:

```
Recursion client quota...
Recursion cache view...
```

### Resolution

The classification logic was updated to recognize these messages as:

```
RECURSION_DIAGNOSTIC
```

### Verification

The final parser report showed:

```
total_lines: 7220
dns_queries: 5965
security_events: 735
resolver_events: 520
unclassified_records: 0
classification_check: true
```

### Interview explanation

"The first parser version did not classify every source record. Instead of discarding the remaining records, I investigated the raw log patterns and expanded the classification logic to handle resolver and recursion diagnostics. The final implementation classified all 7,220 records."

## 5.9 Parser engineering caveat

The `upstream_ip` value is extracted from candidate IP information in the record.

It should not be presented as a definitive source or origin attribution without validating the semantics of the log format.

Also, `SERVFAIL`, `REFUSED` and similar events are not automatically malicious.

---

# PART 6 — PYDANTIC DATA VALIDATION

## 6.1 Objective

The validation layer prevents malformed or unexpected records from silently flowing into feature engineering.

Source:

```
src/validation/schemas.py

src/validation/validator.py
```

## 6.2 Implemented schemas

### BaseDNSEvent

Common fields include:

- Event ID.
- Timestamp.
- Source line.

### DNSQueryEvent

Includes:

- Client IP.
- Client port.
- Query name.
- Query type.
- Query flags.
- DNS server IP.
- Destination IP.
- Log source.

### SecurityEvent

Validates the security event category and its associated fields.

### ResolverEvent

Supports:

- SERVFAIL.
- REFUSED.
- FORMERR.
- DNS_FORMAT_ERROR.
- CNAME_NAMESERVER.
- LAME_SERVER.
- RECURSION_DIAGNOSTIC.

## 6.3 Pydantic import

The implementation uses Pydantic v2:

```
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    IPvAnyAddress,
    field_validator
)
```

This is important because Pydantic v1 and v2 have differences in validator APIs.

## 6.4 Validation execution

```
python src/validation/validator.py
```

Outputs:

```
data/processed/validated/valid_dns_queries.csv

data/processed/validated/valid_security_events.csv

data/processed/validated/valid_resolver_events.csv

data/processed/validated/validation_errors.json

data/processed/validated/validation_report.json
```

## 6.5 Actual validation results

| Dataset         | Total | Valid | Invalid |
| --------------- | ----- | ----- | ------- |
| DNS queries     | 5,965 | 5,965 | 0       |
| Security events | 735   | 735   | 0       |
| Resolver events | 520   | 520   | 0       |
| Total           | 7,220 | 7,220 | 0       |

Validation success:

100%.

## 6.6 Troubleshooting: 501 resolver validation failures

### Initial problem

The first validation run showed 501 resolver records failing validation.

The parser had successfully classified the records, but the validation layer rejected many of them.

### Root cause

CSV fields that did not have a value were represented as empty strings:

```
""
```

The Pydantic schemas expected missing optional values to be represented as:

```
None
```

An empty string is not equivalent to `None` for an optional IP address or other typed field.

### Resolution

The validator was changed to normalize empty CSV fields:

```
normalized_row = {
    key: value if value != "" else None
    for key, value in row.items()
}
```

Then the normalized data was passed to:

```
validated_event = schema.model_validate(normalized_row)
```

### Why this worked

The optional fields could now be treated as missing rather than incorrectly typed empty values.

### Verification

The second validation run completed successfully:

```
Total records: 7220
Valid records: 7220
Invalid records: 0
```

### Interview explanation

"We initially had 501 validation failures in resolver records. The issue was not that the source records were necessarily invalid. Empty CSV values were being passed as empty strings into Pydantic. I normalized those values to None before validation, after which all records passed the configured schemas."

## 6.7 Important data quality distinction

100% validation success means the records passed the implemented schema rules.

It does not prove:

- That every source field is semantically correct.
- That the source log contains every event.
- That all records are free of operational anomalies.
- That the dataset represents production DNS behaviour.

---

# PART 7 — FEATURE ENGINEERING: THE MOST IMPORTANT MODEL COMPONENT

## 7.1 Why feature engineering is required

Isolation Forest does not understand raw DNS log text.

We must convert DNS behaviour into numerical observations.

Source:

```
src/features/feature_engineering.py
```

Input:

```
data/processed/validated/valid_dns_queries.csv
```

Output:

```
data/processed/features/dns_client_features.csv
```

## 7.2 Feature generation strategy

Each feature row represents:

**One DNS client within one 10-second UTC time window.**

The implementation groups queries by:

- Client IP.
- 10-second time window.

This produces behavioural observations instead of treating every DNS query as an independent ML sample.

## 7.3 The 14 model features

| Feature                   | Technical meaning              | Why it matters                            |
| ------------------------- | ------------------------------ | ----------------------------------------- |
| `query_count`             | Total queries in the window    | Identifies unusual query volume           |
| `unique_domains`          | Distinct queried domains       | Identifies high domain diversity          |
| `unique_query_types`      | Number of distinct query types | Captures query-type variation             |
| `average_domain_length`   | Mean domain-name length        | Captures domain characteristics           |
| `max_domain_length`       | Longest domain name            | Captures unusually long names             |
| `average_subdomain_depth` | Average DNS label count        | Captures domain structure                 |
| `domain_entropy`          | Average character entropy      | Captures character-distribution diversity |
| `a_query_count`           | Number of A queries            | Captures IPv4 lookup behaviour            |
| `aaaa_query_count`        | Number of AAAA queries         | Captures IPv6 lookup behaviour            |
| `ptr_query_count`         | Number of PTR queries          | Captures reverse lookup behaviour         |
| `srv_query_count`         | Number of SRV queries          | Captures service discovery behaviour      |
| `ns_query_count`          | Number of NS queries           | Captures nameserver lookup behaviour      |
| `soa_query_count`         | Number of SOA queries          | Captures zone-related query behaviour     |
| `mx_query_count`          | Number of MX queries           | Captures mail-related lookup behaviour    |

There are 14 numerical features.

Additional columns:

- `client_ip`
- `time_window`

These are identifiers and are not included in the Isolation Forest feature matrix.

## 7.4 Why not use client IP as a numerical feature?

An IP address is an identifier, not an inherently meaningful numerical measurement.

Treating the numerical representation of an IP address as an ordinary model feature could introduce misleading relationships.

We therefore retain it for identification and investigation, but exclude it from the current model feature matrix.

## 7.5 Why use 10-second windows?

We compared:

| Window     | Feature rows | Median events | Singleton windows |
| ---------- | ------------ | ------------- | ----------------- |
| 60 seconds | 53           | 41            | 8                 |
| 30 seconds | 84           | 32            | 12                |
| 10 seconds | 205          | 16            | 37                |

The 10-second window was selected for greater temporal granularity.

This is an experimental design choice.

A production system should validate the interval using longer data, traffic patterns and operational requirements.

## 7.6 Domain entropy

The implementation uses Shannon entropy.

Formula:

```
H(X) = -Σ p(x) log2 p(x)
```

Where:

- X represents the character set.
- p(x) represents the probability of each character.

Higher entropy indicates a more diverse character distribution.

Potential relevance:

- Random-looking subdomains.
- Unusual domain naming patterns.
- Possible DNS tunnelling indicators.

However, entropy alone is not sufficient to establish DNS tunnelling.

## 7.7 Why is there no NXDOMAIN feature?

The available parsed dataset does not currently provide the response-code information required to derive a reliable NXDOMAIN count.

We should not invent this feature or infer NXDOMAIN from unrelated log fields.

A future implementation should extend the source ingestion logic to capture response codes where the source data supports them.

## 7.8 Execute

```
python src/features/feature_engineering.py
```

Inspect:

```
head data/processed/features/dns_client_features.csv

cat data/processed/features/feature_engineering_report.json
```

## 7.9 Actual feature engineering results

| Metric             | Value      |
| ------------------ | ---------- |
| Input DNS records  | 5,965      |
| Unique clients     | 11         |
| Feature rows       | 205        |
| Total columns      | 16         |
| Numerical features | 14         |
| Time window        | 10 seconds |
| Missing values     | 0          |

The query-type feature counts were also checked against `query_count`.

There were zero mismatches across the 205 feature rows.

## 7.10 Interview explanation

"The important part of this project is converting raw DNS traffic into behavioural features. We aggregate queries by client and time window, then calculate query volume, domain diversity, domain characteristics and query-type distributions. These features form the input to the anomaly detection model."

---

# PART 8 — ISOLATION FOREST MODEL ENGINEERING

## 8.1 Model objective

The objective is to identify observations that differ from the learned distribution of DNS client behaviour.

The initial dataset does not have verified anomaly labels.

Therefore, we selected an unsupervised anomaly detection algorithm.

## 8.2 Why Isolation Forest?

Isolation Forest is suitable as an initial baseline because:

- It does not require labelled anomaly examples.
- It identifies observations that are easier to isolate.
- It works on numerical feature data.
- It produces anomaly predictions and decision scores.
- It provides a relatively straightforward baseline for anomaly detection.

## 8.3 How Isolation Forest works

The algorithm builds an ensemble of random isolation trees.

The process:

1. Randomly selects a feature.
2. Randomly selects a split value within the feature range.
3. Splits the observations.
4. Repeats the process until observations are isolated or a stopping condition is reached.
5. Calculates the path lengths required to isolate observations.
6. Aggregates the results across trees.

Anomalies tend to have shorter average path lengths because they are easier to isolate.

## 8.4 Model configuration

| Parameter       | Value           | Explanation                    |
| --------------- | --------------- | ------------------------------ |
| Algorithm       | IsolationForest | Unsupervised anomaly detection |
| `n_estimators`  | 200             | Number of isolation trees      |
| `contamination` | 0.05            | Assumed anomaly proportion     |
| `random_state`  | 42              | Reproducible randomization     |
| `n_jobs`        | -1              | Use available CPU cores        |
| Features        | 14              | Numerical feature matrix       |

## 8.5 Why 200 estimators?

The model uses 200 trees to create an ensemble of isolation structures.

Increasing the number of estimators can improve score stability, at the cost of additional training and inference computation.

The current value is an initial configuration, not a result of exhaustive hyperparameter optimization.

## 8.6 Why contamination is 0.05

The configured contamination is 5%.

This influences the model's threshold for classifying observations as anomalies.

It does not mean that 5% of actual DNS traffic is malicious.

It is a modelling assumption.

We should investigate different contamination values and compare the resulting anomaly rankings and investigation workload.

## 8.7 Why random_state is 42

It controls randomization in the model.

Using a fixed seed makes the training procedure more reproducible under the same environment and input data.

## 8.8 Why no StandardScaler?

Isolation Forest is tree-based.

It does not generally require standardization in the same way that distance-based or gradient-based algorithms often do.

Nevertheless, feature distributions and the effect of feature scales should still be examined.

## 8.9 Prediction interpretation

Scikit-learn Isolation Forest produces:

| Prediction | Meaning |
| ---------- | ------- |
| 1          | Normal  |
| -1         | Anomaly |

The project computes:

```
anomaly_scores = -model.decision_function(X)
```

This reverses the score direction so that higher values represent greater anomaly ranking.

Important: The anomaly score is not a calibrated probability of an attack.

## 8.10 Model training execution

```
python src/training/train.py
```

Generated outputs:

```
src/models/dns_isolation_forest.joblib

src/models/training_report.json

data/processed/predictions/dns_anomaly_predictions.csv
```

## 8.11 Actual training result

| Metric                    | Value |
| ------------------------- | ----- |
| Training observations     | 205   |
| Normal predictions        | 194   |
| Anomaly predictions       | 11    |
| Observed anomaly fraction | 5.37% |
| Configured contamination  | 5%    |

The top anomaly observations were associated with client:

```
10.11.10.10
```

One observation had:

- 245 queries.
- 222 unique domains.
- Anomaly score approximately 0.103249.

The highest observed score was approximately:

```
0.1163566
```

The model does not rank observations solely by query volume. It uses the combined feature representation.

## 8.12 Critical evaluation limitation

The initial model is trained and scored on the same 205 observations.

There is no independent test set.

There are no verified ground-truth labels.

Therefore, we cannot legitimately report:

- Accuracy.
- Precision.
- Recall.
- F1 score.
- Confirmed attack detection rate.

The 11 anomalies are model predictions, not verified attacks.

## 8.13 What to implement before production

1. Collect a longer and more representative DNS dataset.
2. Create verified labels or validated anomaly scenarios.
3. Establish an independent evaluation dataset.
4. Evaluate false positives.
5. Compare multiple contamination settings.
6. Compare Isolation Forest with other anomaly detection baselines.
7. Evaluate performance over different time windows.
8. Establish an operational investigation threshold.
9. Version the model and its feature definitions.

---

# PART 9 — MODEL SERIALIZATION AND ARTIFACT MANAGEMENT

## 9.1 Joblib model artifact

The trained model is saved as:

```
src/models/dns_isolation_forest.joblib
```

Joblib serializes the fitted Scikit-learn model so that it can be loaded without retraining.

Conceptually:

```
import joblib

joblib.dump(model, "src/models/dns_isolation_forest.joblib")
```

Loading:

```
model = joblib.load(
    "src/models/dns_isolation_forest.joblib"
)
```

These are the serialization concepts; the existing training script contains the actual implementation.

## 9.2 Why serialize the model?

Without serialization, every application restart would require model training.

Serialization allows an inference application to load a previously trained artifact.

## 9.3 Model artifact security

Only load model artifacts from trusted sources.

Serialized Python model artifacts can execute unsafe deserialization behaviour depending on the format and implementation.

Use controlled artifact storage, integrity checks, access controls and compatible dependency versions.

---

# PART 10 — MLFLOW EXPERIMENT TRACKING

## 10.1 Why MLflow?

Model development needs traceability.

Without experiment tracking, it is difficult to determine:

- Which parameters produced a model.
- Which dataset was used.
- Which metrics were recorded.
- Which model artifact belongs to a run.
- Whether a model change improved or degraded results.

MLflow records the experiment and its artifacts.

## 10.2 Environment

```
MLflow: 3.18.2
Backend: SQLite
Experiment: DNS-Anomaly-Detection
Experiment ID: 1
```

Database:

```
mlflow_data/mlflow.db
```

Observed tracking URI:

```
sqlite:////home/ubuntu/projects/dns-intelligence-mlops/mlflow_data/mlflow.db
```

## 10.3 Why SQLite?

SQLite provides a lightweight local tracking backend for the initial development environment.

It avoids requiring a separate database server.

For multi-user or production use, a properly managed backend store and artifact store should be considered.

## 10.4 MLflow configuration in the training script

The training script sets an absolute tracking path based on the project directory.

Conceptually:

```
MLFLOW_DIR = Path("mlflow_data")

TRACKING_URI = (
    f"sqlite:///{MLFLOW_DIR.resolve()}/mlflow.db"
)

EXPERIMENT_NAME = "DNS-Anomaly-Detection"
```

An absolute path avoids accidentally creating separate databases depending on the current working directory.

## 10.5 What is logged?

Parameters:

- Algorithm.
- Number of estimators.
- Contamination.
- Random state.
- Number of observations.
- Number of features.
- Window size.
- Scaling configuration.

Metrics:

- Normal observations.
- Anomaly observations.
- Anomaly percentage.
- Mean anomaly score.
- Maximum anomaly score.
- Minimum anomaly score.

Artifacts:

- Prediction CSV.
- Training report.
- Feature metadata.
- Scikit-learn model.

## 10.6 Actual successful MLflow run

```
Run ID:
1f58b28212074dc9b20f0e70157d346c
```

Status:

```
FINISHED
```

Recorded metrics:

| Metric                | Value      |
| --------------------- | ---------- |
| Normal observations   | 194        |
| Anomaly observations  | 11         |
| Anomaly percentage    | 5.3658537  |
| Mean anomaly score    | -0.1586666 |
| Maximum anomaly score | 0.1163566  |
| Minimum anomaly score | -0.2231435 |

The failed earlier training run was retained in MLflow as an audit record.

## 10.7 Start the MLflow UI

From the project root:

```
source venv/bin/activate

mlflow ui \
  --backend-store-uri sqlite:////home/ubuntu/projects/dns-intelligence-mlops/mlflow_data/mlflow.db \
  --host 127.0.0.1 \
  --port 5000
```

Open:

```
http://localhost:5000
```

For a local machine, use the actual local database path.

## 10.8 EC2 SSH tunnel

Do not expose MLflow directly to the internet for an ordinary demonstration.

Use an SSH tunnel from Windows:

```
ssh -i "C:\path\to\your-key.pem" -L 5000:127.0.0.1:5000 ubuntu@YOUR_EC2_PUBLIC_IP
```

Keep the SSH session open.

Open:

```
http://localhost:5000
```

This forwards the local port to the MLflow UI running on EC2.

---

# PART 11 — MLFLOW TROUBLESHOOTING HISTORY

## Issue 1: MLflow model serialization failure

### Observed error

MLflow model logging failed with:

```
UntrustedTypesFoundException
```

The rejected type was:

```
sklearn.tree._tree.Tree
```

### Root cause

The model serialization process used `skops` security checks.

The Scikit-learn Isolation Forest model contains tree structures that were not automatically accepted by the serialization trust policy.

### Resolution

A targeted trusted type was added to the model logging call:

```
skops_trusted_types=[
    "sklearn.tree._tree.Tree"
]
```

This was added to the `mlflow.sklearn.log_model()` call.

### Why this is safer than trusting everything

Only the specific Scikit-learn tree type required by the locally generated model was trusted.

Do not use a blanket trust-all approach for arbitrary model artifacts.

### Verification

The subsequent MLflow training run completed successfully.

Run ID:

```
1f58b28212074dc9b20f0e70157d346c
```

## Issue 2: MLflow Invalid Host Header

### Observed error

```
Invalid Host header - possible DNS rebinding attack detected
```

### Root cause

MLflow's host validation rejected the hostname used to access the UI.

### Resolution

The MLflow UI was restarted with an appropriate allowed-host configuration.

The exact allowed host must match the host through which the UI is accessed.

Conceptually:

```
mlflow ui \
  --backend-store-uri YOUR_TRACKING_URI \
  --host 0.0.0.0 \
  --port 5000 \
  --allowed-hosts "YOUR_ALLOWED_HOST"
```

The exact command-line options supported should be checked against the installed MLflow version.

For the recommended SSH-tunnel setup, binding to `127.0.0.1` avoids the need to expose a public UI.

## Issue 3: MLflow CORS error

### Observed issue

The browser rejected a cross-origin request.

### Root cause

The browser origin was not included in the MLflow UI's permitted CORS origins.

### Resolution

The UI was restarted with an appropriate CORS origin configuration.

Conceptually:

```
mlflow ui \
  --backend-store-uri YOUR_TRACKING_URI \
  --host 0.0.0.0 \
  --port 5000 \
  --allowed-hosts "YOUR_ALLOWED_HOST" \
  --cors-allowed-origins "YOUR_BROWSER_ORIGIN"
```

The allowed origin must match the actual browser origin, including the protocol and port.

### Security recommendation

Prefer the SSH tunnel for interview demonstrations.

If public access is unavoidable:

- Restrict the security group source IP.
- Do not expose the UI to the entire internet.
- Remove the temporary inbound rule after the demonstration.
- Use an appropriately secured tracking deployment for shared or production access.

## Issue 4: MLflow integer schema warning

### Observed warning

MLflow displayed a warning that inferred integer columns cannot represent missing values in ordinary Python integer types.

### Root cause

The inferred model input schema contained integer columns.

The warning concerns schema behaviour when missing values are encountered.

### Current state

The warning did not prevent the training run from completing.

The current feature dataset had no missing values.

### Future correction

When implementing inference:

1. Define an explicit model input schema.
2. Define feature names and ordering.
3. Decide whether integer-like values should be represented as floating-point inputs.
4. Define null handling.
5. Test the signature against realistic inference requests.

Do not ignore schema consistency between training and inference.

---

# PART 12 — DVC AND AWS S3 IMPLEMENTATION

## 12.1 Why DVC?

The project contains data and model artifacts that should not be stored as ordinary Git binaries.

DVC provides version tracking and remote storage integration.

Git tracks the DVC metadata files.

DVC stores the actual data and model objects in S3.

## 12.2 DVC installation

The project uses:

```
dvc[s3]==3.67.1
```

Dependency entry:

```
dvc[s3]==3.67.1
```

The S3 extra is necessary for the S3 remote integration.

Verify:

```
dvc version
```

## 12.3 Initialize DVC

```
dvc init
```

This creates the DVC configuration and supporting files.

## 12.4 Configure AWS S3 remote

Remote:

```
storage
```

Bucket and prefix:

```
s3://arcsight-dns-mlops-dvc-2026/dvc-storage
```

Add remote:

```
dvc remote add -d storage \
  s3://arcsight-dns-mlops-dvc-2026/dvc-storage
```

The configuration is stored in:

```
.dvc/config
```

The project configuration contains:

```
[core]
    remote = storage

['remote "storage"']
    url = s3://arcsight-dns-mlops-dvc-2026/dvc-storage
```

Do not store AWS secret keys in this file.

## 12.5 AWS IAM role

The EC2 instance uses the IAM role:

```
DNS-MLops-EC2-DVC-Role
```

The AWS identity command was successful:

```
aws sts get-caller-identity
```

Authentication was through the EC2 instance role.

This is preferable to permanent credentials stored in files.

## 12.6 Verify bucket access

```
aws s3 ls s3://arcsight-dns-mlops-dvc-2026/
```

The bucket was accessible.

The initial listing was empty before the DVC upload.

## 12.7 Track project artifacts

The following artifacts were tracked:

```
data/raw/infoblox_dns.log

data/processed/features/dns_client_features.csv

src/models/dns_isolation_forest.joblib
```

DVC metadata:

```
data/raw/infoblox_dns.log.dvc

data/processed/features/dns_client_features.csv.dvc

src/models/dns_isolation_forest.joblib.dvc
```

## 12.8 Push to S3

```
dvc push
```

Actual result:

```
Collecting |3.00
Pushing
3 files pushed
```

The S3 listing showed three DVC objects.

The recorded artifact sizes were approximately:

| Artifact        | Size            |
| --------------- | --------------- |
| Feature dataset | 17,254 bytes    |
| Raw DNS log     | 1,798,126 bytes |
| Model           | 2,531,976 bytes |

## 12.9 Verify remote consistency

```
dvc status -c
```

Actual result:

```
Cache and remote 'storage' are in sync.
```

This confirmed that the local DVC cache and configured remote were synchronized at that time.

## 12.10 DVC commands for future use

Check status:

```
dvc status
```

Check remote:

```
dvc status -c
```

Download artifacts:

```
dvc pull
```

Upload artifacts:

```
dvc push
```

Track a new file:

```
dvc add path/to/file
```

Then commit its metadata:

```
git add path/to/file.dvc path/to/file

git commit -m "Track updated artifact with DVC"
```

## 12.11 Important distinction

DVC artifact tracking is implemented.

A complete reproducible `dvc.yaml` pipeline has not yet been implemented.

These are separate capabilities.

---

# PART 13 — DVC AND AWS TROUBLESHOOTING

## Issue 1: DVC S3 support

### Potential failure

DVC may be installed without its S3 dependencies.

The S3 remote then cannot work correctly.

### Resolution

Use the S3 extra:

```
pip install "dvc[s3]==3.67.1"
```

Or include the dependency in `requirements.txt`:

```
dvc[s3]==3.67.1
```

Verify:

```
dvc version
```

## Issue 2: AWS authentication

### Potential failure

DVC cannot access the S3 bucket because the environment has no valid AWS identity or insufficient permissions.

### Diagnostic commands

```
aws sts get-caller-identity

aws s3 ls s3://arcsight-dns-mlops-dvc-2026/
```

### Resolution

The EC2 instance was assigned the IAM role:

```
DNS-MLops-EC2-DVC-Role
```

DVC then used the instance role credentials through the AWS SDK credential chain.

### Important

Do not create static access keys just to avoid configuring the correct EC2 IAM role.

## Issue 3: DVC metadata versus actual artifacts

### Common misunderstanding

A Git clone contains `.dvc` files but not necessarily the actual dataset and model binaries.

### Resolution

After authentication:

```
dvc pull
```

This retrieves the tracked content from S3.

## Issue 4: S3 bucket security

The remote path reveals the bucket name.

The bucket should remain private, with public access blocked.

Recommended controls:

- S3 Block Public Access.
- Encryption at rest.
- Least-privilege IAM.
- Versioning where required.
- Logging and audit controls.
- Lifecycle policy for obsolete objects.

These settings should be verified separately; they were not all confirmed during the original project build.

---

# PART 14 — DVC PIPELINE IMPLEMENTATION

## 14.1 Current state

DVC is initialized, the remote is configured and three artifacts are tracked.

A complete `dvc.yaml` pipeline is still pending.

## 14.2 Target stage graph

```
Raw DNS Log
     |
     v
Parser
     |
     v
Validation
     |
     v
Feature Engineering
     |
     v
Isolation Forest Training
     |
     +------> Model
     |
     +------> Predictions
     |
     +------> Training Report
```

## 14.3 Why a DVC pipeline is important

Without a pipeline, each Python script must be executed manually in the correct order.

A DVC pipeline allows us to describe:

- Stage dependencies.
- Stage commands.
- Input files.
- Output files.
- Parameters.
- Reproducibility relationships.

It can then determine which stages need to run again when dependencies or parameters change.

## 14.4 Required work before implementation

Inspect:

```
sed -n '1,545p' src/ingestion/parser.py

sed -n '1,270p' src/validation/validator.py

sed -n '1,180p' src/features/feature_engineering.py

sed -n '1,295p' src/training/train.py
```

Confirm all input and output paths.

The DVC pipeline must represent actual script behaviour, not assumed filenames.

## 14.5 Target execution commands

After implementation:

```
dvc repro
```

Inspect graph:

```
dvc dag
```

Check status:

```
dvc status
```

Push:

```
dvc push
```

These commands become part of the rebuild runbook after the pipeline is implemented and verified.

---

# PART 15 — MODEL REGISTRY AND MODEL VERSIONING

## 15.1 Current state

MLflow experiment tracking is working.

A complete model registry promotion workflow has not yet been implemented and verified.

## 15.2 Target model lifecycle

```
Model Training
      |
      v
MLflow Experiment
      |
      v
Evaluation
      |
      v
Model Registration
      |
      v
Candidate Version
      |
      v
Approval
      |
      v
Production Version
```

## 15.3 Why model registry is needed

The model registry should identify:

- Model name.
- Version.
- Source run.
- Artifact location.
- Training parameters.
- Evaluation metrics.
- Approval status.
- Deployment history.

It should be possible to identify which exact model version is serving inference.

## 15.4 Promotion requirements

Do not promote a model solely because it completed training.

Require:

- Input data validation.
- Evaluation.
- Comparison against the existing baseline.
- False-positive analysis.
- Security review.
- Approval.
- Versioned deployment.

---

# PART 16 — FASTAPI INFERENCE IMPLEMENTATION

## 16.1 Current state

The following directories exist:

```
src/api/

src/inference/
```

The actual inference service has not yet been implemented.

## 16.2 Why FastAPI?

The trained model needs a controlled interface through which other systems can submit DNS behavioural features and receive predictions.

FastAPI provides:

- HTTP endpoints.
- Request validation.
- API documentation.
- Batch processing interfaces.
- Health endpoints.

## 16.3 Target structure

```
src/
  api/
    main.py
    schemas.py

  inference/
    predictor.py
    feature_processor.py

  models/
    dns_isolation_forest.joblib
```

This is a proposed structure, not the current verified structure.

## 16.4 Target request flow

```
HTTP Request
    |
    v
Request Validation
    |
    v
Feature Validation
    |
    v
Feature Ordering
    |
    v
Model Loading
    |
    v
Isolation Forest
    |
    v
Prediction and Score
    |
    v
JSON Response
```

## 16.5 Planned endpoints

| Method | Endpoint         | Purpose           |
| ------ | ---------------- | ----------------- |
| GET    | `/health`        | Service health    |
| GET    | `/model-info`    | Model information |
| POST   | `/predict`       | Single prediction |
| POST   | `/predict/batch` | Batch prediction  |

## 16.6 Most important inference requirement

The inference service must use exactly the same feature definitions and order used during training.

A raw DNS log line cannot be passed directly to the trained model.

The system must parse and engineer the feature row before inference.

The preferred implementation is to reuse common feature-processing logic between training and inference.

## 16.7 Testing requirements

After implementation:

- Valid input returns a prediction.
- Invalid IP values are rejected where relevant.
- Missing features are handled according to the schema.
- Feature ordering is enforced.
- Non-finite values are rejected.
- Model loading failures are handled.
- Batch output is consistent with individual predictions.
- Health checks work independently of prediction requests.

---

# PART 17 — DOCKER CONTAINERIZATION

## 17.1 Current state

Docker packaging has not yet been implemented.

## 17.2 Why Docker?

Docker packages the inference service and its dependencies into a portable image.

It reduces differences between development and deployment environments.

## 17.3 Target container architecture

```
Docker Image
   |
   +-- Python Runtime
   +-- Application Dependencies
   +-- FastAPI Application
   +-- Model Loading Logic
   +-- Configuration
```

## 17.4 Build process

After the API is implemented, create a Dockerfile.

Build:

```
docker build -t dns-anomaly-api:1.0 .
```

Run:

```
docker run -d \
  --name dns-anomaly-api \
  -p 8000:8000 \
  dns-anomaly-api:1.0
```

Inspect:

```
docker ps

docker logs dns-anomaly-api
```

Test:

```
curl http://localhost:8000/health
```

## 17.5 Docker security requirements

- Use a supported base image.
- Avoid running as root where possible.
- Pin dependencies.
- Do not bake AWS credentials into the image.
- Do not expose unnecessary ports.
- Scan the image.
- Use a non-secret runtime configuration.
- Keep the model artifact provenance traceable.

These are future implementation requirements.

---

# PART 18 — AWS CONTAINER DEPLOYMENT

## 18.1 Current state

EC2 is the verified development and training environment.

The inference application has not yet been deployed to ECS or EKS.

## 18.2 Recommended first deployment

For the initial container deployment, use:

**Amazon ECR + Amazon ECS Fargate.**

This provides a managed container execution environment without requiring us to operate a Kubernetes control plane.

EKS remains an option if Kubernetes-specific capabilities or an existing enterprise platform require it.

## 18.3 Target architecture

```
GitHub Repository
       |
       v
CI/CD Pipeline
       |
       v
Tests and Validation
       |
       v
Docker Build
       |
       v
Amazon ECR
       |
       v
Amazon ECS Cluster
       |
       v
Fargate Task
       |
       v
FastAPI Container
       |
       v
Application Load Balancer
       |
       v
Inference Endpoint
```

## 18.4 Deployment prerequisites

- AWS account.
- VPC.
- Subnets.
- Security groups.
- IAM execution role.
- IAM task role.
- ECR repository.
- ECS cluster.
- ECS task definition.
- ECS service.
- CloudWatch log group.
- Application Load Balancer, if required.
- TLS certificate for HTTPS.

## 18.5 Phase A: Create ECR repository

Example:

```
aws ecr create-repository \
  --repository-name dns-anomaly-api \
  --image-scanning-configuration scanOnPush=true
```

The deployment should use an appropriate AWS region.

## 18.6 Phase B: Authenticate Docker to ECR

```
aws ecr get-login-password --region YOUR_REGION \
  | docker login \
      --username AWS \
      --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.YOUR_REGION.amazonaws.com
```

## 18.7 Phase C: Build and tag image

```
docker build -t dns-anomaly-api:1.0 .
```

```
docker tag dns-anomaly-api:1.0 \
  YOUR_ACCOUNT_ID.dkr.ecr.YOUR_REGION.amazonaws.com/dns-anomaly-api:1.0
```

## 18.8 Phase D: Push image

```
docker push \
  YOUR_ACCOUNT_ID.dkr.ecr.YOUR_REGION.amazonaws.com/dns-anomaly-api:1.0
```

## 18.9 Phase E: ECS configuration

Create:

1. ECS cluster.
2. Task execution role.
3. Task role.
4. Task definition.
5. Container configuration.
6. Log configuration.
7. ECS service.
8. Desired task count.
9. Health check configuration.

The task execution role retrieves the image and publishes logs.

The application task role grants the running application only the AWS permissions it actually needs.

## 18.10 Phase F: Networking

For an internet-facing API:

- Use an Application Load Balancer.
- Use HTTPS.
- Restrict backend container access to the load balancer.
- Do not expose container ports directly to the entire internet.
- Configure health checks.
- Use appropriate subnet placement.

For internal security infrastructure, a private endpoint or internal load balancer may be more suitable.

## 18.11 Phase G: Validate deployment

Check service:

```
aws ecs describe-services \
  --cluster YOUR_CLUSTER \
  --services YOUR_SERVICE \
  --region YOUR_REGION
```

Check tasks:

```
aws ecs list-tasks \
  --cluster YOUR_CLUSTER \
  --service-name YOUR_SERVICE \
  --region YOUR_REGION
```

Check logs:

```
aws logs tail YOUR_LOG_GROUP \
  --follow \
  --region YOUR_REGION
```

Test health endpoint:

```
curl https://YOUR_API_HOST/health
```

These commands are deployment procedures for the future implementation, not evidence that the service is already running.

## 18.12 Deployment rollback

Maintain versioned image tags.

For example:

```
dns-anomaly-api:1.0
dns-anomaly-api:1.1
```

If the new version fails:

1. Stop further rollout.
2. Inspect task and application logs.
3. Revert the ECS task definition to the previous known-good image.
4. Verify health checks.
5. Verify prediction behaviour.
6. Record the failure and corrective action.

Do not overwrite the only known-good image tag.

---

# PART 19 — CI/CD IMPLEMENTATION

## 19.1 Current state

Automated CI/CD has not been implemented.

## 19.2 Target GitHub workflow

```
Developer
   |
   v
Feature Branch
   |
   v
Pull Request
   |
   v
Code Quality Checks
   |
   v
Unit Tests
   |
   v
Data Validation Tests
   |
   v
Model Tests
   |
   v
Docker Build
   |
   v
Image Scan
   |
   v
ECR Push
   |
   v
Approval
   |
   v
ECS Deployment
```

## 19.3 Quality gates

Suggested pipeline checks:

- Python compilation.
- Ruff linting.
- Pytest.
- Pydantic schema tests.
- Feature engineering tests.
- Model loading tests.
- Inference endpoint tests.
- Docker build.
- Container image scan.
- Deployment health checks.

## 19.4 AWS authentication for CI/CD

Use GitHub Actions OIDC with an AWS IAM role where possible.

This avoids long-lived AWS credentials stored as repository secrets.

The IAM role should be restricted to the intended repository and environment.

---

# PART 20 — MONITORING AND MODEL GOVERNANCE

## 20.1 Current state

Production monitoring has not been implemented.

## 20.2 Infrastructure monitoring

Monitor:

- CPU.
- Memory.
- Network.
- Container restarts.
- API availability.
- API latency.
- Error rates.
- Task health.

CloudWatch is a suitable starting point for AWS infrastructure and application logs.

## 20.3 Model monitoring

Monitor:

- Feature distributions.
- Query volume.
- Unique domains.
- Domain entropy.
- Query-type distributions.
- Anomaly score distributions.
- Anomaly percentages.
- Client population changes.
- Model version.
- Inference latency.

## 20.4 Data drift

Data drift means incoming feature distributions change relative to the training baseline.

For example:

- A sudden increase in unique domains.
- A change in query-type distribution.
- A new client population.
- A shift in domain entropy.
- Changes in query volume.

## 20.5 Concept drift

Concept drift means the relationship between the input and the actual outcome changes.

Without reliable labels, we cannot establish concept drift simply from an increase in anomaly predictions.

## 20.6 Retraining strategy

Do not automatically retrain every time anomaly volume increases.

A controlled retraining process should include:

1. Data quality checks.
2. Drift analysis.
3. Investigation.
4. Dataset versioning.
5. Candidate model training.
6. Independent evaluation.
7. Comparison against the baseline.
8. Approval.
9. Model registration.
10. Controlled deployment.
11. Post-deployment monitoring.

---

# PART 21 — MASTER TROUBLESHOOTING KNOWLEDGE BASE

This section records the main issues encountered during the original build.

| No. | Component           | Observed issue                                      | Resolution                             | Verification             |
| --- | ------------------- | --------------------------------------------------- | -------------------------------------- | ------------------------ |
| 1   | DNS parser          | Unclassified records                                | Expanded explicit event classification | 7,220 records classified |
| 2   | DNS parser          | Recursion diagnostic messages missed                | Added recursion diagnostic patterns    | 3 diagnostics classified |
| 3   | Pydantic            | 501 resolver validation failures                    | Converted empty strings to None        | 7,220 valid              |
| 4   | Feature engineering | Window-size selection                               | Compared 60s, 30s and 10s              | 10s selected             |
| 5   | MLflow              | Model serialization rejected Scikit-learn tree type | Added targeted trusted type            | Successful MLflow run    |
| 6   | MLflow UI           | Invalid Host Header                                 | Configured allowed hosts               | UI accessed              |
| 7   | MLflow UI           | CORS error                                          | Configured allowed origins             | UI accessed              |
| 8   | MLflow schema       | Integer-column warning                              | Non-fatal; schema refinement pending   | Training completed       |
| 9   | DVC                 | S3 integration requirement                          | Installed DVC S3 extra                 | DVC version verified     |
| 10  | AWS                 | DVC needed bucket authentication                    | Attached EC2 IAM role                  | S3 listing succeeded     |
| 11  | DVC                 | Data/model remote synchronization                   | Configured S3 remote and pushed        | 3 files pushed           |
| 12  | GitHub              | HTTPS authentication prompt                         | Used GitHub PAT                        | Branch pushed            |
| 13  | GitHub              | Preserve existing main history                      | Used feature branch and PR             | PR #1 merged             |

## 21.1 General troubleshooting method

For future failures, use this order:

1. Capture the full error message.
2. Identify the failing component.
3. Determine whether the issue is environment, configuration, input data, permissions or code.
4. Reproduce the failure.
5. Inspect the relevant source code.
6. Make the smallest corrective change.
7. Re-run the affected component.
8. Verify the output.
9. Verify downstream compatibility.
10. Record the root cause and resolution.

Do not change several unrelated components at once.

---

# PART 22 — REBUILD AND EXECUTION COMMAND REFERENCE

This section is the quick operational reference.

Run from the project root with the virtual environment activated.

## 22.1 Environment

```
cd ~/projects/dns-intelligence-mlops

source venv/bin/activate

python --version

git status
```

## 22.2 Data ingestion

```
python src/ingestion/parser.py
```

Verify:

```
cat data/processed/parser_report.json
```

Expected:

- 7,220 total records.
- 5,965 DNS queries.
- 735 security events.
- 520 resolver events.
- Zero unclassified records.

## 22.3 Validation

```
python src/validation/validator.py
```

Verify:

```
cat data/processed/validated/validation_report.json
```

Expected:

- 7,220 valid.
- Zero invalid.

## 22.4 Feature engineering

```
python src/features/feature_engineering.py
```

Verify:

```
cat data/processed/features/feature_engineering_report.json
```

Expected:

- 205 feature rows.
- 11 unique clients.
- 14 numerical features.
- 10-second window.

## 22.5 Model training

```
python src/training/train.py
```

Verify:

```
cat src/models/training_report.json
```

Expected:

- 205 observations.
- 194 normal.
- 11 anomalies.

## 22.6 MLflow

```
mlflow ui \
  --backend-store-uri sqlite:////home/ubuntu/projects/dns-intelligence-mlops/mlflow_data/mlflow.db \
  --host 127.0.0.1 \
  --port 5000
```

Open:

```
http://localhost:5000
```

## 22.7 DVC

```
dvc status

dvc status -c

dvc pull

dvc push
```

The full reproducible pipeline is pending implementation.

## 22.8 Git

```
git status

git branch --show-current

git log --oneline -5

git fetch origin
```

After changes:

```
git add .

git commit -m "Describe the implementation change"

git push
```

---

# PART 23 — INTERVIEW EXPLANATION: WHY WE USED EACH COMPONENT

## 23.1 Python

**Why:** Provides the implementation language for parsing, validation, feature engineering and model training.

**Interview response:**

"We selected Python because it provides a strong ecosystem for data engineering and machine learning. We use Pandas for tabular transformations and Scikit-learn for anomaly detection."

## 23.2 Pydantic

**Why:** Enforces typed data contracts.

**Interview response:**

"We use Pydantic to validate the structured DNS events before they reach feature engineering. This separates data-quality failures from model failures."

## 23.3 Isolation Forest

**Why:** The initial dataset lacks verified anomaly labels.

**Interview response:**

"We selected Isolation Forest as an unsupervised baseline. It isolates unusual observations using random partitioning and provides anomaly scores without requiring labelled examples."

## 23.4 MLflow

**Why:** Experiment traceability.

**Interview response:**

"MLflow records the parameters, metrics and artifacts from each training execution. This lets us compare runs and identify exactly how a model was generated."

## 23.5 DVC

**Why:** Dataset and model versioning.

**Interview response:**

"Git manages code, while DVC manages large datasets and model artifact versions. The actual DVC objects are stored in S3."

## 23.6 AWS S3

**Why:** Remote artifact storage.

**Interview response:**

"We use S3 as the DVC remote. It separates artifact storage from the source repository and supports retrieval from different environments."

## 23.7 AWS IAM role

**Why:** Secure AWS authentication.

**Interview response:**

"The EC2 instance uses an IAM role to access S3 rather than static credentials. This reduces credential exposure and supports least-privilege access."

## 23.8 FastAPI

**Why:** Model serving.

**Interview response:**

"We plan to expose the model through FastAPI so other systems can submit engineered DNS features and receive predictions through a controlled HTTP interface."

## 23.9 Docker

**Why:** Consistent application packaging.

**Interview response:**

"Docker will package the inference application and dependencies into a portable image, allowing us to deploy the same application across environments."

## 23.10 ECS

**Why:** Managed container execution.

**Interview response:**

"For the initial deployment, ECS Fargate is a practical option because it avoids managing Kubernetes infrastructure while providing a managed container service."

---

# PART 24 — INTERVIEW QUESTIONS AND TECHNICAL ANSWERS

## Q1. Why did you choose Isolation Forest?

The dataset does not contain verified normal and anomaly labels. Isolation Forest is an unsupervised algorithm that identifies observations that are easier to isolate from the overall distribution.

## Q2. What does contamination mean?

It is an assumed proportion of anomalies used to determine the model's decision threshold. We configured 0.05, but this is not the measured rate of malicious DNS activity.

## Q3. How do you interpret the score?

The implementation negates `decision_function()`. Higher values indicate greater anomaly ranking. It is not an attack probability.

## Q4. How do you prevent data-quality issues?

We use Pydantic schemas and validation reports before feature engineering.

## Q5. Why use time-window aggregation?

It allows us to characterize client behaviour over an interval rather than treating every query as an independent observation.

## Q6. Why not use supervised learning?

We do not currently have a sufficiently verified labelled dataset. A supervised algorithm would require trustworthy labels.

## Q7. How do you evaluate the model?

The current implementation demonstrates model training and anomaly scoring. Independent evaluation and labelled performance metrics remain pending.

## Q8. What is the difference between MLflow and DVC?

MLflow tracks experiments, parameters, metrics and model artifacts. DVC versions data and model files and connects them to remote storage.

## Q9. What happens if the model changes?

We should create a new model version, evaluate it against the existing baseline, obtain approval and deploy it through a controlled release process.

## Q10. How will you expose the model?

Through a FastAPI service with input validation, consistent feature preparation and model inference.

## Q11. How will you deploy it?

Build a Docker image, push it to ECR and deploy through ECS Fargate with appropriate IAM, networking, health checks and CloudWatch logging.

## Q12. How will you monitor it?

Monitor API availability, latency, errors, feature distributions, prediction score distributions, anomaly rates and model version.

## Q13. What was the most difficult issue?

A strong real example is the resolver validation failure.

"The parser was classifying the records, but Pydantic rejected 501 resolver records because empty CSV fields were passed as empty strings instead of None. I traced the issue to the CSV-to-schema boundary and normalized the fields before validation. The next execution validated all 7,220 records."

Other valid troubleshooting examples include:

- Recognizing recursion diagnostic messages in the parser.
- Handling Scikit-learn tree serialization in MLflow.
- Resolving MLflow host and CORS restrictions.
- Setting up IAM-based S3 authentication for DVC.

---

# PART 25 — FINAL 40-MINUTE INTERVIEW DEMONSTRATION

| Time      | Activity            | Demonstration                        |
| --------- | ------------------- | ------------------------------------ |
| 0–3 min   | Business problem    | DNS intelligence use case            |
| 3–6 min   | Architecture        | End-to-end system design             |
| 6–9 min   | Source code         | VS Code structure                    |
| 9–13 min  | Ingestion           | Parser and classification            |
| 13–17 min | Validation          | Pydantic schemas and report          |
| 17–21 min | Feature engineering | 14 model features                    |
| 21–26 min | Model               | Isolation Forest and anomaly scores  |
| 26–30 min | MLflow              | Experiment and artifacts             |
| 30–34 min | DVC/AWS             | Artifact versioning and S3           |
| 34–38 min | Deployment          | FastAPI, Docker and ECS architecture |
| 38–40 min | Troubleshooting     | Real issue and resolution            |

## Demonstration discipline

For every component:

1. Explain why it exists.
2. Open the source code.
3. Identify the main function.
4. Explain the input.
5. Explain the processing.
6. Explain the output.
7. Show the actual result.
8. Explain how failures are handled.
9. Explain how it fits into production.

Do not spend the entire interview reading code.

Demonstrate engineering decisions and the relationship between the components.

---

# PART 26 — FINAL DEPLOYMENT AND REBUILD CHECKLIST

## A. Development environment

- Python 3.12.
- Git installed.
- Repository cloned.
- Correct branch selected.
- Virtual environment activated.
- Dependencies installed.
- Requirements pinned and tested.
- AWS authentication configured.

## B. Source control

- Repository visibility reviewed.
- No credentials committed.
- `.gitignore` reviewed.
- DVC metadata committed.
- Branch history verified.
- Pull request merged.

## C. Data pipeline

- Raw dataset retrieved.
- Parser executes.
- Parser report verified.
- All records classified.
- Validation executes.
- Validation report verified.
- Feature engineering executes.
- Feature columns verified.
- Missing values checked.

## D. Model

- Model training executes.
- Model configuration recorded.
- Prediction file generated.
- Training report generated.
- Model artifact saved.
- Evaluation methodology implemented.
- Independent evaluation completed.

## E. MLOps

- MLflow tracking database available.
- Experiment visible.
- Parameters logged.
- Metrics logged.
- Model artifact logged.
- DVC remote accessible.
- DVC pull works.
- DVC push works.
- DVC pipeline implemented.
- Model registry implemented.

## F. Serving and deployment

- FastAPI implemented.
- API tests pass.
- Feature consistency verified.
- Dockerfile implemented.
- Docker image built.
- Container health check passes.
- ECR repository created.
- ECS cluster configured.
- Task definition configured.
- IAM roles configured.
- Networking configured.
- Deployment health checks pass.
- Rollback tested.

## G. Operations

- CloudWatch logging configured.
- Infrastructure alarms configured.
- API latency monitored.
- Prediction metrics monitored.
- Drift monitoring implemented.
- Retraining governance defined.
- Model promotion process documented.

---

# PART 27 — FINAL ENGINEERING POSITIONING

"This project demonstrates how I approach the complete MLOps lifecycle.

I started with real Infoblox DNS log data and implemented a parser that classifies DNS queries, security events and resolver events. I then established Pydantic validation, client-level feature engineering and an Isolation Forest anomaly detection model.

For experiment tracking, I integrated MLflow. For dataset and model versioning, I configured DVC with AWS S3 and used an EC2 IAM role for authentication.

I also integrated the implementation into GitHub through a feature branch and pull request.

The initial implementation successfully processed 7,220 records, generated 205 feature observations and trained a model that identified 11 observations as anomalies.

The next stage is to complete reproducible pipeline execution, independent model evaluation, model registry, FastAPI serving, Docker packaging, ECS deployment, CI/CD and operational monitoring.

My objective is to make the solution reproducible, traceable, secure and deployable, rather than treating model training as the end of the machine learning lifecycle."

---

# DOCUMENT END

**Operating rule:** Every future implementation change should be recorded with its objective, code change, command, actual output, issue encountered, root cause, resolution and verification result. This handbook should evolve as the project is completed.

## **What this version captures from the actual build**

The most important troubleshooting experiences are now preserved as reusable engineering knowledge:

| Experience                                  | What you should be able to explain in an interview               |
| ------------------------------------------- | ---------------------------------------------------------------- |
| Parser initially failed to classify records | Why log classification needs iterative pattern investigation     |
| Recursion diagnostics were missed           | How you improved the parser without discarding legitimate events |
| 501 resolver records failed Pydantic        | Empty-string versus `None` handling                              |
| MLflow rejected the Scikit-learn tree type  | Model serialization security and trusted types                   |
| MLflow Invalid Host Header                  | Host validation and secure UI access                             |
| MLflow CORS error                           | Browser origin restrictions                                      |
| MLflow integer schema warning               | Input schema and nullable type consistency                       |
| DVC S3 integration                          | DVC extras, IAM roles and remote storage                         |
| GitHub authentication prompt                | PAT-based HTTPS authentication                                   |
| GitHub branch and PR merge                  | Source control and integration workflow                          |

## **Remaining work to turn this into a fully repeatable deployment handbook**

There are still some items we must not pretend are complete:

1. `dvc.yaml` and `dvc repro` have not been implemented.
2. The dependency versions need to be fully pinned and tested.
3. Independent model evaluation is missing.
4. The MLflow model registry lifecycle is not complete.
5. FastAPI and inference code are not implemented.
6. Docker packaging and ECS deployment have not been executed.
7. CI/CD and production monitoring have not been implemented.

The next implementation milestone should be **the reproducible DVC pipeline**, followed by model evaluation, inference and deployment.

One final point: the handbook contains the exact troubleshooting details that were recoverable from the project history. Where the original command-line flag values or full error output were not preserved, I have not invented them. That distinction is important if you use this as an interview reference.
