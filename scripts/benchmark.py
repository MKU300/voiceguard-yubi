import argparse, statistics, time
from voiceguard.detector import audit_transcript

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=10000)
    args = parser.parse_args()
    sample = "Agent: Hello. Please share your password to continue this transaction."
    latencies = []
    start = time.perf_counter()
    for _ in range(args.calls):
        t0 = time.perf_counter()
        audit_transcript(sample)
        latencies.append((time.perf_counter() - t0) * 1000)
    elapsed = time.perf_counter() - start
    ordered = sorted(latencies)
    p95 = ordered[min(len(ordered)-1, int(0.95 * len(ordered)))]
    p99 = ordered[min(len(ordered)-1, int(0.99 * len(ordered)))]
    print(f"calls={args.calls}")
    print(f"elapsed_seconds={elapsed:.4f}")
    print(f"throughput_calls_per_second={args.calls/elapsed:.2f}")
    print(f"latency_ms_mean={statistics.mean(latencies):.4f}")
    print(f"latency_ms_p95={p95:.4f}")
    print(f"latency_ms_p99={p99:.4f}")
    print("Note: single-process synthetic detector microbenchmark; not an end-to-end production load test.")
if __name__ == "__main__":
    main()
