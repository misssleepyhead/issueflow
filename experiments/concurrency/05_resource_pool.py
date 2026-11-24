import time
from queue import Queue
from concurrent.futures import ThreadPoolExecutor

instrument_ids = ["Keysight-001", "Keysight-002", "Keysight-003"]

resources = Queue()
for i in instrument_ids:
    resources.put(i)


def run_device_test(device_id: str) -> dict[str, str]:
    time.sleep(0.1)  # Initialization
    instrument = resources.get()  # Acquire resource

    try:
        print(f"{device_id} acquired {instrument}")

        time.sleep(0.2)
        return {"device_id": device_id, "instrument_id": instrument, "status": "PASS"}

    finally:
        resources.put(instrument)
        print(f"{device_id} released {instrument}")


if __name__ == "__main__":
    devices = [f"Device-{i:03d}" for i in range(1, 11)]

    start_time = time.perf_counter()

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(run_device_test, devices))
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time

    pass_result = sum(1 for result in results if result["status"] == "PASS")
    total_device = len(results)
    assert pass_result == 10

    print(f"Total devices tested: {total_device}")
    print(f"Passed devicesL {pass_result}")
    q_size = resources.qsize()
    print(f"Available instruments: {q_size}")
    assert q_size == 3

    print(f"Duration: {elapsed_time:.4f} seconds")
    assert total_device == len(devices)
    assert pass_result == len(devices)
    assert resources.qsize() == len(instrument_ids)
