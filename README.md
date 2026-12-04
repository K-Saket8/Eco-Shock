# EcoShock — Economic Shock Analysis & Decision Support

## Run locally
Open a terminal in this folder and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Workspace
- Overview: latest market and macro snapshot
- Market Intelligence: return comparison, rolling volatility, macro series
- Policy Events: repo-rate event list and descriptive event windows
- Scenario Lab: one-period VAR impulse scenarios vs baseline
- Model & Validation: holdout performance and limitations
- Data Explorer: filter and export integrated data

## Important model note
The current VAR model is exploratory. The project validation file indicates it does not outperform the zero-return benchmark in the current holdout. Scenario outputs should not be interpreted as causal estimates, probabilities, investment advice, or guaranteed forecasts.

The Scenario Lab applies a one-period impulse. Persistent shocks, confidence intervals, Monte Carlo uncertainty, stronger validation, and a broader decision-support layer remain future development work.
