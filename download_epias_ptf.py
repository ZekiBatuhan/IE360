from pathlib import Path
import os

from eptr2 import EPTR2


OUT_DIR = Path("data")
OUT_DIR.mkdir(exist_ok=True)

TRAIN_START = "2019-01-01"
TRAIN_END = "2024-12-31"
TEST_START = "2025-01-01"
TEST_END = "2026-02-28"


def ensure_credentials():
    username = os.environ.get("EPTR_USERNAME")
    password = os.environ.get("EPTR_PASSWORD")
    if not username or not password:
        raise SystemExit(
            "EPTR_USERNAME and EPTR_PASSWORD must be set before running this script."
        )
    return username, password


def fetch_ptf(eptr: EPTR2, start_date: str, end_date: str):
    df = eptr.call("mcp", start_date=start_date, end_date=end_date)
    rename_map = {}
    if "date" in df.columns:
        rename_map["date"] = "datetime"
    if "mcp" in df.columns:
        rename_map["mcp"] = "value"
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


def main():
    username, password = ensure_credentials()
    eptr = EPTR2(username=username, password=password, recycle_tgt=True, use_dotenv=False)

    train_df = fetch_ptf(eptr, TRAIN_START, TRAIN_END)
    test_df = fetch_ptf(eptr, TEST_START, TEST_END)

    train_path = OUT_DIR / "epias_hourly_train.csv"
    test_path = OUT_DIR / "epias_hourly_test.csv"

    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    print(f"Saved {len(train_df)} rows to {train_path}")
    print(f"Saved {len(test_df)} rows to {test_path}")


if __name__ == "__main__":
    main()
