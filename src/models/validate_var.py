
from pathlib import Path
import pandas as pd
from statsmodels.tsa.api import VAR

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"

# Load the same data used to fit the VAR.
df = pd.read_csv(
    DATA_DIR / "var_model_data.csv",
    parse_dates=["Date"]
).sort_values("Date")

df["repo_rate_change_pp"] = df["repo_rate_pct"].diff()

model_data = df[
    [
        "repo_rate_change_pp",
        "nifty50_return_pct",
        "nifty_auto_return_pct"
    ]
].dropna()

# Refit the same exploratory one-lag VAR.
model = VAR(model_data)
fitted = model.fit(1)

print("VAR VALIDATION")
print("-" * 40)

# Check model stability.
print("Is the VAR stable?", fitted.is_stable())
print("VAR roots:", fitted.roots)

print("\nInverse roots:")
print(fitted.roots)

# Check residual autocorrelation.
# Null hypothesis: no residual autocorrelation up to the tested lag.
test_lags = 5
test = fitted.test_whiteness(
    nlags=test_lags,
    adjusted=True
)

print("\nResidual autocorrelation test")
print(test.summary())

print("\nInterpretation:")
print("- Stable VAR: required for standard impulse-response analysis.")
print("- Whiteness-test p-value above 0.05: no evidence of")
print("  residual autocorrelation up to the tested lag.")
print("- These checks do not establish causal identification.")
