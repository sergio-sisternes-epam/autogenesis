#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import test_source_contract
import test_validate_consumer


ROOT = Path(__file__).resolve().parents[1]
TESTS = {
    "no-live-legacy-references": "test_live_evaluation_references_follow_history_allowlist",
    "behavioural-contract-vally-only": "test_behavioural_contract_rejection_diagnostic",
    "vally-format-version-pinned": "test_vally_authoring_guide_pins_format_and_boundary",
    "telemetry-off-every-command": "test_vally_commands_set_telemetry_opt_out",
    "autogenesis-never-runs-suite-tasks": "test_no_agent_evaluation_commands_in_live_sources",
    "graders-use-vally-contract": "test_program_graders_use_environment_contract",
    "suite-not-shipped": "test_eval_content_is_not_shipped",
    "no-vally-apm-dependency": "test_vally_is_not_an_apm_dependency",
}


def run_test(name: str) -> None:
    cases = [test_source_contract.SourceContractTests(name)]
    if name == "test_eval_content_is_not_shipped":
        cases.append(
            test_validate_consumer.ValidateConsumerTests(
                "test_shipped_eval_suite_is_rejected"
            )
        )
    for case in cases:
        result = unittest.TestResult()
        case.run(result)
        if not result.wasSuccessful():
            raise AssertionError(
                "\n".join(
                    message for _, message in result.errors + result.failures
                )
            )


def run_lints() -> None:
    binary = ROOT / ".apm/evals/node_modules/.bin/vally"
    env = {**os.environ, "VALLY_TELEMETRY_OPTOUT": "1", "DO_NOT_TRACK": "1"}
    with tempfile.TemporaryDirectory() as temporary:
        skill_root = Path(temporary) / "autogenesis"
        skill_root.symlink_to(ROOT, target_is_directory=True)
        subprocess.run(
            [str(binary), "lint", "--strict", str(skill_root)],
            cwd=ROOT,
            env=env,
            check=True,
        )
    subprocess.run(
        [
            str(binary),
            "lint",
            "--strict",
            "-e",
            ".apm/evals/autogenesis/eval.yaml",
        ],
        cwd=ROOT,
        env=env,
        check=True,
    )


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: run_eval_scenario_smoke.py SMOKE_ID")
    smoke_id = sys.argv[1]
    try:
        if smoke_id in TESTS:
            run_test(TESTS[smoke_id])
        elif smoke_id == "suite-lints-strict":
            run_lints()
        elif smoke_id == "fixture-verdict-parity":
            subprocess.run(
                [sys.executable, "scripts/regrade_fixtures.py"],
                cwd=ROOT,
                env={
                    **os.environ,
                    "VALLY_TELEMETRY_OPTOUT": "1",
                    "DO_NOT_TRACK": "1",
                },
                check=True,
            )
        else:
            raise ValueError(f"unknown smoke id: {smoke_id}")
        print(json.dumps({"ok": True}))
    except Exception as error:
        print(json.dumps({"ok": False, "error": str(error)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
