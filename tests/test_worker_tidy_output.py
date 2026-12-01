# Verifica di DownloadWorker._tidy_completed_output: a download finito il
# file esce dalla struttura di lavoro <base>/ciclo_N/ e atterra in root
# output, con residui (.part, sidecar) e cartelle vuote rimossi.
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QApplication

from src.core.state import SessionState
from src.downloader.worker import DownloadWorker
from src.proxy.pool import ProxyPool


@pytest.fixture(scope="module", autouse=True)
def _qapp():
    # DownloadWorker e' un QThread: basta una QApplication nel processo.
    QApplication.instance() or QApplication([])


def _worker(out: Path, file_id: int = 0) -> DownloadWorker:
    return DownloadWorker(
        file_id, "https://mega.nz/file/AAA#BBB", ProxyPool(), SessionState(),
        output_root=out,
    )


def _fake_completed(w: DownloadWorker, out: Path, name: str = "film.mkv") -> Path:
    base = out / f"{name}_0"
    ciclo = base / "ciclo_1"
    ciclo.mkdir(parents=True)
    final = ciclo / name
    final.write_bytes(b"x" * 10)
    (ciclo / f"{name}.part").write_bytes(b"parziale")
    (ciclo / f"{name}.part.progress.json").write_text("{}")
    (ciclo / f"{name}.part.progress.json.tmp").write_text("{}")
    (ciclo / ".smbdeleteAAA1be438b").write_text("{}")
    (ciclo / "._DS_Store").write_text("{}")
    w._current_base_dir = base
    w._last_final_path = final
    return final


def test_tidy_moves_file_to_root_and_prunes(tmp_path):
    w = _worker(tmp_path)
    final = _fake_completed(w, tmp_path)
    w._tidy_completed_output()
    assert (tmp_path / "film.mkv").read_bytes() == b"x" * 10
    assert not final.exists()
    assert not list(tmp_path.glob("**/*")) or [
        p for p in tmp_path.rglob("*") if p.name == "film.mkv"
    ]
    assert w._last_final_path == tmp_path / "film.mkv"


def test_tidy_dedups_existing_name(tmp_path):
    (tmp_path / "film.mkv").write_bytes(b"vecchio")
    w = _worker(tmp_path)
    _fake_completed(w, tmp_path)
    w._tidy_completed_output()
    assert (tmp_path / "film.mkv").read_bytes() == b"vecchio"
    assert (tmp_path / "film (1).mkv").exists()


def test_tidy_skips_multiple_finals(tmp_path):
    w = _worker(tmp_path)
    base = tmp_path / "film.mkv_0"
    for n in (1, 2):
        ciclo = base / f"ciclo_{n}"
        ciclo.mkdir(parents=True)
        (ciclo / "film.mkv").write_bytes(b"x")
    w._current_base_dir = base
    w._last_final_path = base / "ciclo_1" / "film.mkv"
    w._tidy_completed_output()
    # Due file con lo stesso nome: struttura invariata.
    assert (base / "ciclo_1" / "film.mkv").exists()
    assert (base / "ciclo_2" / "film.mkv").exists()


def test_tidy_skips_folder_job(tmp_path):
    w = _worker(tmp_path)
    w._folder_job = object()  # qualunque job-cartella
    _fake_completed(w, tmp_path)
    w._tidy_completed_output()
    assert (tmp_path / "film.mkv_0" / "ciclo_1" / "film.mkv").exists()


def test_tidy_staged_moves_to_final_root(tmp_path, monkeypatch):
    # Con staging attivo la struttura di lavoro sta sul disco locale
    # (_output_root = STAGING_DIR) e il file finale va su _final_root,
    # che qui simula il NAS: volumi diversi nello stesso tmp_path.
    import src.downloader.worker as worker_mod

    stage = tmp_path / "stage"
    monkeypatch.setattr(worker_mod, "STAGING_DIR", stage)
    dest = tmp_path / "nas"
    dest.mkdir()
    w = _worker(dest)
    w._output_root = stage
    w._staged = True
    base = stage / "film.mkv_0"
    ciclo = base / "ciclo_1"
    ciclo.mkdir(parents=True)
    final = ciclo / "film.mkv"
    final.write_bytes(b"x" * 10)
    w._current_base_dir = base
    w._last_final_path = final
    w._tidy_completed_output()
    assert (dest / "film.mkv").read_bytes() == b"x" * 10
    assert not base.exists()
    assert w._last_final_path == dest / "film.mkv"


def test_maybe_enable_staging_same_device_noop(tmp_path, monkeypatch):
    # Stessa unità' per staging e destinazione (tmp_path): niente staging.
    import src.downloader.worker as worker_mod

    monkeypatch.setattr(worker_mod, "STAGING_DIR", tmp_path / "stage")
    w = _worker(tmp_path)
    w._current_base_dir = tmp_path / "abc_0"
    w._maybe_enable_staging(1024)
    assert not w._staged
    assert w._output_root == tmp_path
