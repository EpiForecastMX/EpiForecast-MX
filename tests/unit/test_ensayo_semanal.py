"""Ensayo en seco del paso semanal: decide y resume, nunca escribe en los repos (2-dic-2026)."""

from pathlib import Path

import pytest
from scripts import ensayo_semanal as es


def test_ultimo_por_anio_y_semana() -> None:
    reg = {"bulletins": {"2026-52": {"u": 1}, "2027-01": {"u": 2}, "2026-46": {"u": 3}}}
    anio, sem, info = es.ultimo(reg)
    assert (anio, sem, info) == (2027, 1, {"u": 2})


def test_ultimo_acepta_claves_heredadas() -> None:
    reg = {
        "bulletins": {"45": {"filename": "2026_sem45.pdf"}, "46": {"filename": "2026_sem46.pdf"}}
    }
    assert es.ultimo(reg)[:2] == (2026, 46)


def test_semana_servida() -> None:
    assert es.semana_servida({"carpeta": "assets/boletin/2026-w46"}) == (2026, 46)
    with pytest.raises(ValueError):
        es.semana_servida({})


def test_resumen_de_veredictos() -> None:
    filas = [
        {"disease": "a", "verdict": "INCOMPLETE", "weeks": "2/4"},
        {"disease": "b", "verdict": "PASS", "weeks": "4/4"},
        {"disease": "c", "verdict": "FAIL", "weeks": "4/4"},
        {"disease": "d", "error": "boom"},
    ]
    r = es.resumen_veredictos(filas)
    assert r["cuenta"] == {"ERROR": 1, "FAIL": 1, "INCOMPLETE": 1, "PASS": 1}
    assert r["fail"] == ["c"] and r["error"] == ["d"] and r["a_4_de_4"] == ["b", "c"]


def test_el_informe_dice_que_no_escribe_y_lista_los_fail() -> None:
    datos = {
        "anio": 2026,
        "semana": 47,
        "generado": "2026-12-08 20:00",
        "url": "https://www.gob.mx/x/sem47.pdf",
        "sha256": "ab" * 32,
        "bytes": 2_500_000,
        "last_modified": "Mon, 07 Dec 2026 20:10:00 GMT",
        "servido": [2026, 46],
        "revisa": "142 publicados del runner; 0 problemas",
        "veredictos": es.resumen_veredictos([{"disease": "x", "verdict": "FAIL", "weeks": "4/4"}]),
    }
    md = es.informe_md(datos)
    assert "no registra observaciones, no hace dvc push" in md
    assert "FAIL previstos (1): x." in md
    assert "empezando por los FAIL previstos" in md


def test_el_guion_no_contiene_escrituras_del_paso_semanal() -> None:
    src = Path(es.__file__).read_text(encoding="utf-8")
    for prohibido in ('"--write"', '"dvc"', '"commit"', '"push"', '"gh"'):
        assert prohibido not in src, prohibido
