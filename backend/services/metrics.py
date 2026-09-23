import statistics


latencies = []


def record_latency(latency: float):
    latencies.append(latency)


def get_metrics():
    if not latencies:
        return {
            "queries": 0,
            "median_latency": 0,
            "p95_latency": 0,
        }

    ordered = sorted(latencies)

    median = statistics.median(ordered)

    index = int(len(ordered) * 0.95)
    index = min(index, len(ordered) - 1)

    return {
        "queries": len(ordered),
        "median_latency": round(median, 4),
        "p95_latency": round(ordered[index], 4),
    }