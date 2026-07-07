# Project Health RAG Methodology
### Zycus – AI Engineer Intern – Project Health Reporting Agent
**Author:** Mukund N | **Date:** 8 July 2026 | **Version 1.2**

---

**Objective:** Automated, explainable weekly RAG for Professional Services implementation projects, without chasing PMs.

### 1. Signal Framework (6-pillar)

| Pillar | Weight | Source | Green | Amber | Red |
|---|---|---|---|---|---|
| **Schedule Slippage** | 25% | Tasks: Planned vs Actual dates, % complete | ≤5% behind | 5–15% | >15% |
| **Budget Burn** | 20% | Budget: CPI ≥0.95, variance ≤5% | CPI ≥0.95 | 0.85–0.95 | <0.85 |
| **Milestone Health** | 20% | Milestones on-time % | ≥90% on-time | 70–89% | <70% |
| **Blockers** | 15% | Risks/Issues: Open P0/P1 | 0 critical | 1 critical | ≥2 critical |
| **Stakeholder Sentiment** | 10% | Survey 1–5 / Last CSAT | ≥4.0 | 3.0–3.9 | <3.0 |
| **Risk Exposure** | 10% | Open High risks | ≤1 | 2–3 | >3 |

Weighted Health Score = Σ (pillar_score_0-100 × weight)
- **Green: ≥75**
- **Amber: 50–74**
- **Red: <50**

### 2. Hard Red Overrides
Auto-Red irrespective of score, if ANY:
- Critical blocker >14 days aged, unresolved
- Critical milestone missed, no recovery plan
- Budget overrun >25%
- Formal stakeholder escalation logged

Auto-Amber floor: 1 critical blocker open <14d, or stakeholder sentiment 2.5–2.9.

### 3. Calculation Examples
- **Schedule:** Slippage = (Actual days elapsed – Planned)/Planned ×100. Score 100→0 linear 0–25%.
- **Budget:** CPI = EV/AC. Score 100 at CPI≥1.0, 80 at 0.95, 50 at 0.85, 20 below.
- **Milestones:** On-time % ×100.
- **Blockers:** 100 – (n×15) – ageing_penalty.
- **Sentiment:** (score/5)×100.
- **Risk:** 100, 75, 50, 25 tiers.

### 4. Missing Data Handling
- Impute conservative defaults: Sentiment 3.5 Amber, CPI 0.92, 0 blockers with low-confidence flag.
- Missing critical field: –15 confidence.
- Confidence <60% → “Low Confidence – verify with PM” banner, auto-Amber floor.
- Output always includes: score, RAG, top 3 drivers, confidence %, data gaps list.

### 5. Reasoning Output
Plain-English 3-sentence executive brief + bullet drivers:
> “AMBER – 62/100, Medium Confidence 71%. Schedule 12% behind due to UAT delay, 1 critical SSO blocker Day 9, budget healthy CPI 0.96. Recommend unblock SSO in 48h, fast-track UAT.”

### 6. Assumptions
- Weekly Excel project plan input – Zycus PS standard: Summary, Milestones, Tasks, Budget, Risks, Stakeholder sheets.
- Dates ISO, costs INR, sentiment 1–5.
- Professional Services SaaS implementation, 12–20 week cycles.
- PM attests blocker severity.
- No external LLM required – deterministic, auditable, optional LLM narrative polish.

**Why this works for Zycus:** Procurement GenAI PM alignment, explainable to VPs/clients, handles messy PS data, scales to portfolio roll-up. Escalation <24h for Red.
