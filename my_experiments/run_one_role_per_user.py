
import csv
from pathlib import Path
from time import perf_counter

from inspect_upa import load_upa

ROOT = Path(__file__).resolve().parent.parent

DATASET = ROOT / "datasets" / "domino.txt"
OUTPUT = ROOT / "my_experiments" / "one_role_per_user_results.csv"


def mine_one_role_per_user(upa):
    ua = {}
    pa = {}

    for index, (user, permissions) in enumerate(
        sorted(upa.items()), start=1
    ):
        role = f"R{index}"

        # Mỗi user có một role riêng
        ua[user] = role

        # Role giữ đúng quyền của user
        pa[role] = set(permissions)

    return ua, pa


def evaluate(upa, ua, pa):
    original = {
        (user, permission)
        for user, permissions in upa.items()
        for permission in permissions
    }

    reconstructed = {
        (user, permission)
        for user, role in ua.items()
        for permission in pa[role]
    }

    correct = original & reconstructed
    excess = reconstructed - original
    missing = original - reconstructed

    roles = len(pa)
    ua_count = len(ua)
    pa_count = sum(len(perms) for perms in pa.values())

    wsc = roles + ua_count + pa_count

    coverage = (
        len(correct) / len(original) * 100
        if original else 0
    )

    return {
        "roles": roles,
        "ua": ua_count,
        "pa": pa_count,
        "wsc": wsc,
        "original_pairs": len(original),
        "reconstructed_pairs": len(reconstructed),
        "coverage_percent": round(coverage, 4),
        "excess": len(excess),
        "missing": len(missing),
        "exact_match": original == reconstructed
    }


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Không tìm thấy: {DATASET}")

    upa, users, permissions, invalid_lines = load_upa(DATASET)

    if invalid_lines:
        raise ValueError(
            f"Dataset có dòng lỗi: {invalid_lines[:10]}"
        )

    start = perf_counter()

    ua, pa = mine_one_role_per_user(upa)

    runtime = perf_counter() - start

    result = {
        "dataset": DATASET.name,
        "users": len(users),
        "permissions": len(permissions),
        "upa_pairs": sum(len(x) for x in upa.values()),
        **evaluate(upa, ua, pa),
        "runtime_seconds": round(runtime, 6)
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(result.keys())
        )

        writer.writeheader()
        writer.writerow(result)

    print("\n===== ONE ROLE PER USER =====")

    for key, value in result.items():
        print(f"{key}: {value}")

    print(f"\nĐã lưu kết quả: {OUTPUT}")


if __name__ == "__main__":
    main()
