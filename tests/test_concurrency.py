import concurrent.futures
import requests
import uuid
import time
import statistics

API_URL = "http://localhost:8000/audit"
TOTAL_REQUESTS = 100

def send_request(index):
    payload = {
        "call_id": f"load-{uuid.uuid4().hex[:12]}",
        "agent_id": f"agent-{index}",
        "turns": [
            {"speaker": "agent", "text": "Hello, how can I help you today?"},
            {"speaker": "customer", "text": "I need help with my account."}
        ]
    }

    start = time.perf_counter()

    try:
        response = requests.post(API_URL, json=payload, timeout=30)
        response.raise_for_status()
        latency = (time.perf_counter() - start) * 1000

        return {"success": True, "latency": latency}
    except Exception as error:
        latency = (time.perf_counter() - start) * 1000
        return {"success": False, "latency": latency, "error": str(error)}

def percentile(values, p):
    values = sorted(values)
    index = min(int(len(values) * p), len(values) - 1)
    return values[index]

if __name__ == "__main__":
    print("VOICEGUARD AI - CONCURRENCY COMPARISON")

    # Warm-up request (excluded from measurements)
    warmup = send_request(9999)
    if not warmup["success"]:
        raise RuntimeError("API warm-up failed: " + warmup["error"])

    for workers in [5, 10, 20]:
        start = time.perf_counter()

        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
            results = list(executor.map(send_request, range(TOTAL_REQUESTS)))

        elapsed = time.perf_counter() - start
        successful = [r for r in results if r["success"]]
        failed = [r for r in results if not r["success"]]
        latencies = [r["latency"] for r in successful]

        print("\n========== WORKERS: {} ==========".format(workers))
        print("Total requests:", TOTAL_REQUESTS)
        print("Successful:", len(successful))
        print("Failed:", len(failed))
        print("Execution time: {:.3f} sec".format(elapsed))
        print("Throughput: {:.2f} req/sec".format(len(successful) / elapsed if elapsed else 0))

        if latencies:
            print("Average latency: {:.2f} ms".format(statistics.mean(latencies)))
            print("P50 latency: {:.2f} ms".format(percentile(latencies, 0.50)))
            print("P95 latency: {:.2f} ms".format(percentile(latencies, 0.95)))
            print("P99 latency: {:.2f} ms".format(percentile(latencies, 0.99)))

        if failed:
            print("First error:", failed[0]["error"])

    print("\nBenchmark comparison completed.")
