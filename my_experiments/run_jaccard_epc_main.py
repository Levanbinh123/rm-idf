from pathlib import Path
from time import perf_counter
from collections import defaultdict
import csv
import random

import numpy as np
import pandas as pd

from sklearn.cluster import AgglomerativeClustering
from baseline_clustering import build_jaccard_distance_matrix
from inspect_upa import load_upa


# ==================================================
# 1. CONFIGURATION
# ==================================================

SEED = 0
NUM_RUNS = 3

THRESHOLDS = [0.2, 0.6, 0.8]

random.seed(SEED)
np.random.seed(SEED)


# ==================================================
# 2. ROLE MINING
# ==================================================

def mine(upa, threshold, epc):

    users, distances = build_jaccard_distance_matrix(upa)

    labels = AgglomerativeClustering(
        metric="precomputed",
        linkage="average",
        distance_threshold=threshold,
        n_clusters=None
    ).fit_predict(distances)

    groups = defaultdict(list)

    for u, label in zip(users, labels):
        groups[label].append(u)

    ua = defaultdict(set)
    pa = {}

    def assign(members, permissions):

        key = frozenset(permissions)

        if not key:
            return

        # EPC: reuse identical permission sets
        role = key if epc else len(pa)

        pa[role] = key

        for u in members:
            ua[u].add(role)

    for members in groups.values():

        sets = [upa[u] for u in members]

        if epc:

            # Common permissions
            common = set.intersection(*map(set, sets))

            assign(members, common)

            # Add remaining permissions
            for u in members:

                remaining = upa[u] - common

                assign([u], remaining)

        else:

            # Baseline: union of permissions
            permissions = set.union(*map(set, sets))

            assign(members, permissions)

    return ua, pa


# ==================================================
# 3. EVALUATION
# ==================================================

def evaluate(upa, ua, pa):

    original = {
        (u, p)
        for u, ps in upa.items()
        for p in ps
    }

    predicted = {
        (u, p)
        for u, rs in ua.items()
        for r in rs
        for p in pa[r]
    }

    correct = original & predicted
    excess = predicted - original
    missing = original - predicted

    roles = len(pa)

    ua_count = sum(map(len, ua.values()))

    pa_count = sum(map(len, pa.values()))

    wsc = roles + ua_count + pa_count

    coverage = (
        len(correct) / len(original)
        if original else 0
    )

    precision = (
        len(correct) / len(predicted)
        if predicted else 0
    )

    excess_rate = (
        len(excess) / len(predicted)
        if predicted else 0
    )

    affected_users = len({
        u for u, p in excess
    })

    affected_permissions = len({
        p for u, p in excess
    })

    max_permissions_per_role = max(
        (len(ps) for ps in pa.values()),
        default=0
    )

    baseline_wsc = 2 * len(upa) + len(original)

    wsc_reduction = (
        (baseline_wsc - wsc) / baseline_wsc
        if baseline_wsc else 0
    )

    return {
        "roles": roles,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "coverage": coverage,
        "precision": precision,
        "excess": len(excess),
        "missing": len(missing),
        "excess_rate": excess_rate,
        "affected_users": affected_users,
        "affected_permissions": affected_permissions,
        "max_permissions_per_role": max_permissions_per_role,
        "original_pairs": len(original),
        "predicted_pairs": len(predicted),
        "baseline_wsc": baseline_wsc,
        "wsc_reduction": wsc_reduction
    }


# ==================================================
# 4. SAVE RAW RESULTS
# ==================================================

def save_results(rows, output):

    if not rows:
        return

    with output.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)


# ==================================================
# 5. STATISTICAL SUMMARY
# ==================================================

def summarize(rows, output):

    df = pd.DataFrame(rows)

    summary = df.groupby(
        ["dataset", "algorithm", "threshold"]
    ).agg(

        runs=("run", "count"),

        roles_mean=("roles", "mean"),
        roles_std=("roles", "std"),

        ua_mean=("ua", "mean"),
        ua_std=("ua", "std"),

        pa_mean=("pa", "mean"),
        pa_std=("pa", "std"),

        wsc_mean=("wsc", "mean"),
        wsc_std=("wsc", "std"),

        coverage_mean=("coverage", "mean"),
        coverage_std=("coverage", "std"),

        precision_mean=("precision", "mean"),
        precision_std=("precision", "std"),

        excess_mean=("excess", "mean"),
        excess_std=("excess", "std"),

        missing_mean=("missing", "mean"),
        missing_std=("missing", "std"),

        excess_rate_mean=("excess_rate", "mean"),

        affected_users_mean=("affected_users", "mean"),

        affected_permissions_mean=(
            "affected_permissions", "mean"
        ),

        max_permissions_per_role=(
            "max_permissions_per_role", "max"
        ),

        runtime_mean=("runtime_s", "mean"),
        runtime_std=("runtime_s", "std"),
        runtime_min=("runtime_s", "min"),
        runtime_max=("runtime_s", "max"),

        wsc_reduction_mean=("wsc_reduction", "mean")

    ).reset_index()

    summary.to_csv(
        output,
        index=False,
        encoding="utf-8-sig"
    )

    return summary


# ==================================================
# 6. MAIN EXPERIMENT
# ==================================================

def main():

    base = Path(__file__).resolve().parent

    dataset = (
        base.parent
        / "datasets"
        / "synt_5k_4k.txt"
    )

    raw_output = (
        base / "jaccard_epc_main_results.csv"
    )

    summary_output = (
        base / "jaccard_epc_main_summary.csv"
    )

    if not dataset.exists():
        raise FileNotFoundError(dataset)

    upa, _, _, invalid = load_upa(dataset)

    if invalid:
        raise ValueError(invalid[:10])

    permissions = {
        p
        for ps in upa.values()
        for p in ps
    }

    original_pairs = sum(
        len(ps) for ps in upa.values()
    )

    baseline_wsc = (
        2 * len(upa) + original_pairs
    )

    total_runs = (
        len(THRESHOLDS) * 2 * NUM_RUNS
    )

    rows = []
    completed = 0

    experiment_start = perf_counter()

    print("=" * 80)
    print("JACCARD ROLE MINING - LARGE DATASET")
    print("=" * 80)

    print("Dataset:", dataset.name)
    print("Users:", len(upa))
    print("Permissions:", len(permissions))
    print("UPA pairs:", original_pairs)
    print("Baseline WSC:", baseline_wsc)
    print("Thresholds:", THRESHOLDS)
    print("Seed:", SEED)
    print("Runs per configuration:", NUM_RUNS)
    print("Total runs:", total_runs)

    print("=" * 80)

    for threshold in THRESHOLDS:

        for epc in [False, True]:

            algorithm = (
                "Jaccard-EPC"
                if epc
                else "Jaccard-Union"
            )

            for run in range(1, NUM_RUNS + 1):

                random.seed(SEED)
                np.random.seed(SEED)

                print(
                    f"\nStarting {algorithm} | "
                    f"Threshold={threshold:.1f} | "
                    f"Run={run}/{NUM_RUNS}",
                    flush=True
                )

                start = perf_counter()

                ua, pa = mine(
                    upa,
                    threshold,
                    epc
                )

                elapsed = perf_counter() - start

                metrics = evaluate(
                    upa,
                    ua,
                    pa
                )

                # Verify exact reconstruction
                if epc:

                    assert metrics["excess"] == 0, (
                        "EPC generated excess permissions"
                    )

                    assert metrics["missing"] == 0, (
                        "EPC generated missing permissions"
                    )

                    assert metrics["coverage"] == 1.0

                row = {
                    "dataset": dataset.name,
                    "algorithm": algorithm,
                    "threshold": threshold,
                    "seed": SEED,
                    "run": run,
                    "runtime_s": elapsed,
                    **metrics
                }

                rows.append(row)

                completed += 1

                # Save after every completed run
                save_results(rows, raw_output)

                print("-" * 80)

                print(
                    f"Progress: "
                    f"{completed}/{total_runs}"
                )

                print("Algorithm:", algorithm)
                print("Threshold:", threshold)
                print("Run:", run)

                print("Roles:", metrics["roles"])
                print("UA:", metrics["ua"])
                print("PA:", metrics["pa"])
                print("WSC:", metrics["wsc"])

                print(
                    f"Coverage: "
                    f"{metrics['coverage']:.2%}"
                )

                print(
                    f"Precision: "
                    f"{metrics['precision']:.2%}"
                )

                print("Excess:", metrics["excess"])
                print("Missing:", metrics["missing"])

                print(
                    "Affected users:",
                    metrics["affected_users"]
                )

                print(
                    "Affected permissions:",
                    metrics["affected_permissions"]
                )

                print(
                    "Max permissions per role:",
                    metrics["max_permissions_per_role"]
                )

                print(
                    f"WSC reduction: "
                    f"{metrics['wsc_reduction']:.2%}"
                )

                print(f"Runtime: {elapsed:.6f}s")

                print("-" * 80, flush=True)

    # Statistical summary
    summary = summarize(
        rows,
        summary_output
    )

    print("\n" + "=" * 80)
    print("STATISTICAL SUMMARY")
    print("=" * 80)

    columns = [
        "algorithm",
        "threshold",
        "runs",
        "roles_mean",
        "roles_std",
        "wsc_mean",
        "wsc_std",
        "coverage_mean",
        "precision_mean",
        "excess_mean",
        "missing_mean",
        "runtime_mean",
        "runtime_std"
    ]

    print(
        summary[columns].to_string(
            index=False
        )
    )

    # Best valid EPC configuration
    valid_epc = summary[
        (summary["algorithm"] == "Jaccard-EPC")
        & (summary["excess_mean"] == 0)
        & (summary["missing_mean"] == 0)
    ]

    if not valid_epc.empty:

        best = valid_epc.loc[
            valid_epc["wsc_mean"].idxmin()
        ]

        print("\n" + "=" * 80)
        print("BEST TESTED JACCARD-EPC CONFIGURATION")
        print("=" * 80)

        print("Threshold:", best["threshold"])
        print("Roles:", best["roles_mean"])
        print("WSC:", best["wsc_mean"])

        print(
            f"Coverage: "
            f"{best['coverage_mean']:.2%}"
        )

        print(
            f"Precision: "
            f"{best['precision_mean']:.2%}"
        )

        print("Excess:", best["excess_mean"])
        print("Missing:", best["missing_mean"])

        print(
            f"Runtime Mean: "
            f"{best['runtime_mean']:.6f}s"
        )

        print(
            f"Runtime SD: "
            f"{best['runtime_std']:.6f}s"
        )

    total_time = perf_counter() - experiment_start

    print("\n" + "=" * 80)
    print("EXPERIMENT COMPLETED")
    print("=" * 80)

    print("Total runs:", completed)
    print(f"Total time: {total_time:.2f}s")
    print("Raw results:", raw_output)
    print("Summary:", summary_output)

    print("=" * 80)


if __name__ == "__main__":
    main()
