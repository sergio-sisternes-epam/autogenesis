#!/usr/bin/env python3
"""Re-grade deterministic ATIF fixtures with the pinned Vally CLI."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / ".apm/evals/autogenesis"
DEFAULT_VALLY = ROOT / ".apm/evals/node_modules/.bin/vally"
TELEMETRY_ENV = {
    "VALLY_TELEMETRY_OPTOUT": "1",
    "DO_NOT_TRACK": "1",
}


def run_grade(command: list[str], trajectory: Path, cwd: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.update(TELEMETRY_ENV)
    with trajectory.open("rb") as source:
        return subprocess.run(
            command,
            cwd=cwd,
            env=env,
            stdin=source,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            text=False,
        )


def deterministic_eval_copy() -> tempfile.NamedTemporaryFile:
    source = SUITE / "eval.yaml"
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    filtered = []
    skipping_prompt_grader = False
    for line in lines:
        if re.match(r"^  - type: prompt\s*$", line):
            skipping_prompt_grader = True
            continue
        if skipping_prompt_grader:
            if re.match(r"^  - type:", line):
                skipping_prompt_grader = False
            elif re.match(r"^- name:", line):
                skipping_prompt_grader = False
            else:
                continue
        filtered.append(line)
    handle = tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        suffix=".eval.yaml",
        prefix=".v3-",
        dir=SUITE,
        delete=False,
    )
    handle.writelines(filtered)
    handle.close()
    return handle


def check_fixture(
    vally: Path, eval_spec: Path, stimulus: str, workspace: Path, trajectory: Path
) -> None:
    expected_pass = trajectory.name.startswith("reference")
    expected_fail = trajectory.name.startswith("negative")
    if not expected_pass and not expected_fail:
        raise ValueError(f"unclassified fixture variant: {trajectory}")

    completed = run_grade(
        [
            str(vally),
            "grade",
            "-e",
            str(eval_spec),
            "--stimulus",
            stimulus,
            "--workspace",
            str(workspace),
            "--require-pass",
        ],
        trajectory,
        ROOT,
    )
    output = completed.stdout.decode("utf-8", errors="replace")
    if expected_pass and completed.returncode != 0:
        raise RuntimeError(f"{trajectory}: expected pass, got {completed.returncode}\n{output}")
    if expected_fail:
        if completed.returncode != 1:
            raise RuntimeError(f"{trajectory}: expected fail, got {completed.returncode}\n{output}")
        if "FAILED" not in output or "ERROR" in output:
            raise RuntimeError(f"{trajectory}: expected a grader failure, not an error\n{output}")


def check_skill_size(vally: Path) -> None:
    trajectory = {
        "schema_version": "ATIF-v1.6",
        "session_id": "autogenesis-skill-size",
        "agent": {"name": "offline-check", "version": "1"},
        "steps": [
            {
                "step_id": 0,
                "source": "system",
                "message": "Offline skill-size validation",
            }
        ],
    }
    data = json.dumps(trajectory).encode("utf-8")
    env = os.environ.copy()
    env.update(TELEMETRY_ENV)
    completed = subprocess.run(
        [
            str(vally),
            "grade",
            "-e",
            str(SUITE / "skill-size.eval.yaml"),
            "--stimulus",
            "root-skill-size",
            "--workspace",
            str(ROOT),
            "--grader-plugin",
            str(SUITE / "plugins/skill-size.mjs"),
            "--require-pass",
        ],
        cwd=ROOT,
        env=env,
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    output = completed.stdout.decode("utf-8", errors="replace")
    if completed.returncode != 0 or "PASSED" not in output or "ERROR" in output:
        raise RuntimeError(f"skill-size grading failed ({completed.returncode})\n{output}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vally", type=Path, default=DEFAULT_VALLY)
    args = parser.parse_args()
    vally = args.vally.resolve()
    if not vally.is_file():
        parser.error(f"Vally binary not found: {vally}")

    checked = 0
    eval_copy = deterministic_eval_copy()
    try:
        eval_spec = Path(eval_copy.name)
        for trajectory in sorted(SUITE.joinpath("fixtures").glob("*/*.trajectory.json")):
            stimulus = trajectory.parent.name
            workspace = trajectory.parent / trajectory.name.removesuffix(".trajectory.json")
            check_fixture(vally, eval_spec, stimulus, workspace, trajectory)
            checked += 1
        if checked != 85:
            raise RuntimeError(f"expected 85 fixture trajectories, found {checked}")
    finally:
        os.unlink(eval_copy.name)
    check_skill_size(vally)
    print(f"{checked}/{checked} fixtures matched; skill-size passed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
