"""
scrape_boletines.py - Scraper automatizado de boletines SINAVE.

Ubicacion: scripts/scrape_boletines.py

Descarga boletines nuevos a data/raw_PDFs/ (versionados con DVC).
Escribe /tmp/sinave_new_files.txt con los nombres de archivos nuevos
para que el workflow de GitHub Actions sepa si debe correr dvc add/push.

Uso local:
  cd EpiForecast-MX
  python scripts/scrape_boletines.py

Variables de entorno (opcionales, para CI/CD):
  SNS_TOPIC_ARN   - ARN del topic SNS para notificaciones
  AWS_REGION       - Region AWS (default: us-east-1)
"""

from datetime import UTC, date, datetime, timedelta
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import sys
import time
from typing import Any
from urllib.parse import urlparse

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By

# ──────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────
BASE_URL = "https://www.gob.mx"

# gob.mx responde 403 a los User-Agent de cliente automatizado. Selenium ya navegaba con uno de
# navegador, pero la descarga directa no, de modo que el scraper encontraba el boletin y fallaba al
# bajarlo. Una sola fuente de verdad para ambos.
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)
DOWNLOAD_HEADERS = {
    "User-Agent": BROWSER_USER_AGENT,
    "Accept": "application/pdf,*/*",
    "Accept-Language": "es-MX,es;q=0.9",
}
PDF_MAGIC = b"%PDF-"
MIN_PDF_BYTES = 1024
TARGET_URL = (
    f"{BASE_URL}/salud/documentos/"
    "boletinepidemiologico-sistema-nacional-de-vigilancia-"
    "epidemiologica-sistema-unico-de-informacion-417103"
)

# Solo se descargan boletines servidos por gob.mx (mesa del 1-dic-2026).
ALLOWED_HOSTS = frozenset({"www.gob.mx"})

# Directorio raiz del proyecto (un nivel arriba de scripts/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Paths relativos al repo
REGISTRY_PATH = PROJECT_ROOT / "data" / "registry.json"
LOCAL_PDF_DIR = PROJECT_ROOT / "data" / "raw_PDFs"

# Flag file para CI/CD: lista de archivos nuevos descargados
NEW_FILES_FLAG = Path("/tmp/sinave_new_files.txt")

# AWS (solo para SNS)
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# Registry
# ──────────────────────────────────────────────
def registry_key(year: int, semana: str) -> str:
    """Clave del registro: (año, semana) como «2026-46». Antes era sólo «46» y el año salía del reloj."""
    return f"{year}-{int(semana):02d}"


def migrate_registry(registry: dict[str, Any]) -> dict[str, Any]:
    """Convierte claves heredadas «NN» a «AAAA-NN» tomando el año del nombre del archivo."""
    nuevas: dict[str, dict[str, Any]] = {}
    for clave, info in registry.get("bulletins", {}).items():
        if re.fullmatch(r"\d{4}-\d{2}", clave):
            nuevas[clave] = info
            continue
        m = re.match(r"(\d{4})_sem(\d{2})\.pdf$", str(info.get("filename", "")))
        if not m:
            raise ValueError(f"registro heredado sin año deducible: {clave!r} -> {info!r}")
        nueva = registry_key(int(m.group(1)), m.group(2))
        if nueva in nuevas:
            raise ValueError(f"clave duplicada al migrar el registro: {nueva}")
        nuevas[nueva] = info
    return {**registry, "bulletins": dict(sorted(nuevas.items()))}


def load_registry() -> dict[str, Any]:
    if REGISTRY_PATH.exists():
        with open(REGISTRY_PATH) as f:
            return migrate_registry(json.load(f))
    return {"bulletins": {}}


def _inicio_mmwr(year: int) -> date:
    """Domingo que abre la semana epidemiológica 1 (la que contiene el 4 de enero)."""
    j4 = date(year, 1, 4)
    return j4 - timedelta(days=(j4.weekday() + 1) % 7)


def semana_mmwr(d: date) -> tuple[int, int]:
    """(año, semana) epidemiológicos MMWR de una fecha."""
    year = d.year + 1 if d >= _inicio_mmwr(d.year + 1) else d.year
    if d < _inicio_mmwr(year):
        year -= 1
    return year, (d - _inicio_mmwr(year)).days // 7 + 1


def infer_year(semana: str, href: str, hoy: date) -> int:
    """Año del boletín sin depender sólo del reloj.

    1. Si el archivo trae «SSAA» con la misma semana (p. ej. «Boletin-0326.pdf»), manda ese año.
    2. Si no, el año epidemiológico de hoy; y si la semana listada queda más de dos semanas por
       delante de la actual, es del año anterior (en enero, la página aún lista el 52 o 53).
    """
    sem = int(semana)
    m = re.search(r"(\d{2})(\d{2})\.pdf$", href or "", re.IGNORECASE)
    if m and int(m.group(1)) == sem:
        return 2000 + int(m.group(2))
    year, actual = semana_mmwr(hoy)
    return year - 1 if sem > actual + 2 else year


def save_registry(registry: dict[str, Any]) -> None:
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REGISTRY_PATH, "w") as f:
        json.dump(registry, f, indent=2, ensure_ascii=False)
    log.info("Registry actualizado: %s", REGISTRY_PATH)


# ──────────────────────────────────────────────
# Scraper
# ──────────────────────────────────────────────
DOC_SELECTOR = "li.clearfix.documents"


def _is_challenge(driver: Any) -> bool:
    """True si la pagina actual es el muro anti-bot (reto JS), no el contenido real."""
    title = (driver.title or "").lower()
    if "challenge" in title or "validation" in title or "just a moment" in title:
        return True
    # El reto de gob.mx usa estos contenedores.
    return bool(driver.find_elements(By.CSS_SELECTOR, "#sec-container, #sec-cpt-if"))


def _load_with_challenge(driver: Any, attempts: int = 3, per_attempt: int = 75) -> list[Any]:
    """Navega al TARGET_URL y espera a que el reto anti-bot se resuelva y aparezcan los
    documentos. El reto se resuelve solo en JS y RECARGA la pagina; por eso sondeamos el
    DOM en vez de un unico WebDriverWait. Reintenta si expira."""
    for attempt in range(1, attempts + 1):
        log.info("Navegando a %s (intento %d/%d)", TARGET_URL, attempt, attempts)
        driver.get(TARGET_URL)
        deadline = time.time() + per_attempt
        challenge_logged = False
        while time.time() < deadline:
            items = driver.find_elements(By.CSS_SELECTOR, DOC_SELECTOR)
            if items:
                return list(items)
            if _is_challenge(driver):
                if not challenge_logged:
                    log.info("Muro anti-bot detectado; esperando a que el reto se resuelva...")
                    challenge_logged = True
            time.sleep(3)
        log.warning(
            "Intento %d expiro tras %ds (reto sin resolver o DOM cambiado)", attempt, per_attempt
        )

    # Diagnostico para depurar en CI.
    try:
        Path("/tmp/sinave_page.html").write_text(driver.page_source, encoding="utf-8")
        driver.save_screenshot("/tmp/sinave_page.png")
        log.error(
            "Guardado /tmp/sinave_page.html y .png para diagnostico. Titulo: %r", driver.title
        )
    except Exception as e:  # noqa: BLE001
        log.error("No se pudo guardar diagnostico: %s", e)
    return []


def scrape_bulletins() -> list[dict[str, Any]]:
    """
    Estructura real de la pagina:
      <li class="clearfix documents">
        <div>Semana Epidemiologica 03</div>
        <div>
          <a class="btn btn-default"
             href="/cms/uploads/attachment/file/.../Boletin-0326.pdf">
          </a>
        </div>
      </li>
    """
    # gob.mx agrego (jun 2026) un muro anti-bot con reto JavaScript de prueba-de-trabajo
    # ("Challenge Validation"): la pagina carga un reto, lo resuelve en JS y se RECARGA sola
    # con el contenido real. Selenium debe (1) parecer un navegador real (sin huellas de
    # automatizacion) y (2) ESPERAR a que el reto se resuelva antes de buscar los documentos.
    headless = os.getenv("SCRAPER_HEADLESS", "1") != "0"
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--lang=es-MX")
    # Anti-deteccion: oculta las huellas tipicas de Selenium que dispara el muro anti-bot.
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(f"user-agent={BROWSER_USER_AGENT}")

    driver = webdriver.Chrome(options=options)
    # Borra navigator.webdriver antes de que cargue cualquier script de la pagina.
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {"source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"},
    )
    bulletins = []

    try:
        items = _load_with_challenge(driver)
        log.info("Encontrados %d boletines en la pagina", len(items))

        for item in items:
            text = item.text.strip()
            match = re.search(r"(\d+)", text)
            semana = match.group(1).zfill(2) if match else None

            try:
                link = item.find_element(By.CSS_SELECTOR, "a.btn.btn-default")
                href = link.get_attribute("href") or ""
            except Exception:
                href = ""

            full_url = BASE_URL + href if href.startswith("/") else href
            if full_url and urlparse(full_url).hostname not in ALLOWED_HOSTS:
                log.warning("Enlace fuera de gob.mx, se ignora: %s", full_url)
                continue

            if semana and full_url:
                year = infer_year(semana, full_url, datetime.now(UTC).date())
                bulletins.append(
                    {
                        "semana": semana,
                        "year": year,
                        "key": registry_key(year, semana),
                        "url": full_url,
                        "filename": f"{year}_sem{semana}.pdf",
                    }
                )

    finally:
        driver.quit()

    return bulletins


class NotAPdfError(RuntimeError):
    """La respuesta se descargo pero no es un PDF utilizable."""


def download_pdf(url: str, dest: Path) -> dict[str, Any]:
    """Descarga un boletin de forma atomica y verificada.

    Falla cerrado: si la respuesta no empieza con la firma de PDF o es demasiado
    pequena para serlo, no deja archivo en destino. Escribe primero a un temporal
    contiguo y solo entonces renombra, para que una descarga interrumpida no deje
    un PDF truncado que el pipeline tomaria por bueno.
    """
    log.info("Descargando: %s", url)
    if urlparse(url).hostname not in ALLOWED_HOSTS:
        raise ValueError(f"{url}: sólo se descargan boletines de gob.mx")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")

    try:
        r = requests.get(url, stream=True, timeout=60, headers=DOWNLOAD_HEADERS)
        r.raise_for_status()
        digest = hashlib.sha256()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(8192):
                if chunk:
                    f.write(chunk)
                    digest.update(chunk)

        size = tmp.stat().st_size
        if size < MIN_PDF_BYTES:
            raise NotAPdfError(f"{url}: {size} bytes, demasiado pequeno para un boletin")
        with open(tmp, "rb") as f:
            magic = f.read(len(PDF_MAGIC))
        if magic != PDF_MAGIC:
            raise NotAPdfError(f"{url}: la respuesta no es un PDF (empieza con {magic!r})")

        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)

    size = dest.stat().st_size
    log.info("Guardado: %s (%d bytes)", dest, size)
    headers = getattr(r, "headers", None) or {}
    return {
        "sha256": digest.hexdigest(),
        "bytes": size,
        "last_modified": headers.get("Last-Modified"),
    }


# ──────────────────────────────────────────────
# Notificacion SNS
# ──────────────────────────────────────────────
def notify(new_bulletins: list[dict[str, Any]]) -> None:
    if not SNS_TOPIC_ARN:
        log.info("SNS_TOPIC_ARN no configurado, skip notificacion")
        return

    import boto3

    sns = boto3.client("sns", region_name=AWS_REGION)
    lines = [f"  - {b['year']} semana {b['semana']}: {b['filename']}" for b in new_bulletins]
    message = (
        f"Se detectaron {len(new_bulletins)} boletines nuevos "
        f"({datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}):\n\n"
        + "\n".join(lines)
        + "\n\nVersionados con DVC en EpiForecast-MX."
    )
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=f"SINAVE: {len(new_bulletins)} boletin(es) nuevo(s)",
        Message=message,
    )
    log.info("Notificacion SNS enviada")


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────
def main() -> int:
    log.info("=== Inicio scraping boletines SINAVE ===")
    log.info("Proyecto raiz: %s", PROJECT_ROOT)

    # 1. Cargar historial
    registry = load_registry()
    known = set(registry["bulletins"].keys())
    log.info("Boletines conocidos: %d", len(known))

    # 2. Scrape
    bulletins = scrape_bulletins()
    if not bulletins:
        log.warning("No se encontraron boletines en la pagina")
        return 1

    log.info("Boletines en pagina: %d", len(bulletins))

    # 3. Detectar nuevos (no en registry Y no existe el archivo)
    new_bulletins = []
    ahora = datetime.now(UTC).isoformat()
    for b in bulletins:
        already_in_registry = b["key"] in known
        already_on_disk = (LOCAL_PDF_DIR / b["filename"]).exists()
        if not already_in_registry and not already_on_disk:
            new_bulletins.append(b)
        elif not already_in_registry and already_on_disk:
            log.info("Ya existe en disco, registrando: %s", b["filename"])
            registry["bulletins"][b["key"]] = {
                "url": b["url"],
                "filename": b["filename"],
                "first_seen_at": ahora,
                "downloaded_at": ahora,
            }

    if not new_bulletins:
        log.info("No hay boletines nuevos para descargar.")
        save_registry(registry)
        return 0

    log.info("Boletines NUEVOS: %d", len(new_bulletins))

    # 4. Descargar localmente a data/raw_PDFs/
    new_filenames = []
    for b in new_bulletins:
        dest = LOCAL_PDF_DIR / b["filename"]
        meta = download_pdf(b["url"], dest)

        registry["bulletins"][b["key"]] = {
            "url": b["url"],
            "filename": b["filename"],
            "first_seen_at": ahora,
            "downloaded_at": datetime.now(UTC).isoformat(),
            **meta,
        }
        new_filenames.append(b["filename"])

    # 5. Guardar registry
    save_registry(registry)

    # 6. Escribir flag de archivos nuevos (para CI/CD)
    NEW_FILES_FLAG.write_text("\n".join(new_filenames))
    log.info("Flag de archivos nuevos: %s (%d archivos)", NEW_FILES_FLAG, len(new_filenames))

    # 7. Escribir GITHUB_OUTPUT si estamos en CI
    github_output = os.getenv("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a") as f:
            f.write(f"new_count={len(new_filenames)}\n")

    # 8. Notificar
    notify(new_bulletins)

    # 9. Resumen
    for b in new_bulletins:
        print(f"NUEVO: {b['key']} -> {b['filename']}")

    log.info("=== Fin: %d nuevos boletines procesados ===", len(new_bulletins))
    return 0


if __name__ == "__main__":
    sys.exit(main())
