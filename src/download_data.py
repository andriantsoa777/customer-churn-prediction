from pathlib import Path
import shutil

import kagglehub


DATASET_ID = "blastchar/telco-customer-churn"
RAW_DATA_DIR = Path("data/raw")


def main() -> None:
    path = Path(kagglehub.dataset_download(DATASET_ID))
    csv_files = list(path.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(f"No CSV file found in {path}")

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    destination = RAW_DATA_DIR / csv_files[0].name
    shutil.copy2(csv_files[0], destination)

    print(f"Path to dataset files: {path}")
    print(f"CSV copied to: {destination}")


if __name__ == "__main__":
    main()