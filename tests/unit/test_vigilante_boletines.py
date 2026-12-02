"""Vigilante del carril de boletines (mesa del 1-dic-2026)."""

from datetime import UTC, datetime
import json
from pathlib import Path

import pytest
from scripts import vigilante_boletines as vb

AHORA = datetime(2026, 12, 2, 15, 0, tzinfo=UTC)


def _run(fecha: str, conclusion: str = "success", status: str = "completed") -> dict:
    return {"createdAt": fecha, "updatedAt": fecha, "conclusion": conclusion, "status": status}


def test_scraper_al_dia_sin_alertas() -> None:
    runs = [_run("2026-12-01T21:20:00Z"), _run("2026-12-01T14:30:00Z")]
    assert vb.alertas_scraper(runs, AHORA, 48) == []


def test_scraper_callado_mas_de_48_h() -> None:
    (alerta,) = vb.alertas_scraper([_run("2026-11-28T20:00:00Z")], AHORA, 48)
    assert "no termina con éxito desde hace 91 h" in alerta


def test_dos_fallas_seguidas() -> None:
    runs = [
        _run("2026-12-02T14:30:00Z", "failure"),
        _run("2026-12-01T21:20:00Z", "failure"),
        _run("2026-12-01T14:30:00Z"),
    ]
    assert any("dos últimas corridas" in a for a in vb.alertas_scraper(runs, AHORA, 48))


def test_una_corrida_en_curso_no_cuenta_como_falla() -> None:
    runs = [
        _run("2026-12-02T14:30:00Z", None, "in_progress"),
        _run("2026-12-01T21:20:00Z", "failure"),
        _run("2026-12-01T14:30:00Z"),
    ]
    assert vb.alertas_scraper(runs, AHORA, 48) == []


REG = {
    "bulletins": {
        "2026-45": {"downloaded_at": "2026-11-25T03:21:57Z"},
        "2026-46": {"first_seen_at": "2026-11-30T21:20:00Z"},
    }
}


def test_sitio_al_dia() -> None:
    assert vb.alerta_sitio(REG, {"carpeta": "assets/boletin/2026-w46"}, AHORA, 48) == []


def test_sitio_atrasado_dentro_del_margen() -> None:
    assert vb.alerta_sitio(REG, {"carpeta": "assets/boletin/2026-w45"}, AHORA, 48) == []


def test_sitio_atrasado_fuera_del_margen() -> None:
    (alerta,) = vb.alerta_sitio(REG, {"carpeta": "assets/boletin/2026-w45"}, AHORA, 24)
    assert "sirve el boletín 45 de 2026 y el 46 de 2026" in alerta


def test_cruce_de_anio_compara_por_anio_y_semana() -> None:
    reg = {"bulletins": {"2026-52": {}, "2027-01": {"first_seen_at": "2027-01-05T21:00:00Z"}}}
    ahora = datetime(2027, 1, 9, tzinfo=UTC)
    (alerta,) = vb.alerta_sitio(reg, {"carpeta": "assets/boletin/2026-w52"}, ahora, 48)
    assert "el 1 de 2027" in alerta


def test_claves_heredadas_son_entrada_invalida() -> None:
    with pytest.raises(ValueError):
        vb.ultimo_registrado({"bulletins": {"46": {}}})


def test_main_codigos_de_salida(tmp_path: Path) -> None:
    runs = tmp_path / "runs.json"
    runs.write_text(json.dumps([_run("2026-12-01T21:20:00Z")]))
    reg = tmp_path / "reg.json"
    reg.write_text(json.dumps(REG))
    act = tmp_path / "act.json"
    act.write_text(json.dumps({"carpeta": "assets/boletin/2026-w46"}))
    base = ["--runs", str(runs), "--registry", str(reg), "--actual", str(act)]
    assert vb.main([*base, "--ahora", "2026-12-02T15:00:00Z"]) == 0
    act.write_text(json.dumps({"carpeta": "assets/boletin/2026-w44"}))
    salida = tmp_path / "alertas.txt"
    assert vb.main([*base, "--ahora", "2026-12-04T15:00:00Z", "--salida", str(salida)]) == 2
    assert "falta el paso semanal" in salida.read_text()
    act.write_text("{}")
    assert vb.main(base) == 1


def test_el_workflow_corre_el_vigilante_y_el_registro_del_repo_es_valido() -> None:
    raiz = Path(__file__).resolve().parents[2]
    wf = (raiz / ".github/workflows/vigilante_boletines.yml").read_text()
    assert "scripts/vigilante_boletines.py" in wf and "issues: write" in wf
    vb.ultimo_registrado(json.loads((raiz / "data/registry.json").read_text()))
