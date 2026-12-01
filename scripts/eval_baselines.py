#!/usr/bin/env python3
"""Generate deterministic manifests for the offline eval subject baselines."""

from __future__ import annotations

import base64
import json
import os
import stat
from pathlib import Path


SUBJECTS = (
    "python-app",
    "subject",
    "subject-designed",
    "subject-legacy",
    "subject-unmounted",
)


def manifest_bytes(source: Path) -> bytes:
    entries = []
    for directory, names, filenames in os.walk(source, followlinks=False):
        names.sort()
        filenames.sort()
        for name in names + filenames:
            path = Path(directory) / name
            relative = path.relative_to(source).as_posix()
            mode = os.lstat(path).st_mode
            if stat.S_ISDIR(mode):
                entries.append({"path": relative, "type": "dir"})
            elif stat.S_ISREG(mode):
                entries.append(
                    {
                        "path": relative,
                        "type": "file",
                        "content_b64": base64.b64encode(path.read_bytes()).decode(
                            "ascii"
                        ),
                    }
                )
            else:
                raise ValueError(f"unsupported baseline entry: {relative}")
    entries.sort(key=lambda entry: entry["path"])
    return (
        json.dumps(
            {"schema": "baseline/v1", "entries": entries},
            indent=1,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")
