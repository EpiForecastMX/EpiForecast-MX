"""Regla que reconoce la semana en guion de un cuadro (sensibilidad del artículo COMIA 2027)."""

import pytest
from scripts.paper_comia_guiones import en_guion

pytestmark = pytest.mark.unit


def test_marca_el_cero_tras_semanas_con_casos() -> None:
    assert en_guion([3, 3, 1, 0, 0, 1, 1, 4, 0])


def test_no_marca_series_casi_vacias_ni_semanas_con_casos() -> None:
    assert not en_guion([0, 1, 0, 0, 2, 0, 0, 1, 0])
    assert not en_guion([3, 3, 1, 2, 2, 1, 1, 4, 5])
