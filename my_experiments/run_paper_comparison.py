import csv
from pathlib import Path
from time import perf_counter

import pandas as pd

from run_rm_idf_main import run_one, FIELDS


# ==================================================
# CONFIGURATION
# ==================================================

BASE = Path(__file__).resolve().parent

MPR_VALUES = [4, 12]

ACCESS_MATRICES = ["upa", "uncupa"]
MINIMUM_VALUES = ["len", "idf"]
SELECTION_VALUES = ["first", "rnd", "idf"]

RANDOM_SEEDS = [0, 1, 2]

OUTPUT = BASE / "paper_comparison_results.csv"
SUMMARY = BASE / "paper_comparison_summary.csv"


# ==================================================
# MAP CONFIGURATION TO PAPER
# ==================================================

def paper_variant(access_matrix, minimum, selection):

    a = {
        "upa": "O",
        "uncupa": "U"
    }[access_matrix]

    b = {
        "len": "L",
        "idf": "I"
    }[minimum]

    c = {
        "first": "F",
        "rnd": "R",
        "idf": "I"
    }[selection]

    return a + b + c


# ==================================================
# MAIN
# ==================================================

def main():

    start = perf_counter()

    total = 0

    print("=" * 80)
    print("PAPER REPRODUCTION - TABLE 17")
    print("=" * 80)

    print("Dataset: synt_5k_4k.txt")
    print("MPR:", MPR_VALUES)
    print("Random seeds:", RANDOM_SEEDS)
    print("Total runs: 40")

    fields = FIELDS + ["variant"]

    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fields
        )

        writer.writeheader()

        for mpr in MPR_VALUES:

            for access_matrix in ACCESS_MATRICES:

                for minimum in MINIMUM_VALUES:

                    for selection in SELECTION_VALUES:

                        seeds = (
                            RANDOM_SEEDS
                            if selection == "rnd"
                            else [None]
                        )

                        variant = paper_variant(
                            access_matrix,
                            minimum,
                            selection
                        )

                        for seed in seeds:

                            print(
                                f"\nMPR={mpr} | "
                                f"Variant={variant} | "
                                f"Seed={seed}",
                                flush=True
                            )

                            result = run_one(
                                mpr,
                                access_matrix,
                                minimum,
                                selection,
                                seed
                            )

                            result["variant"] = variant

                            expected_wsc = (
                                result["roles"]
                                + result["ua"]
                                + result["pa"]
                            )

                            assert (
                                result["wsc"] == expected_wsc
                            ), "Invalid WSC"

                            writer.writerow(result)

                            f.flush()

                            total += 1

                            print(
                                f"Progress={total}/40 | "
                                f"Roles={result['roles']} | "
                                f"UA={result['ua']} | "
                                f"PA={result['pa']} | "
                                f"WSC={result['wsc']} | "
                                f"Valid={result['valid']} | "
                                f"Time={result['runtime_seconds']}s",
                                flush=True
                            )

    # ==================================================
    # STATISTICAL SUMMARY
    # ==================================================

    df = pd.read_csv(OUTPUT)

    summary = df.groupby(
        ["mpr", "variant"]
    ).agg(

        runs=("wsc", "count"),

        roles_mean=("roles", "mean"),

        ua_mean=("ua", "mean"),

        pa_mean=("pa", "mean"),

        wsc_mean=("wsc", "mean"),

        wsc_std=("wsc", "std"),

        wsc_min=("wsc", "min"),

        wsc_max=("wsc", "max"),

        runtime_mean=("runtime_seconds", "mean"),

        runtime_std=("runtime_seconds", "std"),

        all_valid=("valid", "all")

    ).reset_index()

    summary.to_csv(
        SUMMARY,
        index=False,
        encoding="utf-8-sig"
    )

    # ==================================================
    # PRINT RESULTS
    # ==================================================

    print("\n" + "=" * 80)
    print("STATISTICAL SUMMARY")
    print("=" * 80)

    print(
        summary.to_string(index=False)
    )

    print("\n" + "=" * 80)
    print("WSC COMPARISON TABLE")
    print("=" * 80)

    order = [
        "OLF", "OLR", "OLI",
        "OIF", "OIR", "OII",
        "ULF", "ULR", "ULI",
        "UIF", "UIR", "UII"
    ]

    table = summary.pivot(
        index="mpr",
        columns="variant",
        values="wsc_mean"
    )

    table = table.reindex(columns=order)

    print(table.to_string())

    print("\n" + "=" * 80)
    print("EXPERIMENT COMPLETED")
    print("=" * 80)

    print("Total runs:", total)

    print(
        f"Total time: "
        f"{perf_counter() - start:.2f}s"
    )

    print("Raw results:", OUTPUT)
    print("Summary:", SUMMARY)


if __name__ == "__main__":
    main()
