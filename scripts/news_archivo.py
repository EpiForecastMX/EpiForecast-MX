"""Archivo estático de noticias (`novedades.html`) agrupado, desde `news.json`.

Auditoría editorial de Astra 6.3 (20-dic-2026): el archivo mostraba las 51 notas completas una tras
otra y las notas semanales casi idénticas tapaban todo lo demás. Ahora se ordena así:

1. «Lo más reciente»: la primera nota de `news.json`, completa y con el único titular grande.
2. «Boletines semanales anteriores»: las notas semanales previas, plegadas en un `<details>` que
   se abre solo (con o sin JavaScript) cuando un enlace apunta a una de ellas.
3. Las demás notas, agrupadas por mes; si el cuerpo es largo se ve el resumen y la nota completa
   se despliega.
4. Las notas sin fecha, al final.

Cada nota sale una sola vez, con el `id` de `anclas()`, así que los enlaces de la portada y los
compartidos siguen llegando. Es la única representación del archivo: el JavaScript de la página ya
no la vuelve a pintar, sólo filtra por categoría y abre el grupo de la nota enlazada.
"""

from __future__ import annotations

import html as html_mod
import re
from typing import Any

# Taxonomía editorial (seis categorías); la etiqueta visible se deriva del tipo.
TIPOS: dict[str, str] = {
    "semanal": "Datos semanales",
    "cobertura": "Padecimientos",
    "correccion": "Corrección",
    "investigacion": "Investigación",
    "plataforma": "Plataforma",
    "congreso": "Congresos y premios",
}
_MESES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]
# Un cuerpo de más palabras que esto se muestra con su resumen y se despliega al pedirlo.
PALABRAS_PLEGABLES = 70


def es_semanal(it: dict[str, Any]) -> bool:
    """`datos` es el tipo anterior a la taxonomía; se acepta para no romper notas viejas."""
    return (it.get("type") or "semanal") in ("semanal", "datos")


def _esc(x: Any) -> str:
    return html_mod.escape(str(x if x is not None else ""), quote=True)


def _palabras(cuerpo: list[str]) -> int:
    return len(re.sub(r"<[^>]+>", " ", " ".join(cuerpo)).split())


def _mes(iso: str) -> str:
    y, m = iso[:4], int(iso[5:7])
    return f"{_MESES[m - 1].capitalize()} de {y}"


def _articulo(it: dict[str, Any], ancla: str, modo: str) -> str:
    """modo: `reciente` (completa y grande), `nota` (resumen y despliegue) o `semana` (compacta)."""
    tipo = it.get("type") or "semanal"
    clase = {"reciente": " arch-item--featured", "semana": " arch-item--semana"}.get(modo, "")
    iso = str(it.get("iso") or "")
    fecha = (
        f'<time class="arch-date" datetime="{_esc(iso)}">{_esc(it.get("date"))}</time>'
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso)
        else f'<span class="arch-date">{_esc(it.get("date"))}</span>'
    )
    cuerpo = it.get("body") or []
    parrafos = "".join(f"<p>{p}</p>" for p in cuerpo)
    resumen = it.get("summary")
    if modo == "semana":
        texto = (
            f'<p class="arch-resumen">{_esc(resumen)}</p>'
            if resumen
            else (f'<div class="arch-body">{parrafos}</div>')
        )
    elif modo == "nota" and resumen and _palabras(cuerpo) > PALABRAS_PLEGABLES:
        texto = (
            f'<p class="arch-resumen">{_esc(resumen)}</p>'
            '<details class="arch-mas"><summary>Leer la nota completa</summary>'
            f'<div class="arch-body">{parrafos}</div></details>'
        )
    else:
        texto = f'<div class="arch-body">{parrafos}</div>'
    nota = (
        f'<p class="arch-nota">{_esc(it.get("nota_historica"))}</p>' if it.get("historico") else ""
    )
    link = it.get("link") or {}
    enlace = (
        f'<a class="arch-link" href="{_esc(link.get("href"))}">'
        f"{_esc(link.get('text') or 'Leer más')} &rarr;</a>"
        if link.get("href")
        else ""
    )
    return (
        f'<article class="arch-item{clase}" id="{ancla}" tabindex="-1" data-tipo="{_esc(tipo)}">'
        f'<div class="arch-meta">{fecha}<span class="arch-tag arch-tag--{_esc(tipo)}">'
        f"{_esc(it.get('tag'))}</span></div>"
        f'<h3 class="arch-title">{_esc(it.get("title"))}</h3>{texto}{nota}{enlace}</article>'
    )


def _filtros(items: list[dict[str, Any]]) -> str:
    """Botones de categoría; ocultos sin JavaScript (no harían nada)."""
    cuenta: dict[str, int] = {}
    for it in items:
        t = "semanal" if es_semanal(it) else str(it.get("type"))
        cuenta[t] = cuenta.get(t, 0) + 1
    botones = [
        '<button type="button" class="arch-filtro" data-tipo="todas" aria-pressed="true">'
        f'Todas <span class="arch-filtro-n">{len(items)}</span></button>'
    ]
    for tipo, rotulo in TIPOS.items():
        if cuenta.get(tipo):
            botones.append(
                f'<button type="button" class="arch-filtro" data-tipo="{tipo}" '
                f'aria-pressed="false">{rotulo} <span class="arch-filtro-n">{cuenta[tipo]}'
                "</span></button>"
            )
    return (
        '<div class="arch-filtros" role="group" aria-label="Filtrar las noticias por categoría" '
        f"hidden>{''.join(botones)}</div>"
    )


def _seccion(clave: str, titulo: str, articulos: list[str]) -> str:
    return (
        f'<section class="arch-grupo" aria-labelledby="arch-h-{clave}">'
        f'<h2 class="arch-grupo-titulo" id="arch-h-{clave}">{titulo}</h2>\n'
        + "\n".join(articulos)
        + "\n</section>"
    )


def render_archivo(items: list[dict[str, Any]], ids: list[str]) -> str:
    """HTML interior del bloque `noticias:archivo`; `ids` son las anclas de `anclas(items)`."""
    if len(ids) != len(items):
        raise ValueError("una ancla por nota")
    tipos_desconocidos = {
        str(it.get("type")) for it in items if not es_semanal(it) and it.get("type") not in TIPOS
    }
    if tipos_desconocidos:
        raise ValueError(f"categorías de noticia sin rótulo: {sorted(tipos_desconocidos)}")
    semanales = [i for i, it in enumerate(items) if es_semanal(it)]
    plegadas = [i for i in semanales[1:] if i != 0]
    bloques = [_filtros(items)]
    if items:
        bloques.append(
            _seccion("reciente", "Lo más reciente", [_articulo(items[0], ids[0], "reciente")])
        )
    if plegadas:
        filas = "\n".join(_articulo(items[i], ids[i], "semana") for i in plegadas)
        bloques.append(
            '<details class="arch-semanas" id="semanales-anteriores">'
            '<summary class="arch-semanas-resumen"><span class="arch-semanas-titulo">'
            "Boletines semanales anteriores</span>"
            f'<span class="arch-semanas-n">{len(plegadas)} notas</span></summary>\n'
            f"{filas}\n</details>"
        )
    meses: dict[str, list[str]] = {}
    sin_fecha: list[str] = []
    for i, it in enumerate(items):
        if i == 0 or i in plegadas:
            continue
        iso = str(it.get("iso") or "")
        art = _articulo(it, ids[i], "nota")
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso):
            meses.setdefault(iso[:7], []).append(art)
        else:
            sin_fecha.append(art)
    for clave in sorted(meses, reverse=True):
        bloques.append(_seccion(clave, _mes(clave + "-01"), meses[clave]))
    if sin_fecha:
        bloques.append(_seccion("sobre", "Sobre esta sección", sin_fecha))
    return "\n" + "\n".join(bloques) + "\n"
