"""Check workflow filenames and labels for each installed handoff example."""

from pathlib import Path
import re

import yaml


def title(value, location):
    if (not isinstance(value, str) or not value or value != value.strip()
            or re.search(r" {2,}|[^\S ]|&", value)):
        raise ValueError(f"{location}: use a nonempty name with ordinary spaces and 'and'")
    return value


root = Path(__file__).resolve().parents[2]
paths = sorted((root / "examples").rglob("*.yml"))
if not paths:
    raise ValueError("handoff examples are required")
for path in paths:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 1048576:
        raise ValueError("workflow examples must be bounded regular source files")
    # Alternatives install separately under the same canonical workflow name.
    document = yaml.safe_load(path.read_text())
    if not isinstance(document, dict):
        raise ValueError(f"{path}: workflow must be a mapping")
    name = title(document.get("name"), path)
    expected = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".yml"
    if path.name != expected:
        raise ValueError(f"{path}: filename must match workflow name: {expected}")
    jobs = document.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        raise ValueError(f"{path}: workflow jobs must be a nonempty mapping")
    for key, job in jobs.items():
        if not isinstance(job, dict):
            raise ValueError(f"{path}: job {key} must be a mapping")
        title(job.get("name"), f"{path}: job {key}")
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps:
            raise ValueError(f"{path}: job {key} must declare steps")
        for index, step in enumerate(steps, 1):
            if not isinstance(step, dict):
                raise ValueError(f"{path}: job {key} step {index} must be a mapping")
            title(step.get("name"), f"{path}: job {key} step {index}")
print(f"Checked {len(paths)} alternative workflow examples.")
