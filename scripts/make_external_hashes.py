#!/usr/bin/env python3
"""Build the shareable description of the two external datasets: content hashes, labels, overlap flags.

Input  (written by notebooks/14_external_checks.ipynb, NOT committed; contains third-party text):
    export/datasetA_original_and_normalized.csv   (42,662 records after de-duplication on decoded text)
    export/datasetB_original_and_normalized.csv   (5,600 records after de-duplication)
Output (committed):
    results/external_datasets/datasetA_hashes.csv, datasetB_hashes.csv
    columns: sha256_original, sha256_normalized, label, overlap_with_training
`overlap_with_training` marks the rows removed before evaluation (12 for Dataset A, 1,080 for Dataset B).
"""
import hashlib, os, sys
import pandas as pd

SRC, DST = "export", os.path.join("results", "external_datasets")
EXPECTED_OVERLAP = {"A": 12, "B": 1080}


def sha(s):
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()


def main():
    os.makedirs(DST, exist_ok=True)
    for tag in ("A", "B"):
        path = os.path.join(SRC, f"dataset{tag}_original_and_normalized.csv")
        if not os.path.exists(path):
            sys.exit(f"Missing {path}. Run notebooks/14_external_checks.ipynb first.")
        df = pd.read_csv(path)
        orig = "orig" if "orig" in df.columns else "original"
        out = pd.DataFrame({"sha256_original": df[orig].map(sha),
                            "sha256_normalized": df["normalized"].map(sha),
                            "label": df["label"].astype(int),
                            "overlap_with_training": df["overlap_with_training"].astype(bool)})
        out.to_csv(os.path.join(DST, f"dataset{tag}_hashes.csv"), index=False)
        n = int(out["overlap_with_training"].sum())
        note = "" if n == EXPECTED_OVERLAP[tag] else f"  (paper reports {EXPECTED_OVERLAP[tag]})"
        print(f"Dataset {tag}: {len(out):,} records, {n:,} overlap with training{note}")


if __name__ == "__main__":
    main()
