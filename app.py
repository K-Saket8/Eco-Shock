from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "processed"
RESULTS_DIR = ROOT / "results"

st.set_page_config(
    page_title="EcoShock | Economic Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Data ----------

@st.cache_data
def load_market_data():
    path = DATA_DIR / "auto_rbi_nifty50_oil_fx_cpi_bond_integrated.csv"
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    return df

@st.cache_data
def load_scenario_data():
    path = DATA_DIR / "multifactor_var_data.csv"
    df = pd.read_csv(path, parse_dates=["Date"])
    return df.sort_values("Date").reset_index(drop=True)

@st.cache_data
def load_policy_events():
    path = DATA_DIR / "rbi_policy_events_verified.csv"
    if not path.exists():
        return pd.DataFrame()
    events = pd.read_csv(path)
    if "effective_date" in events:
        events["effective_date"] = pd.to_datetime(events["effective_date"], errors="coerce")
    if "announcement_date" in events:
        events["announcement_date"] = pd.to_datetime(events["announcement_date"], errors="coerce")
    return events

def fmt_pct(value, digits=2):
    return f"{value:+.{digits}f}%"

try:
    df = load_market_data()
    scenario_data = load_scenario_data()
    policy_events = load_policy_events()
except Exception as exc:
    st.error(f"Could not load project data: {exc}")
    st.stop()

if df.empty:
    st.error("The integrated market dataset is empty.")
    st.stop()

# ---------- Sidebar ----------

with st.sidebar:
    st.markdown("## 📈 EcoShock")
    st.caption("Economic Shock Analysis & Decision Support")
    page = st.radio(
        "Workspace",
        [
            "Overview",
            "Market Intelligence",
            "Policy Events",
            "Scenario Lab",
            "Model & Validation",
            "Data Explorer",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Research prototype • India market focus")
    st.caption(f"Data window: {df['Date'].min():%d %b %Y} – {df['Date'].max():%d %b %Y}")

st.title(page)
st.caption("Explore macroeconomic conditions, market behaviour, and hypothetical scenarios.")

# ---------- Overview ----------

if page == "Overview":
    st.markdown("### India macro-market snapshot")
    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("NIFTY Auto", f"{latest['Close']:,.2f}", fmt_pct(latest.get("daily_return_pct", np.nan)))
    c2.metric("NIFTY 50", f"{latest['nifty50_close']:,.2f}", fmt_pct(latest.get("nifty50_return_pct", np.nan)))
    c3.metric("Repo rate", f"{latest['repo_rate_pct']:.2f}%")
    c4.metric("USD / INR", f"{latest['USD_INR_Rate']:.2f}" if pd.notna(latest.get("USD_INR_Rate")) else "—")

    st.divider()
    left, right = st.columns([1.6, 1])
    with left:
        st.markdown("#### Relative market performance")
        perf = df[["Date", "Close", "nifty50_close"]].dropna().copy()
        perf = perf.set_index("Date")
        perf = perf / perf.iloc[0] * 100
        perf.columns = ["NIFTY Auto", "NIFTY 50"]
        st.line_chart(perf, height=320)
        st.caption("Both indices rebased to 100 at the start of the available data window.")
    with right:
        st.markdown("#### Latest macro indicators")
        macro_rows = [
            ("Crude oil (OPEC basket)", "OPEC_Basket_USD_per_Barrel", "USD / barrel"),
            ("CPI index", "India_CPI_Index", "index"),
            ("10Y bond yield", "India_10Y_Bond_Yield_Pct", "%"),
        ]
        for label, col, unit in macro_rows:
            value = latest.get(col, np.nan)
            shown = f"{value:,.2f} {unit}" if pd.notna(value) else "Not available"
            st.metric(label, shown)
        st.markdown("#### Data coverage")
        st.metric("Trading observations", f"{len(df):,}")
        st.metric("Policy-rate events", f"{len(policy_events):,}")
    st.info("This workspace is for historical analysis and scenario exploration. Model outputs are estimates, not causal findings or investment advice.")

# ---------- Market Intelligence ----------

elif page == "Market Intelligence":
    st.markdown("### Explore market behaviour")
    min_date, max_date = df["Date"].min().date(), df["Date"].max().date()
    d1, d2 = st.date_input("Analysis window", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    view = df[(df["Date"].dt.date >= d1) & (df["Date"].dt.date <= d2)].copy()
    if view.empty:
        st.warning("No observations in this date range.")
        st.stop()

    returns = view[["Date", "daily_return_pct", "nifty50_return_pct"]].dropna().set_index("Date")
    returns.columns = ["NIFTY Auto", "NIFTY 50"]
    a, b, c = st.columns(3)
    a.metric("Auto average daily return", fmt_pct(returns["NIFTY Auto"].mean(), 3))
    b.metric("NIFTY 50 average daily return", fmt_pct(returns["NIFTY 50"].mean(), 3))
    corr = returns.corr().iloc[0, 1] if len(returns) > 1 else np.nan
    c.metric("Daily return correlation", f"{corr:.3f}" if pd.notna(corr) else "—")

    tab1, tab2, tab3 = st.tabs(["Daily returns", "Rolling risk", "Macro indicators"])
    with tab1:
        st.line_chart(returns, height=350)
        st.caption("Daily percentage returns can be noisy; compare patterns rather than interpreting individual moves as causes.")
    with tab2:
        window = st.slider("Rolling window (trading days)", 10, 90, 30, 5)
        rolling = returns.rolling(window).std() * np.sqrt(252)
        rolling.columns = ["NIFTY Auto annualized volatility", "NIFTY 50 annualized volatility"]
        st.line_chart(rolling, height=350)
        st.caption("Annualized rolling standard deviation of daily returns; a descriptive risk measure.")
    with tab3:
        available = [c for c in ["repo_rate_pct", "OPEC_Basket_USD_per_Barrel", "USD_INR_Rate", "India_CPI_Index", "India_10Y_Bond_Yield_Pct"] if c in view.columns]
        selected = st.multiselect("Indicators", available, default=available[:3])
        if selected:
            st.line_chart(view.set_index("Date")[selected], height=350)
        else:
            st.info("Choose at least one indicator.")

# ---------- Policy Events ----------

elif page == "Policy Events":
    st.markdown("### RBI repo-rate event timeline")
    if policy_events.empty:
        st.warning("No verified policy event file was found.")
    else:
        events = policy_events.copy()
        if "repo_rate_change_pp" in events:
            events = events[events["repo_rate_change_pp"].notna() & (events["repo_rate_change_pp"] != 0)]
        st.metric("Recorded repo-rate changes", len(events))
        st.dataframe(events, use_container_width=True, hide_index=True)
        st.markdown("#### Market movement around an event")
        if "effective_date" in events:
            choices = events["effective_date"].dropna().dt.strftime("%Y-%m-%d").tolist()
            if choices:
                selected_date = st.selectbox("Select effective date", choices)
                event_date = pd.Timestamp(selected_date)
                window = st.slider("Window around event (trading observations)", 3, 20, 5)
                market = df[["Date", "daily_return_pct", "nifty50_return_pct", "repo_rate_pct"]].copy()
                market["Date"] = pd.to_datetime(market["Date"])
                idx = (market["Date"] - event_date).abs().idxmin()
                start, end = max(0, idx-window), min(len(market), idx+window+1)
                around = market.iloc[start:end].copy()
                around["Days from effective date"] = np.arange(start, end) - idx
                around = around.set_index("Days from effective date")
                st.line_chart(around[["daily_return_pct", "nifty50_return_pct"]], height=300)
                st.dataframe(around.reset_index(), use_container_width=True, hide_index=True)
                st.caption("Descriptive event window only. This simple window does not isolate the policy decision from other market news.")

# ---------- Scenario Lab ----------

elif page == "Scenario Lab":
    st.markdown("### Stress-test a hypothetical macroeconomic change")
    st.write("Set one or more shocks. The model applies them as a one-period impulse and traces the VAR response relative to an unchanged baseline.")
    with st.form("scenario_form"):
        lcol, rcol = st.columns(2)
        with lcol:
            oil = st.number_input("Crude oil price change (%)", -100.0, 200.0, 0.0, 5.0)
            repo = st.number_input("Repo rate change (percentage points)", -5.0, 5.0, 0.0, 0.25)
            fx = st.number_input("USD/INR change (%)", -50.0, 50.0, 0.0, 1.0)
        with rcol:
            cpi = st.number_input("CPI change (%)", -20.0, 20.0, 0.0, 0.5)
            bond = st.number_input("10Y bond yield change (percentage points)", -5.0, 5.0, 0.0, 0.25)
            horizon = st.slider("Forecast horizon (trading days)", 1, 30, 10)
        submitted = st.form_submit_button("Run scenario", type="primary", use_container_width=True)

    if submitted:
        shocks = {}
        if oil: shocks["oil_change_pct"] = oil
        if repo: shocks["repo_change"] = repo
        if fx: shocks["fx_change_pct"] = fx
        if cpi: shocks["cpi_change_pct"] = cpi
        if bond: shocks["bond_yield_change_pp"] = bond
        if not shocks:
            st.warning("Enter at least one non-zero shock.")
        else:
            try:
                from src.simulate_shock import simulate_shock
                result = simulate_shock(shocks, days=horizon)
                first = result.iloc[0]
                last = result.iloc[-1]
                auto_imp = first["Auto Impact (percentage points)"]
                nifty_imp = first["NIFTY 50 Impact (percentage points)"]
                total_auto = result["Auto Impact (percentage points)"].sum()
                total_nifty = result["NIFTY 50 Impact (percentage points)"].sum()
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Day 1 · NIFTY Auto", f"{auto_imp:+.3f} pp")
                m2.metric("Day 1 · NIFTY 50", f"{nifty_imp:+.3f} pp")
                m3.metric(f"Cumulative {horizon}d · Auto", f"{total_auto:+.3f} pp")
                m4.metric(f"Cumulative {horizon}d · NIFTY 50", f"{total_nifty:+.3f} pp")
                st.markdown("#### Response path vs baseline")
                chart = result.set_index("Day")[["Auto Impact (percentage points)", "NIFTY 50 Impact (percentage points)"]]
                st.line_chart(chart, height=350)
                st.markdown("#### Scenario details")
                st.dataframe(result, use_container_width=True, hide_index=True)
                with st.expander("Interpretation"):
                    leader = "NIFTY Auto" if abs(auto_imp) > abs(nifty_imp) else "NIFTY 50" if abs(nifty_imp) > abs(auto_imp) else "both indices equally"
                    st.write(f"The model's Day 1 response is {auto_imp:+.3f} percentage points for NIFTY Auto and {nifty_imp:+.3f} percentage points for NIFTY 50.")
                    st.write(f"The larger absolute Day 1 response is in {leader}.")
                    st.write(f"By day {horizon}, the response relative to baseline is {last['Auto Impact (percentage points)']:+.4f} pp for NIFTY Auto and {last['NIFTY 50 Impact (percentage points)']:+.4f} pp for NIFTY 50.")
                st.warning("These are model-based impulse responses from a historical VAR, not causal estimates, probabilities, or guaranteed forecasts. The current model has not beaten a zero-return benchmark in validation.")
            except Exception as exc:
                st.error(f"Scenario failed: {exc}")

# ---------- Model & Validation ----------

elif page == "Model & Validation":
    st.markdown("### Model transparency")
    st.write("The current engine is a seven-variable VAR(1): repo change, oil change, USD/INR change, CPI change, 10-year yield change, NIFTY Auto return, and NIFTY 50 return.")
    pred_path = RESULTS_DIR / "multifactor_var_predictions.csv"
    if pred_path.exists():
        pred = pd.read_csv(pred_path)
        actual = pred["actual_auto_return_pct"]
        predicted = pred["predicted_auto_return_pct"]
        mae = float(np.mean(np.abs(actual-predicted)))
        rmse = float(np.sqrt(np.mean((actual-predicted)**2)))
        zero_mae = float(np.mean(np.abs(actual)))
        zero_rmse = float(np.sqrt(np.mean(actual**2)))
        cols = st.columns(4)
        cols[0].metric("VAR MAE", f"{mae:.4f}")
        cols[1].metric("Zero baseline MAE", f"{zero_mae:.4f}")
        cols[2].metric("VAR RMSE", f"{rmse:.4f}")
        cols[3].metric("Zero baseline RMSE", f"{zero_rmse:.4f}")
        st.markdown("#### Actual vs predicted NIFTY Auto returns")
        chart = pred[["actual_auto_return_pct", "predicted_auto_return_pct"]].copy()
        chart.columns = ["Actual", "VAR prediction"]
        st.line_chart(chart, height=300)
        st.caption("Chronological holdout with rolling one-step predictions. The baseline predicts zero daily return.")
        if mae >= zero_mae:
            st.error("Validation: the VAR does not outperform the zero-return baseline on MAE. Treat scenario outputs as exploratory.")
        else:
            st.success("Validation: VAR MAE is lower than the zero-return baseline on this holdout. This does not establish causal validity.")
    else:
        st.warning("Prediction validation file not found.")
    st.markdown("#### Model assumptions & limitations")
    st.markdown("""
- Linear relationships and one lag (VAR(1)).
- Historical relationships may change during unusual economic conditions.
- CPI and bond-yield changes are low-frequency indicators mapped onto daily observations in the prepared dataset.
- A shock is currently treated as a one-period impulse; a persistent shock mode is not yet implemented.
- No confidence intervals or Monte Carlo uncertainty bands are included yet.
""")
    irf_path = RESULTS_DIR / "var_irf.png"
    if irf_path.exists():
        with st.expander("Earlier VAR impulse-response figure"):
            st.image(str(irf_path), use_container_width=True)
            st.caption("This figure belongs to the earlier model specification, not the current seven-variable VAR.")

# ---------- Data Explorer ----------

elif page == "Data Explorer":
    st.markdown("### Inspect the integrated dataset")
    st.caption("Use filters to inspect records and download a working extract.")
    start, end = st.date_input(
        "Date range",
        value=(df["Date"].min().date(), df["Date"].max().date()),
        min_value=df["Date"].min().date(),
        max_value=df["Date"].max().date(),
        key="explorer_dates",
    )
    filtered = df[(df["Date"].dt.date >= start) & (df["Date"].dt.date <= end)]
    search = st.text_input("Filter columns by name", placeholder="e.g. repo, oil, yield")
    cols = [c for c in filtered.columns if search.lower() in c.lower()] if search else list(filtered.columns)
    st.dataframe(filtered[cols], use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered CSV",
        filtered[cols].to_csv(index=False).encode("utf-8"),
        file_name="ecoshock_data.csv",
        mime="text/csv",
        use_container_width=True,
    )
