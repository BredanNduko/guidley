from services import metrics


def test_record_latency():
    metrics.latencies.clear()

    metrics.record_latency(1.0)
    metrics.record_latency(2.0)
    metrics.record_latency(3.0)

    result = metrics.get_metrics()

    assert result["queries"] == 3
    assert result["median_latency"] == 2.0


def test_empty_metrics():
    metrics.latencies.clear()

    result = metrics.get_metrics()

    assert result["queries"] == 0
    assert result["median_latency"] == 0
    assert result["p95_latency"] == 0