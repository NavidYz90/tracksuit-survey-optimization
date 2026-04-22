import pandas as pd
from config import TARGET_COMPLETES

def load_and_prepare_data(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path).copy()

    required_cols = [
        "category_id",
        "category_name",
        "incidence_rate",
        "category_length_seconds"
    ]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["required_exposures"] = TARGET_COMPLETES / df["incidence_rate"]
    df["expected_time"] = df["incidence_rate"] * df["category_length_seconds"]

    return df