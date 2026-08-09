from __future__ import annotations

import os
import platform
import resource
import shutil
import subprocess
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from .types import JSONObject


def process_rss_bytes() -> int:
    """Return the current resident set size on Linux."""
    fields = Path("/proc/self/statm").read_text(encoding="utf-8").split()
    return int(fields[1]) * os.sysconf("SC_PAGE_SIZE")


def process_peak_rss_bytes() -> int:
    """Return peak process RSS in bytes on Linux."""
    return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def environment_metadata(*, threads: int) -> JSONObject:
    """Collect stable environment details needed to interpret an experiment."""
    packages: JSONObject = {}
    for package in ("faiss-cpu", "matplotlib", "numpy", "pandas", "scipy", "torch"):
        try:
            packages[package] = version(package)
        except PackageNotFoundError:
            packages[package] = "not-installed"

    page_size = os.sysconf("SC_PAGE_SIZE")
    physical_pages = os.sysconf("SC_PHYS_PAGES")
    cpu_model = platform.processor()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        for line in cpuinfo.read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", maxsplit=1)[1].strip()
                break
    try:
        git_revision = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        git_revision = "unavailable"
    disk = shutil.disk_usage(Path.cwd())
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "processor": cpu_model,
        "logical_cpu_count": os.cpu_count(),
        "physical_memory_bytes": int(page_size * physical_pages),
        "disk_total_bytes": disk.total,
        "disk_free_bytes": disk.free,
        "configured_threads": threads,
        "git_revision": git_revision,
        "packages": packages,
    }
