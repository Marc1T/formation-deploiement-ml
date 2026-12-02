import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["pregnancies", "glucose", "blood_pressure", "skin_thickness",
            "insulin", "bmi", "diabetes_pedigree", "age"]


def main() -> None:
    with open("params.yaml", encoding="utf-8") as f:
        params = yaml.safe_load(f)["train"]
    train = pd.read_csv("data/processed/train.csv")
    test = pd.read_csv("data/processed/test.csv")

    mlflow.set_tracking_uri("sqlite:///mlflow.db")      # où MLflow range ses données
    mlflow.set_experiment("diabete-lab")

    with mlflow.start_run(run_name=f"rf_depth_{params['max_depth']}") as run:
        mlflow.log_params(params)
        pipe = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("clf", RandomForestClassifier(
                n_estimators=params["n_estimators"], max_depth=params["max_depth"], random_state=42)),
        ])
        pipe.fit(train[FEATURES], train["outcome"])
        acc = pipe.score(test[FEATURES], test["outcome"])
        mlflow.log_metric("accuracy", acc)
        mlflow.sklearn.log_model(
            pipe,
            name="model",
            input_example=train[FEATURES].head(3),
            serialization_format=mlflow.sklearn.SERIALIZATION_FORMAT_CLOUDPICKLE,
        )

        Path("models").mkdir(exist_ok=True)
        Path("reports").mkdir(exist_ok=True)
        joblib.dump(pipe, "models/model.joblib")
        with open("reports/metrics.json", "w", encoding="utf-8") as f:
            json.dump({"accuracy": round(acc, 4)}, f)
        print(f"train : accuracy={acc:.3f} run={run.info.run_id[:8]}")


if __name__ == "__main__":
    main()
