
from pathlib import Path
from inspect_upa import load_upa


def one_role_per_user(upa):
    """
    Mỗi user có một role riêng.
    Role chứa đúng permissions của user.
    """

    user_assignment = {}
    permission_assignment = {}

    for index, user_id in enumerate(sorted(upa), start=1):
        role_id = f"R{index}"

        # Gán user vào role
        user_assignment[user_id] = role_id

        # Gán permissions cho role
        permission_assignment[role_id] = set(upa[user_id])

    return user_assignment, permission_assignment


def evaluate(upa, user_assignment, permission_assignment):
    original_pairs = set()
    predicted_pairs = set()

    for user_id, permissions in upa.items():
        for permission in permissions:
            original_pairs.add((user_id, permission))

    # Tái tạo quyền từ UA và PA
    for user_id, role_id in user_assignment.items():
        role_permissions = permission_assignment[role_id]

        for permission in role_permissions:
            predicted_pairs.add((user_id, permission))

    correct = original_pairs & predicted_pairs
    excess = predicted_pairs - original_pairs
    missing = original_pairs - predicted_pairs

    coverage = len(correct) / len(original_pairs) if original_pairs else 0

    role_count = len(permission_assignment)
    ua_count = len(user_assignment)
    pa_count = sum(len(p) for p in permission_assignment.values())

    # WSC với trọng số w1 = w2 = w3 = 1
    wsc = ua_count + pa_count + role_count

    print("\n========== EVALUATION ==========")
    print("Role Count:", role_count)
    print("UA assignments:", ua_count)
    print("PA assignments:", pa_count)
    print("WSC:", wsc)
    print("Original permissions:", len(original_pairs))
    print("Reconstructed permissions:", len(predicted_pairs))
    print("Correct permissions:", len(correct))
    print("Coverage:", round(coverage * 100, 2), "%")
    print("Excess permissions:", len(excess))
    print("Missing permissions:", len(missing))


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    dataset_path = base_dir / "datasets" / "synt_5k_4k.txt"

    upa, users, permissions, invalid = load_upa(dataset_path)

    ua, pa = one_role_per_user(upa)

    print("Dataset: domino.txt")
    print("Users:", len(users))
    print("Permissions:", len(permissions))

    evaluate(upa, ua, pa)
