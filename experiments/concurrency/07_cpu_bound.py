import time
from concurrent.futures import ThreadPoolExecutor


def run_cpu_task(task_id: int) -> dict[str, int]:
    total = 0
    for i in range(3_000_000):
        total += i * i
    return {"task_id": task_id, "total": total}


def run_sequential(tasks: list[int]) -> list[dict[str, int]]:
    results = list(map(run_cpu_task, tasks))
    return results


def run_threaded(tasks: list[int], worker_count: int) -> list[dict[str, int]]:

    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        results = list(executor.map(run_cpu_task, tasks))

    return results


if __name__ == "__main__":
    tasks = [1, 2, 3, 4]

    worker_counts = [1, 2, 4]

    seq_start_time = time.perf_counter()
    seq_result = run_sequential(tasks)

    seq_end_time = time.perf_counter()
    seq_elapsed_time = seq_end_time - seq_start_time
    print(f"sequential time: {seq_elapsed_time} seconds")

    for wc in worker_counts:
        wk_start_time = time.perf_counter()
        threaded_result = run_threaded(tasks, wc)
        wk_end_time = time.perf_counter()
        assert seq_result == threaded_result
        print(f"Workers:{wc}")
        print(f"Results match:{ seq_result == threaded_result}")
        print(f"Execution time: {wk_end_time - wk_start_time} seconds")
