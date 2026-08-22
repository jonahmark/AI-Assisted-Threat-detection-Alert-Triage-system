# AI-Assisted Threat Detection & Alert Triage System
**Phase One — Detection & Triage Prototype**

> Mutebi Jonah Mark · S24B23/105 · BSc Computer Science (Software Engineering)  
> Uganda Christian University · Department of Computing & Technology · 2026

---

## What This System Does

1. **Monitors** network traffic data (from benchmark datasets or live Zeek logs)
2. **Detects** anomalous behaviour using Isolation Forest (unsupervised ML)
3. **Classifies** attacks by type using Random Forest and XGBoost
4. **Triages** alerts by severity — Critical / High / Medium / Low
5. **Explains** each alert using SHAP feature importance
6. **Presents** prioritised alerts to a human analyst via a React dashboard

All response decisions remain with the human analyst.

---

## Project Structure

```
ai-soc-triage/
├── data/
│   ├── raw/            ← Download datasets here
│   └── processed/      ← Cleaned data saved here automatically
├── models/             ← Trained model files (.pkl)
├── notebooks/          ← Jupyter notebooks for EDA and training
├── src/
│   ├── preprocessing/  ← Data cleaning and feature engineering
│   ├── detection/      ← Isolation Forest anomaly detector
│   ├── classification/ ← Random Forest + XGBoost classifiers
│   ├── triage/         ← Severity scoring, ATT&CK mapping, SHAP
│   └── api/            ← FastAPI backend
├── frontend/           ← React.js analyst dashboard
├── tests/              ← pytest test suite
├── docs/               ← Architecture diagrams and research docs
├── requirements.txt
├── .env.example
└── README.md
```

---

## Setup (Windows)

### Step 1 — Clone the repository
```bash
git clone https://github.com/mutebi-jonah/ai-soc-triage.git
cd ai-soc-triage
```

### Step 2 — Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Set up environment variables
```bash
copy .env.example .env
```

### Step 5 — Download the NSL-KDD dataset
Go to: https://www.unb.ca/cic/datasets/nsl.html  
Download **KDDTrain+.txt** and **KDDTest+.txt**  
Place both files in: `data/raw/`

### Step 6 — Run the preprocessing pipeline
```bash
python src/preprocessing/preprocess.py
```

### Step 7 — Run EDA notebook
```bash
jupyter notebook notebooks/01_eda.ipynb
```

---

## Datasets

| Dataset | Download Link | Place in |
|---|---|---|
| NSL-KDD | https://www.unb.ca/cic/datasets/nsl.html | `data/raw/` |
| CICIDS 2017 | https://www.unb.ca/cic/datasets/ids-2017.html | `data/raw/` |
| UNSW-NB15 | https://research.unsw.edu.au/projects/unsw-nb15-dataset | `data/raw/` |

---

## Running the System

### Backend (Terminal 1)
```bash
# Activate virtual environment
venv\Scripts\activate

# Run full pipeline in order:
python src/preprocessing/preprocess.py
python src/detection/train_isolation_forest.py
python src/classification/train_classifier.py
python src/triage/triage_engine.py

# Start FastAPI server
uvicorn src.api.main:app --reload
# API now live at: http://localhost:8000
# API docs at:     http://localhost:8000/docs
```

### Frontend (Terminal 2)
```bash
cd frontend
npm install
npm run dev
# Dashboard now live at: http://localhost:3000
```

### Run Tests (Terminal 1)
```bash
pytest tests/ -v
```

### What You'll See
- **http://localhost:8000/docs** — Interactive API documentation (Swagger UI)
- **http://localhost:3000** — Analyst dashboard with:
  - Live alert feed sorted by severity (Critical first)
  - Expandable alert cards with SHAP explanations
  - MITRE ATT&CK tactic/technique mapping per alert
  - Analyst TP/FP verdict buttons
  - Category donut chart + severity bar chart
  - Real-time stats: total alerts, FP rate, reviewed count

---

## Phase Roadmap

| Phase | Focus | Status |
|---|---|---|
| Phase 1 | Detection + Triage + Dashboard | ✅ In Progress |
| Phase 2 | Automated Response Engine | 🔲 Planned |
| Phase 3 | Federated Threat Intelligence | 🔲 Future |
| Phase 4 | Fully Autonomous SOC | 🔲 Future |
