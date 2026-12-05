"""Los generadores de páginas públicas no presentan al IMSS como patrocinador ni socio del proyecto.

Orden del autor (4-dic-2026): EpiForecast-MX es un proyecto académico independiente; el IMSS sólo aparece como
afiliación personal (Juan Carlos Pérez Nava, Ruth Pérez-Hernández). Los lemas «IMSS × Tec», «IMSS 2026» o «en
colaboración con el IMSS» que estampaban los generadores volvían a las páginas en cada paso semanal; esta prueba
impide que regresen. La afiliación personal (p. ej. ``build_web_knowledge.py``) no se revisa aquí.
"""

from __future__ import annotations

from pathlib import Path
import re

import pytest

RAIZ = Path(__file__).resolve().parents[3]

GENERADORES = (
    "scripts/genera_bitacora.py",
    "scripts/genera_validacion_semanal.py",
    "scripts/templates/reporte_resultados.tmpl.html",
    "src/epiforecast/visualization/comparison_html.py",
    "README.md",
)

ENCUADRE = re.compile(
    r"IMSS\s*(?:&times;|×|x)\s*Tec"
    r"|IMSS\s+2026"
    r"|Stakeholders?\s+IMSS"
    r"|(?:in collaboration|in partnership|en colaboraci(?:ó|&oacute;)n)\s+with\s+the\s+(?:Instituto Mexicano|IMSS)"
    r"|en colaboraci(?:ó|&oacute;)n con el (?:Instituto Mexicano|IMSS)"
    r"|para el IMSS"
    r"|imss-logo",
    re.IGNORECASE,
)


@pytest.mark.unit
@pytest.mark.parametrize("ruta", GENERADORES)
def test_generador_sin_encuadre_institucional(ruta: str) -> None:
    texto = (RAIZ / ruta).read_text(encoding="utf-8")
    hallados = sorted({m.group(0) for m in ENCUADRE.finditer(texto)})
    assert not hallados, f"{ruta} presenta al IMSS como patrocinador o socio: {hallados}"


@pytest.mark.unit
def test_el_patron_detecta_los_lemas_retirados() -> None:
    for lema in (
        "EpiForecast-MX &middot; IMSS &times; Tec de Monterrey",
        "EpiForecast-MX | IMSS 2026",
        "Stakeholder IMSS — Epidemiología",
        "In collaboration with the Instituto Mexicano del Seguro Social (IMSS)",
        "desarrollada en colaboraci&oacute;n con el Instituto Mexicano del Seguro Social",
    ):
        assert ENCUADRE.search(lema), lema
    assert not ENCUADRE.search(
        "Juan Carlos Pérez Nava | Instituto Mexicano del Seguro Social (IMSS)"
    )
