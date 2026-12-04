from pathlib import Path
import pickle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "results" / "multifactor_var_model.pkl"


def load_var_model():
    """Load the fitted VAR and its training-only scaling parameters."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"VAR model file not found: {MODEL_PATH}")
    with MODEL_PATH.open("rb") as file:
        saved = pickle.load(file)
    required = {"model", "means", "stds", "columns"}
    missing = required.difference(saved)
    if missing:
        raise ValueError(f"Saved model is missing keys: {sorted(missing)}")
    return saved


def simulate_shock(shocks, days=10):
    """
    Simulate a one-period macroeconomic impulse against a zero-change baseline.

    Each user shock is interpreted in the original units of its model variable
    (e.g. oil_change_pct=20 means a +20% oil-price change). The impulse is
    standardized as delta / training_std because the baseline is standardized
    zero (the training mean), not as (delta - training_mean) / training_std.
    """
    if not isinstance(shocks, dict) or not shocks:
        raise ValueError("Provide at least one non-zero shock as a dictionary.")
    if not isinstance(days, int) or days < 1 or days > 90:
        raise ValueError("days must be an integer from 1 to 90.")

    saved = load_var_model()
    model = saved["model"]
    means = saved["means"]
    stds = saved["stds"]
    columns = list(saved["columns"])

    auto_index = columns.index("auto_return_pct")
    nifty_index = columns.index("nifty50_return_pct")

    baseline_start = np.zeros(len(columns), dtype=float)
    shock_start = baseline_start.copy()

    for variable, shock_value in shocks.items():
        if variable not in columns:
            raise ValueError(f"Unknown shock variable: {variable}")
        try:
            shock_value = float(shock_value)
        except (TypeError, ValueError):
            raise ValueError(f"Shock for {variable} must be numeric.")
        if not np.isfinite(shock_value):
            raise ValueError(f"Shock for {variable} must be finite.")

        index = columns.index(variable)
        scale = float(stds[variable])
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError(f"Invalid training standard deviation for {variable}.")
        # A scenario is a change from baseline, so standardize the delta itself.
        shock_start[index] = shock_value / scale

    def forecast_path(starting_point):
        history = [starting_point]
        path = []
        for day in range(1, days + 1):
            forecast = model.forecast(
                y=np.asarray(history[-model.k_ar:], dtype=float),
                steps=1,
            )[0]
            history.append(forecast)
            original = forecast * stds.to_numpy() + means.to_numpy()
            path.append([day, original[auto_index], original[nifty_index]])

        return pd.DataFrame(
            path,
            columns=["Day", "NIFTY Auto Return (%)", "NIFTY 50 Return (%)"],
        )

    baseline = forecast_path(baseline_start)
    scenario = forecast_path(shock_start)
    output = scenario.copy()
    output["Baseline Auto Return (%)"] = baseline["NIFTY Auto Return (%)"]
    output["Baseline NIFTY 50 Return (%)"] = baseline["NIFTY 50 Return (%)"]
    output["Auto Impact (percentage points)"] = (
        scenario["NIFTY Auto Return (%)"] - baseline["NIFTY Auto Return (%)"]
    )
    output["NIFTY 50 Impact (percentage points)"] = (
        scenario["NIFTY 50 Return (%)"] - baseline["NIFTY 50 Return (%)"]
    )
    output["Cumulative Auto Impact (percentage points)"] = (
        output["Auto Impact (percentage points)"].cumsum()
    )
    output["Cumulative NIFTY 50 Impact (percentage points)"] = (
        output["NIFTY 50 Impact (percentage points)"].cumsum()
    )
    return output


if __name__ == "__main__":
    result = simulate_shock({"oil_change_pct": 20}, days=10)
    print(result.to_string(index=False))
