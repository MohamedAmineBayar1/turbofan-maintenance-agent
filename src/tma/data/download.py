"""Fetch the NASA benchmark and FAA Powerplant handbook."""

from pathlib import Path
from zipfile import ZipFile

import httpx

NASA = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
FAA = "https://www.faa.gov/regulations_policies/handbooks_manuals/aviation/amt_powerplant_handbook.pdf"


def fetch(url: str, path: Path, magic: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        temp = path.with_suffix(".part")
        with httpx.stream("GET", url, follow_redirects=True, timeout=120) as response:
            response.raise_for_status()
            with temp.open("wb") as out:
                for block in response.iter_bytes():
                    out.write(block)
        with temp.open("rb") as stream:
            if stream.read(len(magic)) != magic:
                raise ValueError(f"Unexpected content from {url}")
        temp.replace(path)
    report(path)


def report(path: Path) -> None:
    print(f"{path.as_posix()} {path.stat().st_size:,} bytes", flush=True)


def main() -> None:
    root = Path("data/raw")
    archive = root / "cmapss/CMAPSSData.zip"
    fetch(NASA, archive, b"PK")
    with ZipFile(archive) as source:
        for number in range(1, 5):
            for split in ("train", "test", "RUL"):
                path = archive.parent / f"{split}_FD{number:03}.txt"
                if (
                    not path.exists()
                    or path.stat().st_size != source.getinfo(path.name).file_size
                ):
                    path.write_bytes(source.read(path.name))
                report(path)
    fetch(FAA, root / "faa/FAA-H-8083-32B.pdf", b"%PDF-")


if __name__ == "__main__":
    main()
