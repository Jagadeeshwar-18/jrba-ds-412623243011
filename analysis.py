from pathlib import Path
import sqlite3
import sys
import matplotlib.pyplot as plt
import pandas as pd


def load_raw(path="data/orders.csv"):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


# AI-assisted (Gemini), checked by me
def clean_orders(raw):
    df = raw.copy()

    # R1: Strip leading and trailing spaces from every value
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2: category in Title case, payment in UPPER case
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3: unit_price as int (remove "Rs" and commas)
    df["unit_price"] = (
        df["unit_price"]
        .str.replace("Rs", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(int)
    )

    # R4: order_date as pandas datetime (YYYY-MM-DD or DD-MM-YYYY)
    d_iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    d_dmy = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")
    df["order_date"] = d_iso.fillna(d_dmy)

    # R5: delivered_late and returned as 1 / 0
    df["delivered_late"] = (df["delivered_late"].str.lower() == "yes").astype(int)
    df["returned"] = (df["returned"].str.lower() == "yes").astype(int)

    # R6: Drop repeated order_id rows, keeping the first
    df = df.drop_duplicates(subset=["order_id"], keep="first")

    # R7: quantity >= 1 (drop empty, 0, or negative), then int
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    df = df[qty.notna() & (qty >= 1)].copy()
    df["quantity"] = df["quantity"].astype(int)

    # R8: Add revenue = quantity * unit_price (int), original column order + revenue, reset index
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype(int)
    cols = list(raw.columns) + ["revenue"]
    return df[cols].reset_index(drop=True)


# AI-assisted (Gemini), checked by me
def kpis(df):
    orders = int(len(df))
    customers = int(df["customer_id"].nunique())
    revenue = int(df["revenue"].sum())
    aov = round(revenue / orders, 2)
    cust_counts = df["customer_id"].value_counts()
    repeat_customer_pct = round(float((cust_counts >= 2).sum()) / customers * 100, 1)
    late_pct = round(float(df["delivered_late"].mean()) * 100, 1)
    return_pct = round(float(df["returned"].mean()) * 100, 1)
    return {
        "orders": orders,
        "customers": customers,
        "revenue": revenue,
        "aov": aov,
        "repeat_customer_pct": repeat_customer_pct,
        "late_pct": late_pct,
        "return_pct": return_pct,
    }


def late_rate_table(df):
    zones = ["Tamil Nadu", "Other South", "Rest of India"]
    tbl = (
        df.pivot_table(
            index="courier", columns="zone", values="delivered_late", aggfunc="mean"
        )
        * 100
    )
    tbl["All"] = df.groupby("courier")["delivered_late"].mean() * 100
    return tbl[zones + ["All"]].sort_index().round(1)


def run_queries(df, sql_path="queries.sql"):
    """Load df into an in-memory SQLite table called orders and run every '-- name:' query in sql_path."""
    con = sqlite3.connect(":memory:")
    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)
    results, name, lines = {}, None, []
    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)
    con.close()
    return results


# AI-assisted (Gemini), checked by me
def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    path = argv[0] if argv else "data/orders.csv"

    raw = load_raw(path)
    df = clean_orders(raw)
    k = kpis(df)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {k['orders']}")
    print(f"Revenue: Rs {k['revenue']}")
    print(f"Average order value: Rs {k['aov']:.2f}")
    print(f"Repeat customers: {k['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {k['late_pct']:.1f}%")

    out_dir = Path("out")
    out_dir.mkdir(exist_ok=True)

    csv_df = df.copy()
    csv_df["order_date"] = csv_df["order_date"].dt.strftime("%Y-%m-%d")
    csv_df.to_csv(out_dir / "orders_clean.csv", index=False)

    sql_results = run_queries(df)

    monthly = sql_results["monthly_summary"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(monthly["month"], monthly["revenue"])
    ax.set_title("Monthly Revenue (2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    fig.savefig(out_dir / "monthly_revenue.png", dpi=150)
    plt.close(fig)

    late_tbl = late_rate_table(df)
    ax = late_tbl.T.plot(kind="bar", figsize=(8, 4.5))
    ax.set_title("Late Delivery % by Zone and Courier")
    ax.set_xlabel("Zone")
    ax.set_ylabel("Late Delivery (%)")
    plt.xticks(rotation=0)
    plt.tight_layout()
    ax.get_figure().savefig(out_dir / "late_by_courier.png", dpi=150)
    plt.close(ax.get_figure())

    return 0


if __name__ == "__main__":
    sys.exit(main())
