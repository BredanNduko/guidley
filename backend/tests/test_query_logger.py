import csv

from services import query_logger


def test_log_query(tmp_path, monkeypatch):
    log_file = tmp_path / "queries.csv"

    monkeypatch.setattr(
        query_logger,
        "LOG_FILE",
        log_file,
    )

    query_logger.log_query(
        "How many leave days?",
        1.25,
        3,
    )

    with open(
        log_file,
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.reader(file))

    assert rows[0] == [
        "timestamp",
        "question",
        "latency",
        "sources",
    ]

    assert rows[1][1] == "How many leave days?"
    assert rows[1][2] == "1.25"
    assert rows[1][3] == "3"