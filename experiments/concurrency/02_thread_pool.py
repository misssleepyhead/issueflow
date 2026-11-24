import time
from concurrent.futures import ThreadPoolExecutor


def run_device_test(device_id: str) -> dict[str, str]:
    print(f"{device_id} start testing...")
    time.sleep(1)
    print(f"Completed test on {device_id}")

    return {"device_id": device_id, "status": "PASS"}


def run_concurrent_tests(devices: list[str], max_workers: int) -> list[dict[str, str]]:

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(run_device_test, devices))
        return results


if __name__ == "__main__":
    devices = [
        "Device-001",
        "Device-002",
        "Device-003",
        "Device-004",
        "Device-005",
    ]

    worker_counts = [1, 2, 5]
    for i in worker_counts:
        start_time = time.perf_counter()
        results = run_concurrent_tests(devices, i)
        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        print(f"worker count: {i}. Results: {results}. Duration:{elapsed_time:.4f}.")
