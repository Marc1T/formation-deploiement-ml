# Solution du lab 3 · MLflow

Valeurs obtenues en rejouant le lab à la lettre (MLflow 3.18, scikit-learn 1.9, novembre 2026).

## Code

Le `train.py` instrumenté est celui de l'énoncé. Le point qui fait échouer la plupart des premiers essais :

```python
mlflow.sklearn.log_model(
    pipe,
    name="model",
    input_example=train[FEATURES].head(3),
    serialization_format=mlflow.sklearn.SERIALIZATION_FORMAT_CLOUDPICKLE,
)
```

Sans `serialization_format`, MLflow 3 récent utilise le format *skops*, qui refuse les types `sklearn.tree._tree.Tree` d'une forêt aléatoire : `MlflowException: The saved sklearn model references untrusted types`. Le run est alors créé puis marqué *Failed* dans l'interface. L'alternative est `skops_trusted_types=["sklearn.tree._tree.Tree", "numpy.dtype"]`, plus sûre si l'on charge des modèles venus d'ailleurs.

Ajout au `.gitignore` : `mlflow.db`, `mlruns/`, `mlartifacts/`.

## Sorties attendues

```
$ uv run dvc repro
train : accuracy=0.734 run=466a7250

$ uv run dvc exp run --set-param train.max_depth=3
train : accuracy=0.734 run=86e13693

$ uv run dvc exp run --set-param train.max_depth=12
train : accuracy=0.740 run=7b7a84d2
```

Les identifiants de run diffèrent chez vous ; les accuracies sont identiques pour tout le monde.

| Run | max_depth | accuracy (test) |
|---|---|---|
| rf_depth_6 | 6 | 0,7338 |
| rf_depth_3 | 3 | 0,7338 |
| rf_depth_12 | 12 | 0,7403 |

## Ce que montre la comparaison

La profondeur 12 « gagne » avec 0,7403, soit **une seule patiente de plus** bien classée sur les 154 du jeu de test (1/154 = 0,0065). Ce n'est pas une amélioration démontrée : c'est le bruit d'un seul découpage. Mesuré en validation croisée sur le jeu d'entraînement du fil rouge :

| Modèle | cv_accuracy | cv_roc_auc | accuracy d'entraînement |
|---|---|---|---|
| Régression logistique (C = 1) | 0,782 | 0,843 | 0,796 |
| Forêt aléatoire, profondeur 4 | 0,769 | 0,836 | 0,827 |
| Forêt aléatoire, profondeur 6 | 0,774 | 0,833 | 0,884 |
| Forêt aléatoire, profondeur 12 | 0,782 | 0,826 | 0,998 |

La profondeur 12 apprend le jeu d'entraînement presque par cœur (0,998) et son AUC de validation baisse : c'est du surapprentissage. La régression logistique, plus simple, est la meilleure en AUC. Le bon réflexe : comparer sur une métrique adaptée au problème (ici le rappel ou l'AUC, puisqu'on cherche à ne pas rater les cas positifs) et garder le modèle le plus simple à performance égale.

## Registre et service

```
$ uv run python -c "import mlflow; mlflow.set_tracking_uri('sqlite:///mlflow.db'); print(mlflow.register_model('runs:/<RUN_ID>/model', 'diabete-risque'))"
Created version '1' of model 'diabete-risque'.

$ export MLFLOW_TRACKING_URI=sqlite:///mlflow.db
$ uv run mlflow models serve -m "models:/diabete-risque/1" -p 5001 --env-manager local
INFO:     Uvicorn running on http://127.0.0.1:5001 (Press CTRL+C to quit)

$ curl -X POST http://127.0.0.1:5001/invocations -H "Content-Type: application/json" -d '{"dataframe_split": {...}}'
{"predictions": [1]}
```

## Autolog (★★)

```python
mlflow.sklearn.autolog(log_models=True)
with mlflow.start_run():
    pipe.fit(...)
```

MLflow enregistre alors tous les hyperparamètres du pipeline (dont ceux par défaut), les métriques d'entraînement et le modèle. C'est exhaustif mais bruyant : les paramètres explicites restent préférables pour un projet qu'on relit.

## Serveur partagé (★★)

```bash
# dans projet-fil-rouge
docker compose up -d mlflow
# dans votre projet : retirer mlflow.set_tracking_uri(...) du code, puis
export MLFLOW_TRACKING_URI=http://localhost:5000
uv run dvc repro -f
```

Le run apparaît sur http://localhost:5000. Le code du fil rouge lit `MLFLOW_TRACKING_URI` en priorité sur `params.yaml` (voir `config.tracking_uri`).
