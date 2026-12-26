
import csv
import random
import sys
from pathlib import Path
from time import perf_counter

# Thư mục gốc repo rm-idf
ROOT = Path(__file__).resolve().parent.parent
CODE_DIR = ROOT / "code" / "pucc-idf"
DATASET = ROOT / "datasets" / "synt_5k_4k.txt"
OUTPUT = ROOT / "my_experiments" / "rm_idf_main_results.csv"

sys.path.insert(0, str(CODE_DIR))

from pucc_idf import PUCC_IDF

FIELDS = [
    "dataset", "mpr", "access_matrix", "minimum",
    "selection", "seed", "roles", "ua", "pa",
    "wsc", "valid", "verify", "runtime_seconds"
]


def run_one(mpr, access_matrix, minimum, selection, seed):
    if seed is not None:
        random.seed(seed)

    start = perf_counter()

    model = PUCC_IDF(
        dataset=str(DATASET),
        mpr=mpr,
        access_matrix=access_matrix,
        minimum=minimum,
        selection=selection
    )

    model.mine()

    runtime = perf_counter() - start

    wsc, roles, ua, pa = model.get_wsc()

    return {
        "dataset": DATASET.name,
        "mpr": mpr,
        "access_matrix": access_matrix,
        "minimum": minimum,
        "selection": selection,
        "seed": "" if seed is None else seed,
        "roles": roles,
        "ua": ua,
        "pa": pa,
        "wsc": wsc,
        "valid": model.check_solution(),
        "verify": model.verify(),
        "runtime_seconds": round(runtime, 6)
    }


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Không tìm thấy dataset: {DATASET}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()

        total = 0

        for mpr in [3, 8, 16]:
            for access_matrix in ["upa", "uncupa"]:
                for minimum in ["len", "idf"]:
                    for selection in ["first", "rnd", "idf"]:

                        seeds = [0, 1, 2] if selection == "rnd" else [None]

                        for seed in seeds:
                            print(
                                f"\nMPR={mpr} | {access_matrix} | "
                                f"{minimum} | {selection} | seed={seed}",
                                flush=True
                            )

                            result = run_one(
                                mpr,
                                access_matrix,
                                minimum,
                                selection,
                                seed
                            )

                            writer.writerow(result)
                            f.flush()

                            total += 1

                            print(
                                f"Roles={result['roles']} | "
                                f"UA={result['ua']} | "
                                f"PA={result['pa']} | "
                                f"WSC={result['wsc']} | "
                                f"Valid={result['valid']} | "
                                f"Verify={result['verify']} | "
                                f"Time={result['runtime_seconds']}s",
                                flush=True
                            )

    print(f"\nHoàn thành {total} lần chạy.")
    print(f"Kết quả: {OUTPUT}")


if __name__ == "__main__":
    main()
