import json
from datetime import datetime, timezone
from pathlib import Path

results_path = Path(__file__).resolve().parent / "results"


def convert_data(value):
    if isinstance(value, bytes):
        return {"encoding": "hex", "value": value.hex()}

    return str(value)


def save_results(results):
    timestamp = datetime.now(timezone.utc)
    results_path.mkdir(exist_ok=True)

    filename = results_path / f"scan_{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.json"

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False, default=convert_data)

    print("Results saved:", filename)