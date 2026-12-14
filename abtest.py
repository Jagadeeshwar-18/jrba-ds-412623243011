import math
from statistics import NormalDist
import sys
import pandas as pd
from scipy import stats


def load_experiment(path="data/experiment.csv"):
    return pd.read_csv(path)


# AI-assisted (Gemini), checked by me
def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    p1 = p_base
    p2 = p_base + mde
    p_bar = (p1 + p2) / 2
    z_a = NormalDist().inv_cdf(1 - alpha / 2)
    z_b = NormalDist().inv_cdf(power)
    num = z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(
        p1 * (1 - p1) + p2 * (1 - p2)
    )
    return math.ceil((num / mde) ** 2)


def srm_check(n_a, n_b):
    _, p_value = stats.chisquare([n_a, n_b])
    return round(float(p_value), 4)


# AI-assisted (Gemini), checked by me
def proportion_test(conv_a, n_a, conv_b, n_b):
    rate_a = conv_a / n_a
    rate_b = conv_b / n_b
    diff = rate_b - rate_a

    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z = diff / se_pool
    p_value = 2 * (1 - NormalDist().cdf(abs(z)))

    se_unpool = math.sqrt(
        rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b
    )
    ci_low = diff - 1.96 * se_unpool
    ci_high = diff + 1.96 * se_unpool

    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "diff": round(diff, 4),
        "z": round(z, 3),
        "p_value": round(p_value, 4),
        "ci_low": round(ci_low, 4),
        "ci_high": round(ci_high, 4),
    }


def test_groups(df):
    a = df[df["group"] == "A"]
    b = df[df["group"] == "B"]
    return proportion_test(
        int(a["converted"].sum()),
        int(len(a)),
        int(b["converted"].sum()),
        int(len(b)),
    )


def revenue_test(df):
    a = df[df["group"] == "A"]["revenue"]
    b = df[df["group"] == "B"]["revenue"]
    t_stat, p_val = stats.ttest_ind(b, a, equal_var=False)
    return {
        "mean_a": round(float(a.mean()), 2),
        "mean_b": round(float(b.mean()), 2),
        "t": round(float(t_stat), 3),
        "p_value": round(float(p_val), 4),
    }


# AI-assisted (Gemini), checked by me
def segment_report(df, by="device"):
    segments = sorted(df[by].unique())
    k = len(segments)
    rows = []
    for seg in segments:
        sub = df[df[by] == seg]
        a = sub[sub["group"] == "A"]
        b = sub[sub["group"] == "B"]
        res = proportion_test(
            int(a["converted"].sum()),
            int(len(a)),
            int(b["converted"].sum()),
            int(len(b)),
        )
        p_bonf = round(min(1.0, res["p_value"] * k), 4)
        rows.append(
            {
                by: seg,
                "users_a": int(len(a)),
                "users_b": int(len(b)),
                "rate_a_pct": round(res["rate_a"] * 100, 2),
                "rate_b_pct": round(res["rate_b"] * 100, 2),
                "diff_pts": round(res["diff"] * 100, 2),
                "p_value": res["p_value"],
                "p_bonferroni": p_bonf,
            }
        )
    return pd.DataFrame(rows).set_index(by)


# AI-assisted (Gemini), checked by me
def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    path = argv[0] if argv else "data/experiment.csv"
    df = load_experiment(path)

    n_a = int((df["group"] == "A").sum())
    n_b = int((df["group"] == "B").sum())
    srm_p = srm_check(n_a, n_b)
    needed = sample_size_per_group(0.04, 0.008)
    prop = test_groups(df)
    rev = revenue_test(df)
    table = segment_report(df, by="device")

    print(f"Users: A {n_a}, B {n_b} (SRM p-value {srm_p:.4f})")
    print(f"Needed per group for a 0.8-point lift from 4%: {needed}")
    print(
        f"Conversion: A {prop['rate_a'] * 100:.2f}%, B {prop['rate_b'] * 100:.2f}%, "
        f"lift {prop['diff'] * 100:+.2f} points "
        f"(95% CI {prop['ci_low'] * 100:+.2f} to {prop['ci_high'] * 100:+.2f})"
    )
    print(f"z = {prop['z']:.3f}, p-value = {prop['p_value']:.4f}")
    print(
        f"Revenue per user: A Rs {rev['mean_a']:.2f}, B Rs {rev['mean_b']:.2f} "
        f"(Welch p-value {rev['p_value']:.4f})"
    )
    print(table.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
