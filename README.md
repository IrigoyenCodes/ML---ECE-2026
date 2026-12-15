# B3 Advanced Machine Learning - Final Project

Team: _add names_

| Part | Topic | Dataset | Notebook | MLflow experiment |
| --- | --- | --- | --- | --- |
| I | Regression, regularization and PCA | [100,000 UK Used Car Data set](https://www.kaggle.com/datasets/adityadesai13/used-car-dataset-ford-and-mercedes) | `part1/` | _tbd_ |
| II | Clustering: K-Means vs DBSCAN vs GMM | [Online Retail II](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci) | `part2/` | _tbd_ |

## Layout

```
part1/              notebook(s) and data for Part I
part2/              notebook(s) and data for Part II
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

Run both from the repository root, then open http://127.0.0.1:5000.

MLflow is pinned to 3.12.2, the last release that accepts the `./mlruns` folder
store without extra configuration. With MLflow 3.13 or later, set
`MLFLOW_ALLOW_FILE_STORE=true` before running the command above.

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
MLflow version pin are present.

Final test: clone the repository into a new folder, run the `mlflow ui` command
above and confirm that both experiments, their runs and their plots appear.
