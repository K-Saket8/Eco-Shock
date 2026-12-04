
import pickle
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.api import VAR

# Load prepared data
file_path = "data/processed/multifactor_var_data.csv"
df = pd.read_csv(file_path)

# Remove first row with unavailable daily changes/returns
df = df.dropna().reset_index(drop=True)

# Model variables (seven factors/market series)
columns = [
    "repo_change",
    "oil_change_pct",
    "fx_change_pct",
    "cpi_change_pct",
    "bond_yield_change_pp",
    "auto_return_pct",
    "nifty50_return_pct",
]

data = df[columns].astype(float)

# Chronological 80% training / 20% testing split
split = int(len(data) * 0.8)
train = data.iloc[:split]
test = data.iloc[split:]

# Standardize using training data only
means = train.mean()
stds = train.std().replace(0, 1)

train_scaled = (train - means) / stds
test_scaled = (test - means) / stds

# Fit a VAR(1) model
model = VAR(train_scaled)
results = model.fit(1)
print("\nVAR stability check:")
print("Stable:", results.is_stable())
print("Model coefficients shape:", results.coefs.shape)

print("VAR model trained.")
print("Training rows:", len(train))
print("Testing rows:", len(test))
print("Variables:", len(columns))
print("Lag order:", results.k_ar)

# Rolling one-step-ahead predictions:
# each prediction uses the actual previous day's values
history = train_scaled.values.tolist()
predictions = []

for i in range(len(test_scaled)):
    forecast = results.forecast(
    y=np.array(history[-results.k_ar:]), steps=1)[0]
    predictions.append(forecast)

    # Add actual observation for next day's one-step prediction
    history.append(test_scaled.iloc[i].values)

# Convert predictions back to original units
predictions = pd.DataFrame(
    predictions,
    columns=columns,
    index=test.index
)

predictions = predictions * stds + means

actual_auto = test["auto_return_pct"]
predicted_auto = predictions["auto_return_pct"]

# Zero-return baseline
zero_predictions = [0] * len(actual_auto)

var_mae = mean_absolute_error(actual_auto, predicted_auto)
zero_mae = mean_absolute_error(actual_auto, zero_predictions)

var_rmse = mean_squared_error(
    actual_auto, predicted_auto
) ** 0.5

zero_rmse = mean_squared_error(
    actual_auto, zero_predictions
) ** 0.5

print("\nNIFTY Auto one-step prediction evaluation")
print(f"VAR MAE:       {var_mae:.4f}")
print(f"Zero baseline: {zero_mae:.4f}")
print(f"VAR RMSE:      {var_rmse:.4f}")
print(f"Zero RMSE:     {zero_rmse:.4f}")

if var_mae < zero_mae:
    print("VAR MAE is better than the zero-return baseline.")
else:
    print("VAR MAE is NOT better than the zero-return baseline.")

# Save model and scaling information
model_file = "results/multifactor_var_model.pkl"

with open(model_file, "wb") as f:
    pickle.dump(
        {
            "model": results,
            "means": means,
            "stds": stds,
            "columns": columns,
        },
        f,
    )

# Save test predictions
prediction_output = pd.DataFrame({
    "Date": df.iloc[split:]["Date"].values,
    "actual_auto_return_pct": actual_auto.values,
    "predicted_auto_return_pct": predicted_auto.values,
})

prediction_output.to_csv(
    "results/multifactor_var_predictions.csv",
    index=False
)

print("\nModel saved to:", model_file)
print("Test predictions saved.")
