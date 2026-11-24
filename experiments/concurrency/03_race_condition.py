import time
from concurrent.futures import ThreadPoolExecutor

passed_count = 0


def run_device_test(device_id: str) -> dict[str, str]:
    global passed_count

    time.sleep(0.1)
    local_count = passed_count

    time.sleep(0.01)
    local_count += 1
    passed_count = local_count
    return {"Device_id": device_id, "Status": "PASS"}


if __name__ == "__main__":
    devices = [f"Device-{i:03d}" for i in range(1, 101)]

    worker_counts = [1, 5, 10]

    for worker in worker_counts:
        passed_count = 0

        with ThreadPoolExecutor(max_workers=worker) as executor:
            results = list(executor.map(run_device_test, devices))

        pass_result = sum(1 for result in results if result["Status"] == "PASS")
        print(f"Worker count: {worker}")
        print(f"Pass result: {pass_result}")
        print(f"pass count:{passed_count}")
        print(f"the difference:{pass_result-passed_count}")
