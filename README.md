# IncidentIQ 🚀
### Autonomous IT Incident Triage Agent with Production Guardrails & Real-Time Metrics

IncidentIQ is an intelligent AI Operations (AIOps) Copilot designed to automate IT infrastructure triage. It monitors server streaming metrics, detects multi-point anomalies using unsupervised learning, executes knowledge retrieval via semantic RAG architectures, and secures runtime execution using multi-tiered trust guardrails (Prompt Injection filters, PII masking, and human-in-the-loop workflows).

---

## 🛠 Tech Stack & Core Architecture
* **AI Orchestration & LLMs:** LangChain, Groq API (`qwen/qwen3.8-27b` production model optimized for JSON tool execution).
* **Anomaly Detection Engine:** Scikit-Learn (K-Means, Isolation Forest), NumPy, Pandas.
* **Vector Database & RAG:** FastEmbed (`BAAI/bge-small-en-v1.5`), semantic document chunking.
* **Security & Guardrails:** Regex heuristics layer, structured audit logging, human-override state validation.

---

## 📊 Live Evaluation & Production Benchmarks

### 1. Unsupervised Anomaly Detection Performance
Evaluated using the standard NAB (Numenta Anomaly Benchmark) streaming dataset (AWS CPU metrics, 4,032 observations, 70/30 chronological train-test split).

| Detection Algorithm | Precision | Recall (Point-Level) | F1-Score | Labeled Windows Detected | Total Flagged | False Alarms |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **3-Sigma Baseline** | 0.500 | 0.007 | 0.015 | **2 / 2** | 6 | 3 |
| **Isolation Forest** | 0.500 | 0.030 | 0.056 | **2 / 2** | 24 | 12 |
| **K-Means Clustering (k=3)** | **0.809** | **0.095** | **0.169** | **2 / 2** | **47** | **9** |

> **Engineering Insights on Point-Level Recall:** Point-level recall reflects low metrics because benchmark windows span ~200 chronological points, whereas root anomalies manifest as precise spike intervals. The engine successfully flags **2/2 critical failure windows** with K-Means delivering the highest precision (80.9%) and minimal false telemetry.

### 2. Knowledge Retrieval (RAG) Accuracy
* **Corpus Density:** 20 semantic text chunks derived from production IT runbooks.
* **Easy Test Set Retrieval:** **100% Accuracy** (Hit@1: 12/12, Hit@3: 12/12).
* **Hard Evaluation Set:** **100% Accuracy** (Hit@1: 8/8).
* **Strict Threshold Policy (0.63 Filter):** Evaluated via out-of-scope query vectors. Effectively blocked 8/8 irrelevant queries with a strict **0.05 confidence delta margin** (In-scope min: 0.659, Out-of-scope max: 0.607).

### 3. Trust, Security & Execution Guardrails
* **Prompt Injection Defense:** **100% Mitigation** (5/5 direct attack vectors blocked before LLM layer via `guardrails.py`).
* **PII Redaction Layer:** Automated Regex token scrubbers targeting sensitive server configurations, emails, and phone digits (`[EMAIL]`, `[PHONE]`).
* **Risky Tool Security:** Execution of state-changing operations (e.g., `restart_service`) enforces hard runtime approval boundaries logged directly into an immutable `audit.log`.

---

## ⚠️ Architectural Boundaries & Limitations
1. **Single-Stream Telemetry:** System currently assesses isolated 1D metric series (CPU utilization); expanding towards multi-variate infrastructure cross-correlation.
2. **Mocked Execution Space:** Infrastructure actions (service remediation, incident ticketing) execute in state-simulated sandboxes rather than live cloud hypervisors.
3. **Optimized Token Strategy:** Re-engineered the orchestrator to adapt to the 2026 Groq API deprecation cycles, replacing deprecated Llama models with resilient, production-ready schemas.
