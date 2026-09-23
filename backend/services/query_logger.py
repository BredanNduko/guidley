import csv
from datetime import datetime
from pathlib import Path


LOG_FILE = Path("data/logs/queries.csv")


def log_query(
    question: str,
    latency: float,
    sources: int,
):
    LOG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_exists = LOG_FILE.exists()

    with open(
        LOG_FILE,
        "a",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(
                [
                    "timestamp",
                    "question",
                    "latency",
                    "sources",
                ]
            )

        writer.writerow(
            [
                datetime.now().isoformat(),
                question,
                round(latency, 4),
                sources,
            ]
        )