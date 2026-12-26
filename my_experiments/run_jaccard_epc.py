from pathlib import Path
from time import perf_counter
import csv
from collections import defaultdict

from sklearn.cluster import AgglomerativeClustering
from baseline_clustering import build_jaccard_distance_matrix
from inspect_upa import load_upa


# ==================================================
# 1. ROLE MINING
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

    # Tao role va gan role cho user
    def assign(members, permissions):

        key = frozenset(permissions)

        if not key:
            return

        # EPC tai su dung cac role trung nhau
        role = key if epc else len(pa)

        pa[role] = key

        for u in members:
            ua[u].add(role)

    for members in groups.values():

        sets = [upa[u] for u in members]

        if epc:

            # Lay giao cac tap quyen
            common = set.intersection(*map(set, sets))

            # Tao role chung
            assign(members, common)

            # Bo sung cac quyen con thieu
            for u in members:
                remaining = upa[u] - common
                assign([u], remaining)

        else:

            # Baseline: lay hop cac tap quyen
            permissions = set.union(*map(set, sets))

            assign(members, permissions)

    return ua, pa


# ==================================================
# 2. EVALUATION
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

    roles = len(pa)
    ua_count = sum(map(len, ua.values()))
    pa_count = sum(map(len, pa.values()))

    correct = original & predicted
    excess = predicted - original
    missing = original - predicted

    wsc = roles + ua_count + pa_count

    coverage = len(correct) / len(original)

    precision = (
        len(correct) / len(predicted)
        if predicted else 0
    )

    affected_users = len({
        u for u, p in excess
    })

    return {
        "roles": roles,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "coverage": coverage,
        "excess": len(excess),
        "missing": len(missing),
        "affected_users": affected_users,
        "precision": precision
    }


# ==================================================
# 3. EXPERIMENTS
# ==================================================

def main():

    base = Path(__file__).resolve().parent

    dataset = base.parent / "datasets" / "domino.txt"

    upa, _, _, invalid = load_upa(dataset)

    if invalid:
        raise ValueError(invalid[:10])

    thresholds = [
        0.2, 0.3, 0.4, 0.5,
        0.6, 0.7, 0.8
    ]

    num_runs = 3
    rows = []

    print("=" * 70)
    print("JACCARD ROLE MINING EXPERIMENTS")
    print("=" * 70)
    print("Dataset:", dataset.name)
    print("Users:", len(upa))
    print("Runs per configuration:", num_runs)

    for threshold in thresholds:

        for epc in [False, True]:

            algorithm = (
                "Jaccard-EPC"
                if epc
                else "Jaccard-Union"
            )

            for run in range(1, num_runs + 1):

                start = perf_counter()

                ua, pa = mine(
                    upa,
                    threshold,
                    epc
                )

                elapsed = perf_counter() - start

                metrics = evaluate(upa, ua, pa)

                # Kiem tra tinh dung dan cua EPC
                if epc:
                    assert metrics["excess"] == 0
                    assert metrics["missing"] == 0

                row = {
                    "algorithm": algorithm,
                    "threshold": threshold,
                    "run": run,
                    "runtime_s": elapsed,
                    **metrics
                }

                rows.append(row)

                print(
                    f"{algorithm:16s} | "
                    f"Threshold={threshold:.1f} | "
                    f"Run={run} | "
                    f"Roles={metrics['roles']} | "
                    f"WSC={metrics['wsc']} | "
                    f"Coverage={metrics['coverage']:.2%} | "
                    f"Excess={metrics['excess']} | "
                    f"Missing={metrics['missing']} | "
                    f"Time={elapsed:.6f}s"
                )

    # Luu ket qua CSV
    output = base / "jaccard_epc_results.csv"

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

    print("=" * 70)
    print("EXPERIMENT COMPLETED")
    print("Total runs:", len(rows))
    print("Results saved to:", output)
    print("=" * 70)


if __name__ == "__main__":
    main()
