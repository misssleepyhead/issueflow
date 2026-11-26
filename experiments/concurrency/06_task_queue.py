import time
from threading import Thread
from queue import Queue

task_queue = Queue()  # devices ids and stop signals
result_queue = Queue()  # result dictionary


def run_device_test(device_id: str) -> dict[str, str]:
    time.sleep(0.1)

    return {"device_id": device_id, "status": "PASS"}


def worker(worker_id: str):
    while True:
        task = task_queue.get()
        if task is None:
            print(f"{worker_id} shutting down...")
            break

        print(f"Worker id: {worker_id} is testing Device id: {task}")
        result = run_device_test(task)
        result_queue.put(result)


def run_tests(devices: list[str], worker_count: int) -> list[dict[str, str]]:
    if worker_count <= 0:
        raise ValueError("Worker count must be positive")

    print(f"\nRunning tests with {worker_count} workers")

    threads = []
    for device in devices:
        task_queue.put(device)

    # 2: Add sentinel values
    for i in range(worker_count):
        task_queue.put(None)

    # create threads
    for i in range(worker_count):
        thread = Thread(target=worker, args=(f"Worker-{i + 1}",))
        threads.append(thread)

    start_time = time.perf_counter()

    # start all threads
    for thread in threads:
        thread.start()

    # wait for all threads finishs
    for thread in threads:
        thread.join()

    end_time = time.perf_counter()

    elapsed_time = end_time - start_time

    print(f"Execution time: {elapsed_time:.4f} seconds")

    assert result_queue.qsize() == len(devices)

    results = []
    for i in range(len(devices)):
        results.append(result_queue.get())

    for result in results:
        assert result["status"] == "PASS"

    assert result_queue.empty()
    assert task_queue.empty()

    return results


if __name__ == "__main__":
    devices = [f"Device-{i:03d}" for i in range(1, 11)]

    worker_counts = [1, 2, 3]
    for count in worker_counts:
        results = run_tests(devices, count)
