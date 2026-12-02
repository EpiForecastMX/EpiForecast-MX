"""ensayo_semanal.py: ensayo en seco del paso semanal cuando hay un boletín nuevo (mesa del 1-dic-2026).

Decisión del autor (2-dic-2026): el agente local sólo ensaya e informa. No escribe observaciones,
no hace ``dvc push``, no crea ramas, commits ni PR, y no publica. Corre en esta Mac porque la base
del paso semanal y el productor viven en ``planes/``, fuera de los repositorios.

Flujo:
1. Lee el registro del scraper en ``origin/main`` (``data/registry.json``) y el boletín servido en
   epiforecast.mx (``assets/boletin/actual.json``). Si el sitio ya sirve el último boletín, o ya
   hay un informe de ese boletín, termina sin hacer nada.
2. Descarga el PDF desde gob.mx (sólo ese dominio), verifica la firma y guarda sha256 y
   ``Last-Modified``.
3. Corre ``paso_semanal revisa`` y ``paso_semanal observa`` en seco (``--dry-run``) para los
   publicados del runner, y resume los veredictos previstos (PASS, FAIL, INCOMPLETE, CONTROL_ONLY).
4. Escribe ``INFORME.md`` y ``informe.json`` en ``<salida>/boletin_<AAAA>_sem<SS>/`` y avisa con
   una notificación de macOS.

Uso:
    .venv/bin/python -m scripts.ensayo_semanal --salida ../planes/ensayos_semanales [--forzar]
Código de salida: 0 sin trabajo o ensayo sin FAIL; 3 si el ensayo prevé algún FAIL; 1 error.
"""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import UTC, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any
from urllib.parse import urlparse

_ROOT = Path(__file__).resolve().parent.parent
SITIO_ACTUAL = "https://epiforecast.mx/assets/boletin/actual.json"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


def _get(url: str, timeout: int = 60) -> tuple[bytes, dict[str, str]]:
    import requests  # certifi: el urllib del venv no trae la cadena de certificados

    r = requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=timeout)
    r.raise_for_status()
    return r.content, dict(r.headers)


def registro_remoto(root: Path = _ROOT) -> dict[str, Any]:
    """``data/registry.json`` de ``origin/main`` tras un fetch (no toca el árbol de trabajo)."""
    subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=root, check=True)
    txt = subprocess.run(
        ["git", "show", "origin/main:data/registry.json"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return dict(json.loads(txt))


def ultimo(registry: dict[str, Any]) -> tuple[int, int, dict[str, Any]] | None:
    """Boletín más nuevo del registro; acepta claves «AAAA-SS» y las heredadas «SS» (año del archivo)."""
    mejor: tuple[int, int, dict[str, Any]] | None = None
    for clave, info in registry.get("bulletins", {}).items():
        m = re.fullmatch(r"(\d{4})-(\d{2})", clave)
        h = re.match(r"(\d{4})_sem(\d{2})\.pdf$", str(info.get("filename", "")))
        par = (
            (int(m.group(1)), int(m.group(2)))
            if m
            else (int(h.group(1)), int(h.group(2)))
            if h
            else None
        )
        if par and (mejor is None or par > mejor[:2]):
            mejor = (par[0], par[1], info)
    return mejor


def semana_servida(actual: dict[str, Any]) -> tuple[int, int]:
    m = re.fullmatch(r"assets/boletin/(\d{4})-w(\d{2})", str(actual.get("carpeta", "")))
    if not m:
        raise ValueError(f"actual.json sin carpeta reconocible: {actual!r}")
    return int(m.group(1)), int(m.group(2))


def resumen_veredictos(filas: list[dict[str, Any]]) -> dict[str, Any]:
    """Cuenta de veredictos y listas de los que cierran o fallan."""
    cuenta = Counter(str(f.get("verdict") or "ERROR") for f in filas)
    fail = sorted(f["disease"] for f in filas if f.get("verdict") == "FAIL")
    error = sorted(f["disease"] for f in filas if not f.get("verdict"))
    cierran = sorted(
        f["disease"]
        for f in filas
        if f.get("verdict") in ("PASS", "FAIL", "CONTROL_ONLY")
        and str(f.get("weeks", "")).split("/")[0] == str(f.get("weeks", "")).split("/")[-1]
    )
    return {
        "cuenta": dict(sorted(cuenta.items())),
        "fail": fail,
        "error": error,
        "a_4_de_4": cierran,
    }


def informe_md(datos: dict[str, Any]) -> str:
    r = datos["veredictos"]
    lineas = [
        f"# Ensayo en seco del boletín {datos['semana']} de {datos['anio']}",
        "",
        f"Generado: {datos['generado']} (UTC). Ensayo sin escritura: no registra observaciones, no hace "
        "dvc push, no crea ramas ni PR y no publica.",
        "",
        "## Fuente",
        "",
        f"- URL: {datos['url']}",
        f"- sha256: `{datos['sha256']}` ({datos['bytes']:,} bytes)",
        f"- Last-Modified (gob.mx): {datos.get('last_modified') or 'no informado'}",
        f"- Sitio servido: boletín {datos['servido'][1]} de {datos['servido'][0]}",
        "",
        "## Revisión previa (`paso_semanal revisa`)",
        "",
        datos["revisa"].strip() or "(sin salida)",
        "",
        "## Veredictos previstos (`paso_semanal observa --dry-run`)",
        "",
        "| Veredicto | Padecimientos |",
        "| --- | ---: |",
        *[f"| {k} | {v} |" for k, v in r["cuenta"].items()],
        "",
        f"FAIL previstos ({len(r['fail'])}): {', '.join(r['fail']) or 'ninguno'}.",
        "",
        f"Con error ({len(r['error'])}): {', '.join(r['error']) or 'ninguno'}.",
        "",
        f"Llegan a su última semana en este boletín ({len(r['a_4_de_4'])}): "
        f"{', '.join(r['a_4_de_4']) or 'ninguno'}.",
        "",
        "## Qué sigue",
        "",
        "El paso semanal real (observación con escritura, dvc push, consolidado, vistas, radar, PR, "
        "fusión y despliegue) sigue siendo manual y requiere tu decisión"
        + (", empezando por los FAIL previstos." if r["fail"] else "."),
        "",
    ]
    return "\n".join(lineas)


def _notifica(titulo: str, texto: str) -> None:
    if sys.platform != "darwin":
        return

    def esc(t: str) -> str:
        return t.replace("\\", "\\\\").replace('"', '\\"')

    subprocess.run(
        ["osascript", "-e", f'display notification "{esc(texto)}" with title "{esc(titulo)}"'],
        check=False,
        capture_output=True,
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--forzar", action="store_true", help="ensaya aunque el sitio ya lo sirva")
    a = ap.parse_args(argv)

    reg = registro_remoto()
    ult = ultimo(reg)
    if ult is None:
        print("Registro del scraper vacío.", file=sys.stderr)
        return 1
    anio, sem, info = ult
    actual, _ = _get(SITIO_ACTUAL)
    servido = semana_servida(json.loads(actual))
    destino = a.salida / f"boletin_{anio}_sem{sem:02d}"
    if not a.forzar and (anio, sem) <= servido:
        print(f"El sitio ya sirve el boletín {servido[1]} de {servido[0]}: nada que ensayar.")
        return 0
    if not a.forzar and (destino / "informe.json").exists():
        print(f"Ya hay un ensayo del boletín {sem} de {anio}: {destino}")
        return 0

    url = str(info.get("url", ""))
    if urlparse(url).hostname != "www.gob.mx":
        print(f"URL fuera de gob.mx: {url!r}", file=sys.stderr)
        return 1
    cuerpo, cab = _get(url, timeout=120)
    if not cuerpo.startswith(b"%PDF-") or len(cuerpo) < 1024:
        print(f"La respuesta de {url} no es un PDF.", file=sys.stderr)
        return 1
    (destino / "fuente").mkdir(parents=True, exist_ok=True)
    pdf = destino / "fuente" / f"{anio}_sem{sem:02d}.pdf"
    pdf.write_bytes(cuerpo)

    entorno = {**os.environ, "PYTHONPATH": f"{_ROOT / 'src'}:{_ROOT}"}
    revisa = subprocess.run(
        [sys.executable, "-m", "scripts.paso_semanal", "revisa"],
        cwd=_ROOT,
        env=entorno,
        capture_output=True,
        text=True,
    )
    obs_dir = destino / "observa_seco"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.paso_semanal",
            "observa",
            "--pdf",
            str(pdf),
            "--salida",
            str(obs_dir),
        ],
        cwd=_ROOT,
        env=entorno,
        capture_output=True,
        text=True,
    )
    resumen = obs_dir / "resumen.json"
    filas = json.loads(resumen.read_text(encoding="utf-8")) if resumen.exists() else []
    datos: dict[str, Any] = {
        "anio": anio,
        "semana": sem,
        "generado": datetime.now(UTC).strftime("%Y-%m-%d %H:%M"),
        "url": url,
        "sha256": hashlib.sha256(cuerpo).hexdigest(),
        "bytes": len(cuerpo),
        "last_modified": cab.get("Last-Modified"),
        "servido": list(servido),
        "revisa": (revisa.stdout + revisa.stderr)[-4000:],
        "revisa_rc": revisa.returncode,
        "veredictos": resumen_veredictos(filas),
        "n_publicados": len(filas),
    }
    (destino / "informe.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (destino / "INFORME.md").write_text(informe_md(datos), encoding="utf-8")
    v = datos["veredictos"]
    _notifica(
        f"EpiForecast: ensayo del boletín {sem}",
        f"{len(filas)} publicados; FAIL previstos: {len(v['fail'])}; errores: {len(v['error'])}.",
    )
    print(destino / "INFORME.md")
    return 3 if v["fail"] else (1 if v["error"] or not filas else 0)


if __name__ == "__main__":
    sys.exit(main())
