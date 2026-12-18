"""Run hello-pipeline against a Kubeflow Pipelines deployment and assert success."""

import importlib.util
import time
from pathlib import Path

from kfp import Client

PIPELINE_FILE = Path(__file__).parent.parent / "hello-pipeline.py"
TIMEOUT_SECONDS = 600
POLL_INTERVAL_SECONDS = 10
TERMINAL_STATES = {"SUCCEEDED", "FAILED", "SKIPPED", "ERROR"}


def load_pipeline():
    spec = importlib.util.spec_from_file_location("hello_pipeline", PIPELINE_FILE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load pipeline from {PIPELINE_FILE}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_pipeline() -> None:
    pipeline = load_pipeline()

    client = Client(host="http://localhost:8888")

    run = client.create_run_from_pipeline_func(
        pipeline.my_pipeline,
        arguments={"message": "Hello from CI"},
    )
    run_id = run.run_id
    print(f"Run created: {run_id}")

    deadline = time.monotonic() + TIMEOUT_SECONDS
    while True:
        status = client.get_run(run_id).state
        print(f"Run status: {status}")
        if status in TERMINAL_STATES:
            break
        if status in {"SUCCEEDED", "FAILED", "SKIPPED", "ERROR"}:
            break
        if time.monotonic() > deadline:
            raise TimeoutError(f"Run {run_id} did not finish within {TIMEOUT_SECONDS}s")
        time.sleep(POLL_INTERVAL_SECONDS)

    if status != "SUCCEEDED":
        raise RuntimeError(f"Run {run_id} finished with status {status}")
    print(f"Run {run_id} succeeded")


if __name__ == "__main__":
    run_pipeline()
