"""vigilante_boletines.py: alerta ante el silencio del carril de boletines (mesa del 1-dic-2026).

El scraper sólo avisaba cuando encontraba un boletín nuevo; si no corría, fallaba o el sitio se
quedaba atrás, nadie se enteraba. Este vigilante evalúa tres condiciones y escribe las alertas en
texto plano (una por línea) para que el workflow abra o actualice un issue:

1. El scraper no termina con éxito desde hace más de ``--horas-scraper`` horas.
2. Las dos últimas corridas terminadas del scraper fallaron.
3. El registro del scraper tiene un boletín más nuevo que el servido en epiforecast.mx y lo
   descargó hace más de ``--horas-sitio`` horas (el paso semanal sigue siendo manual).

Entradas: el JSON de ``gh run list --json conclusion,status,createdAt,updatedAt``, el
``data/registry.json`` del repo y el ``assets/boletin/actual.json`` servido. Sin red propia: el
workflow descarga y este módulo sólo decide, para poder probarlo.

Uso:
    python scripts/vigilante_boletines.py --runs runs.json --registry data/registry.json \
        --actual actual.json [--ahora 2026-12-02T15:00:00Z] [--salida alertas.txt]
Código de salida: 0 sin alertas, 2 con alertas, 1 si las entradas son inválidas.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import re
import sys
from typing import Any


def _fecha(texto: str) -> datetime:
    return datetime.fromisoformat(texto.replace("Z", "+00:00")).astimezone(UTC)


def alertas_scraper(runs: list[dict[str, Any]], ahora: datetime, horas: float) -> list[str]:
    """Condiciones 1 y 2 sobre las corridas del scraper (cualquier orden)."""
    terminadas = sorted(
        (r for r in runs if r.get("status") == "completed"),
        key=lambda r: _fecha(r["createdAt"]),
        reverse=True,
    )
    alertas: list[str] = []
    exitos = [r for r in terminadas if r.get("conclusion") == "success"]
    if not exitos:
        alertas.append("El scraper de boletines no tiene ninguna corrida exitosa reciente.")
    else:
        ultima = max(_fecha(r.get("updatedAt") or r["createdAt"]) for r in exitos)
        edad = (ahora - ultima).total_seconds() / 3600
        if edad > horas:
            alertas.append(
                f"El scraper de boletines no termina con éxito desde hace {edad:.0f} h "
                f"(última: {ultima:%Y-%m-%d %H:%M} UTC; tope {horas:.0f} h)."
            )
    fallas = [r.get("conclusion") for r in terminadas[:2]]
    if len(fallas) == 2 and all(c not in ("success", "skipped", "cancelled") for c in fallas):
        alertas.append(
            f"Las dos últimas corridas del scraper fallaron ({', '.join(map(str, fallas))})."
        )
    return alertas


def ultimo_registrado(registry: dict[str, Any]) -> tuple[tuple[int, int], dict[str, Any]] | None:
    """Boletín más nuevo del registro (claves «AAAA-SS»)."""
    mejor: tuple[tuple[int, int], dict[str, Any]] | None = None
    for clave, info in registry.get("bulletins", {}).items():
        m = re.fullmatch(r"(\d{4})-(\d{2})", clave)
        if not m:
            raise ValueError(f"clave de registro inválida: {clave!r}")
        par = (int(m.group(1)), int(m.group(2)))
        if mejor is None or par > mejor[0]:
            mejor = (par, info)
    return mejor


def servido(actual: dict[str, Any]) -> tuple[int, int]:
    """(año, semana) del boletín que sirve el sitio, desde ``assets/boletin/actual.json``."""
    m = re.fullmatch(r"assets/boletin/(\d{4})-w(\d{2})", str(actual.get("carpeta", "")))
    if not m:
        raise ValueError(f"actual.json sin carpeta reconocible: {actual!r}")
    return int(m.group(1)), int(m.group(2))


def alerta_sitio(
    registry: dict[str, Any], actual: dict[str, Any], ahora: datetime, horas: float
) -> list[str]:
    """Condición 3: gob.mx (visto por el scraper) va por delante del sitio servido."""
    ultimo = ultimo_registrado(registry)
    if ultimo is None:
        return ["El registro del scraper está vacío."]
    (anio, sem), info = ultimo
    sitio = servido(actual)
    if (anio, sem) <= sitio:
        return []
    visto = info.get("first_seen_at") or info.get("downloaded_at")
    if not visto:
        return [f"El boletín {sem} de {anio} está en el registro sin fecha de captura."]
    edad = (ahora - _fecha(visto)).total_seconds() / 3600
    if edad <= horas:
        return []
    return [
        f"El sitio sirve el boletín {sitio[1]} de {sitio[0]} y el {sem} de {anio} se capturó "
        f"hace {edad:.0f} h (tope {horas:.0f} h): falta el paso semanal."
    ]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", type=Path, required=True)
    ap.add_argument("--registry", type=Path, required=True)
    ap.add_argument("--actual", type=Path, required=True)
    ap.add_argument("--ahora", default=None)
    ap.add_argument("--horas-scraper", type=float, default=48)
    ap.add_argument("--horas-sitio", type=float, default=48)
    ap.add_argument("--salida", type=Path, default=None)
    a = ap.parse_args(argv)
    try:
        ahora = _fecha(a.ahora) if a.ahora else datetime.now(UTC)
        runs = json.loads(a.runs.read_text(encoding="utf-8"))
        registry = json.loads(a.registry.read_text(encoding="utf-8"))
        actual = json.loads(a.actual.read_text(encoding="utf-8"))
        alertas = alertas_scraper(runs, ahora, a.horas_scraper) + alerta_sitio(
            registry, actual, ahora, a.horas_sitio
        )
    except (OSError, ValueError, KeyError) as e:
        print(f"entradas inválidas: {e}", file=sys.stderr)
        return 1
    texto = "\n".join(alertas)
    if a.salida:
        a.salida.write_text(texto + ("\n" if texto else ""), encoding="utf-8")
    print(texto or "Sin alertas.")
    return 2 if alertas else 0


if __name__ == "__main__":
    sys.exit(main())
