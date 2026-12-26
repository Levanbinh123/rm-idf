
import sys
import csv
import random
from pathlib import Path
from time import perf_counter

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(BASE_DIR / "code" / "pucc-idf")
)

from pucc_idf import PUCC_IDF


# Chỉ chạy bổ sung hai giá trị MPR mới.
# Kết quả MPR = 41 hiện có sẽ được giữ nguyên.
MPR_VALUES = [3, 8, 16]

ACCESS_MATRICES = ["upa", "uncupa"]
MINIMUM_OPTIONS = ["len", "idf"]
SELECTION_OPTIONS = ["first", "rnd", "idf"]

# Mỗi cấu hình random chạy với 3 seed.
RANDOM_SEEDS = [0, 1, 2]

OUTPUT_FILE = (
    BASE_DIR / "my_experiments" / "pucc_idf_domino_mpr_results.csv"
)

FIELDNAMES = [
    "dataset",
    "mpr",
    "access_matrix",
    "minimum",
    "selection",
    "seed",
    "roles",
    "ua",
    "pa",
    "wsc",
    "valid",
    "verify",
    "runtime"
]


def run_experiment(mpr, access_matrix, minimum, selection, seed=None):
    dataset = str(BASE_DIR / "datasets" / "domino.txt")

    if seed is not None:
        random.seed(seed)

    start = perf_counter()

    model = PUCC_IDF(
        dataset=dataset,
        mpr=mpr,
        access_matrix=access_matrix,
        minimum=minimum,
        selection=selection
    )

    model.mine()

    runtime = perf_counter() - start

    wsc, role_count, ua_count, pa_count = model.get_wsc()

    return {
        "dataset": "domino.txt",
        "mpr": mpr,
        "access_matrix": access_matrix,
        "minimum": minimum,
        "selection": selection,
        "seed": seed,
        "roles": role_count,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "valid": model.check_solution(),
        "verify": model.verify(),
        "runtime": runtime
    }


def load_existing_results():
    if not OUTPUT_FILE.exists():
        return []

    with open(OUTPUT_FILE, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def make_result_key(row):
    return (
        str(row["dataset"]),
        str(row["mpr"]),
        str(row["access_matrix"]),
        str(row["minimum"]),
        str(row["selection"]),
        "" if row["seed"] in (None, "") else str(row["seed"])
    )


def save_results(results):
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(results)


def main():
    results = load_existing_results()

    existing_keys = {
        make_result_key(row)
        for row in results
    }

    print("Existing results:", len(results))
    print("New MPR values:", MPR_VALUES)
    print("-" * 80)

    added = 0
    skipped = 0

    for mpr in MPR_VALUES:
        for access_matrix in ACCESS_MATRICES:
            for minimum in MINIMUM_OPTIONS:
                for selection in SELECTION_OPTIONS:

                    seeds = (
                        RANDOM_SEEDS
                        if selection == "rnd"
                        else [None]
                    )

                    for seed in seeds:

                        expected_key = (
                            "domino.txt",
                            str(mpr),
                            access_matrix,
                            minimum,
                            selection,
                            "" if seed is None else str(seed)
                        )

                        if expected_key in existing_keys:
                            print(
                                f"SKIP | MPR={mpr} | "
                                f"{access_matrix} | {minimum} | "
                                f"{selection} | Seed={seed}"
                            )
                            skipped += 1
                            continue

                        result = run_experiment(
                            mpr,
                            access_matrix,
                            minimum,
                            selection,
                            seed
                        )

                        results.append(result)
                        existing_keys.add(expected_key)
                        added += 1

                        # Lưu ngay sau mỗi lần chạy để tránh mất kết quả.
                        save_results(results)

                        print(
                            f"MPR={mpr:3} | "
                            f"{access_matrix:7} | "
                            f"{minimum:4} | "
                            f"{selection:5} | "
                            f"Seed={str(seed):4} | "
                            f"Roles={result['roles']:3} | "
                            f"WSC={result['wsc']:4} | "
                            f"Valid={result['valid']} | "
                            f"Time={result['runtime']:.6f}s"
                        )

    print("\n" + "=" * 80)
    print("EXPERIMENT COMPLETED")
    print("New results:", added)
    print("Skipped existing results:", skipped)
    print("Total results:", len(results))
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
