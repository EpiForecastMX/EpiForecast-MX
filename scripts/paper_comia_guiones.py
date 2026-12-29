"""Sensibilidad de las sombras a los cuadros que un boletín imprime sólo con guiones (COMIA 2027).

El boletín 50 de 2026 trae guion en las 32 entidades para quince padecimientos que venían reportando
casos. La serie conserva lo impreso (0). Aquí se repite la comparación de las sombras congeladas sin
la semana en guion de esos padecimientos. Sólo lee runs/ y docs/paper_comia2027/prospectivo/.

Uso: python -m scripts.paper_comia_guiones (después de scripts.paper_comia_prospectivo)
"""

from __future__ import annotations

import pandas as pd
from scripts.paper_comia_prospectivo import _ROOT, OUT, SOMBRAS, _json, pruebas

from epiforecast.data.epi_geo_exposure import load_geo_catalog
from epiforecast.publication.prospective import read_base_history
from epiforecast.runner import sombra_v2 as sv
from epiforecast.runner import sombra_v2_flujo as flujo

SEMANAS_PREVIAS = 8
MINIMO_CON_CASOS = 6


def en_guion(totales: list[float]) -> bool:
    """La última semana suma 0 y al menos seis de las ocho previas tuvieron casos."""
    previas = totales[-1 - SEMANAS_PREVIAS : -1]
    return totales[-1] == 0 and sum(t > 0 for t in previas) >= MINIMO_CON_CASOS


def main() -> int:
    catalogo = load_geo_catalog()
    s = pd.read_csv(OUT / "sombras.csv").set_index(["disease_id", "politica"])
    marcados: set[str] = set()
    for politica, eid in SOMBRAS.items():
        reglas = sv.cargar_reglas(_ROOT / "config" / "sombra" / f"{politica}.yaml")
        carpeta = _ROOT / "runs" / politica / eid
        padecimientos = _json(carpeta / "emision.json")["padecimientos"]
        assert isinstance(padecimientos, list)
        for e in padecimientos:
            d = e["disease_id"]
            historia = read_base_history(flujo.observacion(d, _ROOT)[1])
            periodos = sorted(set.intersection(*(set(h) for h in historia.values())))
            if not en_guion([sum(h[p] for h in historia.values()) for p in periodos[-9:]]):
                continue
            marcados.add(d)
            em = pd.read_csv(carpeta / f"{d}.csv", dtype={"geography_id": str})
            emitidas = set(zip(em["epi_year"], em["epi_week"], strict=True))
            usar = [p for p in periodos[:-1] if p > tuple(e["origen"]) and p in emitidas]
            base = pd.DataFrame(
                [
                    {
                        "geography_id": g,
                        "sex": sexo,
                        "epi_year": p[0],
                        "epi_week": p[1],
                        "y_true_cases": historia[(g, sexo)][p],
                    }
                    for (g, sexo) in historia
                    for p in usar
                ]
            )
            release = _ROOT / "artifacts" / "releases" / d / e["release_id"]
            pub = pd.read_csv(release / "forecast" / "forecast.csv", dtype={"geography_id": str})
            nuevo = sv.evaluar(
                em,
                sv.productos(base, catalogo, ["y_true_cases"]),
                pub[[*sv.LLAVE, *sv.PERIODO, "y_pred_cases"]],
                reglas.niveles,
            )
            for columna, valor in nuevo.items():
                s.loc[(d, politica), columna] = valor
    salida = s.reset_index()
    salida.assign(sin_semana_en_guion=salida["disease_id"].isin(marcados)).to_csv(
        OUT / "sombras_sin_guiones.csv", index=False
    )
    pruebas(salida).to_csv(OUT / "sombras_sin_guiones_pruebas.csv", index=False)
    print(len(marcados), "padecimientos en guion:", ", ".join(sorted(marcados)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
