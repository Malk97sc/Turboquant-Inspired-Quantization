from __future__ import annotations

import argparse
import shutil
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from common.datasets import SIFT1M_BASE_FILE, SIFT1M_DIRECTORY, SIFT1M_QUERY_FILE, sift1m_paths
from common.io import file_sha256

SIFT1M_SOURCE_URL = "ftp://ftp.irisa.fr/local/texmex/corpus/sift.tar.gz"


def _download(url: str, destination: Path) -> None:
    with urllib.request.urlopen(url) as response, destination.open("wb") as output:
        shutil.copyfileobj(response, output)


def _extract_required_files(archive_path: Path, destination: Path) -> None:
    expected = {SIFT1M_BASE_FILE, SIFT1M_QUERY_FILE}
    with tarfile.open(archive_path, mode="r:gz") as archive:
        members = {Path(member.name).name: member for member in archive.getmembers()}
        missing = expected.difference(members)
        if missing:
            raise ValueError(f"SIFT1M archive is missing: {', '.join(sorted(missing))}")
        destination.mkdir(parents=True, exist_ok=True)
        for filename in sorted(expected):
            source = archive.extractfile(members[filename])
            if source is None:
                raise ValueError(f"could not extract {filename} from SIFT1M archive")
            with source, (destination / filename).open("wb") as output:
                shutil.copyfileobj(source, output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and validate the canonical SIFT1M inputs")
    parser.add_argument("--data-dir", type=Path, default=SIFT1M_DIRECTORY)
    parser.add_argument("--verify-only", action="store_true")
    arguments = parser.parse_args()

    if not arguments.verify_only:
        with tempfile.TemporaryDirectory(prefix="turboquant-sift1m-") as temporary_directory:
            archive_path = Path(temporary_directory) / "sift.tar.gz"
            print(f"Downloading SIFT1M from {SIFT1M_SOURCE_URL}")
            _download(SIFT1M_SOURCE_URL, archive_path)
            _extract_required_files(archive_path, arguments.data_dir)

    base_path, query_path = sift1m_paths(arguments.data_dir)
    print(f"Validated {base_path}: sha256={file_sha256(base_path)}")
    print(f"Validated {query_path}: sha256={file_sha256(query_path)}")


if __name__ == "__main__":
    main()
