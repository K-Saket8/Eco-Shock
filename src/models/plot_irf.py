
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.api import VAR

# Find the project folders
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "processed"
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Load the prepared data
df = pd.read_csv(
    DATA_DIR / "var_model_data.csv",
    parse_dates=["Date"]
).sort_values("Date")

# Calculate changes in the RBI repo rate
df["repo_rate_change_pp"] = df["repo_rate_pct"].diff()

# Select the variables in the same order used by our model
columns = [
    "repo_rate_change_pp",
    "nifty50_return_pct",
    "nifty_auto_return_pct"
]
model_data = df[columns].dropna()

# Fit the exploratory VAR(1) model
model = VAR(model_data)
fitted = model.fit(1)

# Calculate responses over 10 periods
irf = fitted.irf(10)

# Plot all impulse responses
irf.plot(orth=False)
plt.gcf().suptitle(
    "VAR Impulse Responses: Exploratory Statistical Analysis",
    y=1.02
)
plt.tight_layout()

# Save the graph
output_path = RESULTS_DIR / "var_irf.png"
plt.savefig(output_path, dpi=150, bbox_inches="tight")

print(f"Impulse response graph saved to: {output_path}")

plt.show()

