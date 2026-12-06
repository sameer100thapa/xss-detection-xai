#!/usr/bin/env python3
"""Turn the raw prediction exports of notebook 15 into shareable, hashed files.

Input  (written by notebooks/15_feature_ablation.ipynb, NOT committed):
    export/predictions_test.csv, export/predictions_datasetA.csv, export/predictions_datasetB.csv
Output (committed):
    results/predictions/predictions_{test,datasetA,datasetB}.csv

The payload text is replaced by its SHA-256 hash so third-party text is not redistributed.
For Dataset A a boolean column `wikihow` is added (text contains 'wikihow.com'), because the
WikiHow diagnostic of Section 4.3.3 cannot be recomputed from hashes alone.
Model columns keep the notebook's names: '<model>|<feature set>|pred' and '<model>|<feature set>|score'.
"""
import hashlib, os, sys
import pandas as pd

SRC, DST = "export", os.path.join("results", "predictions")
TAGS = ["test", "datasetA", "datasetB"]

def sha(s: str) -> str:
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()

def main():
    os.makedirs(DST, exist_ok=True)
    for tag in TAGS:
        path = os.path.join(SRC, f"predictions_{tag}.csv")
        if not os.path.exists(path):
            sys.exit(f"Missing {path}. Run notebooks/15_feature_ablation.ipynb first.")
        df = pd.read_csv(path)
        out = pd.DataFrame({"sha256": df["text"].map(sha), "label": df["label"].astype(int)})
        if tag == "datasetA":
            out["wikihow"] = df["text"].astype(str).str.contains("wikihow.com", case=False, na=False)
        for c in df.columns:
            if c not in ("text", "label"):
                out[c] = df[c]
        out.to_csv(os.path.join(DST, f"predictions_{tag}.csv"), index=False)
        print(f"{tag}: {len(out):,} rows -> {DST}/predictions_{tag}.csv")

if __name__ == "__main__":
    main()
