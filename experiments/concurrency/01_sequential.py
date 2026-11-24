import time


def run_device_test(device_id: str) -> dict[str, str]:

    print(f"{device_id} start testing...")
    time.sleep(1)
    print(f"Completed test on {device_id}")
    return {"device_id": device_id, "status": "PASS"}


def run_sequential_tests(devices: list[str]) -> list[dict[str, str]]:

    results = list(map(run_device_test, devices))
    return results


if __name__ == "__main__":
    devices = [
        "Device-001",
        "Device-002",
        "Device-003",
        "Device-004",
        "Device-005",
    ]

    start_time = time.perf_counter()
    result = run_sequential_tests(devices)
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    print(result)
    print(f"Total devices tested: {len(result)}")
    print(f"Total execution time: {elapsed_time:.4f} seconds")
