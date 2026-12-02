from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

ZERO_MEANS_MISSING = ["glucose", "blood_pressure", "skin_thickness", "insulin", "bmi"]


def main() -> None:
    with open("params.yaml", encoding="utf-8") as f:
        params = yaml.safe_load(f)["data"]
    df = pd.read_csv("data/raw/diabetes.csv")
    for col in ZERO_MEANS_MISSING:
        df[col] = df[col].replace(0, np.nan)
    train, test = train_test_split(
        df, test_size=params["test_size"], random_state=params["random_state"], stratify=df["outcome"]
    )
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    train.to_csv("data/processed/train.csv", index=False)
    test.to_csv("data/processed/test.csv", index=False)
    print(f"prepare : {len(train)} train / {len(test)} test")


if __name__ == "__main__":
    main()
