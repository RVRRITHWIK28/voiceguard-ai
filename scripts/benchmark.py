import argparse
import json
import statistics
import time
from pathlib import Path
import requests


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/sample_calls.jsonl")
    parser.add_argument("--base-url", default="http://localhost:8000")
    parser.add_argument("--batch-size", type=int, default=250)
    args = parser.parse_args()

    records = [
        json.loads(line)
        for line in Path(args.input).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    if not records:
        print("No records found.")
        return

    if not 1 <= args.batch_size <= 500:
        print("Batch size must be between 1 and 500.")
        return

    session = requests.Session()

    try:
        print("Performing warm-up request...")

        response = session.post(
            f"{args.base_url}/audit/batch",
            json=records[:1],
            timeout=120
        )
        response.raise_for_status()

        print("Warm-up completed successfully!\n")

        latencies = []
        completed = 0
        started = time.perf_counter()

        print(f"Starting benchmark: {len(records)} calls")

        for start in range(0, len(records), args.batch_size):
            batch = records[start:start + args.batch_size]

            batch_started = time.perf_counter()

            response = session.post(
                f"{args.base_url}/audit/batch",
                json=batch,
                timeout=120
            )
            response.raise_for_status()

            results = response.json()

            if len(results) != len(batch):
                raise RuntimeError("Unexpected result count.")

            batch_time = time.perf_counter() - batch_started
            latencies.append(batch_time * 1000)
            completed += len(batch)

            print(
                f"Progress: {completed}/{len(records)} calls | "
                f"Batch time: {batch_time:.3f}s"
            )

        elapsed = time.perf_counter() - started

        print("\n========== WARMED BENCHMARK RESULTS ==========")
        print(f"Total calls: {len(records)}")
        print(f"Total time: {elapsed:.3f} seconds")
        print(f"Throughput: {len(records) / elapsed:.2f} calls/second")
        print(f"Average batch latency: {statistics.mean(latencies):.2f} ms")
        print(f"Maximum batch latency: {max(latencies):.2f} ms")
        print("==============================================")

    except requests.RequestException as error:
        print(f"Benchmark failed: {error}")

    finally:
        session.close()


if __name__ == "__main__":
    main()