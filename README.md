# xss-detection-xai
Explainable AI framework for XSS attack detection using LIME/SHAP

# Explainable XSS detection: efficiency, explainability and cross-dataset validation

Code and saved results for the paper *[Developing an Explainable AI Framework for Detecting Cross-Site Scripting Attacks in Web Applications]* [2026].
Seven classifiers were trained on one XSS dataset; three were then evaluated, without retraining, on two external datasets.

## Headline result (full-dataset scores; paper Table 7)
| Classifier | In-dist. F1 | Dataset A F1 | Dataset B F1 |
|---|---|---|---|
| Decision Tree | 0.9983 | 0.6332 | 0.8363 |
| Random Forest | 0.9997 | 0.7726 | 0.8937 |
| XGBoost | 0.9997 | 0.6933 | 0.9167 |

The WikiHow exclusion in Dataset A (8,571 benign records) is a separate diagnostic, not the main result.
Dataset B is only partially independent of the training data (1,080 overlapping payloads removed).

## Quick check (about 2 minutes, no data download)
```bash
git clone https://github.com/sameer100thapa/xss-detection-xai.git && cd xss-detection-xai
pip install -r requirements.txt
python scripts/reproduce_table7.py
```
Expected: record counts and F1 scores match Table 7 (the script prints `ALL MATCH THE PAPER`).
Predictions are stored with hashed payload text and labels; third-party text is not redistributed.

## Full reproduction
1. Download the datasets (links and checksums in `data/README.md`).
2. Run the notebooks in `notebooks/` in numeric order; the table below maps paper items to notebooks.
3. Seeds are fixed (42). Latency and memory depend on hardware; expect run-to-run variation (Section 3.9).

| Paper item | Notebook |
|---|---|
| ... fill from Step 3 ... | ... |

## Environment
Python 3.13.18, scikit-learn 1.6.1, XGBoost 3.4.1, NumPy 2.4.6, pandas 2.2.3 (Google Colab, CPU).
The original run and the SHAP/LIME analysis used earlier, unrecorded Colab installations.
`environment/requirements_freeze_colab.txt` lists the final environment.

## Data
Kaggle XSS dataset (13,686 records), Mereani and Howe dataset (43,217 records),
`shengqin/web-attacks` (Hugging Face; 11,046 records). See `data/README.md` for sources and licences.

## Limitations
Single runs; bootstrap intervals reflect resampling of evaluation records only; offline evaluation, no live firewall test.

## Citation
See `CITATION.cff`.
