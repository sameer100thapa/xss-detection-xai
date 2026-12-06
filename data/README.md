# Data

This folder holds the Kaggle XSS dataset used for training, and the
processed feature files derived from it. The two external evaluation
datasets are **not** redistributed here.

## Included

| Path | What it is |
|---|---|
| `raw/XSS_dataset.csv` | Kaggle XSS dataset (13,686 records), Shah and Hussain, 2024 |
| `processed/X_train_selected.npy`, `X_test_selected.npy` | Selected 1,000-feature matrices (original run) |
| `processed/y_train.npy`, `y_test.npy` | Labels (benign = 0, malicious = 1) |
| `processed/tfidf_vectorizer.pkl` | Fitted TF-IDF vectorizer |
| `processed/selected_feature_idx.pkl` | Information Gain feature indices |

The `.pkl` files were created with the package versions listed in
`requirements_freeze.txt` (original run: versions not recorded, see paper Section 3.9).

## Not included (download from the original sources)

| Dataset | Source | Accessed |
|---|---|---|
| Kaggle XSS dataset | https://www.kaggle.com/datasets/syedsaqlainhussain/cross-site-scripting-xss-dataset-for-deep-learning | 15 Nov 2026 |
| Mereani and Howe (Dataset A), file `Payloads.csv`, 43,217 records | https://github.com/fmereani/Cross-Site-Scripting-XSS | 15 Nov 2026 |
| shengqin/web-attacks (Dataset B), test and validate splits, 11,046 records | https://huggingface.co/datasets/shengqin/web-attacks | 15 Nov 2026 |

The redistribution terms of the two external datasets were not verified,
so only hashes of their contents, labels and overlap flags are provided
(see `results/predictions/`).

## Checksums

`checksums.sha256` lists SHA-256 checksums of the original downloaded files.
Compare them with your own downloads to confirm you have the same data.
