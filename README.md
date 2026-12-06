# Explainable XSS detection: efficiency, explainability and cross-dataset validation

Code and saved results for the paper *Developing an Explainable AI Framework for Detecting
Cross-Site Scripting Attacks in Web Applications* (Thapa, Ujjan and Thankappan, 2026).
Seven classifiers were trained on one XSS dataset; three of them (Decision Tree, Random Forest,
XGBoost) were then evaluated, without retraining, on two external datasets.

## Headline result (full-dataset scores; paper Table 8)

| Classifier | In-dist. F1 | Dataset A F1 | Dataset B F1 |
|---|---|---|---|
| Decision Tree | 0.9983 | 0.6332 | 0.8363 |
| Random Forest | 0.9997 | 0.7726 | 0.8937 |
| XGBoost | 0.9997 | 0.6933 | 0.9167 |

The WikiHow exclusion in Dataset A (8,571 benign records) is a separate diagnostic, not the main result.
Dataset B is only partially independent of the training data (1,080 overlapping payloads were removed).

## Quick check (about 2 minutes, no data download)

```bash
git clone https://github.com/sameer100thapa/xss-detection-xai.git
cd xss-detection-xai
python -m venv .venv && source .venv/bin/activate      # optional but recommended
pip install -r requirements.txt
python scripts/reproduce_table8.py
```

The script reads `results/predictions/` (SHA-256 hashes of the payload text, true labels, predicted
labels and model scores), recomputes the record counts, precision, recall and F1 of Table 8 and the
confusion counts of Figure 13, and prints `ALL MATCH THE PAPER` if every value agrees with the paper
(otherwise it lists the mismatches and exits with code 1). Third-party payload text is not redistributed.

## Regenerating the prediction files

The files in `results/predictions/` are produced from the notebook exports:

1. Run `notebooks/15_feature_ablation.ipynb`. It writes `export/predictions_{test,datasetA,datasetB}.csv`
   (these contain raw payload text and are not committed).
2. Run `python scripts/make_hashed_predictions.py`. It writes `results/predictions/` with a dataset
   identifier, the SHA-256 hash of the text, the true label, and the predicted label and model score of every
   model and feature set. It also adds the `wikihow` flag used for the diagnostic of Section 4.3.3.
3. Run `notebooks/14_external_checks.ipynb`, then `python scripts/make_external_hashes.py`. It writes
   `results/external_datasets/` with content hashes, labels and overlap flags for Datasets A and B.

## Full reproduction

1. Download the datasets (sources and access dates in `data/README.md`).
2. Run the notebooks in `notebooks/` in numeric order. Seeds are fixed (42). Latency and memory depend on
   hardware, so expect run-to-run variation (paper Section 3.9).
3. The table below maps paper items to notebooks.

| Paper item | Notebook(s) |
|---|---|
| Figure 2 (class distribution) | `01_eda` |
| Section 3.2 preprocessing | `02_preprocessing` |
| Section 3.3 features; Figure 5 (fold-internal top-k) | `03_feature_engineering`; `14_external_checks` |
| Tables 2 and 5; Figure 8 (training, tuning, test metrics) | `04_model_training`, `05_evaluation` |
| Table 6; Figure 9 (efficiency profiling) | `07_efficiency_profiling`, `11_efficiency_corrected`, `13_leakfree` |
| Tables 4, 7 and 8; Figures 10-13 (external evaluation) | `14_external_checks`, `15_feature_ablation` (earlier versions: `09`, `10`, `12`) |
| Section 4.3.3 (WikiHow diagnostic) | `14_external_checks`, `15_feature_ablation` |
| Figure 14 (efficiency under distribution shift) | `13_leakfree` |
| Table 9 and bootstrap intervals (feature ablation) | `15_feature_ablation` |
| Section 4.5; Figures 15-18 (LIME and SHAP) | `06_xai_lime_shap`, `08_results_visualization` |

Figures 1, 3, 4, 6 and 7 are diagrams drawn outside the notebooks.

## Environment

The package versions of the final environment are listed in `requirements_freeze.txt`
(Google Colab, CPU only). The original run (Table 5 and the SHAP/LIME analysis) and the isolated-process
timing measurements used earlier Colab installations whose versions were not recorded (paper Section 3.9).
`requirements.txt` is only what the quick check needs (numpy, pandas).

## Data

Kaggle XSS dataset (13,686 records), Mereani and Howe dataset (43,217 records) and
`shengqin/web-attacks` (Hugging Face; 11,046 records). See `data/README.md`.
The original and normalized text of every Kaggle record is in
`data/processed/kaggle_split_original_and_normalized.csv`. The two external datasets are not
redistributed: `results/external_datasets/` holds content hashes, labels and overlap flags, and the notebooks
rebuild the evaluation sets from the original sources.

## Limitations

Single runs; bootstrap intervals reflect resampling of evaluation records only; offline evaluation with no
live firewall test.

## Citation

See `CITATION.cff`.
