"""ci_process_boletines falla si hubo boletines nuevos y la extracción no dio filas (mesa del 1-dic-2026)."""

from pathlib import Path
import sys
import types

import pytest
from scripts import ci_process_boletines as cp


@pytest.fixture
def entorno(tmp_path: Path, monkeypatch):
    pdfs = tmp_path / "raw_PDFs"
    pdfs.mkdir()
    (pdfs / "2026_sem46.pdf").write_bytes(b"%PDF-1.7\n")
    monkeypatch.setattr(cp, "RAW_PDFS_DIR", pdfs)
    monkeypatch.setattr(cp, "DATASET_PATH", tmp_path / "processed" / "dataset.csv")
    monkeypatch.setattr(cp, "UPDATE_DIR", tmp_path / "_ci_update")
    monkeypatch.setattr(cp, "UPDATE_OUTPUT_DIR", tmp_path / "_ci_update" / "output")
    monkeypatch.setattr(cp, "get_existing_year_weeks", lambda _p: set())
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)

    def instala(escribe):
        mod = types.ModuleType("epiforecast.data.extraction.extraction_pipeline")
        mod.run_pipeline = lambda **kw: escribe(Path(kw["output_dir"]))
        monkeypatch.setitem(sys.modules, mod.__name__, mod)

    return instala


def test_sin_csv_de_salida_falla(entorno) -> None:
    entorno(lambda _out: None)
    assert cp.main() == 1


def test_csv_sin_filas_falla(entorno) -> None:
    entorno(lambda out: (out / "dataset_boletin_epidemiologico.csv").write_text("Anio,Semana\n"))
    assert cp.main() == 1


def test_sin_boletines_nuevos_es_exito(entorno, monkeypatch) -> None:
    monkeypatch.setattr(cp, "find_new_pdfs", lambda *a, **k: [])
    assert cp.main() == 0


def test_el_workflow_no_versiona_el_consolidado_sin_boletines_nuevos() -> None:
    wf = (
        Path(__file__).resolve().parents[2] / ".github/workflows/process_boletines.yml"
    ).read_text()
    bloque = wf[wf.index("- name: Version dataset con DVC") :]
    assert "if: steps.process.outputs.files_processed != '0'" in bloque.split("- name:", 2)[1]
