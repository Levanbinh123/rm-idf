
from pucc_idf import PUCC_IDF

# 1. Duong dan du lieu
dataset = "../../datasets/domino.txt"

# 2. Khoi tao thuat toan
model = PUCC_IDF(
    dataset=dataset,
    mpr=3,
    access_matrix="upa",
    minimum="len",
    selection="first"
)

# 3. Chay khai pha Role
model.mine()

# 4. Thong ke du lieu
print("=" * 50)
print("THONG KE DU LIEU")
print("=" * 50)

print("So User:", len(model._users))
print("So Permission:", len(model._permissions))
print("So Role:", len(model._pa))
print("So cap quyen ban dau:", model._n)

# 5. In cac Role
print("\nDANH SACH ROLE")

for role_id, permissions in model._pa.items():
    print(f"Role {role_id}: {sorted(permissions)}")

# 6. In User - Role
print("\nDANH SACH USER - ROLE")

for user_id, roles in model._ua.items():
    print(f"User {user_id}: {sorted(roles)}")

# 7. Kiem tra khoi phuc quyen
print("\nKIEM TRA KHOI PHUC QUYEN")

errors = []

for user_id in model._users:
    original = model._upa[user_id]

    reconstructed = set()

    for role_id in model._ua.get(user_id, set()):
        reconstructed.update(model._pa[role_id])

    missing = original - reconstructed
    excess = reconstructed - original

    if missing or excess:
        errors.append({
            "user": user_id,
            "missing": missing,
            "excess": excess
        })

if not errors:
    print("PASS: Tat ca User duoc khoi phuc dung quyen ban dau.")
else:
    print("FAIL: Phat hien sai lech quyen.")

    for error in errors:
        print(error)

print("\nSo User bi sai lech:", len(errors))
