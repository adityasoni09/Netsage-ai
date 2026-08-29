from pathlib import Path
import csv
import pickle
import random

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "cases.csv"
MODEL_FILE = BASE_DIR / "model" / "netsage_model.pkl"

FEATURES = [
    "latency",
    "packet_loss",
    "bandwidth",
    "jitter",
]

def load_cases():
    with DATA_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def generate_samples(cases, samples_per_case=100):
    """
    Creates controlled variations inside each case's supplied ranges.
    The ranges and solutions must come from the curated NetSage dataset.
    """
    X, y = [], []

    for case in cases:
        for _ in range(samples_per_case):
            row = []
            for feature in FEATURES:
                low = float(case[f"{feature}_min"])
                high = float(case[f"{feature}_max"])
                row.append(random.uniform(low, high))
            X.append(row)
            y.append(str(case["case_id"]))

    return X, y

def main():
    cases = load_cases()

    if len(cases) < 50:
        raise ValueError(
            f"Expected at least 50 curated cases, but found {len(cases)}. "
            "Fill data/cases.csv before training."
        )

    X, y = generate_samples(cases, samples_per_case=100)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)

    print(f"\nNetSage model trained.")
    print(f"Training samples: {len(X_train)}")
    print(f"Testing samples:  {len(X_test)}")
    print(f"Accuracy:         {accuracy * 100:.2f}%\n")

    print(classification_report(y_test, predictions, zero_division=0))

    with MODEL_FILE.open("wb") as f:
        pickle.dump(model, f)

    print(f"Model saved to: {MODEL_FILE}")

if __name__ == "__main__":
    main()
