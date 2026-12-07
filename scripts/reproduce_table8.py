#!/usr/bin/env python3
"""Regenerate paper Table 8 (and the Figure 13 confusion counts) from the saved predictions.

Reads results/predictions/predictions_{test,datasetA,datasetB}.csv (hashed text, labels,
predictions, scores) and recomputes record counts, precision, recall and F1 for the three
tuned classifiers with the combined feature set. Compares every value with the paper and
prints ALL MATCH THE PAPER, or the list of mismatches (exit code 1). Needs only numpy and pandas.

Usage:  python scripts/reproduce_table8.py
"""
import os
import sys

import numpy as np
import pandas as pd

PRED = os.path.join("results", "predictions")
FS = "Combined (paper)"
MODELS = ["Decision Tree", "Random Forest", "XGBoost"]

# ---- values reported in the paper -------------------------------------------------------
N = {"test": 2184, "datasetA": 42650, "datasetB": 4520}   # Tables 4 and 7
MAL = {"test": 1465, "datasetA": 14584, "datasetB": 2617}
PAPER = {  # Table 8
    "Decision Tree": dict(test=0.9983, A_P=0.4927, A_R=0.8859, A_F1=0.6332, A_X=0.7690, B_P=0.8342, B_R=0.8384, B_F1=0.8363),
    "Random Forest": dict(test=0.9997, A_P=0.6795, A_R=0.8954, A_F1=0.7726, A_X=0.9368, B_P=1.0000, B_R=0.8078, B_F1=0.8937),
    "XGBoost":       dict(test=0.9997, A_P=0.5520, A_R=0.9318, A_F1=0.6933, A_X=0.8510, B_P=0.9955, B_R=0.8494, B_F1=0.9167),
}
CONF = {  # Figure 13: (TN, FP, FN, TP)
    ("Decision Tree", "A"): (14763, 13303, 1664, 12920), ("Decision Tree", "B"): (1467, 436, 423, 2194),
    ("Random Forest", "A"): (21907, 6159, 1526, 13058),  ("Random Forest", "B"): (1903, 0, 503, 2114),
    ("XGBoost", "A"):       (17036, 11030, 995, 13589),  ("XGBoost", "B"):       (1893, 10, 394, 2223),
}
WIKIHOW_RECORDS, WIKIHOW_RF_FP = 8571, 5922               # Section 4.3.3
# -----------------------------------------------------------------------------------------


def conf(y, p):
    y, p = np.asarray(y).astype(int), np.asarray(p).astype(int)
    return (int(((y == 0) & (p == 0)).sum()), int(((y == 0) & (p == 1)).sum()),
            int(((y == 1) & (p == 0)).sum()), int(((y == 1) & (p == 1)).sum()))


def prf(c):
    tn, fp, fn, tp = c
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    return precision, recall, f1


def main():
    data = {}
    for tag in N:
        path = os.path.join(PRED, f"predictions_{tag}.csv")
        if not os.path.exists(path):
            sys.exit(f"Missing {path}. See the README section 'Regenerating the prediction files'.")
        data[tag] = pd.read_csv(path)

    failures = []

    def check(name, got, want, tol=5e-5):
        ok = abs(got - want) <= tol
        if not ok:
            failures.append(f"{name}: got {got:.4f}, paper {want:.4f}")
        return ok

    for tag in N:
        df = data[tag]
        if len(df) != N[tag]:
            failures.append(f"{tag}: {len(df)} records, paper {N[tag]}")
        if int(df["label"].sum()) != MAL[tag]:
            failures.append(f"{tag}: {int(df['label'].sum())} malicious, paper {MAL[tag]}")
        n_dup = int(df["sha256"].duplicated().sum())
        # Section 3.2: normalization created five duplicate payloads in the Kaggle data, so the
        # Kaggle test partition may repeat a hash; Datasets A and B are de-duplicated after normalization.
        limit = 5 if tag == "test" else 0
        if n_dup > limit:
            failures.append(f"{tag}: {n_dup} duplicate payload hashes (allowed: {limit})")
    print(f"Records  test={len(data['test']):,}  Dataset A={len(data['datasetA']):,}  "
          f"Dataset B={len(data['datasetB']):,}")

    test, a, b = data["test"], data["datasetA"], data["datasetB"]
    wh = a["wikihow"].astype(bool)
    if int(wh.sum()) != WIKIHOW_RECORDS:
        failures.append(f"WikiHow records {int(wh.sum())}, paper {WIKIHOW_RECORDS}")
    if int(a.loc[wh, "label"].sum()) != 0:
        failures.append("WikiHow records are not all benign")

    print(f"\n{'Classifier':14s} {'In-dist':>8} | {'A: P':>7} {'R':>7} {'F1':>7} {'F1 excl.':>9} | "
          f"{'B: P':>7} {'R':>7} {'F1':>7}")
    for m in MODELS:
        col = f"{m}|{FS}|pred"
        ref = PAPER[m]
        f_test = prf(conf(test["label"], test[col]))[2]
        c_a = conf(a["label"], a[col])
        p_a, r_a, f_a = prf(c_a)
        f_x = prf(conf(a.loc[~wh, "label"], a.loc[~wh, col]))[2]
        c_b = conf(b["label"], b[col])
        p_b, r_b, f_b = prf(c_b)
        ok = all([check(f"{m} in-dist F1", f_test, ref["test"]),
                  check(f"{m} A precision", p_a, ref["A_P"]), check(f"{m} A recall", r_a, ref["A_R"]),
                  check(f"{m} A F1", f_a, ref["A_F1"]), check(f"{m} A F1 excl. WikiHow", f_x, ref["A_X"]),
                  check(f"{m} B precision", p_b, ref["B_P"]), check(f"{m} B recall", r_b, ref["B_R"]),
                  check(f"{m} B F1", f_b, ref["B_F1"])])
        if c_a != CONF[(m, "A")]:
            failures.append(f"{m} Dataset A confusion {c_a}, paper {CONF[(m, 'A')]}")
            ok = False
        if c_b != CONF[(m, "B")]:
            failures.append(f"{m} Dataset B confusion {c_b}, paper {CONF[(m, 'B')]}")
            ok = False
        print(f"{m:14s} {f_test:8.4f} | {p_a:7.4f} {r_a:7.4f} {f_a:7.4f} {f_x:9.4f} | "
              f"{p_b:7.4f} {r_b:7.4f} {f_b:7.4f}" + ("" if ok else "   <-- MISMATCH"))
        if m == "Random Forest":
            fp_wh = int((a.loc[wh, col] == 1).sum())
            if fp_wh != WIKIHOW_RF_FP:
                failures.append(f"RF WikiHow false positives {fp_wh}, paper {WIKIHOW_RF_FP}")

    print("\nConfusion counts (TN, FP, FN, TP) were compared with Figure 13. The overlap removal "
          "(12 and 1,080 rows, Table 4) happens upstream in notebooks 14-15.")
    if failures:
        print("\nMISMATCHES:")
        for f in failures:
            print("  -", f)
        sys.exit(1)
    print("\nALL MATCH THE PAPER")


if __name__ == "__main__":
    main()
