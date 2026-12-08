"""Evidencia posterior a la publicación para el artículo de COMIA 2027 (corte: boletín 46).

Sólo lee lo ya registrado: los veredictos de cuatro semanas (config/publication/*/) y la validación
de las sombras congeladas (runs/sombra_v*/). No pronostica, no re-emite y no toca releases.

Escribe en docs/paper_comia2027/prospectivo/: veredictos.csv, sombras.csv, sombras_pruebas.csv y
resumen.json. El desenlace de cada padecimiento sale del corte del 22-nov-2026
(evidencia/padecimientos.csv), que no se regenera: describe los 152 publicados de entonces.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from epiforecast.banco import estadistica as est

_ROOT = Path(__file__).resolve().parents[1]
DOC = _ROOT / "docs" / "paper_comia2027"
OUT = DOC / "prospectivo"
BOLETIN = "2026-W46"
SOMBRAS = {
    "sombra_v2": "sombra_v2_20261122_4ba61a03dc",
    "sombra_v3": "sombra_v3_20261122_c0f26063ce",
    "sombra_v4": "sombra_v4_20261122_7c5f823426",
}


def _json(ruta: Path) -> dict[str, object]:
    data: dict[str, object] = json.loads(ruta.read_text(encoding="utf-8"))
    return data


def veredictos() -> pd.DataFrame:
    desenlace = pd.read_csv(DOC / "evidencia" / "padecimientos.csv").set_index("disease_id")
    filas = []
    for ruta in sorted((_ROOT / "config" / "publication").glob("*/prospective_status.json")):
        d = ruta.parent.name
        s = _json(ruta)
        prov = _json(ruta.parent / "bulletin_provenance.json")["bulletins"]
        assert isinstance(prov, list)
        semanas = s["completed_weeks"]
        assert isinstance(semanas, list)
        filas.append(
            {
                "disease_id": d,
                "desenlace": desenlace.loc[d, "desenlace"],
                "veredicto": s["verdict"],
                "semanas": s["weeks_available"],
                "primera": "-W".join(map(str, semanas[0])) if semanas else "",
                "ultima": "-W".join(map(str, semanas[-1])) if semanas else "",
                "boletines_previos_a_la_emision": sum(
                    not b["after_emission"]["first_available"] for b in prov
                ),
            }
        )
    return pd.DataFrame(filas)


def sombras() -> pd.DataFrame:
    partes = []
    for politica, eid in SOMBRAS.items():
        df = pd.read_csv(_ROOT / "runs" / politica / eid / "validacion.csv")
        partes.append(df.assign(politica=politica))
    return pd.concat(partes, ignore_index=True)


def pruebas(s: pd.DataFrame) -> pd.DataFrame:
    """Cada sombra frente al control en las mismas semanas; Holm entre las sombras, por métrica."""
    salida = []
    for metrica in ("nacional", "bases", "all"):
        tabla = s.pivot(index="disease_id", columns="politica", values=f"smape_{metrica}_sombra")
        ref = s[s["politica"] == "sombra_v2"].set_index("disease_id")
        tabla["control"] = ref[f"smape_{metrica}_control"]
        tabla["publicado"] = ref[f"smape_{metrica}_publicado"]
        r = est.contra_referencia(tabla, "control")
        r["mediana_smape"] = r["engine"].map(tabla.median())
        r["mediana_control"] = tabla["control"].median()
        salida.append(r.assign(metrica=metrica))
    return pd.concat(salida, ignore_index=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    v, s = veredictos(), sombras()
    p = pruebas(s)
    v.to_csv(OUT / "veredictos.csv", index=False)
    s.to_csv(OUT / "sombras.csv", index=False)
    p.to_csv(OUT / "sombras_pruebas.csv", index=False)
    cruce = pd.crosstab(v["desenlace"], v["veredicto"])
    res = {
        "corte_boletin": BOLETIN,
        "veredictos": v["veredicto"].value_counts().to_dict(),
        "por_desenlace": {str(k): f.to_dict() for k, f in cruce.iterrows()},
        "semanas_de_las_sombras": sorted(int(x) for x in s["semanas"].unique()),
        "padecimientos_en_sombra": int(s["disease_id"].nunique()),
    }
    (OUT / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
