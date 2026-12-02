# Point de départ de la séance 2

Vous n'avez pas pu suivre la séance 1, ou votre projet ne fonctionne plus ? Le dossier [diabete-lab/](diabete-lab) contient le projet tel qu'il est à la fin du lab 3 : vous démarrez la séance 2 au même endroit que tout le monde, en cinq minutes.

## Ce que contient le projet

| Élément | Rôle | Vu au |
|---|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | dépendances déclarées et figées, Python 3.11 | lab 1 (uv) |
| `src/diabete_lab/prepare.py`, `train.py` | préparation des données, entraînement d'une forêt aléatoire | labs 1 et 2 |
| `data/raw/diabetes.csv` et son pointeur `.dvc` | données suivies par DVC, pas par Git | lab 2 (DVC) |
| `dvc.yaml`, `dvc.lock`, `params.yaml` | pipeline `prepare` → `train` et ses paramètres | lab 2 |
| `reports/metrics.json` | métriques du modèle (accuracy 0,7338) | lab 2 |
| `train.py` instrumenté | chaque entraînement est tracé par MLflow dans `mlflow.db` | lab 3 (MLflow) |

Le modèle lui-même (`models/model.joblib`) n'est pas fourni : vous le régénérez avec `dvc repro`, comme le ferait n'importe quel membre d'une équipe.

## Mise en route

Prérequis : les installations de la page [prérequis](../../00-prerequis/README.md) (Git, uv, Docker Desktop), et le dépôt de la formation cloné sur votre machine. **Terminal** : Git Bash sous Windows, Terminal sous macOS et Linux.

Copiez le projet **hors** du dépôt de la formation (il aura son propre dépôt Git), par exemple dans votre dossier personnel :

```bash
cp -r formation-deploiement-ml/seance-2-application-web/depart/diabete-lab ~/diabete-lab
cd ~/diabete-lab
```

Puis :

```bash
git init -b main
uv sync                                # Python 3.11 et les dépendances de uv.lock
uv run dvc add data/raw/diabetes.csv   # met les données dans le cache DVC
uv run dvc repro                       # régénère le modèle
uv run dvc push                        # crée le remote DVC local ../dvc-remote
git add -A
git commit -m "Point de départ de la séance 2"
```

> **Point de contrôle** : `dvc repro` affiche `train : accuracy=0.734` ; `uv run dvc metrics show` affiche `0.7338` ; `git status` ne montre rien. Vous pouvez commencer le [lab 4](../labs/lab-04-fastapi.md).

## Ce qu'il faut retenir de la séance 1

- **uv** déclare les dépendances dans `pyproject.toml` et les fige dans `uv.lock` ; `uv sync` recrée l'environnement à l'identique, `uv run` exécute dedans.
- **DVC** versionne les données et le modèle à côté de Git : Git garde de petits pointeurs, DVC garde les fichiers. `dvc repro` ne relance que les étapes dont une entrée a changé.
- **MLflow** trace chaque entraînement (paramètres, métriques, modèle) ; `uv run mlflow ui --backend-store-uri sqlite:///mlflow.db` les compare.

Pour rattraper : la [vidéo résumé de la séance 1](https://notebooklm.link.google/o24sCoFtNgrw), le [cours de la séance 1](../../seance-1-fondations/README.md), son [mémo des commandes](../../seance-1-fondations/memo.md) et les [solutions des labs 1 à 3](../../seance-1-fondations/labs/solutions/lab-01.md).

## Dépannage

| Symptôme | Cause | Solution |
|---|---|---|
| `fatal: not a git repository` à l'étape DVC | `git init` oublié | `git init -b main`, puis reprendre |
| `uv: command not found` | uv non installé, ou terminal ouvert avant l'installation | suivre les prérequis, rouvrir le terminal |
| `dvc repro` : `data/raw/diabetes.csv` introuvable | dossier copié sans le CSV (téléchargement partiel) | `curl -sSL -o data/raw/diabetes.csv https://raw.githubusercontent.com/Marc1T/formation-deploiement-ml/main/seance-2-application-web/depart/diabete-lab/data/raw/diabetes.csv` |
| `'charmap' codec can't encode` (Windows) | console en encodage ancien | `export PYTHONUTF8=1`, puis relancer |
| Le projet est copié **dans** le dépôt de la formation | `cp` lancé au mauvais endroit | le déplacer ailleurs : un dépôt Git dans un autre crée des conflits |
