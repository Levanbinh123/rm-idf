
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT = BASE_DIR / "comparison_two_datasets.csv"

OUTPUT = BASE_DIR / "comparison_figures"
OUTPUT.mkdir(exist_ok=True)

df = pd.read_csv(INPUT)

DATASETS = ["domino.txt", "synt_5k_4k.txt"]
ALGORITHMS = ["PUCC-R", "PUCC-C", "CRM"]
MPRS = [3, 8, 16]

COLORS = {
    "PUCC-R": "#2563EB",
    "PUCC-C": "#EA580C",
    "CRM": "#16A34A"
}

BASELINE = {
    "domino.txt": 888,
    "synt_5k_4k.txt": 23537
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.spines.top": False,
    "axes.spines.right": False
})


def save_figure(fig, filename):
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


def line_chart(metric, ylabel, filename,
               show_baseline=False, log_scale=False):

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5)
    )

    for ax, dataset in zip(axes, DATASETS):

        subset = df[df["dataset"] == dataset]

        for algorithm in ALGORITHMS:

            data = subset[
                subset["algorithm"] == algorithm
            ].sort_values("mpr")

            ax.plot(
                data["mpr"].astype(str),
                data[metric],
                marker="o",
                linewidth=2,
                markersize=7,
                label=algorithm,
                color=COLORS[algorithm]
            )

        if show_baseline:
            ax.axhline(
                BASELINE[dataset],
                color="gray",
                linestyle="--",
                label="Baseline"
            )

        if log_scale:
            ax.set_yscale("log")

        ax.set_title(
            dataset.replace(".txt", ""),
            fontweight="bold"
        )

        ax.set_xlabel("MPR")
        ax.set_ylabel(ylabel)

        ax.grid(
            axis="y",
            alpha=0.2
        )

        ax.legend()

    save_figure(fig, filename)


def bar_chart(metric, ylabel, filename):

    fig, axes = plt.subplots(
        1, 2,
        figsize=(13, 5)
    )

    x = np.arange(len(MPRS))
    width = 0.24

    for ax, dataset in zip(axes, DATASETS):

        subset = df[df["dataset"] == dataset]

        for i, algorithm in enumerate(ALGORITHMS):

            data = subset[
                subset["algorithm"] == algorithm
            ].set_index("mpr").reindex(MPRS)

            bars = ax.bar(
                x + (i - 1) * width,
                data[metric],
                width,
                label=algorithm,
                color=COLORS[algorithm]
            )

            if metric == "wsc_reduction_pct":
                labels = [
                    f"{v:.1f}%"
                    for v in data[metric]
                ]
            else:
                labels = [
                    f"{v:,.0f}"
                    for v in data[metric]
                ]

            ax.bar_label(
                bars,
                labels=labels,
                fontsize=8,
                padding=3
            )

        ax.set_title(
            dataset.replace(".txt", ""),
            fontweight="bold"
        )

        ax.set_xticks(x)
        ax.set_xticklabels(MPRS)

        ax.set_xlabel("MPR")
        ax.set_ylabel(ylabel)

        ax.axhline(
            0,
            color="black",
            linewidth=0.8
        )

        ax.grid(
            axis="y",
            alpha=0.2
        )

        ax.margins(y=0.18)
        ax.legend()

    save_figure(fig, filename)


# Hinh 1: So luong vai tro
line_chart(
    "roles",
    "Number of roles",
    "01_roles.png"
)

# Hinh 2: WSC
line_chart(
    "wsc",
    "Weighted Structural Complexity",
    "02_wsc.png",
    show_baseline=True
)

# Hinh 3: UA
bar_chart(
    "ua",
    "User-Role assignments",
    "03_ua.png"
)

# Hinh 4: PA
bar_chart(
    "pa",
    "Role-Permission assignments",
    "04_pa.png"
)

# Hinh 5: Runtime
line_chart(
    "runtime",
    "Runtime (seconds, log scale)",
    "05_runtime.png",
    log_scale=True
)

# Hinh 6: Ty le giam WSC
bar_chart(
    "wsc_reduction_pct",
    "WSC reduction (%)",
    "06_wsc_reduction.png"
)

print("\nAll figures generated successfully.")
print("Output folder:", OUTPUT)
