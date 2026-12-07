"""Create a course-submission ZIP containing tracked source and documentation only.

Run from the repository root after all reviewed changes have been committed:

    python scripts/package_submission.py
    python scripts/package_submission.py --output ../AI_Network_Intrusion_Final_Code_Docs.zip

Uses Git's tracked-file list, so it never collects local datasets, virtual
folders, ignored downloads, or uncommitted new files by accident.
"""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile


ARCHIVE_FOLDER = "ai-network-intrusion-detection"
DEFAULT_ZIP_NAME = "AI_Network_Intrusion_Final_Code_Docs.zip"

# The professor requested code and docs, not data or generated outputs.
# Deliberately exclude JSON/CSV/image data files, including model metrics.
SOURCE_AND_DOC_EXTENSIONS = {
    ".py", ".md", ".txt", ".rst", ".css", ".html",
    ".js", ".ts", ".sh", ".ps1", ".toml", ".yaml",
    ".yml", ".pdf", ".cfg", ".ini",
}
SPECIAL_FILENAMES = {".gitignore", ".gitattributes"}

EXCLUDED_FOLDERS = {
    ".git", ".vscode", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".idea", "results", "scratch",
    "models", "model", "checkpoints", "artifacts", "outputs", "demo",
}
EXCLUDED_DATA_FOLDERS = {"raw", "sample", "processed", "interim", "external"}
EXCLUDED_SUFFIXES = {".csv", ".json", ".pkl", ".joblib", ".npy", ".npz", ".parquet", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ipynb", ".pyc"}


def repo_root() -> Path:
    """Resolve the real Git checkout, regardless of the current directory."""
    try:
        output = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            stderr=subprocess.STDOUT,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit("Run this script inside the project's Git repository.") from exc
    return Path(output.strip()).resolve()


def tracked_paths(root: Path) -> list[PurePosixPath]:
    """Get exact Git-tracked names, including unusual filenames safely."""
    try:
        raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit("Could not list tracked files with Git.") from exc
    return [PurePosixPath(name.decode("utf-8", errors="surrogateescape"))
            for name in raw.split(b"\0") if name]


def is_source_or_doc(path: PurePosixPath) -> bool:
    parts = tuple(part.lower() for part in path.parts)
    if any(part in EXCLUDED_FOLDERS for part in parts[:-1]):
        return False
    if len(parts) >= 3 and parts[0] == "data" and parts[1] in EXCLUDED_DATA_FOLDERS:
        return False
    if parts[-1].startswith(".env") or "secret" in parts[-1] or "credential" in parts[-1]:
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    return (path.suffix.lower() in SOURCE_AND_DOC_EXTENSIONS
            or path.name in SPECIAL_FILENAMES)


def package(output: Path) -> tuple[list[str], list[str]]:
    root = repo_root()
    # Avoid writing the ZIP into the repo by default, and do not accidentally
    # include it when it is explicitly placed within the checkout.
    output = output.expanduser().resolve()
    names: list[str] = []
    skipped: list[str] = []
    output.parent.mkdir(parents=True, exist_ok=True)

    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=7) as archive:
        for path in sorted(tracked_paths(root), key=str):
            rel_name = path.as_posix()
            src = root.joinpath(*path.parts)
            if not is_source_or_doc(path):
                skipped.append(rel_name)
                continue
            if not src.is_file() or src.is_symlink():
                skipped.append(rel_name)
                continue
            arc_name = f"{ARCHIVE_FOLDER}/{rel_name}"
            archive.write(src, arcname=arc_name)
            names.append(arc_name)

    required = {
        "README.md", "requirements.txt", "project_utils/core.py",
        "person1_baseline/train.py", "person2_random_forest/train.py",
        "person3_svm/train.py", "person4_isolation_forest/train.py",
        "person5_dashboard/app.py", "scripts/validate_results.py",
        "scripts/package_submission.py",
    }
    actual_relative = {name.removeprefix(ARCHIVE_FOLDER + "/") for name in names}
    missing = sorted(required - actual_relative)
    if missing:
        output.unlink(missing_ok=True)
        raise SystemExit("Cannot package: missing tracked source files: " + ", ".join(missing))

    with ZipFile(output, "r") as archive:
        bad = archive.testzip()
        if bad is not None:
            output.unlink(missing_ok=True)
            raise SystemExit(f"ZIP integrity check failed: {bad}")
        if len(archive.namelist()) != len(names):
            output.unlink(missing_ok=True)
            raise SystemExit("ZIP entry count did not match the selected files.")

    print(f"Created: {output}")
    print(f"Included: {len(names)} code and documentation files")
    print(f"Excluded: {len(skipped)} tracked files (data, results, models, or other outputs)")
    print("\nIncluded paths:")
    for name in names:
        print(f"  {name}")
    print("\nValidated: required source files present; ZIP integrity OK.")
    return names, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=None,
        help="Output ZIP path (default: repository parent / standard ZIP name)",
    )
    args = parser.parse_args()
    root = repo_root()
    output = args.output or root.parent / DEFAULT_ZIP_NAME
    if not output.is_absolute():
        output = Path.cwd() / output
    package(output)


if __name__ == "__main__":
    main()
