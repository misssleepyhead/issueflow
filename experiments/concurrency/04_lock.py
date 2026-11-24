import time
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

passed_count = 0

lock = Lock()


def run_device_test(device_id: str) -> dict[str, str]:
    global passed_count

    # Simulate device testing
    time.sleep(0.1)

    with lock:
        # critical section
        local_count = passed_count
        time.sleep(0.01)
        local_count += 1
        passed_count = local_count

    return {"device_id": device_id, "status": "PASS"}


if __name__ == "__main__":
    devices = [f"Device-{i:03d}" for i in range(1, 101)]

    worker_counts = [1, 5, 10]

    for worker in worker_counts:
        passed_count = 0

        start_time = time.perf_counter()

        with ThreadPoolExecutor(max_workers=worker) as executor:
            results = list(executor.map(run_device_test, devices))

        end_time = time.perf_counter()
        elapsed_time = end_time - start_time
        pass_result = sum(1 for result in results if result["status"] == "PASS")
        print(f"Worker count: {worker}")
        print(f"Pass result: {pass_result}")
        print(f"pass count:{passed_count}")
        print(f"the difference:{pass_result-passed_count}")
        print(f"Duration: {elapsed_time:.4f}")
        assert pass_result == 100
        assert passed_count == 100
