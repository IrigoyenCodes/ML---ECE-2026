# B3 Advanced Machine Learning - Final Project

Used car pricing and customer segmentation, with every experiment tracked in MLflow.

Team: _tbd_

## The two parts

| | Part I | Part II |
| --- | --- | --- |
| Problem | Regression: predict the price of a used car | Clustering: find groups of customers of an online shop |
| Question | Do regularization and PCA improve a plain linear regression? | Do K-Means, DBSCAN and GMM find the same groups, and which result is most useful? |
| Dataset | [100,000 UK Used Car Data set](https://www.kaggle.com/datasets/adityadesai13/used-car-dataset-ford-and-mercedes) | [Online Retail II](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci) |
| Models | Linear regression, Ridge, Lasso, ElasticNet, each with and without PCA | K-Means, Gaussian Mixture, DBSCAN |
| Notebook | `part1/` | `part2/` |
| MLflow experiment | _tbd_ | _tbd_ |

## Repository layout

```
part1/              notebook and data for Part I
part2/              notebook and data for Part II
mlruns/             MLflow tracking data for both parts (one experiment per part)
report.pdf          final report
presentation.pptx   slides
requirements.txt    Python dependencies, including the MLflow version
scripts/            check_submission.py, a pre-submission check
```

## Viewing the experiments

```bash
pip install -r requirements.txt
```

```bash
mlflow ui --backend-store-uri ./mlruns
```

Run both from the repository root, then open http://127.0.0.1:5000. Each part
has its own experiment; every run carries its parameters, metrics, fitted
model and plots.

MLflow is pinned to 3.12.2, the last release that accepts the `./mlruns` folder
store without extra configuration. With MLflow 3.13 or later, set
`MLFLOW_ALLOW_FILE_STORE=true` before running the command above.

## Data

Both datasets come from Kaggle (a free account is needed to download).

- **Part I.** Download the dataset and put the per-brand CSV files in
  `part1/data/`. The notebook merges them and adds the brand as a column.
- **Part II.** Download the dataset and put the sales file in `part2/data/`.
  The notebook cleans the sales lines and builds one row per customer
  (recency, frequency, monetary value). The raw sales file is close to
  GitHub's 100 MB limit and is not committed; the per-customer table is.

## Results

Every number below comes from an MLflow run and uses the metric name logged in
that run.

### Part I - test set

| Run | test_rmse | test_mae | test_r2 |
| --- | --- | --- | --- |
| Linear regression | _tbd_ | _tbd_ | _tbd_ |
| Regularized model | _tbd_ | _tbd_ | _tbd_ |
| PCA + linear regression | _tbd_ | _tbd_ | _tbd_ |
| PCA + regularized model | _tbd_ | _tbd_ | _tbd_ |

### Part II - final models

| Run | Clusters | Silhouette | Noise share |
| --- | --- | --- | --- |
| K-Means | _tbd_ | _tbd_ | - |
| GMM | _tbd_ | _tbd_ | - |
| DBSCAN | _tbd_ | _tbd_ | _tbd_ |

The interpretation of these results is in `report.pdf`.

## Logging to the shared store

Every notebook logs to the single `mlruns/` folder at the repository root.
The first cell of each notebook moves to the root and points MLflow there:

```python
import os
from pathlib import Path
import mlflow

REPO_ROOT = Path.cwd() if (Path.cwd() / "requirements.txt").exists() else Path.cwd().parent
os.chdir(REPO_ROOT)
mlflow.set_tracking_uri("./mlruns")
```

After that cell, paths are relative to the root (for example `part1/data/...`).

Three rules keep the store readable after a clone:

1. Set the tracking URI before logging anything. Otherwise MLflow creates a
   second store next to the notebook.
2. Log at least one parameter, one metric and one artifact in every run. Git
   does not store empty folders, and MLflow reports a run as "not found" when
   its `params/`, `metrics/` or `artifacts/` folder is missing.
3. Run the check below before every commit that touches `mlruns/`. MLflow
   records absolute paths of the machine that logged the run; the check
   rewrites them to relative ones so plots and models open on any machine.

## Before submitting

```bash
python scripts/check_submission.py --fix
```

The script repairs the artifact paths, then checks that `mlruns/` is at the
root, is not git-ignored and is fully committed, that no file is near GitHub's
100 MB limit, and that the notebooks, `report.pdf`, `presentation.pptx` and the
MLflow version pin are present. It also warns while this README still contains
`_tbd_` placeholders.

Final test: clone the repository into a new folder, run the `mlflow ui` command
above and confirm that both experiments, their runs and their plots appear.

## Use of AI

The notebooks, the models and the MLflow logging were written by the team. An
AI assistant was used for the repository setup (`requirements.txt`,
`.gitignore`, `scripts/check_submission.py`, this README) and for planning
the work.
