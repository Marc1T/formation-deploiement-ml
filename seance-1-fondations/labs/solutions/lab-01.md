# Solution du lab 1 · Projet uv

Toutes les valeurs ci-dessous ont été obtenues en rejouant le lab à la lettre (uv 0.9, Python 3.11, novembre 2026).

## Arborescence obtenue

```
diabete-lab/
├── .git/                    (créé par uv init)
├── .gitignore               (créé par uv init, complété à l'étape 6)
├── .python-version          -> 3.11
├── .venv/                   (non versionné)
├── README.md
├── data/raw/diabetes.csv    (dans Git jusqu'au lab 2)
├── models/model.joblib      (non versionné)
├── pyproject.toml
├── src/diabete_lab/
│   ├── __init__.py
│   └── train.py
└── uv.lock
```

## pyproject.toml final

```toml
[project]
name = "diabete-lab"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
authors = [
    { name = "Votre Nom", email = "vous@universite.mg" }
]
requires-python = ">=3.11"
dependencies = [
    "joblib>=1.6.0",
    "pandas>=3.1.1",
    "pyyaml>=6.0.4",
    "scikit-learn>=1.9.1",
]

[project.scripts]
diabete-lab = "diabete_lab:main"
diabete-train = "diabete_lab.train:main"

[build-system]
requires = ["uv_build>=0.9.17,<0.10.0"]
build-backend = "uv_build"

[dependency-groups]
dev = [
    "pytest>=9.2.0",
    "ruff>=0.17.6",
]
```

Les bornes basses écrites par `uv add` sont les versions du jour ; les vôtres peuvent être plus récentes. `authors` est rempli à partir de votre configuration Git.

## Sorties attendues

```
$ uv run python -m diabete_lab.train
accuracy test : 0.740

$ grep -c '^\[\[package\]\]' uv.lock
21

$ git ls-files
.gitignore
.python-version
README.md
data/raw/diabetes.csv
pyproject.toml
src/diabete_lab/__init__.py
src/diabete_lab/train.py
uv.lock
```

## Réponses aux questions

**Pourquoi `src/` ?** Avec une disposition `src/`, le paquet n'est importable qu'une fois installé dans l'environnement, ce que fait `uv sync`. On ne peut donc pas croire que « ça marche » simplement parce que le dossier courant est dans le chemin Python. C'est la disposition recommandée pour tout ce qui sera déployé : le comportement en local est le même que dans Docker ou en CI.

**21 paquets pour 6 demandés.** `uv.lock` contient le projet lui-même, vos 6 dépendances directes et leurs dépendances transitives : numpy, scipy, threadpoolctl, python-dateutil, six, tzdata pour pandas et scikit-learn ; iniconfig, packaging, pluggy, pygments, colorama pour pytest. Le nombre exact varie d'une ou deux unités selon les versions du jour. `pyproject.toml` ne liste que les dépendances directes ; `uv.lock` les fige toutes : c'est toute la différence entre « ce que je demande » et « ce que j'obtiens ».

**Pourquoi `--python 3.11` ?** Sans cette option, uv prend la version la plus récente installée sur la machine (3.13 sur le poste de test) et écrit `requires-python = ">=3.13"`. Le projet devient alors incompatible avec les machines en 3.11 et avec les images Docker `python:3.11` de la séance 2.

**Second `uv sync` plus rapide ?** uv garde un cache global des paquets téléchargés (`uv cache dir` pour le voir). Recréer `.venv` à partir du cache prend quelques secondes.

## Test (★★)

`tests/test_train.py` :

```python
from diabete_lab.train import FEATURES


def test_huit_variables():
    assert len(FEATURES) == 8
    assert FEATURES[0] == "pregnancies"
```

`uv run pytest` → `1 passed`.

## `uv add --dev` et `uv tool install` (★★)

- `uv add --dev ruff` : ruff devient une dépendance du projet, figée dans `uv.lock` ; toute l'équipe et la CI ont la même version.
- `uv tool install ruff` (ou `uvx ruff`) : ruff est installé pour vous seul, indépendamment du projet. Pratique pour des utilitaires personnels, mauvais pour la reproductibilité d'un projet partagé.
