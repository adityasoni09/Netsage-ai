from pathlib import Path
import csv

BASE_DIR = Path(__file__).resolve().parent.parent
CASES_FILE = BASE_DIR / "data" / "cases.csv"

def load_cases():
    with CASES_FILE.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def get_case(case_id):
    for case in load_cases():
        if str(case["case_id"]) == str(case_id):
            return case
    return None
