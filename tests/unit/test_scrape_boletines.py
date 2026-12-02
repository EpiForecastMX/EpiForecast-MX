"""Contratos de descarga del scraper de boletines SINAVE.

Cubren la causa del fallo del 2026-08-18: gob.mx respondio 403 a la descarga directa
porque `requests` mandaba su User-Agent por defecto, mientras que la navegacion con
Selenium si pasaba el muro. El boletin de la semana 31 existia y estaba publicado; lo
que fallo fue bajarlo.

`selenium` vive en el extra `scraping`, que el flujo de pruebas no instala, asi que
este modulo se omite salvo que este presente. Corre en local y en cualquier entorno
que instale ese extra.
"""

import contextlib
from pathlib import Path

import pytest

pytest.importorskip("selenium", reason="scrape_boletines requiere el extra 'scraping'")

from scripts import scrape_boletines as sb  # noqa: E402

PDF_OK = b"%PDF-1.7\n" + b"x" * 4096


class _FakeResponse:
    """Respuesta minima con la superficie que usa download_pdf."""

    def __init__(self, body: bytes, status: int = 200) -> None:
        self._body = body
        self.status_code = status

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise sb.requests.HTTPError(f"{self.status_code} Client Error")

    def iter_content(self, chunk: int):
        for i in range(0, len(self._body), chunk):
            yield self._body[i : i + chunk]


@pytest.fixture
def captura_get(monkeypatch):
    """Sustituye requests.get y guarda con que argumentos fue llamado."""
    llamadas: list[dict] = []
    caja: dict = {"respuesta": _FakeResponse(PDF_OK)}

    def _fake_get(url, **kwargs):
        llamadas.append({"url": url, "kwargs": kwargs})
        return caja["respuesta"]

    monkeypatch.setattr(sb.requests, "get", _fake_get)
    return llamadas, caja


def test_la_descarga_va_con_user_agent_de_navegador(tmp_path: Path, captura_get) -> None:
    """El 403 venia de aqui: sin este encabezado, gob.mx rechaza la descarga."""
    llamadas, _ = captura_get
    sb.download_pdf(
        "https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", tmp_path / "2026_sem31.pdf"
    )

    headers = llamadas[0]["kwargs"]["headers"]
    assert "Mozilla/5.0" in headers["User-Agent"]
    assert "python-requests" not in headers["User-Agent"]


def test_selenium_y_la_descarga_declaran_el_mismo_agente() -> None:
    """Una sola fuente de verdad: si se cambia una, no puede quedarse la otra atras."""
    assert sb.DOWNLOAD_HEADERS["User-Agent"] == sb.BROWSER_USER_AGENT


def test_guarda_el_pdf_cuando_la_respuesta_es_valida(tmp_path: Path, captura_get) -> None:
    dest = tmp_path / "2026_sem31.pdf"
    sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert dest.read_bytes() == PDF_OK


def test_una_respuesta_que_no_es_pdf_no_deja_archivo(tmp_path: Path, captura_get) -> None:
    """Falla cerrado: un portal que devuelve HTML de error no debe pasar por boletin."""
    _, caja = captura_get
    caja["respuesta"] = _FakeResponse(b"<html><body>Acceso denegado</body></html>" + b" " * 2048)
    dest = tmp_path / "2026_sem31.pdf"

    with pytest.raises(sb.NotAPdfError):
        sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert not dest.exists()


def test_una_respuesta_truncada_no_deja_archivo(tmp_path: Path, captura_get) -> None:
    _, caja = captura_get
    caja["respuesta"] = _FakeResponse(b"%PDF-1.7\n")
    dest = tmp_path / "2026_sem31.pdf"

    with pytest.raises(sb.NotAPdfError):
        sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert not dest.exists()


def test_un_error_http_no_deja_archivo(tmp_path: Path, captura_get) -> None:
    _, caja = captura_get
    caja["respuesta"] = _FakeResponse(b"", status=403)
    dest = tmp_path / "2026_sem31.pdf"

    with pytest.raises(sb.requests.HTTPError):
        sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert not dest.exists()


@pytest.mark.parametrize(
    "cuerpo, status",
    [(PDF_OK, 200), (b"<html>no</html>" + b" " * 2048, 200), (b"", 403)],
)
def test_nunca_sobrevive_el_archivo_temporal(tmp_path: Path, captura_get, cuerpo, status) -> None:
    """Ni al triunfar ni al fallar: un .part olvidado confunde al inventario del pipeline."""
    _, caja = captura_get
    caja["respuesta"] = _FakeResponse(cuerpo, status=status)
    dest = tmp_path / "2026_sem31.pdf"

    with contextlib.suppress(Exception):
        sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert list(tmp_path.glob("*.part")) == []


def test_un_pdf_previo_sobrevive_a_una_descarga_fallida(tmp_path: Path, captura_get) -> None:
    """La escritura es atomica: el boletin bueno de ayer no se pierde por el 403 de hoy."""
    _, caja = captura_get
    dest = tmp_path / "2026_sem31.pdf"
    dest.write_bytes(PDF_OK)
    caja["respuesta"] = _FakeResponse(b"<html>403</html>" + b" " * 2048)

    with pytest.raises(sb.NotAPdfError):
        sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem31.pdf", dest)

    assert dest.read_bytes() == PDF_OK


# ── Registro por (año, semana) y año sin depender del reloj (mesa del 1-dic-2026) ──


@pytest.mark.parametrize(
    ("fecha", "esperado"),
    [
        (sb.date(2026, 12, 2), (2026, 48)),
        (sb.date(2027, 1, 2), (2026, 52)),
        (sb.date(2026, 1, 3), (2025, 53)),
        (sb.date(2026, 1, 4), (2026, 1)),
    ],
)
def test_semana_mmwr(fecha, esperado) -> None:
    assert sb.semana_mmwr(fecha) == esperado


@pytest.mark.parametrize(
    ("semana", "href", "hoy", "anio"),
    [
        # En enero la página aún lista el boletín 52 del año anterior.
        (
            "52",
            "https://www.gob.mx/cms/uploads/attachment/file/1/sem52.pdf",
            sb.date(2027, 1, 5),
            2026,
        ),
        (
            "01",
            "https://www.gob.mx/cms/uploads/attachment/file/2/sem01.pdf",
            sb.date(2027, 1, 12),
            2027,
        ),
        # El nombre «SSAA» manda sobre el reloj.
        (
            "03",
            "https://www.gob.mx/cms/uploads/attachment/file/3/Boletin-0326.pdf",
            sb.date(2027, 1, 20),
            2026,
        ),
        (
            "46",
            "https://www.gob.mx/cms/uploads/attachment/file/4/sem46.pdf",
            sb.date(2026, 11, 30),
            2026,
        ),
    ],
)
def test_el_anio_se_infiere_sin_depender_solo_del_reloj(semana, href, hoy, anio) -> None:
    assert sb.infer_year(semana, href, hoy) == anio


def test_el_registro_heredado_migra_a_claves_anio_semana() -> None:
    heredado = {
        "bulletins": {
            "45": {"url": "u45", "filename": "2026_sem45.pdf"},
            "2027-01": {"url": "u1", "filename": "2027_sem01.pdf"},
        }
    }
    nuevo = sb.migrate_registry(heredado)
    assert list(nuevo["bulletins"]) == ["2026-45", "2027-01"]
    assert nuevo["bulletins"]["2026-45"]["url"] == "u45"
    with pytest.raises(ValueError, match="sin año"):
        sb.migrate_registry({"bulletins": {"07": {"filename": "raro.pdf"}}})


def test_el_registro_del_repo_ya_usa_claves_anio_semana() -> None:
    import json

    claves = json.loads(Path(sb.REGISTRY_PATH).read_text(encoding="utf-8"))["bulletins"]
    assert claves and all(sb.re.fullmatch(r"\d{4}-\d{2}", k) for k in claves)


def test_no_descarga_fuera_de_gob_mx(tmp_path: Path, captura_get) -> None:
    with pytest.raises(ValueError, match="gob.mx"):
        sb.download_pdf("https://ejemplo.com/sem46.pdf", tmp_path / "x.pdf")
    assert captura_get[0] == []


def test_la_descarga_devuelve_sha256_y_bytes(tmp_path: Path, captura_get) -> None:
    import hashlib

    dest = tmp_path / "2026_sem46.pdf"
    meta = sb.download_pdf("https://www.gob.mx/cms/uploads/attachment/file/1/sem46.pdf", dest)
    assert meta["sha256"] == hashlib.sha256(dest.read_bytes()).hexdigest()
    assert meta["bytes"] == dest.stat().st_size
    assert "last_modified" in meta
