
import sys
from pathlib import Path
from time import perf_counter

# Cho phép Python tìm module trong repository gốc
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "code" / "pucc-idf"))

from pucc_idf import PUCC_IDF


def main():
    dataset = str(BASE_DIR / "datasets" / "domino.txt")

    # Cấu hình thử nghiệm đầu tiên
    mpr = 41
    access_matrix = "upa"
    minimum = "len"
    selection = "first"

    print("Dataset: domino.txt")
    print("Algorithm: PUCC_IDF")
    print(f"MPR: {mpr}")
    print(f"Access matrix: {access_matrix}")
    print(f"Minimum: {minimum}")
    print(f"Selection: {selection}")

    start = perf_counter()

    model = PUCC_IDF(
        dataset,
        mpr,
        access_matrix,
        minimum,
        selection
    )

    model.mine()

    runtime = perf_counter() - start

    wsc, role_count, ua_count, pa_count = model.get_wsc()

    print("\n========== RESULTS ==========")
    print(f"Role Count: {role_count}")
    print(f"UA assignments: {ua_count}")
    print(f"PA assignments: {pa_count}")
    print(f"WSC: {wsc}")
    print(f"Valid solution: {model.check_solution()}")
    print(f"Missing permissions (verify): {model.verify()}")
    print(f"Runtime: {runtime:.6f} seconds")


if __name__ == "__main__":
    main()
