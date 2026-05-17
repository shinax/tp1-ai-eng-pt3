from tinydb import TinyDB
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(parents=True, exist_ok=True)

outputs = TinyDB(data_dir / "outputs.json")
metrics = TinyDB(data_dir / "metrics.json")


def save_output(data: dict) -> None:
    outputs.insert(data)


def save_metrics(data: dict) -> None:
    metrics.insert(data)
