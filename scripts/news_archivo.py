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

from datetime import date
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
# Un resumen es una línea de vista previa (portada y archivo), no un segundo cuerpo.
MAX_RESUMEN = 150
# Marcado editorial permitido dentro de los párrafos: sólo semántica, nunca estilos ni scripts.
_ETIQUETAS = {"strong", "em", "a", "code", "br", "abbr", "i", "b"}
_RE_ETIQUETA = re.compile(r"<\s*/?\s*([a-zA-Z0-9]+)([^>]*)>")
# Las notas de padecimientos fijan el estado de su día; el vigente vive en cada ficha.
AVISO_VIGENTE = (
    "Esta nota describe el estado al publicarse. El resultado vigente de cada pronóstico (y si se "
    "retiró después) está en su ficha y en la galería."
)


def es_semanal(it: dict[str, Any]) -> bool:
    """`datos` es el tipo anterior a la taxonomía; se acepta para no romper notas viejas."""
    return (it.get("type") or "semanal") in ("semanal", "datos")


def tipo_editorial(it: dict[str, Any]) -> str:
    """Categoría normalizada: `datos` (heredado) es `semanal`; una desconocida detiene todo."""
    if es_semanal(it):
        return "semanal"
    tipo = str(it.get("type"))
    if tipo not in TIPOS:
        raise ValueError(f"categorías de noticia sin rótulo: [{tipo!r}]")
    return tipo


def fecha_iso(it: dict[str, Any]) -> date | None:
    """La fecha de la nota; `None` para la información permanente sin fecha. Una fecha con forma
    válida pero imposible (mes 13, 31 de febrero) detiene la generación."""
    iso = str(it.get("iso") or "")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso):
        return None
    try:
        return date.fromisoformat(iso)
    except ValueError as e:
        raise ValueError(f"fecha imposible en la nota {it.get('title')!r}: {iso}") from e


def fecha_es(d: date) -> str:
    return f"{d.day} de {_MESES[d.month - 1]} de {d.year}"


def valida_items(items: list[dict[str, Any]]) -> None:
    """Reglas editoriales comprobables antes de escribir HTML (auditoría de Astra, 20-dic-2026)."""
    for it in items:
        titulo = it.get("title")
        tipo_editorial(it)
        d = fecha_iso(it)
        if d is not None and it.get("date") and it["date"] != fecha_es(d):
            raise ValueError(f"{titulo!r}: la fecha visible {it['date']!r} no es la de su iso")
        resumen = str(it.get("summary") or "")
        if len(resumen) > MAX_RESUMEN:
            raise ValueError(
                f"{titulo!r}: resumen de {len(resumen)} caracteres (máx. {MAX_RESUMEN})"
            )
        cuerpo = it.get("body") or []
        if not resumen and _palabras(cuerpo) > PALABRAS_PLEGABLES:
            raise ValueError(
                f"{titulo!r}: cuerpo de más de {PALABRAS_PLEGABLES} palabras sin resumen"
            )
        for parrafo in cuerpo:
            for m in _RE_ETIQUETA.finditer(parrafo):
                etiqueta, atributos = m.group(1).lower(), m.group(2)
                if etiqueta not in _ETIQUETAS or re.search(r"\b(style|on\w+)\s*=", atributos):
                    raise ValueError(f"{titulo!r}: marcado no permitido {m.group(0)!r}")


def _esc(x: Any) -> str:
    return html_mod.escape(str(x if x is not None else ""), quote=True)


def _palabras(cuerpo: list[str]) -> int:
    return len(re.sub(r"<[^>]+>", " ", " ".join(cuerpo)).split())


def _mes(iso: str) -> str:
    y, m = iso[:4], int(iso[5:7])
    return f"{_MESES[m - 1].capitalize()} de {y}"


def _articulo(it: dict[str, Any], ancla: str, modo: str) -> str:
    """modo: `reciente` (completa y grande), `nota` (resumen y despliegue) o `semana` (compacta)."""
    tipo = tipo_editorial(it)
    clase = {"reciente": " arch-item--featured", "semana": " arch-item--semana"}.get(modo, "")
    d = fecha_iso(it)
    fecha = (
        f'<time class="arch-date" datetime="{d.isoformat()}">{fecha_es(d)}</time>'
        if d is not None
        else ""
    )
    titulo = _esc(it.get("title"))
    oculto = f'<span class="sr-only"> «{titulo}»</span>'
    cuerpo = it.get("body") or []
    parrafos = "".join(f"<p>{p}</p>" for p in cuerpo)
    resumen = it.get("summary")
    if modo == "semana":
        texto = (
            f'<p class="arch-resumen">{_esc(resumen)}</p>'
            f'<details class="arch-mas"><summary>Ver el detalle{oculto}</summary>'
            f'<div class="arch-body">{parrafos}</div></details>'
            if resumen and cuerpo
            else f'<div class="arch-body">{parrafos}</div>'
        )
    elif modo == "nota" and resumen and _palabras(cuerpo) > PALABRAS_PLEGABLES:
        texto = (
            f'<p class="arch-resumen">{_esc(resumen)}</p>'
            f'<details class="arch-mas"><summary>Leer la nota completa{oculto}</summary>'
            f'<div class="arch-body">{parrafos}</div></details>'
        )
    else:
        texto = f'<div class="arch-body">{parrafos}</div>'
    nota = (
        f'<p class="arch-nota">{_esc(it.get("nota_historica"))}</p>' if it.get("historico") else ""
    )
    vigente = (
        f'<p class="arch-vigente">{AVISO_VIGENTE}</p>'
        if tipo in ("cobertura", "correccion")
        else ""
    )
    link = it.get("link") or {}
    enlace = (
        f'<a class="arch-link" href="{_esc(link.get("href"))}">'
        f"{_esc(link.get('text') or 'Leer más')} &rarr;</a>"
        if link.get("href")
        else ""
    )
    meta = f'<div class="arch-meta">{fecha}<span class="arch-tag arch-tag--{tipo}">{TIPOS[tipo]}</span></div>'
    # Anclas antiguas de una nota cuyo título cambió: también llegan sin JavaScript.
    alias = "".join(
        f'<span class="arch-alias" id="{_esc(a)}"></span>' for a in it.get("alias") or []
    )
    return (
        f'{alias}<article class="arch-item{clase}" id="{ancla}" tabindex="-1" data-tipo="{tipo}">'
        f'{meta}<h3 class="arch-title">{titulo}</h3>{texto}{nota}{vigente}{enlace}</article>'
    )


def _filtros(items: list[dict[str, Any]]) -> str:
    """Botones de categoría; ocultos sin JavaScript (no harían nada)."""
    cuenta: dict[str, int] = {}
    for it in items:
        t = tipo_editorial(it)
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
    valida_items(items)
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
            '<summary class="arch-semanas-resumen"><h2 class="arch-semanas-titulo" '
            'id="arch-h-semanas">Boletines semanales anteriores</h2>'
            f'<span class="arch-semanas-n">{len(plegadas)} notas</span></summary>\n'
            f"{filas}\n</details>"
        )
    meses: dict[str, list[str]] = {}
    sin_fecha: list[str] = []
    for i, it in enumerate(items):
        if i == 0 or i in plegadas:
            continue
        d = fecha_iso(it)
        art = _articulo(it, ids[i], "nota")
        if d is not None:
            meses.setdefault(d.isoformat()[:7], []).append(art)
        else:
            sin_fecha.append(art)
    for clave in sorted(meses, reverse=True):
        bloques.append(_seccion(clave, _mes(clave + "-01"), meses[clave]))
    if sin_fecha:
        bloques.append(_seccion("sobre", "Sobre esta sección", sin_fecha))
    return "\n" + "\n".join(bloques) + "\n"
