
import sys
import csv
from pathlib import Path
from time import perf_counter

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(BASE_DIR / "code" / "pucc-idf")
)

from crm import CRM

DATASET_NAME = "domino.txt"
MPR_VALUES = [3, 8, 16, 209]


def verify_crm(model):

    # Ma tran quyen ban dau
    original_pairs = {
        (u, p)
        for u, permissions in model._upa_bk.items()
        for p in permissions
    }

    reconstructed_pairs = set()
    reconstructed_users = {}
    cluster_pairs = 0

    # Khoi phuc quyen cua tung user goc
    for cluster_id, users in model._users_map.items():

        permissions = set()

        for role_id in model._ua.get(cluster_id, set()):
            permissions.update(model._pa[role_id])

        cluster_pairs += len(permissions)

        for user_id in users:

            reconstructed_users.setdefault(
                user_id, set()
            ).update(permissions)

            for permission in permissions:
                reconstructed_pairs.add(
                    (user_id, permission)
                )

    # Kiem tra tung nguoi dung ban dau
    original_users = len(model._upa_bk)

    incorrect_users = [
        u for u, permissions in model._upa_bk.items()
        if reconstructed_users.get(u, set()) != permissions
    ]

    correct_users = original_users - len(incorrect_users)

    # Kiem tra cac cap User-Permission
    correct = original_pairs & reconstructed_pairs
    missing = original_pairs - reconstructed_pairs
    excess = reconstructed_pairs - original_pairs

    coverage = (
        len(correct) / len(original_pairs)
        if original_pairs else 1.0
    )

    precision = (
        len(correct) / len(reconstructed_pairs)
        if reconstructed_pairs else 1.0
    )

    exact = original_pairs == reconstructed_pairs

    # Tai hien cach dem cua verify() goc
    verify_count = 0

    for u, roles in model._ua.items():
        permissions = set()

        for r in roles:
            permissions.update(model._pa[r])

        verify_count += len(permissions)

    print("\n========== DEBUG VERIFY ==========")
    print("Model _n:", model._n)
    print("Number of clusters:", len(model._users_map))
    print("Cluster pairs:", cluster_pairs)
    print("Original pairs:", len(original_pairs))
    print("Verify counted pairs:", verify_count)
    print("Original Verify:", model.verify())
    print("Calculated Verify:", model._n - verify_count)

    print("\n========== USER VALIDATION ==========")
    print("Original users:", original_users)
    print("Correct users:", correct_users)
    print("Incorrect users:", len(incorrect_users))
    print("Incorrect user IDs:", incorrect_users)

    print("\n========== EXACT VALIDATION ==========")
    print("Original pairs:", len(original_pairs))
    print("Reconstructed pairs:", len(reconstructed_pairs))
    print("Missing:", len(missing))
    print("Excess:", len(excess))
    print(f"Coverage: {coverage * 100:.2f}%")
    print(f"Precision: {precision * 100:.2f}%")
    print("Exact:", exact)

    return {
        "original_users": original_users,
        "correct_users": correct_users,
        "incorrect_users": len(incorrect_users),
        "clusters": len(model._users_map),
        "model_n": model._n,
        "cluster_pairs": cluster_pairs,
        "verify_counted_pairs": verify_count,
        "original_pairs": len(original_pairs),
        "reconstructed_pairs": len(reconstructed_pairs),
        "missing": len(missing),
        "excess": len(excess),
        "coverage": coverage,
        "precision": precision,
        "exact": exact
    }


def run_algorithm(mpr):

    dataset = str(BASE_DIR / "datasets" / DATASET_NAME)

    print("\n" + "=" * 50)
    print("Dataset:", DATASET_NAME)
    print("Algorithm: CRM")
    print("MPR:", mpr)
    print("=" * 50)

    # ==========================================
    # 1. CHAY THUAT TOAN
    # ==========================================

    start = perf_counter()

    model = CRM(
        dataset=dataset,
        mpr=mpr
    )

    model.mine()

    runtime = perf_counter() - start

    # ==========================================
    # 2. KIEM CHUNG QUYEN
    # ==========================================

    validation = verify_crm(model)

    # ==========================================
    # 3. TINH CAC CHI SO
    # ==========================================

    wsc, role_count, ua_count, pa_count = model.get_wsc()

    wsc_correct = (
        wsc == role_count + ua_count + pa_count
    )

    result = {
        "dataset": DATASET_NAME,
        "algorithm": "CRM",
        "mpr": mpr,
        "roles": role_count,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "valid": model.check_solution(),
        "verify": model.verify(),
        "runtime": runtime,
        "wsc_correct": wsc_correct
    }

    result.update(validation)

    # ==========================================
    # 4. IN KET QUA
    # ==========================================

    print("\n========== RESULTS ==========")
    print("Role Count:", role_count)
    print("UA assignments:", ua_count)
    print("PA assignments:", pa_count)
    print("WSC:", wsc)
    print("WSC correct:", wsc_correct)
    print("Valid solution:", result["valid"])
    print("Original Verify:", result["verify"])
    print("Exact validation:", result["exact"])
    print(f"Runtime: {runtime:.6f} seconds")

    return result


def main():

    results = []

    for mpr in MPR_VALUES:
        results.append(run_algorithm(mpr))

    # ==========================================
    # 5. LUU CSV
    # ==========================================

    output_file = (
        BASE_DIR
        / "my_experiments"
        / "crm_domino_mpr_results.csv"
    )

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 50)
    print("Total experiments:", len(results))

    print(
        "All configurations exact:",
        all(r["exact"] for r in results)
    )

    print(
        "All WSC correct:",
        all(r["wsc_correct"] for r in results)
    )

    print("Saved results to:", output_file)


if __name__ == "__main__":
    main()
