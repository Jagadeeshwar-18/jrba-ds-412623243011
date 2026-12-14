from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    df = pd.read_csv(path, parse_dates=["week_start"])
    df["week_no"] = range(1, len(df) + 1)
    return df


def time_split(df, test_weeks=16):
    train = df.iloc[:-test_weeks].copy()
    test = df.iloc[-test_weeks:].copy()
    return train, test


def fit_model(train, formula=FORMULA):
    return smf.ols(formula, data=train).fit()


# AI-assisted (Gemini), checked by me
def coef_table(results):
    ci = results.conf_int()
    tbl = pd.DataFrame(
        {
            "coef": results.params,
            "ci_low": ci[0],
            "ci_high": ci[1],
            "p_value": results.pvalues,
        }
    )
    return tbl.round(3)


def baseline_forecast(train, test):
    mean_last_8 = float(train["orders"].iloc[-8:].mean())
    return pd.Series(mean_last_8, index=test.index)


def mae(actual, predicted):
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(a - p))), 1)


def mape(actual, predicted):
    a = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(a - p) / np.abs(a)) * 100), 1)


# AI-assisted (Gemini), checked by me
def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    row = pd.DataFrame(
        [
            {
                "week_no": week_no,
                "festival": festival,
                "ad_spend_k": ad_spend_k,
                "discount_pct": discount_pct,
            }
        ]
    )
    frame = results.get_prediction(row).summary_frame(alpha=0.05)
    return (
        int(round(float(frame["mean"].iloc[0]))),
        int(round(float(frame["obs_ci_lower"].iloc[0]))),
        int(round(float(frame["obs_ci_upper"].iloc[0]))),
    )


# AI-assisted (Gemini), checked by me
def main(argv=None):
    df = load_weekly("data/weekly_orders.csv")
    train, test = time_split(df, test_weeks=16)

    model = fit_model(train, FORMULA)
    no_fest = fit_model(train, NO_FESTIVAL)

    test_pred = model.predict(test)
    base_pred = baseline_forecast(train, test)

    print(f"Train weeks: {len(train)}, Test weeks: {len(test)}")
    print(f"R-squared: {model.rsquared:.3f}")
    print(coef_table(model).to_string())
    print(
        f"Test MAE - model: {mae(test['orders'], test_pred):.1f}, "
        f"baseline: {mae(test['orders'], base_pred):.1f}"
    )
    print(
        f"Test MAPE - model: {mape(test['orders'], test_pred):.1f}%, "
        f"baseline: {mape(test['orders'], base_pred):.1f}%"
    )
    print(f"NO_FESTIVAL ad_spend_k coef: {no_fest.params['ad_spend_k']:.3f}")

    full_model = fit_model(df, FORMULA)
    pongal = what_if(full_model, week_no=107, festival=1, ad_spend_k=25, discount_pct=15)
    print(f"Pongal 2026 forecast (forecast, low, high): {pongal}")

    out_dir = Path("out")
    out_dir.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df["week_start"], df["orders"], label="Actual orders", linewidth=1.8)
    ax.plot(test["week_start"], test_pred, label="Model forecast", linestyle="--", marker="o", markersize=4)
    ax.plot(test["week_start"], base_pred, label="Baseline (last 8w mean)", linestyle=":")
    ax.set_title("Weekly Orders: Actual vs Model Forecast & Baseline")
    ax.set_xlabel("Week Start")
    ax.set_ylabel("Orders")
    ax.legend()
    plt.tight_layout()
    fig.savefig(out_dir / "forecast.png", dpi=150)
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
