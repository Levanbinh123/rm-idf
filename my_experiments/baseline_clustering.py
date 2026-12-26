
from pathlib import Path
from time import perf_counter

import numpy as np
from sklearn.cluster import AgglomerativeClustering

from inspect_upa import load_upa


def build_jaccard_distance_matrix(upa):
    """
    Tính khoảng cách Jaccard giữa từng cặp user.
    """
    users = sorted(upa.keys())
    n = len(users)

    distances = np.zeros((n, n), dtype=float)

    for i in range(n):
        permissions_i = upa[users[i]]

        for j in range(i + 1, n):
            permissions_j = upa[users[j]]

            intersection = len(permissions_i & permissions_j)
            union = len(permissions_i | permissions_j)

            similarity = intersection / union if union else 1.0
            distance = 1.0 - similarity

            distances[i, j] = distance
            distances[j, i] = distance

    return users, distances


def clustering_role_mining(upa, distance_threshold=0.5):
    """
    Gom nhóm user bằng Agglomerative Clustering.
    Mỗi cụm được chuyển thành một role.
    """
    users, distances = build_jaccard_distance_matrix(upa)

    model = AgglomerativeClustering(
        metric="precomputed",
        linkage="average",
        distance_threshold=distance_threshold,
        n_clusters=None
    )

    labels = model.fit_predict(distances)

    user_assignment = {}
    permission_assignment = {}

    for user_id, cluster_id in zip(users, labels):
        role_id = f"R{cluster_id + 1}"

        user_assignment[user_id] = role_id

        if role_id not in permission_assignment:
            permission_assignment[role_id] = set()

        permission_assignment[role_id].update(upa[user_id])

    return user_assignment, permission_assignment


def evaluate(upa, user_assignment, permission_assignment):
    original_pairs = set()
    predicted_pairs = set()

    for user_id, permissions in upa.items():
        for permission in permissions:
            original_pairs.add((user_id, permission))

    for user_id, role_id in user_assignment.items():
        for permission in permission_assignment[role_id]:
            predicted_pairs.add((user_id, permission))

    correct = original_pairs & predicted_pairs
    excess = predicted_pairs - original_pairs
    missing = original_pairs - predicted_pairs

    coverage = (
        len(correct) / len(original_pairs)
        if original_pairs else 0
    )

    role_count = len(permission_assignment)
    ua_count = len(user_assignment)

    pa_count = sum(
        len(permissions)
        for permissions in permission_assignment.values()
    )

    wsc = ua_count + pa_count + role_count

    print("\n========== EVALUATION ==========")
    print(f"Role Count: {role_count}")
    print(f"UA assignments: {ua_count}")
    print(f"PA assignments: {pa_count}")
    print(f"WSC: {wsc}")

    print(f"Original permissions: {len(original_pairs)}")
    print(f"Reconstructed permissions: {len(predicted_pairs)}")
    print(f"Correct permissions: {len(correct)}")

    print(f"Coverage: {coverage:.2%}")
    print(f"Excess permissions: {len(excess)}")
    print(f"Missing permissions: {len(missing)}")


def main():
    base_dir = Path(__file__).resolve().parent.parent

    dataset_path = base_dir / "datasets" / "domino.txt"

    upa, users, permissions, invalid_lines = load_upa(dataset_path)

    print(f"Dataset: {dataset_path.name}")
    print(f"Users: {len(users)}")
    print(f"Permissions: {len(permissions)}")

    if invalid_lines:
        raise ValueError(f"Invalid lines: {invalid_lines[:10]}")

    start_time = perf_counter()

    thresholds = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]

    for threshold in thresholds:
        print("\n" + "=" * 50)
        print(f"THRESHOLD = {threshold}")
        print("=" * 50)

        start_time = perf_counter()

        user_assignment, permission_assignment = clustering_role_mining(
            upa,
            distance_threshold=threshold
        )

        elapsed = perf_counter() - start_time

        evaluate(upa, user_assignment, permission_assignment)

        print(f"Runtime: {elapsed:.4f} seconds")


if __name__ == "__main__":
    main()
