# Solution du lab 2 · Pipeline DVC

Valeurs obtenues en rejouant le lab à la lettre (DVC 3.67, scikit-learn 1.9, novembre 2026).

## Fichiers ajoutés

```
diabete-lab/
├── .dvc/config                    remote "local" -> ../dvc-remote
├── data/raw/diabetes.csv.dvc      le pointeur (md5 521ac9ee…)
├── data/raw/.gitignore            exclut diabetes.csv de Git
├── data/processed/.gitignore      exclut train.csv et test.csv
├── dvc.yaml                       le pipeline
├── dvc.lock                       son état (empreintes)
├── params.yaml
├── reports/metrics.json           {"accuracy": 0.7338}
└── src/diabete_lab/prepare.py
```

Le code de `prepare.py` et de `train.py` est celui donné dans l'énoncé.

`pyproject.toml` contient en plus :

```toml
[dependency-groups]
dev = ["pytest>=9.2.0", "ruff>=0.17.6"]
mlops = ["dvc>=3.67.1"]

[tool.uv]
default-groups = "all"
```

## Sorties attendues

```
$ uv run dvc repro
Running stage 'prepare':
> python -m diabete_lab.prepare
prepare : 614 train / 154 test
Running stage 'train':
> python -m diabete_lab.train
train : accuracy=0.734

$ uv run dvc repro
'data\raw\diabetes.csv.dvc' didn't change, skipping
Stage 'prepare' didn't change, skipping
Stage 'train' didn't change, skipping
Data and pipelines are up to date.

$ # max_depth: 6 -> 10
$ uv run dvc repro
Stage 'prepare' didn't change, skipping
Running stage 'train':
train : accuracy=0.747

$ uv run dvc params diff
Path         Param            HEAD    workspace
params.yaml  train.max_depth  6       10

$ uv run dvc metrics diff
Path                  Metric    HEAD    workspace    Change
reports/metrics.json  accuracy  0.7338  0.7468       0.013

$ git checkout params.yaml && uv run dvc repro
Stage 'prepare' didn't change, skipping
Stage 'train' is cached - skipping run, checking out outputs
```

La dernière ligne montre le **cache d'exécution** de DVC : cette combinaison exacte de code, données et paramètres a déjà été calculée, DVC restaure le modèle sans réentraîner.

## Réponses aux questions

**Pourquoi `test_size` rend tout périmé ?** `prepare` déclare la section `data` de `params.yaml` : il est périmé (`dvc status` affiche `prepare: changed deps: params.yaml: modified: data`). Sa sortie `train.csv` va changer, et `train` en dépend : il sera relancé à son tour. DVC suit le graphe dans l'ordre.

**Pourquoi `git rm --cached` avant `dvc add` ?** Git suivait le CSV depuis le lab 1. Si les deux outils suivaient le même fichier, Git stockerait quand même le contenu lourd et les deux historiques divergeraient. DVC refuse donc (`already tracked by SCM`). `git rm --cached` retire le fichier de l'index Git sans le supprimer du disque.

**Pourquoi `default-groups = "all"` ?** uv n'installe par défaut que le groupe `dev`, et `uv sync` retire ce qui n'est pas dans les groupes par défaut. Sans ce réglage, le premier `uv sync` après le lab 2 désinstalle DVC (puis MLflow au lab 3) : `dvc: command not found`.

## Pourquoi `cache: false` sur les métriques ? (★★)

Un fichier de métriques est petit et lisible : on veut le voir dans Git, dans les diffs et dans les pull requests, et le comparer entre commits avec `dvc metrics diff`. Avec `cache: true` (le défaut des sorties), DVC le rangerait dans son cache et ne laisserait dans Git qu'une empreinte. `cache: false` dit : « DVC suit ce fichier comme sortie du pipeline, mais c'est Git qui stocke son contenu ».

## Expériences (★★)

```
$ export PYTHONUTF8=1          # Windows uniquement, sinon erreur 'charmap'
$ uv run dvc exp run --set-param train.max_depth=3
$ uv run dvc exp run --set-param train.max_depth=12
$ uv run dvc exp show --md
```

Profondeur 3 : 0,7338 ; profondeur 12 : 0,7403. `dvc exp apply <nom>` reporte une expérience dans l'espace de travail, qu'on commite ensuite.

## Étape `evaluate` avec un plot (★★)

Voir [projet-fil-rouge/dvc.yaml](../../../projet-fil-rouge/dvc.yaml) et [evaluate.py](../../../projet-fil-rouge/src/diabetes_ml/evaluate.py) : la matrice de confusion est écrite en CSV (`actual, predicted, count`) et déclarée avec `template: confusion`. `uv run dvc plots show` génère une page HTML.
