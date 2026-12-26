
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


DATASET_NAME = "synt_5k_4k.txt"
DATASET = str(BASE_DIR / "datasets" / DATASET_NAME)

MPR_VALUES = [3, 8, 16]


def validate_original_users(model):

    original_users = 0
    correct_users = 0
    incorrect_users = []

    for cluster_id, users_in_cluster in model._users_map.items():

        assigned_roles = model._ua.get(cluster_id, set())

        reconstructed_permissions = set()

        for role_id in assigned_roles:
            reconstructed_permissions.update(model._pa[role_id])

        for user_id in users_in_cluster:

            original_users += 1

            original_permissions = model._upa_bk[user_id]

            if reconstructed_permissions == original_permissions:
                correct_users += 1
            else:
                incorrect_users.append(user_id)

    return original_users, correct_users, incorrect_users


def run_crm(mpr):

    print(f"\nRunning CRM | MPR = {mpr}")

    start = perf_counter()

    model = CRM(
        dataset=DATASET,
        mpr=mpr
    )

    model.mine()

    runtime = perf_counter() - start

    # Validate tren user goc
    original_users, correct_users, incorrect_users = (
        validate_original_users(model)
    )

    # Lay cac chi so
    wsc, role_count, ua_count, pa_count = model.get_wsc()

    valid = model.check_solution()

    result = {
        "dataset": DATASET_NAME,
        "algorithm": "CRM",
        "mpr": mpr,
        "roles": role_count,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "valid": valid,
        "original_users": original_users,
        "correct_users": correct_users,
        "incorrect_users": len(incorrect_users),
        "original_users_valid": len(incorrect_users) == 0,
        "verify": model.verify(),
        "runtime": runtime
    }

    print("Role Count:", role_count)
    print("UA assignments:", ua_count)
    print("PA assignments:", pa_count)
    print("WSC:", wsc)

    print("\n========== ORIGINAL USER VALIDATION ==========")
    print("Original users:", original_users)
    print("Correct users:", correct_users)
    print("Incorrect users:", len(incorrect_users))
    print("All original users valid:", len(incorrect_users) == 0)

    print("\nValid solution:", valid)
    print("Verify:", result["verify"])
    print(f"Runtime: {runtime:.6f} seconds")

    return result


def main():

    results = []

    for mpr in MPR_VALUES:

        print("\n" + "=" * 55)
        print("MPR:", mpr)
        print("=" * 55)

        result = run_crm(mpr)
        results.append(result)

    output_file = (
        BASE_DIR
        / "my_experiments"
        / "crm_main_results.csv"
    )

    with open(output_file, "w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("ALL CRM EXPERIMENTS COMPLETED")
    print("Total runs:", len(results))
    print("Saved results to:", output_file)


if __name__ == "__main__":
    main()
