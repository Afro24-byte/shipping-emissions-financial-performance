# Maritime Transition Intelligence
## Python Scoring Engine Architecture v1.0

### Objective

Transform KPI-level assessments into company-level transition readiness rankings through a scalable scoring architecture.

---

### Layer 1 — Raw KPI Score

Original KPI assessment score (0–10).

---

### Layer 2 — Reliability Adjustment

Adjusts KPI scores based on data quality and comparability.

---

### Layer 3 — Transition Momentum Adjustment

Rewards positive transition trajectory and future readiness.

---

### Layer 4 — Adjusted KPI Score

Adjusted KPI Score =
Raw KPI Score
+ Reliability Adjustment
+ Transition Momentum Adjustment

---

### Layer 5 — Transition Category Score

Aggregates KPI scores within each transition category:

- Environmental Efficiency
- Fleet Transition
- Fuel Transition
- Operational Optimization
- Regulatory Readiness
- Strategic Readiness
- Transition Investment

### Category Scoring Methodology

Each KPI Category may contain a different number of underlying KPIs.

To prevent categories with more KPIs from dominating the final score, the engine applies a two-stage aggregation process:

Step 1:
Calculate the average Adjusted Final Score for each Transition Category.

Examples:

* Environmental Efficiency = average of 6 KPIs
* Fleet Transition = average of 2 KPIs
* Fuel Transition = average of 1 KPI

Step 2:
Apply category weights to generate the overall Transition Readiness Score.

This approach ensures that all Transition Categories contribute according to their strategic importance rather than the number of KPIs they contain.

Formula:

Category Score
= Average(Adjusted KPI Scores)

Transition Readiness Score
= Σ(Category Score × Category Weight)


---

### Layer 6 — Transition Readiness Score

Weighted aggregation of transition category scores.

---

### Layer 7 — Company Ranking

Ranks companies by overall transition readiness score.

---

## Category Weights

Environmental Efficiency: 20%

Fleet Transition: 20%

Fuel Transition: 15%

Operational Optimization: 10%

Regulatory Readiness: 10%

Strategic Readiness: 15%

Transition Investment: 10%

Total: 100%

---

### Design Principle

The Python Scoring Engine preserves the original Maritime Transition Intelligence Framework methodology while introducing a scalable analytical architecture capable of supporting additional companies, years, and future scenario analysis.

The framework prioritizes methodological consistency, transparency, and executive-level interpretability over algorithmic complexity.


### Future Scalability

- Additional companies
- Additional years
- Scenario analysis
- Sensitivity analysis
- Automated benchmarking