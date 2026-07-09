# Project Health Reporting Agent
### Zycus Professional Services – Bengaluru

Automated Red/Amber/Green project health reporting for PS implementation projects.

---

## Overview

The Project Health Reporting Agent provides weekly automated RAG status across the Professional Services portfolio, eliminating manual PM chasing.

Input: weekly Excel project plan
Output: RAG status + health score + plain-English reasoning + confidence %

---

## RAG Methodology

Six-pillar weighted framework:

| Signal | Weight | Green | Amber | Red |
|---|---|---|---|---|
| Schedule Slippage | 25% | ≤5% | 5–15% | >15% |
| Budget Burn (CPI) | 20% | ≥0.95 | 0.85–0.95 | <0.85 |
| Milestone Health | 20% | ≥90% on-time | 70–89% | <70% |
| Blockers P0/P1 | 15% | 0 open | 1 open | ≥2 |
| Stakeholder Sentiment | 10% | ≥4.0/5 | 3.0–3.9 | <3.0 |
| Risk Exposure | 10% | ≤1 high | 2–3 | >3 |

Health Score = weighted sum (0–100)
- Green ≥75
- Amber 50–74
- Red <50

Hard Red overrides:
- Critical blocker >14 days
- Critical milestone missed
- Budget overrun >25%
- Stakeholder escalation logged

Full methodology: `docs/RAG_Methodology_OnePager.docx`

---

## System

```
project-health-reporting-agent/
├── config/rag_weights.yaml
├── docs/
├── sample_data/
│   ├── Project_Plan_B.xlsx
│   └── SOP_Project.xlsx
├── src/
│   ├── agent.py
│   ├── data_loader.py
│   ├── rag_engine.py
│   ├── report_generator.py
│   └── monthly_synthesis.py
├── outputs/
│   ├── weekly/
│   └── monthly/Monthly_Executive_Synthesis.pptx
└── requirements.txt
```

Components:
- `data_loader.py` – Excel tolerant parser with missing-data imputation
- `rag_engine.py` – 6-pillar scoring + overrides
- `report_generator.py` – JSON + Markdown output
- `monthly_synthesis.py` – Executive PPT generation (python-pptx)

---

## Current Portfolio – 8 July 2026

**Project Plan B – ACME Manufacturing – S2C Rollout**
- GREEN – 91.0/100 – Confidence 95%
- Schedule 2.7% variance, CPI 1.0, milestones 85.7% on-time, 0 blockers, sentiment 3.8/5

**SOP Project – Globex Procurement Transformation**
- RED – 61.8/100 – Confidence 95%
- Schedule 8.7% behind, 1 critical blocker 11d, CPI 0.95, milestones 42.9%, sentiment 3.4/5
- Overrides: Critical milestone missed / Stakeholder escalation logged

Outputs: `outputs/weekly/`

---

## Monthly Executive Synthesis

`outputs/monthly/Monthly_Executive_Synthesis.pptx` – 7 slides
- Executive Summary
- Trend Analysis
- Emerging Risks
- Project Spotlight
- Insights & Recommendations
- Next Steps

---

## Installation & Run

```
pip install -r requirements.txt
python src/agent.py --all
python src/monthly_synthesis.py
```

Weekly scheduler:
```
python src/agent.py --schedule
# Monday 09:00 IST
```

---

## Configuration

All thresholds in `config/rag_weights.yaml` – weights, RAG cutoffs, override rules, confidence penalties. Tunable per portfolio without code changes.

---

## Data Handling

- Input: .xlsx with sheets: Summary, Milestones, Tasks, Budget, Risks, Stakeholder
- Missing critical field: -15 confidence
- Missing optional field: -5 confidence
- Confidence <60% → Amber floor + “verify with PM” flag
- Defaults: sentiment 3.5, CPI 0.92

---

Zycus Professional Services – Project Health Reporting Agent
Bengaluru – July 2026 – v1.2 – Internal / Confidential
