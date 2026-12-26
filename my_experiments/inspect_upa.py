
from pathlib import Path
from collections import Counter


def load_upa(file_path):
    """
    Đọc file UPA dạng:
    user_id permission_id

    Trả về:
    - upa: dictionary User -> set(Permissions)
    - users: tập hợp user
    - permissions: tập hợp permission
    """

    upa = {}
    invalid_lines = []

    with open(file_path, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            parts = line.split()

            if len(parts) != 2:
                invalid_lines.append(line_number)
                continue

            try:
                user_id = int(parts[0])
                permission_id = int(parts[1])
            except ValueError:
                invalid_lines.append(line_number)
                continue

            if user_id not in upa:
                upa[user_id] = set()

            upa[user_id].add(permission_id)

    users = set(upa.keys())

    permissions = set()
    for user_permissions in upa.values():
        permissions.update(user_permissions)

    return upa, users, permissions, invalid_lines


def inspect_dataset(file_path):
    print("\n" + "=" * 50)
    print("DATASET:", file_path)
    print("=" * 50)

    upa, users, permissions, invalid = load_upa(file_path)

    total_pairs = sum(len(p) for p in upa.values())

    print("Number of users:", len(users))
    print("Number of permissions:", len(permissions))
    print("Number of unique pairs:", total_pairs)
    print("Invalid lines:", len(invalid))

    # Thống kê số permission trên mỗi user
    user_permission_counts = [
        len(up) for up in upa.values()
    ]

    print("\nPermissions per user:")
    print("Minimum:", min(user_permission_counts))
    print("Maximum:", max(user_permission_counts))
    print(
        "Average:",
        round(sum(user_permission_counts) / len(users), 2)
    )

    # Thống kê số user có mỗi permission
    permission_user_counts = Counter()

    for user_id, user_permissions in upa.items():
        for permission_id in user_permissions:
            permission_user_counts[permission_id] += 1

    print("\nUsers per permission:")
    print("Minimum:", min(permission_user_counts.values()))
    print("Maximum:", max(permission_user_counts.values()))
    print(
        "Average:",
        round(
            sum(permission_user_counts.values())
            / len(permissions),
            2
        )
    )

    # Kiểm tra dữ liệu mẫu
    print("\nFirst 5 users:")
    for user_id in sorted(users)[:5]:
        print(
            f"User {user_id}:",
            sorted(upa[user_id])
        )

    return upa


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent

    synthetic_path = base_dir / "datasets" / "synt_5k_4k.txt"
    domino_path = base_dir / "datasets" / "domino.txt"

    upa_synthetic = inspect_dataset(synthetic_path)
    upa_domino = inspect_dataset(domino_path)
