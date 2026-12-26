
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

OUTPUT = BASE_DIR / "comparison_figures"
OUTPUT.mkdir(exist_ok=True)

MPRS = [3, 8, 16]
THRESHOLDS = [0.2, 0.6, 0.8]

DATASETS = ["domino.txt", "synt_5k_4k.txt"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "figure.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False
})

# Load RM-IDF results
idf = pd.concat([
    pd.read_csv(
        BASE_DIR / "pucc_idf_domino_mpr_results.csv"
    ),
    pd.read_csv(
        BASE_DIR / "rm_idf_main_results.csv"
    )
], ignore_index=True)

idf = idf[idf["mpr"].isin(MPRS)].copy()

# Average repeated runs by configuration
idf_summary = idf.groupby([
    "dataset",
    "mpr",
    "access_matrix",
    "minimum",
    "selection"
], as_index=False).agg(
    wsc=("wsc", "mean"),
    roles=("roles", "mean"),
    runtime=("runtime", "mean")
)

comparison = pd.read_csv(
    BASE_DIR / "comparison_two_datasets.csv"
)

# Load Jaccard results
jaccard = pd.concat([
    pd.read_csv(
        BASE_DIR / "jaccard_epc_results.csv"
    ),
    pd.read_csv(
        BASE_DIR / "jaccard_epc_main_results.csv"
    )
], ignore_index=True)

jaccard["algorithm"] = (
    jaccard["algorithm"].str.upper()
)

jaccard["threshold"] = (
    jaccard["threshold"].round(2)
)

jaccard = jaccard[
    jaccard["threshold"].isin(THRESHOLDS)
]

union = jaccard[
    jaccard["algorithm"].str.contains("UNION")
]

union = union.groupby([
    "dataset", "threshold"
], as_index=False).agg(
    roles=("roles", "mean"),
    wsc=("wsc", "mean"),
    excess=("excess", "mean")
)


def save(fig, filename):
    fig.tight_layout()
    path = OUTPUT / filename

    fig.savefig(
        path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)
    print("Saved:", path)


# FIGURE 07: First vs Random vs IDF
fig, axes = plt.subplots(
    1, 2, figsize=(13, 5)
)

for ax, dataset in zip(axes, DATASETS):

    data = idf_summary[
        (idf_summary["dataset"] == dataset)
        & (idf_summary["access_matrix"] == "upa")
        & (idf_summary["minimum"] == "len")
    ]

    for selection, label in [
        ("first", "First"),
        ("rnd", "Random mean"),
        ("idf", "IDF")
    ]:

        subset = data[
            data["selection"] == selection
        ].sort_values("mpr")

        ax.plot(
            subset["mpr"],
            subset["wsc"],
            marker="o",
            linewidth=2,
            label=label
        )

    ax.set_title(dataset.replace(".txt", ""))
    ax.set_xticks(MPRS)
    ax.set_xlabel("MPR")
    ax.set_ylabel("WSC")
    ax.grid(alpha=0.2)
    ax.legend()

save(fig, "07_idf_selection.png")


# FIGURE 08: Best RM-IDF vs other algorithms
fig, axes = plt.subplots(
    1, 2, figsize=(13, 5)
)

best = idf_summary.loc[
    idf_summary.groupby(
        ["dataset", "mpr"]
    )["wsc"].idxmin()
].copy()

x = np.arange(len(MPRS))
width = 0.20

for ax, dataset in zip(axes, DATASETS):

    data = comparison[
        comparison["dataset"] == dataset
    ]

    for i, algorithm in enumerate([
        "PUCC-R", "PUCC-C", "CRM"
    ]):

        subset = data[
            data["algorithm"] == algorithm
        ].set_index("mpr").reindex(MPRS)

        bars = ax.bar(
            x + (i - 1.5) * width,
            subset["wsc"],
            width,
            label=algorithm
        )

        ax.bar_label(
            bars, fmt="%.0f", fontsize=8
        )
    subset = best[
        best["dataset"] == dataset
    ].set_index("mpr").reindex(MPRS)
    bars = ax.bar(
        x + 1.5 * width,
        subset["wsc"],
        width,
        label="Best RM-IDF"
    )
    ax.bar_label(
        bars, fmt="%.0f", fontsize=8
    )
    ax.set_title(dataset.replace(".txt", ""))
    ax.set_xticks(x)
    ax.set_xticklabels(MPRS)
    ax.set_xlabel("MPR")
    ax.set_ylabel("WSC")
    ax.margins(y=0.18)
    ax.legend(fontsize=9)
save(fig, "08_best_idf_comparison.png")
# FIGURE 09: Jaccard-Union roles
fig, axes = plt.subplots(
    1, 2, figsize=(13, 5)
)
for ax, dataset in zip(axes, DATASETS):
    data = union[
        union["dataset"] == dataset
    ].sort_values("threshold")
    ax.plot(
        data["threshold"],
        data["roles"],
        marker="o",
        linewidth=2
    )
    for _, row in data.iterrows():
        ax.annotate(
            f"{row['roles']:.0f}",
            (row["threshold"], row["roles"]),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center"
        )
    ax.set_title(dataset.replace(".txt", ""))
    ax.set_xticks(THRESHOLDS)
    ax.set_xlabel("Distance threshold")
    ax.set_ylabel("Number of roles")
    ax.margins(y=0.15)
    ax.grid(alpha=0.2)
save(fig, "09_jaccard_union_roles.png")
# FIGURE 10: Jaccard-Union WSC vs Excess
fig, axes = plt.subplots(
    1, 2, figsize=(13, 5)
)
for ax, dataset in zip(axes, DATASETS):
    data = union[
        union["dataset"] == dataset
    ].sort_values("threshold")
    ax.plot(
        data["threshold"],
        data["wsc"],
        marker="o",
        linewidth=2,
        label="WSC"
    )
    ax.plot(
        data["threshold"],
        data["excess"],
        marker="s",
        linewidth=2,
        label="Excess"
    )
    ax.set_title(dataset.replace(".txt", ""))
    ax.set_xticks(THRESHOLDS)
    ax.set_xlabel("Distance threshold")
    ax.set_ylabel("Value")
    ax.grid(alpha=0.2)
    ax.legend()
save(fig, "10_jaccard_union_tradeoff.png")
# Export summary tables
idf_summary.to_csv(
    OUTPUT / "idf_summary.csv",
    index=False
)
best.to_csv(
    OUTPUT / "best_idf_configs.csv",
    index=False
)
union.to_csv(
    OUTPUT / "jaccard_union_summary.csv",
    index=False
)
print("\n========== BEST RM-IDF ==========")
print(best.to_string(index=False))
print("\n========== JACCARD UNION ==========")
print(union.to_string(index=False))
print("\nAll figures generated successfully.")
