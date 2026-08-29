import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "netsage_case_dataset_v3.csv"


class CaseLoader:
    def __init__(self, data_file=DATA_FILE):
        self.data_file = Path(data_file)

        if not self.data_file.exists():
            raise FileNotFoundError(
                f"NetSage dataset not found: {self.data_file}"
            )

        self.df = pd.read_csv(self.data_file)

    def all_cases(self):
        return self.df.to_dict(orient="records")

    def get_case(self, case_id):
        result = self.df[
            self.df["case_id"].astype(str).str.upper()
            == str(case_id).upper()
        ]

        if result.empty:
            return None

        return result.iloc[0].to_dict()

    def search(self, keyword):
        keyword = str(keyword).lower()

        mask = self.df.apply(
            lambda row: row.astype(str)
            .str.lower()
            .str.contains(keyword, regex=False)
            .any(),
            axis=1
        )

        return self.df[mask].to_dict(orient="records")

    def count(self):
        return len(self.df)


if __name__ == "__main__":
    loader = CaseLoader()

    print("=" * 50)
    print("NetSage Case Loader")
    print("=" * 50)

    print(f"Dataset: {DATA_FILE}")
    print(f"Total cases: {loader.count()}")

    case = loader.get_case("NS-PT-01")

    if case:
        print("\nSample case:")
        print(f"ID: {case['case_id']}")
        print(f"Name: {case['case_name']}")
        print(f"Fault: {case['expected_fault']}")
        print(f"OSI Layer: {case['osi_layer']}")
    else:
        print("Sample case not found.")