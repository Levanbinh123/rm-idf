
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FILES = [
    "pucc_rc_domino_mpr_results.csv",
    "crm_domino_mpr_results.csv",
    "pucc_rc_main_results.csv",
    "crm_main_results.csv"
]

frames = []

for filename in FILES:
    path = BASE_DIR / filename

    if not path.exists():
        raise FileNotFoundError(path)

    df = pd.read_csv(path)
    frames.append(df)

    print(f"Loaded: {filename} - {len(df)} rows")

results = pd.concat(frames, ignore_index=True)

# Chuan hoa ten thuat toan
results["algorithm"] = (
    results["algorithm"]
    .str.strip()
    .str.replace("_", "-", regex=False)
    .str.upper()
)

# Chi lay cac MPR chung
results = results[
    results["mpr"].isin([3, 8, 16])
].copy()

# Baseline One Role per User
BASELINE = {
    "domino.txt": 888,
    "synt_5k_4k.txt": 23537
}

results["baseline_wsc"] = (
    results["dataset"].map(BASELINE)
)

if results["baseline_wsc"].isna().any():
    raise ValueError("Unknown dataset name")

# Ty le giam WSC
results["wsc_reduction_pct"] = (
    (results["baseline_wsc"] - results["wsc"])
    / results["baseline_wsc"] * 100
)

# Kiem tra cong thuc WSC
results["wsc_correct"] = (
    results["roles"]
    + results["ua"]
    + results["pa"]
    == results["wsc"]
)

# Doi runtime sang mili giay
results["runtime_ms"] = results["runtime"] * 1000

# Kiem tra trung cau hinh
keys = ["dataset", "algorithm", "mpr"]

if results.duplicated(keys).any():
    raise ValueError("Duplicate configurations")

# Sap xep ket qua
results = results.sort_values(
    ["dataset", "mpr", "algorithm"]
)

# Luu toan bo ket qua
output = BASE_DIR / "comparison_two_datasets.csv"

results.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

# In bang tong hop
columns = [
    "dataset",
    "algorithm",
    "mpr",
    "roles",
    "ua",
    "pa",
    "wsc",
    "wsc_reduction_pct",
    "runtime",
    "valid",
    "wsc_correct"
]

print("\n========== COMPARISON ==========")

print(
    results[columns]
    .round(6)
    .to_string(index=False)
)

print("\n========== WSC TABLE ==========")

print(
    results.pivot(
        index=["dataset", "mpr"],
        columns="algorithm",
        values="wsc"
    )
)

print("\n========== SUMMARY ==========")
print("Total configurations:", len(results))
print("Expected configurations: 18")
print("All WSC correct:", results["wsc_correct"].all())
print("Saved:", output)

if len(results) != 18:
    print("WARNING: Check missing configurations")
