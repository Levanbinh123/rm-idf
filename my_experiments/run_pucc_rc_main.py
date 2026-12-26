
import sys
import csv
from pathlib import Path
from time import perf_counter

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(BASE_DIR / "code" / "pucc-idf")
)

from pucc_idf import PUCC_R, PUCC_C

DATASET_NAME = "synt_5k_4k.txt"
DATASET = str(BASE_DIR / "datasets" / DATASET_NAME)

MPR_VALUES = [3, 8, 16]

def run_algorithm(algorithm_name, algorithm_class, mpr):

    print(f"\nRunning {algorithm_name} | MPR = {mpr}")

    start = perf_counter()

    model = algorithm_class(
        dataset=DATASET,
        mpr=mpr
    )

    model.mine()

    runtime = perf_counter() - start

    wsc, role_count, ua_count, pa_count = model.get_wsc()

    valid = model.check_solution()
    verify = model.verify()

    result = {
        "dataset": DATASET_NAME,
        "algorithm": algorithm_name,
        "mpr": mpr,
        "roles": role_count,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "valid": valid,
        "verify": verify,
        "runtime": runtime
    }

    print("Role Count:", role_count)
    print("UA assignments:", ua_count)
    print("PA assignments:", pa_count)
    print("WSC:", wsc)
    print("Valid solution:", valid)
    print("Verify:", verify)
    print(f"Runtime: {runtime:.6f} seconds")

    return result

def main():

    results = []

    algorithms = [
        ("PUCC_R", PUCC_R),
        ("PUCC_C", PUCC_C)
    ]

    for mpr in MPR_VALUES:

        print("\n" + "=" * 55)
        print("MPR:", mpr)
        print("=" * 55)

        for algorithm_name, algorithm_class in algorithms:

            result = run_algorithm(
                algorithm_name,
                algorithm_class,
                mpr
            )

            results.append(result)

    output_file = (
        BASE_DIR
        / "my_experiments"
        / "pucc_rc_main_results.csv"
    )

    with open(output_file, "w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 55)
    print("ALL EXPERIMENTS COMPLETED")
    print("Total runs:", len(results))
    print("Saved results to:", output_file)

if __name__ == "__main__":
    main()