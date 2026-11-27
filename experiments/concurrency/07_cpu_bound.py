import time
from concurrent.futures import ThreadPoolExecutor


def run_cpu_task(task_id: int) -> dict[str, int]:

    # TODO 1: Initialize total to 0
    total = 0
    for i in range(0, 2999999):
        total += i * i
    return {"task_id": task_id, "total": total}

    # TODO 2: Iterate from 0 to 2,999,999

    # TODO 3: Calculate i * i and add it to total

    # TODO 4: Return task_id and total


def run_sequential(tasks: list[int]) -> list[dict[str, int]]:

    # TODO: Execute all CPU tasks sequentially
    # and collect the results
    results = list(map(run_cpu_task, tasks))
    return results


def run_threaded(tasks: list[int], worker_count: int) -> list[dict[str, int]]:

    # TODO: Use ThreadPoolExecutor
    # to execute the same CPU tasks

    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        results = list(executor.map(run_cpu_task, tasks))

    return results


if __name__ == "__main__":
    tasks = [1, 2, 3, 4]

    worker_counts = [1, 2, 4]

    # TODO 1: Measure sequential execution time
    seq_start_time = time.perf_counter()
    seq_result = run_sequential(tasks)

    seq_end_time = time.perf_counter()
    seq_elapsed_time = seq_end_time - seq_start_time

    # TODO 2: Measure threaded execution time
    # for each worker count
    wk_results = []
    wk_elapsed_time = []
    for wc in worker_counts:
        wk_start_time = time.perf_counter()
        wk_results.append(run_threaded(tasks, wc))
        wk_end_time = time.perf_counter()
        wk_elapsed_time.append(wk_end_time - wk_start_time)
    # TODO 3: Print all execution times
    print(f"sequential time: {seq_elapsed_time}")
    print(wk_elapsed_time)

    # TODO 4: Verify that sequential and threaded
    # execution return identical results
    assert seq_result == wk_results
