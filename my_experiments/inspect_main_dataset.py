
from pathlib import Path
from collections import Counter
import hashlib

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET = BASE_DIR / "datasets" / "synt_5k_4k.txt"


def main():
    upa = set()
    user_permissions = {}
    permission_users = {}

    invalid_lines = 0
    total_lines = 0

    with open(DATASET, "r", encoding="utf-8") as f:
        for line in f:
            total_lines += 1
            parts = line.split()

            if len(parts) != 2:
                invalid_lines += 1
                continue

            try:
                user_id = int(parts[0])
                permission_id = int(parts[1])
            except ValueError:
                invalid_lines += 1
                continue

            pair = (user_id, permission_id)

            if pair in upa:
                continue

            upa.add(pair)

            user_permissions.setdefault(user_id, set()).add(permission_id)
            permission_users.setdefault(permission_id, set()).add(user_id)

    user_counts = [
        len(permissions)
        for permissions in user_permissions.values()
    ]

    permission_counts = [
        len(users)
        for users in permission_users.values()
    ]

    sha256 = hashlib.sha256(DATASET.read_bytes()).hexdigest()

    print("========== MAIN DATASET STATISTICS ==========")
    print("Dataset:", DATASET.name)
    print("Total lines:", total_lines)
    print("Invalid lines:", invalid_lines)
    print("Duplicate pairs:", total_lines - invalid_lines - len(upa))
    print("Users:", len(user_permissions))
    print("Permissions:", len(permission_users))
    print("UPA pairs:", len(upa))

    print("\n========== USER PERMISSION DISTRIBUTION ==========")
    print("Min permissions/user:", min(user_counts))
    print("Max permissions/user:", max(user_counts))
    print("Average permissions/user:", round(sum(user_counts) / len(user_counts), 2))

    print("\n========== PERMISSION USER DISTRIBUTION ==========")
    print("Min users/permission:", min(permission_counts))
    print("Max users/permission:", max(permission_counts))
    print("Average users/permission:", round(sum(permission_counts) / len(permission_counts), 2))

    print("\n========== MPR CONFIGURATION ==========")
    max_ppr = max(user_counts)

    print("max_ppr:", max_ppr)
    print("MPR 20%:", int(max_ppr * 0.2))
    print("MPR 50%:", int(max_ppr * 0.5))
    print("MPR 100%:", max_ppr)

    print("\nSHA256:", sha256)


if __name__ == "__main__":
    main()
