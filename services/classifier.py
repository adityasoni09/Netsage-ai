from pathlib import Path
import pickle

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_FILE = BASE_DIR / "model" / "netsage_model.pkl"

FEATURES = [
    "latency",
    "packet_loss",
    "bandwidth",
    "jitter",
]

def load_model():
    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            "NetSage model not found. Run: python model/train_model.py"
        )
    with MODEL_FILE.open("rb") as f:
        return pickle.load(f)

def predict(metrics):
    model = load_model()
    values = [[
        float(metrics["latency"]),
        float(metrics["packet_loss"]),
        float(metrics["bandwidth"]),
        float(metrics["jitter"]),
    ]]

    predicted_case = str(model.predict(values)[0])
    probabilities = model.predict_proba(values)[0]
    confidence = float(max(probabilities))

    return {
        "case_id": predicted_case,
        "confidence": round(confidence * 100, 2),
    }
