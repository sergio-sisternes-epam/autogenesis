#!/usr/bin/env python3
"""Shared Vally program-grader inputs and baseline materialization."""

import base64
import json
import os
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path, PurePosixPath


def fail(message):
    print(message, file=sys.stderr)
    raise SystemExit(2)


def input_path(raw, workspace):
    candidate = Path(raw)
    if candidate.is_absolute():
        return candidate
    for root in (Path.cwd(), workspace):
        resolved = root / candidate
        if resolved.is_file():
            return resolved
    return Path.cwd() / candidate


def materialize_baseline(source, destination):
    try:
        manifest = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        fail(f"cannot read baseline manifest {source}: {error}")
    if manifest.get("schema") != "baseline/v1" or not isinstance(
        manifest.get("entries"), list
    ):
        fail(f"invalid baseline manifest: {source}")
    for entry in manifest["entries"]:
        rel = PurePosixPath(entry.get("path", ""))
        if rel.is_absolute() or not rel.parts or any(
            part in ("", ".", "..") for part in rel.parts
        ):
            fail(f"invalid baseline path in {source}: {entry.get('path')!r}")
        path = destination.joinpath(*rel.parts)
        if entry.get("type") == "dir":
            path.mkdir(parents=True, exist_ok=True)
        elif entry.get("type") == "file":
            try:
                content = base64.b64decode(entry["content_b64"], validate=True)
            except (KeyError, ValueError) as error:
                fail(f"invalid baseline file entry in {source}: {error}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        else:
            fail(f"unsupported baseline entry in {source}: {entry!r}")


@contextmanager
def grader_context():
    raw_workspace = os.environ.get("EVALUATE_WORKSPACE")
    raw_input = os.environ.get("EVALUATE_GRADER_INPUT")
    if not raw_workspace:
        fail("EVALUATE_WORKSPACE is not set")
    if not raw_input:
        fail("EVALUATE_GRADER_INPUT is not set")
    workspace = Path(raw_workspace)
    if not workspace.is_dir():
        fail("EVALUATE_WORKSPACE is not a readable directory")
    input_file = Path(raw_input)
    try:
        grader_input = json.loads(input_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        fail(f"cannot read EVALUATE_GRADER_INPUT: {error}")
    trajectory = grader_input.get("trajectory")
    if not isinstance(trajectory, dict) or not isinstance(
        trajectory.get("output"), str
    ):
        fail("EVALUATE_GRADER_INPUT has no trajectory.output string")

    with tempfile.TemporaryDirectory(prefix="vally-grader-") as temp:
        args = list(sys.argv[1:])
        for index, value in enumerate(args):
            if not value.endswith(".baseline.json"):
                continue
            manifest = input_path(value, workspace)
            destination = Path(temp) / f"baseline-{index}"
            materialize_baseline(manifest, destination)
            args[index] = str(destination)
        yield workspace, trajectory["output"], args
