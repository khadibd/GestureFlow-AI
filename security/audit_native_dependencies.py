import json
import shutil
import subprocess
import sys
from pathlib import Path


SEARCH_ROOTS = [
    Path("/usr/local/bin"),
    Path("/usr/local/lib"),
]


def is_elf_file(path: Path) -> bool:
    """Determine whether a file is a Linux ELF binary."""

    with path.open("rb") as file:
        return file.read(4) == b"\x7fELF"


def discover_native_files():
    """Discover unique native binaries and shared libraries."""

    discovered = set()

    for root in SEARCH_ROOTS:
        if not root.is_dir():
            raise FileNotFoundError(root)

        for path in root.rglob("*"):
            if path.is_symlink() or not path.is_file():
                continue

            if is_elf_file(path):
                discovered.add(path.resolve())

    return sorted(discovered)


def inspect_library(path: Path) -> dict:
    """Inspect a trusted native binary using ldd."""

    result = subprocess.run(
        ["ldd", str(path)],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )

    output = result.stdout + result.stderr

    missing = [
        line.strip()
        for line in output.splitlines()
        if "not found" in line
    ]

    if missing:
        status = "FAILED"
    elif result.returncode == 0:
        status = "PASSED"
    elif any(
        message in output
        for message in (
            "not a dynamic executable",
            "statically linked",
        )
    ):
        status = "SKIPPED"
    else:
        status = "ERROR"

    return {
        "file": str(path),
        "status": status,
        "return_code": result.returncode,
        "missing_dependencies": missing,
        "diagnostic": output.strip()
        if status in ("FAILED", "ERROR")
        else "",
    }


def main() -> int:
    if shutil.which("ldd") is None:
        print("ERROR: ldd is unavailable")
        return 1

    files = discover_native_files()

    if not files:
        print("ERROR: No native files discovered")
        return 1

    results = []

    for path in files:
        try:
            results.append(inspect_library(path))
        except (OSError, subprocess.TimeoutExpired) as exc:
            results.append({
                "file": str(path),
                "status": "ERROR",
                "diagnostic": str(exc),
            })

    summary = {
        "total_native_files": len(results),
        "passed": sum(
            r["status"] == "PASSED" for r in results
        ),
        "failed": sum(
            r["status"] == "FAILED" for r in results
        ),
        "skipped": sum(
            r["status"] == "SKIPPED" for r in results
        ),
        "errors": sum(
            r["status"] == "ERROR" for r in results
        ),
    }

    print("=" * 60)
    print("GESTUREFLOW AI - NATIVE DEPENDENCY AUDIT")
    print("=" * 60)

    print(json.dumps(summary, indent=4))

    for result in results:
        if result["status"] in ("FAILED", "ERROR"):
            print(json.dumps(result, indent=4))

    if (
        summary["failed"] > 0
        or summary["errors"] > 0
        or summary["passed"] == 0
    ):
        print("Native dependency audit FAILED")
        return 1

    print("Native dependency audit PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
