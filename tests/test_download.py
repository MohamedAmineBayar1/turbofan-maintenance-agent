from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import httpx
import pytest

from tma.data import download


def test_cached_download_and_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive = BytesIO()
    with ZipFile(archive, "w") as source:
        for number in range(1, 5):
            for split in ("train", "test", "RUL"):
                source.writestr(f"{split}_FD{number:03}.txt", "fixture")
    calls = []

    def respond(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        data = (
            archive.getvalue() if str(request.url) == download.NASA else b"%PDF-fixture"
        )
        return httpx.Response(200, content=data)

    monkeypatch.chdir(tmp_path)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        monkeypatch.setattr(download.httpx, "stream", client.stream)
        download.main()
        missing = Path("data/raw/cmapss/test_FD004.txt")
        missing.unlink()
        download.main()
    assert missing.read_text() == "fixture"
    assert calls == [download.NASA, download.FAA]
