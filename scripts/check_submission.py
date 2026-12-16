#!/usr/bin/env python3
"""Check that the repository is ready to submit.

Run from anywhere:

    python scripts/check_submission.py         # check only
    python scripts/check_submission.py --fix   # repair what can be repaired, then check

Two things break an mlruns/ folder once it has been pushed and cloned:

1. MLflow writes the absolute path of the machine that logged a run into each
   meta.yaml (artifact_uri / artifact_location). In a clone those paths point
   nowhere, so the UI lists the runs but shows none of their plots or models.
   --fix rewrites them to ./mlruns/..., which resolves correctly when
   `mlflow ui --backend-store-uri ./mlruns` is started from the repo root.

2. Git does not store empty folders, and MLflow reports a run as "not found"
   unless its folder contains params/, metrics/ and artifacts/. A run that
   logged no parameter, no metric or no artifact therefore breaks in a clone.
   --fix adds a placeholder to an empty artifacts/ folder. Empty params/ or
   metrics/ cannot be patched (MLflow would read the placeholder as data):
   log at least one parameter and one metric in every run.

--fix is safe to run repeatedly.

Only the standard library is used.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MLRUNS = ROOT / "mlruns"
SKIP_DIRS = {".git", ".venv", "venv", "env", "node_modules", "__pycache__", ".ipynb_checkpoints"}
GITHUB_LIMIT = 100 * 1024 * 1024
WARN_SIZE = 50 * 1024 * 1024

PATH_LINE = re.compile(r"^(?P<key>artifact_uri|artifact_location):\s*(?P<value>.*?)\s*$")

problems: list[str] = []
warnings: list[str] = []


def ok(msg: str) -> None:
    print(f"  ok    {msg}")


def fail(msg: str) -> None:
    problems.append(msg)
    print(f"  FAIL  {msg}")


def warn(msg: str) -> None:
    warnings.append(msg)
    print(f"  warn  {msg}")


def walk(base: Path):
    """Yield files under base, skipping virtualenvs, .git and similar."""
    for path in base.iterdir():
        if path.name in SKIP_DIRS:
            continue
        if path.is_dir() and not path.is_symlink():
            yield from walk(path)
        elif path.is_file():
            yield path


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def meta_files() -> list[Path]:
    return sorted(p for p in MLRUNS.rglob("meta.yaml") if ".trash" not in p.parts)


def read_field(meta: Path, key: str) -> str | None:
    for line in meta.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().strip("'\"")
    return None


def portable(value: str) -> str | None:
    """Return the ./mlruns/... form of an artifact path, or None if it has no mlruns part."""
    cleaned = value.strip("'\"").replace("\\", "/")
    head, sep, tail = cleaned.rpartition("/mlruns/")
    if not sep:
        return None
    return f"./mlruns/{tail}"


def expected_path(meta: Path) -> str:
    """Where MLflow's folder store keeps the artifacts described by this meta.yaml."""
    folder = "./" + meta.parent.relative_to(ROOT).as_posix()
    is_experiment = meta.parent.parent == MLRUNS
    return folder if is_experiment else f"{folder}/artifacts"


def scan_paths(fix: bool) -> None:
    """Find (and optionally rewrite) machine-specific artifact paths."""
    absolute, misplaced, rewritten = [], [], 0
    for meta in meta_files():
        lines = meta.read_text(encoding="utf-8").splitlines(keepends=True)
        changed = False
        for i, line in enumerate(lines):
            match = PATH_LINE.match(line.rstrip("\r\n"))
            if not match:
                continue
            value = match["value"].strip("'\"")
            if not value.startswith("./mlruns/"):
                target = portable(value)
                if not (fix and target):
                    absolute.append((meta, value))
                    continue
                newline = "\r\n" if line.endswith("\r\n") else "\n"
                lines[i] = f"{match['key']}: {target}{newline}"
                value, changed = target, True
                rewritten += 1
            if value.rstrip("/") != expected_path(meta):
                misplaced.append((meta, value))
        if changed:
            meta.write_text("".join(lines), encoding="utf-8", newline="")

    if rewritten:
        print(f"  fixed {rewritten} artifact path(s) rewritten to ./mlruns/...")
    if absolute:
        sample_meta, sample_value = absolute[0]
        fail(
            f"{len(absolute)} artifact path(s) are machine-specific, e.g. "
            f"{sample_value!r} in {sample_meta.relative_to(ROOT)}. Plots and models will not "
            "show after a clone. Run: python scripts/check_submission.py --fix"
        )
    else:
        ok("artifact paths are relative (./mlruns/...), so they survive a clone")
    for meta, value in misplaced[:5]:
        warn(
            f"{meta.relative_to(ROOT)} points at {value}, not at its own folder "
            f"({expected_path(meta)}); check that this run's plots open in the MLflow UI"
        )


def run_dirs() -> list[Path]:
    return sorted(
        meta.parent for meta in meta_files()
        if meta.parent.parent.parent == MLRUNS and meta.parent.name != "models"
    )


def scan_run_folders(fix: bool) -> None:
    """Every run needs non-empty params/, metrics/ and artifacts/ to survive a clone."""
    kept, broken = 0, False
    for run in run_dirs():
        label = f"run {read_field(run / 'meta.yaml', 'run_name') or run.name!r}"
        for sub, what in (("params", "parameter"), ("metrics", "metric")):
            folder = run / sub
            if not folder.is_dir() or not any(folder.iterdir()):
                broken = True
                fail(
                    f"{label} ({run.relative_to(ROOT)}) logged no {what}. Git drops the empty "
                    f"{sub}/ folder and MLflow then reports the run as not found. "
                    f"Log at least one {what} in it."
                )
        artifacts = run / "artifacts"
        if not artifacts.is_dir() or not any(artifacts.iterdir()):
            if fix:
                artifacts.mkdir(exist_ok=True)
                (artifacts / ".gitkeep").touch()
                kept += 1
            else:
                broken = True
                fail(
                    f"{label} ({run.relative_to(ROOT)}) has no artifact, so its artifacts/ folder "
                    "is lost in a clone and MLflow reports the run as not found. Log an artifact "
                    "or run: python scripts/check_submission.py --fix"
                )
    if kept:
        print(f"  fixed {kept} empty artifacts/ folder(s) given a .gitkeep placeholder")
    if not broken:
        ok("every run has params/, metrics/ and artifacts/ content, so it survives a clone")


def check_store() -> None:
    print("\nMLflow store")
    if not MLRUNS.is_dir():
        fail("no mlruns/ folder at the repo root")
        return
    ok("mlruns/ exists at the repo root")

    stray = [
        p for p in ROOT.rglob("mlruns")
        if p.is_dir() and p != MLRUNS and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS)
        and MLRUNS not in p.parents
    ]
    for p in stray:
        fail(
            f"second store found at {p.relative_to(ROOT)}/ - a notebook logged there instead of "
            "the root mlruns/. Set the tracking URI as shown in the README and re-run it."
        )
    for p in ROOT.rglob("mlflow.db"):
        if not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            warn(
                f"{p.relative_to(ROOT)} exists: some runs went to a SQLite store, not mlruns/. "
                "Set the tracking URI before logging."
            )

    experiments = []
    for exp_dir in sorted(p for p in MLRUNS.iterdir() if p.is_dir() and p.name != ".trash"):
        meta = exp_dir / "meta.yaml"
        if not meta.exists():
            continue
        runs = [r for r in exp_dir.iterdir() if r.is_dir() and (r / "meta.yaml").exists() and r.name != "models"]
        experiments.append((read_field(meta, "name") or exp_dir.name, exp_dir.name, runs))

    named = [e for e in experiments if e[1] != "0"]
    for name, exp_id, runs in experiments:
        print(f"        experiment {name!r}: {len(runs)} run(s)")
        if exp_id == "0" and runs:
            warn("runs were logged to the Default experiment; call mlflow.set_experiment(...) first")
    if len(named) == 2:
        ok("two named experiments (one per part)")
    elif len(named) < 2:
        fail(f"expected one experiment per part, found {len(named)} named experiment(s)")
    else:
        warn(f"{len(named)} named experiments found; the brief asks for one per part")


def check_git() -> None:
    print("\nGit")
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        warn("not a git repository, skipping git checks")
        return
    if git("check-ignore", "-q", "mlruns").returncode == 0:
        fail("mlruns/ is ignored by .gitignore - remove that rule")
    else:
        ok("mlruns/ is not ignored")
    if not MLRUNS.is_dir():
        return
    tracked = git("ls-files", "mlruns").stdout.split("\n")
    if not any(tracked):
        fail("nothing under mlruns/ is committed yet (git add mlruns)")
    pending = [line for line in git("status", "--porcelain", "--", "mlruns").stdout.splitlines() if line]
    if pending:
        fail(f"{len(pending)} change(s) under mlruns/ are not committed yet")
    elif any(tracked):
        ok("everything under mlruns/ is committed")
    ahead = git("rev-list", "--count", "@{u}..HEAD")
    if ahead.returncode == 0 and ahead.stdout.strip() not in ("", "0"):
        warn(f"{ahead.stdout.strip()} commit(s) not pushed yet")


def check_sizes() -> None:
    print("\nFile sizes")
    big = False
    for path in walk(ROOT):
        size = path.stat().st_size
        if size >= GITHUB_LIMIT:
            fail(f"{path.relative_to(ROOT)} is {size / 1e6:.0f} MB - GitHub rejects files over 100 MB")
            big = True
        elif size >= WARN_SIZE:
            warn(f"{path.relative_to(ROOT)} is {size / 1e6:.0f} MB (GitHub warns above 50 MB)")
            big = True
    if not big:
        ok("no file near GitHub's 100 MB limit")


def check_deliverables() -> None:
    print("\nDeliverables")
    req = ROOT / "requirements.txt"
    if req.exists() and re.search(r"^mlflow\s*==\s*\S+", req.read_text(encoding="utf-8"), re.M | re.I):
        ok("requirements.txt pins the MLflow version")
    else:
        fail("requirements.txt must list the MLflow version (mlflow==x.y.z)")
    for part in ("part1", "part2"):
        notebooks = [
            p for p in (ROOT / part).rglob("*.ipynb") if ".ipynb_checkpoints" not in p.parts
        ] if (ROOT / part).is_dir() else []
        if notebooks:
            ok(f"{part}/ has {len(notebooks)} notebook(s)")
        else:
            fail(f"no notebook in {part}/")
    for name in ("report.pdf", "presentation.pptx"):
        if (ROOT / name).is_file():
            ok(f"{name} is at the repo root")
        else:
            fail(f"{name} is missing from the repo root")
    readme = ROOT / "README.md"
    if readme.is_file():
        # A marker quoted in backticks is the README describing the marker, not a gap.
        left = len(re.findall(r"(?<!`)_tbd_", readme.read_text(encoding="utf-8")))
        if left:
            warn(f"README.md still has {left} _tbd_ placeholder(s) to fill in")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--fix", action="store_true",
        help="rewrite machine-specific artifact paths and keep empty artifacts/ folders",
    )
    args = parser.parse_args()

    check_store()
    if MLRUNS.is_dir():
        scan_paths(fix=args.fix)
        scan_run_folders(fix=args.fix)
    check_git()
    check_sizes()
    check_deliverables()

    print()
    if problems:
        print(f"{len(problems)} problem(s) to fix, {len(warnings)} warning(s).")
        return 1
    print(f"Ready to submit ({len(warnings)} warning(s)).")
    print("Last step: clone into a new folder and run  mlflow ui --backend-store-uri ./mlruns")
    return 0


if __name__ == "__main__":
    sys.exit(main())
