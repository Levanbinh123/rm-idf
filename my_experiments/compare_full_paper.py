from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==================================================
# 1. CONFIGURATION
# ==================================================

BASE = Path(__file__).resolve().parent

OLD_FILE = BASE / "rm_idf_main_results.csv"
NEW_FILE = BASE / "paper_comparison_results.csv"

OUTPUT = BASE / "paper_comparison_final"
OUTPUT.mkdir(exist_ok=True)

VARIANTS = [
    "OLF", "OLR", "OLI",
    "OIF", "OIR", "OII",
    "ULF", "ULR", "ULI",
    "UIF", "UIR", "UII"
]

MPR_VALUES = [4, 8, 12, 16]

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 11


# ==================================================
# 2. PAPER REFERENCE - TABLE 17
# ==================================================

paper_values = {
    4: [
        16598, 16608, 16590,
        16579, 16599, 16565,
        16578, 16595, 16578,
        16599, 16603, 16603
    ],
    8: [
        16332, 16332, 16330,
        16318, 16318, 16316,
        16357, 16357, 16357,
        16375, 16375, 16375
    ],
    12: [
        16318, 16318, 16318,
        16304, 16304, 16304,
        16347, 16347, 16347,
        16367, 16367, 16367
    ],
    16: [
        16318, 16318, 16318,
        16304, 16304, 16304,
        16347, 16347, 16347,
        16367, 16367, 16367
    ]
}

paper_rows = []

for mpr, values in paper_values.items():

    for variant, wsc in zip(VARIANTS, values):

        paper_rows.append({
            "mpr": mpr,
            "variant": variant,
            "paper_wsc": wsc
        })

paper = pd.DataFrame(paper_rows)


# ==================================================
# 3. LOAD AND NORMALIZE RESULTS
# ==================================================

def load_results(path):

    if not path.exists():
        raise FileNotFoundError(path)

    df = pd.read_csv(path)

    df.columns = (
        df.columns.str.strip().str.lower()
    )

    aliases = {
        "access_matrix": [
            "access", "matrix", "ac", "a"
        ],
        "minimum": [
            "min", "min_method", "m"
        ],
        "selection": [
            "select", "sel", "s"
        ],
        "runtime_seconds": [
            "runtime", "runtime_s", "time"
        ]
    }

    for target, candidates in aliases.items():

        if target not in df.columns:

            for candidate in candidates:

                if candidate in df.columns:

                    df = df.rename(
                        columns={candidate: target}
                    )

                    break

    if "variant" not in df.columns:

        required = [
            "access_matrix",
            "minimum",
            "selection"
        ]

        missing = [
            c for c in required
            if c not in df.columns
        ]

        if missing:

            raise ValueError(
                f"Missing columns: {missing}\n"
                f"Available: {list(df.columns)}"
            )

        a = (
            df["access_matrix"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map({"upa": "O", "uncupa": "U"})
        )

        b = (
            df["minimum"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map({"len": "L", "idf": "I"})
        )

        c = (
            df["selection"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map({
                "first": "F",
                "rnd": "R",
                "random": "R",
                "idf": "I"
            })
        )

        df["variant"] = a + b + c

    df["variant"] = (
        df["variant"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    df["mpr"] = pd.to_numeric(
        df["mpr"],
        errors="raise"
    )

    for col in [
        "roles", "ua", "pa", "wsc",
        "runtime_seconds"
    ]:

        df[col] = pd.to_numeric(
            df[col],
            errors="raise"
        )

    df["valid"] = (
        df["valid"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "1.0"])
    )

    if not df["variant"].isin(VARIANTS).all():

        raise ValueError(
            "Unknown variant in " + path.name
        )

    if not (
        df["wsc"]
        == df["roles"] + df["ua"] + df["pa"]
    ).all():

        raise ValueError(
            "WSC consistency check failed"
        )

    return df


old = load_results(OLD_FILE)
new = load_results(NEW_FILE)

old = old[old["mpr"].isin([8, 16])]
new = new[new["mpr"].isin([4, 12])]

raw = pd.concat(
    [old, new],
    ignore_index=True
)

raw.to_csv(
    OUTPUT / "01_combined_raw_results.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==================================================
# 4. STATISTICAL SUMMARY
# ==================================================

summary = raw.groupby(
    ["mpr", "variant"]
).agg(

    runs=("wsc", "count"),

    roles_mean=("roles", "mean"),
    ua_mean=("ua", "mean"),
    pa_mean=("pa", "mean"),

    actual_wsc=("wsc", "mean"),
    wsc_std=("wsc", "std"),
    wsc_min=("wsc", "min"),
    wsc_max=("wsc", "max"),

    runtime_mean=("runtime_seconds", "mean"),
    runtime_std=("runtime_seconds", "std"),

    all_valid=("valid", "all")

).reset_index()

result = paper.merge(
    summary,
    on=["mpr", "variant"],
    how="left",
    validate="one_to_one"
)

if result["actual_wsc"].isna().any():

    missing = result[
        result["actual_wsc"].isna()
    ]

    raise ValueError(
        "Missing configurations:\n"
        + missing.to_string(index=False)
    )

result["difference"] = (
    result["actual_wsc"]
    - result["paper_wsc"]
)

result["error_pct"] = (
    result["difference"]
    / result["paper_wsc"]
    * 100
)

result["absolute_error_pct"] = (
    result["error_pct"].abs()
)

result["exact_match"] = np.isclose(
    result["actual_wsc"],
    result["paper_wsc"],
    rtol=0,
    atol=1e-9
)

result["expected_runs"] = (
    result["variant"]
    .str.endswith("R")
    .map({True: 3, False: 1})
)

result["complete_runs"] = (
    result["runs"] == result["expected_runs"]
)

result["wsc_reduction_pct"] = (
    (23537 - result["actual_wsc"])
    / 23537
    * 100
)

result.to_csv(
    OUTPUT / "02_full_paper_comparison.csv",
    index=False,
    encoding="utf-8-sig"
)


# ==================================================
# 5. EXPORT TABLES
# ==================================================

for column, filename in [

    ("actual_wsc", "03_actual_wsc_table.csv"),

    ("paper_wsc", "04_paper_wsc_table.csv"),

    ("error_pct", "05_error_percentage_table.csv")

]:

    table = result.pivot(
        index="variant",
        columns="mpr",
        values=column
    )

    table = table.reindex(
        index=VARIANTS,
        columns=MPR_VALUES
    )

    table.to_csv(
        OUTPUT / filename,
        encoding="utf-8-sig"
    )


# ==================================================
# 6. SAVE FIGURES
# ==================================================

def save_figure(filename):

    plt.tight_layout()

    plt.savefig(
        OUTPUT / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# Figure 1: WSC comparison at each MPR

fig, axes = plt.subplots(
    2, 2,
    figsize=(16, 10)
)

for ax, mpr in zip(
    axes.flatten(),
    MPR_VALUES
):

    d = (
        result[result["mpr"] == mpr]
        .set_index("variant")
        .reindex(VARIANTS)
    )

    x = np.arange(len(VARIANTS))

    ax.bar(
        x - 0.2,
        d["paper_wsc"],
        width=0.4,
        label="Paper"
    )

    ax.bar(
        x + 0.2,
        d["actual_wsc"],
        width=0.4,
        label="Thực nghiệm"
    )

    ax.set_title(f"MPR = {mpr}")

    ax.set_xticks(x)
    ax.set_xticklabels(VARIANTS)

    ax.set_ylabel("WSC")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

fig.suptitle(
    "Đối chiếu WSC với Bảng 17 của paper",
    fontsize=16
)

save_figure("Hinh_01_Doi_chieu_WSC.png")


# Figure 2: Error heatmap

heatmap = result.pivot(
    index="variant",
    columns="mpr",
    values="error_pct"
).reindex(
    index=VARIANTS,
    columns=MPR_VALUES
)

plt.figure(figsize=(9, 9))

limit = max(
    heatmap.abs().to_numpy().max(),
    0.001
)

im = plt.imshow(
    heatmap.to_numpy(),
    cmap="coolwarm",
    vmin=-limit,
    vmax=limit,
    aspect="auto"
)

plt.colorbar(
    im,
    label="Sai lệch WSC (%)"
)

plt.xticks(
    range(len(MPR_VALUES)),
    MPR_VALUES
)

plt.yticks(
    range(len(VARIANTS)),
    VARIANTS
)

for i in range(len(VARIANTS)):

    for j in range(len(MPR_VALUES)):

        plt.text(
            j, i,
            f"{heatmap.iloc[i, j]:.4f}",
            ha="center",
            va="center",
            fontsize=9
        )

plt.xlabel("MPR")
plt.ylabel("Biến thể")

plt.title(
    "Sai lệch WSC so với nghiên cứu gốc (%)"
)

save_figure("Hinh_02_Heatmap_sai_lech.png")


# Figure 3: Exact matches

matches = result.groupby(
    "mpr"
)["exact_match"].sum().reindex(MPR_VALUES)

plt.figure(figsize=(9, 5))

plt.bar(
    MPR_VALUES,
    matches,
    label="Trùng khớp"
)

plt.bar(
    MPR_VALUES,
    12 - matches,
    bottom=matches,
    label="Có sai lệch"
)

for mpr, count in matches.items():

    plt.text(
        mpr,
        count / 2 if count else 0.2,
        f"{count}/12",
        ha="center"
    )

plt.xticks(MPR_VALUES)
plt.yticks(range(0, 13, 2))

plt.xlabel("MPR")
plt.ylabel("Số cấu hình")

plt.title(
    "Số cấu hình trùng WSC với paper"
)

plt.legend()

save_figure("Hinh_03_Ty_le_tai_lap.png")


# Figure 4: Runtime

plt.figure(figsize=(12, 6))

for variant in VARIANTS:

    d = result[
        result["variant"] == variant
    ].sort_values("mpr")

    plt.plot(
        d["mpr"],
        d["runtime_mean"],
        marker="o",
        label=variant
    )

plt.xticks(MPR_VALUES)
plt.xlabel("MPR")
plt.ylabel("Thời gian (giây)")

plt.title(
    "Thời gian thực thi của 12 biến thể"
)

plt.legend(ncol=3)
plt.grid(alpha=0.25)

save_figure("Hinh_04_Runtime.png")


# Figure 5: Best WSC at each MPR

best = result.loc[
    result.groupby("mpr")["actual_wsc"].idxmin()
].sort_values("mpr")

plt.figure(figsize=(10, 6))

bars = plt.bar(
    best["mpr"].astype(str),
    best["actual_wsc"]
)

plt.axhline(
    23537,
    linestyle="--",
    label="One Role per User"
)

for bar, (_, row) in zip(
    bars,
    best.iterrows()
):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 150,
        f"{row['variant']}\n"
        f"{row['actual_wsc']:.0f}",
        ha="center"
    )

plt.ylim(0, 26000)

plt.xlabel("MPR")
plt.ylabel("WSC")

plt.title(
    "Cấu hình có WSC thấp nhất theo MPR"
)

plt.legend()

save_figure("Hinh_05_Best_WSC.png")


# ==================================================
# 7. FINAL REPORT
# ==================================================

total = len(result)

exact = int(
    result["exact_match"].sum()
)

max_error = (
    result["absolute_error_pct"].max()
)

mean_error = (
    result["absolute_error_pct"].mean()
)

report = [
    "FULL PAPER REPRODUCTION - TABLE 17",
    "=" * 70,
    f"Total raw runs: {len(raw)}",
    f"Total configurations: {total}",
    f"Exact matches: {exact}/{total}",
    f"Exact match rate: {exact / total:.2%}",
    f"Maximum absolute error: {max_error:.6f}%",
    f"Mean absolute error: {mean_error:.6f}%",
    f"All valid: {result['all_valid'].all()}",
    f"Expected run counts: {result['complete_runs'].all()}",
    "",
    "EXACT MATCHES BY MPR",
    matches.to_string(),
    "",
    "BEST CONFIGURATIONS",
    best[
        [
            "mpr",
            "variant",
            "actual_wsc",
            "wsc_reduction_pct"
        ]
    ].to_string(index=False),
    "",
    "NON-MATCHING CONFIGURATIONS",
    result.loc[
        ~result["exact_match"],
        [
            "mpr",
            "variant",
            "paper_wsc",
            "actual_wsc",
            "error_pct"
        ]
    ].to_string(index=False)
]

report_text = "\n".join(report)

print(report_text)

(OUTPUT / "06_final_report.txt").write_text(
    report_text,
    encoding="utf-8"
)

print("\nOutput directory:", OUTPUT)
