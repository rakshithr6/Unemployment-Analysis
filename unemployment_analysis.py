import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.gridspec as gridspec
import seaborn as sns
import warnings
import os

warnings.filterwarnings("ignore")

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams.update({
    "figure.facecolor": "#0f0f1a",
    "axes.facecolor": "#1a1a2e",
    "axes.edgecolor": "#444466",
    "axes.labelcolor": "#e0e0ff",
    "xtick.color": "#aaaacc",
    "ytick.color": "#aaaacc",
    "text.color": "#e0e0ff",
    "grid.color": "#2a2a4a",
    "grid.alpha": 0.5,
    "font.family": "DejaVu Sans",
    "axes.titleweight": "bold",
    "axes.titlesize": 13,
    "axes.labelsize": 11,
})

PALETTE_MAIN   = ["#7b61ff", "#ff6b9d", "#00d4ff", "#ffd166", "#06d6a0", "#ef476f"]
PALETTE_RURAL  = "#06d6a0"
PALETTE_URBAN  = "#ff6b9d"
COVID_COLOR    = "#ff4757"
PRE_COLOR      = "#7b61ff"

def load_and_clean(path):
    df = pd.read_csv(path, skipinitialspace=True)
    df.columns = df.columns.str.strip()
    df = df.dropna(subset=["Region"])
    df = df[df["Region"].str.strip() != ""]

    col_map = {
        "Estimated Unemployment Rate (%)": "Unemployment_Rate",
        "Estimated Employed": "Employed",
        "Estimated Labour Participation Rate (%)": "Labour_Participation_Rate",
    }
    df = df.rename(columns=col_map)

    df["Region"] = df["Region"].str.strip()
    df["Area"]   = df["Area"].str.strip()
    df["Date"]   = pd.to_datetime(df["Date"].str.strip(), format="%d-%m-%Y", dayfirst=True)

    df["Unemployment_Rate"]        = pd.to_numeric(df["Unemployment_Rate"], errors="coerce")
    df["Employed"]                 = pd.to_numeric(df["Employed"], errors="coerce")
    df["Labour_Participation_Rate"]= pd.to_numeric(df["Labour_Participation_Rate"], errors="coerce")

    df = df.dropna(subset=["Unemployment_Rate"])
    df = df.sort_values("Date").reset_index(drop=True)

    df["Year"]  = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    df["Period"] = df["Date"].dt.to_period("M")

    df["Covid_Period"] = df["Date"].apply(
        lambda d: "Lockdown\n(Apr-May 2020)" if (d.year == 2020 and d.month in [4, 5])
        else ("Post-Lockdown\n(Jun-Dec 2020)" if (d.year == 2020 and d.month >= 6)
              else "Pre-COVID\n(May 2019 - Mar 2020)")
    )
    return df


def fig_savefig(fig, name):
    path = os.path.join(OUTPUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"  Saved → {path}")


def plot_national_trend(df):
    monthly = (
        df.groupby("Date")["Unemployment_Rate"]
        .mean()
        .reset_index()
        .sort_values("Date")
    )
    monthly["MA3"] = monthly["Unemployment_Rate"].rolling(3, center=True).mean()

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    lockdown_start = pd.Timestamp("2020-03-25")
    lockdown_end   = pd.Timestamp("2020-06-01")
    ax.axvspan(lockdown_start, lockdown_end, alpha=0.18, color=COVID_COLOR, label="COVID Lockdown Period")

    ax.plot(monthly["Date"], monthly["Unemployment_Rate"],
            color="#444466", linewidth=1.2, alpha=0.6)
    ax.plot(monthly["Date"], monthly["MA3"],
            color="#7b61ff", linewidth=2.8, label="3-Month Moving Avg")

    ax.fill_between(monthly["Date"], monthly["MA3"], alpha=0.12, color="#7b61ff")

    peak_row = monthly.loc[monthly["Unemployment_Rate"].idxmax()]
    ax.annotate(
        f"  Peak: {peak_row['Unemployment_Rate']:.1f}%\n  {peak_row['Date'].strftime('%b %Y')}",
        xy=(peak_row["Date"], peak_row["Unemployment_Rate"]),
        xytext=(peak_row["Date"] + pd.DateOffset(months=1), peak_row["Unemployment_Rate"] - 3),
        color=COVID_COLOR, fontsize=9,
        arrowprops=dict(arrowstyle="->", color=COVID_COLOR, lw=1.4),
    )

    ax.set_title("National Average Unemployment Rate — Monthly Trend (2019–2020)", pad=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Avg. Unemployment Rate (%)")
    ax.legend(facecolor="#1a1a2e", edgecolor="#444466")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig_savefig(fig, "01_national_trend.png")


def plot_rural_vs_urban(df):
    grp = (
        df.groupby(["Date", "Area"])["Unemployment_Rate"]
        .mean()
        .reset_index()
        .sort_values("Date")
    )
    rural = grp[grp["Area"] == "Rural"]
    urban = grp[grp["Area"] == "Urban"]

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    lockdown_start = pd.Timestamp("2020-03-25")
    lockdown_end   = pd.Timestamp("2020-06-01")
    ax.axvspan(lockdown_start, lockdown_end, alpha=0.18, color=COVID_COLOR, label="COVID Lockdown")

    ax.plot(rural["Date"], rural["Unemployment_Rate"], color=PALETTE_RURAL,
            linewidth=2.4, label="Rural", marker="o", markersize=3.5, markevery=3)
    ax.fill_between(rural["Date"], rural["Unemployment_Rate"], alpha=0.1, color=PALETTE_RURAL)

    ax.plot(urban["Date"], urban["Unemployment_Rate"], color=PALETTE_URBAN,
            linewidth=2.4, label="Urban", marker="s", markersize=3.5, markevery=3)
    ax.fill_between(urban["Date"], urban["Unemployment_Rate"], alpha=0.1, color=PALETTE_URBAN)

    ax.set_title("Rural vs Urban Unemployment Rate Over Time", pad=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Avg. Unemployment Rate (%)")
    ax.legend(facecolor="#1a1a2e", edgecolor="#444466")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig_savefig(fig, "02_rural_vs_urban.png")


def plot_covid_impact_bar(df):
    period_avg = (
        df.groupby("Covid_Period")["Unemployment_Rate"]
        .mean()
        .reindex(["Pre-COVID\n(May 2019 - Mar 2020)",
                  "Lockdown\n(Apr-May 2020)",
                  "Post-Lockdown\n(Jun-Dec 2020)"])
        .reset_index()
    )
    period_avg.columns = ["Period", "Avg_Rate"]

    colors = [PRE_COLOR, COVID_COLOR, "#ffd166"]

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    bars = ax.bar(period_avg["Period"], period_avg["Avg_Rate"],
                  color=colors, edgecolor="#0f0f1a", linewidth=1.2, width=0.5)

    for bar, val in zip(bars, period_avg["Avg_Rate"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
                f"{val:.1f}%", ha="center", va="bottom", fontsize=11,
                fontweight="bold", color="#e0e0ff")

    ax.set_title("COVID-19 Impact: Average Unemployment by Period", pad=14)
    ax.set_ylabel("Average Unemployment Rate (%)")
    ax.set_ylim(0, period_avg["Avg_Rate"].max() * 1.18)
    ax.grid(True, axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig_savefig(fig, "03_covid_impact_bar.png")


def plot_state_heatmap(df):
    pivot = (
        df.groupby(["Region", "Period"])["Unemployment_Rate"]
        .mean()
        .unstack("Period")
    )
    pivot.columns = [str(p) for p in pivot.columns]
    pivot = pivot.dropna(thresh=int(pivot.shape[1] * 0.5))
    pivot = pivot.sort_index()

    fig, ax = plt.subplots(figsize=(18, 10))
    fig.patch.set_facecolor("#0f0f1a")

    cmap = sns.diverging_palette(250, 10, as_cmap=True)
    sns.heatmap(
        pivot, ax=ax, cmap=cmap,
        linewidths=0.3, linecolor="#0f0f1a",
        cbar_kws={"label": "Unemployment Rate (%)", "shrink": 0.6},
        annot=False, fmt=".1f",
        vmin=0, vmax=55,
    )

    ax.set_title("State-wise Monthly Unemployment Rate Heatmap", pad=14, fontsize=14)
    ax.set_xlabel("Month-Year")
    ax.set_ylabel("State / UT")
    ax.tick_params(axis="x", rotation=45, labelsize=8)
    ax.tick_params(axis="y", labelsize=9)
    fig.tight_layout()
    fig_savefig(fig, "04_state_heatmap.png")


def plot_top_states_covid(df):
    lockdown = df[df["Date"].dt.year == 2020]
    lockdown = lockdown[lockdown["Date"].dt.month.isin([4, 5])]
    state_peak = (
        lockdown.groupby("Region")["Unemployment_Rate"]
        .mean()
        .sort_values(ascending=False)
        .head(12)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    norm = plt.Normalize(state_peak["Unemployment_Rate"].min(),
                         state_peak["Unemployment_Rate"].max())
    colors = plt.cm.plasma(norm(state_peak["Unemployment_Rate"]))

    bars = ax.barh(state_peak["Region"][::-1], state_peak["Unemployment_Rate"][::-1],
                   color=colors[::-1], edgecolor="#0f0f1a", height=0.65)

    for bar, val in zip(bars, state_peak["Unemployment_Rate"][::-1]):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=9, color="#e0e0ff")

    ax.set_title("Top 12 States by Unemployment Rate During COVID Lockdown (Apr–May 2020)", pad=14)
    ax.set_xlabel("Average Unemployment Rate (%)")
    ax.set_xlim(0, state_peak["Unemployment_Rate"].max() * 1.2)
    ax.grid(True, axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig_savefig(fig, "05_top_states_covid.png")


def plot_seasonal_pattern(df):
    pre_covid = df[df["Date"] < "2020-03-25"].copy()
    monthly_avg = (
        pre_covid.groupby("Month")["Unemployment_Rate"]
        .mean()
        .reset_index()
    )
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly_avg["Month_Name"] = monthly_avg["Month"].apply(lambda m: month_names[m - 1])

    fig, ax = plt.subplots(figsize=(10, 5), subplot_kw=dict(polar=False))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    ax.plot(monthly_avg["Month_Name"], monthly_avg["Unemployment_Rate"],
            color="#00d4ff", linewidth=2.5, marker="D", markersize=7,
            markerfacecolor="#ffd166", markeredgecolor="#0f0f1a")
    ax.fill_between(range(len(monthly_avg)), monthly_avg["Unemployment_Rate"],
                    alpha=0.15, color="#00d4ff")

    for i, row in monthly_avg.iterrows():
        ax.annotate(f"{row['Unemployment_Rate']:.1f}%",
                    xy=(i, row["Unemployment_Rate"]),
                    xytext=(0, 8), textcoords="offset points",
                    ha="center", fontsize=8, color="#00d4ff")

    ax.set_xticks(range(len(monthly_avg)))
    ax.set_xticklabels(monthly_avg["Month_Name"])
    ax.set_title("Seasonal Unemployment Pattern — Pre-COVID Baseline (May 2019 – Mar 2020)", pad=14)
    ax.set_ylabel("Avg. Unemployment Rate (%)")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig_savefig(fig, "06_seasonal_pattern.png")


def plot_labour_participation(df):
    monthly = (
        df.groupby(["Date", "Area"])["Labour_Participation_Rate"]
        .mean()
        .reset_index()
        .sort_values("Date")
    )
    rural = monthly[monthly["Area"] == "Rural"]
    urban = monthly[monthly["Area"] == "Urban"]

    fig, ax = plt.subplots(figsize=(14, 5))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    lockdown_start = pd.Timestamp("2020-03-25")
    lockdown_end   = pd.Timestamp("2020-06-01")
    ax.axvspan(lockdown_start, lockdown_end, alpha=0.18, color=COVID_COLOR, label="COVID Lockdown")

    ax.plot(rural["Date"], rural["Labour_Participation_Rate"],
            color=PALETTE_RURAL, linewidth=2.2, label="Rural LPR")
    ax.plot(urban["Date"], urban["Labour_Participation_Rate"],
            color=PALETTE_URBAN, linewidth=2.2, label="Urban LPR")

    ax.set_title("Labour Participation Rate: Rural vs Urban (2019–2020)", pad=14)
    ax.set_xlabel("Date")
    ax.set_ylabel("Labour Participation Rate (%)")
    ax.legend(facecolor="#1a1a2e", edgecolor="#444466")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig_savefig(fig, "07_labour_participation.png")


def plot_correlation_matrix(df):
    numeric = df[["Unemployment_Rate", "Labour_Participation_Rate", "Employed"]].dropna()
    corr = numeric.corr()

    fig, ax = plt.subplots(figsize=(6, 5))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    mask = np.zeros_like(corr, dtype=bool)
    mask[np.triu_indices_from(mask, k=1)] = True

    sns.heatmap(corr, ax=ax, annot=True, fmt=".2f",
                cmap=sns.diverging_palette(220, 10, as_cmap=True),
                linewidths=0.5, linecolor="#0f0f1a",
                cbar_kws={"shrink": 0.8},
                square=True, vmin=-1, vmax=1)

    ax.set_title("Correlation Matrix — Key Economic Indicators", pad=12)
    fig.tight_layout()
    fig_savefig(fig, "08_correlation_matrix.png")


def plot_distribution_boxplot(df):
    order_periods = [
        "Pre-COVID\n(May 2019 - Mar 2020)",
        "Lockdown\n(Apr-May 2020)",
        "Post-Lockdown\n(Jun-Dec 2020)",
    ]
    color_map = {
        "Pre-COVID\n(May 2019 - Mar 2020)": PRE_COLOR,
        "Lockdown\n(Apr-May 2020)": COVID_COLOR,
        "Post-Lockdown\n(Jun-Dec 2020)": "#ffd166",
    }

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#0f0f1a")
    ax.set_facecolor("#1a1a2e")

    data_by_period = [df[df["Covid_Period"] == p]["Unemployment_Rate"].dropna() for p in order_periods]

    bp = ax.boxplot(
        data_by_period,
        patch_artist=True,
        notch=True,
        widths=0.45,
        flierprops=dict(marker="o", markersize=3, alpha=0.4),
        medianprops=dict(color="#ffffff", linewidth=2),
    )
    for patch, period in zip(bp["boxes"], order_periods):
        patch.set_facecolor(color_map[period])
        patch.set_alpha(0.75)
        patch.set_edgecolor("#ffffff")

    ax.set_xticks([1, 2, 3])
    ax.set_xticklabels(order_periods, fontsize=10)
    ax.set_title("Distribution of Unemployment Rates by COVID Period", pad=14)
    ax.set_ylabel("Unemployment Rate (%)")
    ax.grid(True, axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig_savefig(fig, "09_distribution_boxplot.png")


def plot_top_worst_states(df):
    pre   = df[df["Date"] < "2020-03-25"].groupby("Region")["Unemployment_Rate"].mean()
    lock  = df[(df["Date"] >= "2020-04-01") & (df["Date"] <= "2020-05-31")].groupby("Region")["Unemployment_Rate"].mean()

    change = (lock - pre).dropna().sort_values(ascending=False)
    top10  = change.head(8)
    bot10  = change.tail(8)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor("#0f0f1a")
    for ax in axes:
        ax.set_facecolor("#1a1a2e")

    axes[0].barh(top10.index[::-1], top10.values[::-1], color=COVID_COLOR, alpha=0.85, height=0.6, edgecolor="#0f0f1a")
    axes[0].set_title("Highest Rise in Unemployment\n(Lockdown vs Pre-COVID)", fontsize=11)
    axes[0].set_xlabel("Change in Unemployment Rate (pp)")
    axes[0].grid(True, axis="x", linestyle="--", alpha=0.4)
    for i, (val, name) in enumerate(zip(top10.values[::-1], top10.index[::-1])):
        axes[0].text(val + 0.2, i, f"+{val:.1f}pp", va="center", fontsize=8.5)

    axes[1].barh(bot10.index[::-1], bot10.values[::-1], color=PALETTE_RURAL, alpha=0.85, height=0.6, edgecolor="#0f0f1a")
    axes[1].set_title("Smallest Rise / Resilient States\n(Lockdown vs Pre-COVID)", fontsize=11)
    axes[1].set_xlabel("Change in Unemployment Rate (pp)")
    axes[1].grid(True, axis="x", linestyle="--", alpha=0.4)
    for i, (val, name) in enumerate(zip(bot10.values[::-1], bot10.index[::-1])):
        axes[1].text(val - 0.5, i, f"{val:.1f}pp", va="center", ha="right", fontsize=8.5)

    fig.suptitle("State-wise Change in Unemployment Rate: Pre-COVID → Lockdown", fontsize=13, y=1.01)
    fig.tight_layout()
    fig_savefig(fig, "10_state_change_comparison.png")


def print_summary(df):
    print("\n" + "=" * 60)
    print("  UNEMPLOYMENT ANALYSIS - KEY STATISTICS")
    print("=" * 60)

    print(f"\n  Dataset Shape    : {df.shape}")
    print(f"  Date Range       : {df['Date'].min().date()} to {df['Date'].max().date()}")
    print(f"  Unique States    : {df['Region'].nunique()}")
    print(f"  Missing Values   : {df.isnull().sum().sum()}")

    print("\n  Overall Unemployment Rate:")
    print(f"    Mean   : {df['Unemployment_Rate'].mean():.2f}%")
    print(f"    Median : {df['Unemployment_Rate'].median():.2f}%")
    print(f"    Std    : {df['Unemployment_Rate'].std():.2f}%")
    print(f"    Min    : {df['Unemployment_Rate'].min():.2f}%")
    print(f"    Max    : {df['Unemployment_Rate'].max():.2f}%")

    pre  = df[df["Date"] < "2020-03-25"]["Unemployment_Rate"].mean()
    lock = df[(df["Date"] >= "2020-04-01") & (df["Date"] <= "2020-05-31")]["Unemployment_Rate"].mean()
    post = df[df["Date"] >= "2020-06-01"]["Unemployment_Rate"].mean()
    print("\n  COVID Period Averages:")
    print(f"    Pre-COVID (<= Mar 2020)      : {pre:.2f}%")
    print(f"    Lockdown  (Apr-May 2020)    : {lock:.2f}%")
    print(f"    Post-Lockdown (Jun-Dec 2020): {post:.2f}%")
    print(f"    Lockdown spike above pre    : +{lock - pre:.2f} percentage points")

    peak_row = df.loc[df["Unemployment_Rate"].idxmax()]
    print(f"\n  Peak Record:")
    print(f"    State : {peak_row['Region']}  |  Area: {peak_row['Area']}")
    print(f"    Date  : {peak_row['Date'].date()}")
    print(f"    Rate  : {peak_row['Unemployment_Rate']:.2f}%")

    print("\n  Top 5 Most-Affected States (Lockdown Avg):")
    lock_df = df[(df["Date"] >= "2020-04-01") & (df["Date"] <= "2020-05-31")]
    top5 = lock_df.groupby("Region")["Unemployment_Rate"].mean().sort_values(ascending=False).head(5)
    for s, v in top5.items():
        print(f"    {s:<22} : {v:.2f}%")

    print("\n  Rural vs Urban (Overall):")
    ru = df.groupby("Area")["Unemployment_Rate"].mean()
    for area, val in ru.items():
        print(f"    {area:<8}: {val:.2f}%")

    print("=" * 60 + "\n")


def main():
    print("\nLoading and cleaning data...")
    df = load_and_clean("Unemployment in India.csv")
    print(f"  Records loaded: {len(df)}")

    print_summary(df)

    print("Generating visualizations...")
    plot_national_trend(df)
    plot_rural_vs_urban(df)
    plot_covid_impact_bar(df)
    plot_state_heatmap(df)
    plot_top_states_covid(df)
    plot_seasonal_pattern(df)
    plot_labour_participation(df)
    plot_correlation_matrix(df)
    plot_distribution_boxplot(df)
    plot_top_worst_states(df)

    print("\nAll plots saved to the 'outputs/' directory.")
    print("Analysis complete.\n")


if __name__ == "__main__":
    main()
