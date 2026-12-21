"""Refresca la entrada semanal de Novedades (news.json) del sitio con la semana integrada.

Genera/actualiza el item "Datos" de la semana vigente en ``news.json`` (fuente de verdad que
renderizan tanto la landing como ``novedades.html``) y bumpea los datelines "Edición de la
semana N, AAAA" + el fallback estatico del lead en ``index.html``.

Ronda W39 (plan de cierre del 14-oct-2026): la nota ya NO lee ``data/processed/tableau.csv`` —
congelado en W8 y excluido de esta entrega—. Sus entradas son explícitas y se declaran con su hash:

* el consolidado del boletín (``--boletin``): la semana vigente es la última en la que los cuatro
  padecimientos publicados tienen sus 32 entidades; si no comparten la misma semana, falla;
* el seguimiento posterior al corte (``--seguimiento``): debe terminar en esa misma semana y da
  el corte de los modelos y las semanas evaluadas;
* el catálogo canónico (``--catalogo``): el número de gráficos de la galería, que debe coincidir
  con las series productivas;
* el agregado estatal canónico (``--agregado``): debe hablar del mismo corte.

La nota NO publica cifras de desempeño (decisión del autor, 14-oct-2026): ni la desviación del
acumulado ni SMAPE/MASE; los dos puntos del seguimiento no se presentan como precisión del producto.
Idempotente: repetir la misma semana con las mismas entradas no añade ni reescribe la nota.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import html as html_mod
import json
from pathlib import Path
import re
from typing import Any
import unicodedata

import pandas as pd

from epiforecast import registry
from epiforecast.publication.status import load_declared_status
from epiforecast.runner.release_store import default_releases_root, release_path
from epiforecast.utils.semana_epi import fin_semana_boletin, inicio_semana_boletin

REPO_ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = REPO_ROOT.parent / "EpiForecast-IMSS-Dashboard"
PROD_DETAILS = REPO_ROOT / "reports" / "ProdDetails"

# Los publicados salen del registry (C7.7: incluye Obesidad, publicada desde su release). La
# nota y su semana cubren a TODOS: la paridad de corte no distingue carril legacy de release.


def publicados() -> list[str]:
    """Nombres de los padecimientos publicados tal como aparecen en el consolidado."""
    return registry.published_members()


def releases_publicados(releases_root: Path | None = None) -> list[dict[str, Any]]:
    """Publicados desde un release sellado: su origen y sus series, leídos del release declarado.

    Falla cerrada si falta el manifiesto: la nota no describe un release que no puede leer.
    """
    raiz = releases_root or default_releases_root()
    out = []
    for d in registry.release_published():
        release_id = load_declared_status(d.id).release_id
        man = json.loads(
            (release_path(raiz, d.id, release_id) / "release_manifest.json").read_text("utf-8")
        )
        out.append(
            {
                "nombre": d.display_name,
                "origen": [int(x) for x in man["calendar"]["origin"]],
                "series": int(man["counts"]["products"]),
            }
        )
    return out


N_ENTIDADES = 32
MESES = [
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


def _fecha_es(d: Any) -> str:
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def semana_vigente(boletin: Path) -> tuple[int, int]:
    """La última semana del boletín con las 32 entidades, común a todos los publicados."""
    df = pd.read_csv(boletin, usecols=["Anio", "Semana", "Entidad", "Padecimiento"])
    df["Entidad"] = df["Entidad"].replace({"Distrito Federal": "Ciudad de México"})
    n = df.groupby(["Padecimiento", "Anio", "Semana"])["Entidad"].nunique().reset_index()
    completas = n[n["Entidad"] >= N_ENTIDADES]
    ultimas = {}
    for pad in publicados():
        g = completas[completas["Padecimiento"] == pad]
        if g.empty:
            raise ValueError(f"{pad} sin ninguna semana completa en el boletín")
        ultimas[pad] = max(zip(g["Anio"].astype(int), g["Semana"].astype(int), strict=True))
    if len(set(ultimas.values())) != 1:
        raise ValueError(f"corte desigual entre los padecimientos publicados: {ultimas}")
    return next(iter(ultimas.values()))


def compute_data(
    boletin: Path, seguimiento: Path, catalogo: Path, agregado: Path
) -> dict[str, Any]:
    """Semana integrada, corte y vistas disponibles, comprobados entre sí; con la procedencia."""
    year, wk = semana_vigente(boletin)
    seg = json.loads(seguimiento.read_text(encoding="utf-8"))
    ult = seg.get("ultima_semana_observada") or {}
    if (ult.get("anio"), ult.get("semana")) != (year, wk):
        raise ValueError(
            f"el seguimiento termina en {ult.get('etiqueta')} y el boletín en {year}-W{wk:02d}"
        )
    corte = seg["corte"]["etiqueta"]
    evaluadas = [s["etiqueta"] for s in seg.get("semanas", [])]
    if not evaluadas or len(evaluadas) != seg.get("semanas_evaluadas"):
        raise ValueError("el seguimiento no declara sus semanas evaluadas")
    cat = json.loads(catalogo.read_text(encoding="utf-8"))
    graficos = cat.get("gallery_item_count")
    if graficos is None or graficos != cat.get("production_series_count"):
        raise ValueError(
            f"catálogo: {graficos} gráficos frente a {cat.get('production_series_count')} series"
        )
    ag = json.loads(agregado.read_text(encoding="utf-8"))
    if ag.get("corte") != corte:
        raise ValueError(f"el agregado estatal habla del corte {ag.get('corte')}, no de {corte}")
    return {
        "year": year,
        "week": wk,
        "inicio": inicio_semana_boletin(year, wk),
        "fin": fin_semana_boletin(year, wk),
        "corte": corte,
        "semanas_evaluadas": evaluadas,
        "graficos": int(graficos),
        "releases": releases_publicados(),
        "estados": estados_publicados(),
        "procedencia": {str(p): _sha(p) for p in (boletin, seguimiento, catalogo, agregado)},
    }


# Nota semanal corta (auditoría editorial de Astra 6.3, 20-dic-2026): dice qué boletín entró, su
# periodo, a cuántos padecimientos alcanza y el estado de validación contado desde los datos. No
# enumera padecimientos ni semanas (la nota de W48 llegó a 3,612 palabras con una frase por
# release) y no lleva estilos en línea: el detalle vive en la galería y en cada ficha.
ROTULOS_VEREDICTO = (
    ("PASS", "superaron la validación prospectiva"),
    ("FAIL", "no la superaron"),
    ("INCOMPLETE", "siguen en validación"),
    ("CONTROL_ONLY", "se publican como controles estacionales no validados"),
)


def estados_publicados() -> dict[str, int]:
    """Veredicto prospectivo declarado de cada publicado desde un release, contado una vez."""
    conteo: dict[str, int] = {}
    for d in registry.release_published():
        v = load_declared_status(d.id).status.verdict
        conteo[v] = conteo.get(v, 0) + 1
    desconocidos = set(conteo) - {k for k, _ in ROTULOS_VEREDICTO}
    if desconocidos:
        raise ValueError(f"veredictos sin rótulo en la nota: {sorted(desconocidos)}")
    return conteo


_NUMERO = {
    2: "dos",
    3: "tres",
    4: "cuatro",
    5: "cinco",
    6: "seis",
    7: "siete",
    8: "ocho",
    9: "nueve",
}


def _periodo(ini: Any, fin: Any) -> str:
    """«29 de noviembre al 5 de diciembre», o «22 al 28 de noviembre» dentro del mismo mes."""
    if ini.month == fin.month:
        return f"{ini.day} al {fin.day} de {MESES[fin.month - 1]}"
    return f"{ini.day} de {MESES[ini.month - 1]} al {fin.day} de {MESES[fin.month - 1]}"


def _cuenta(n: int) -> str:
    """Con letra hasta nueve, con cifra a partir de diez."""
    return _NUMERO.get(n, str(n))


def _estados_txt(estados: dict[str, int], originales: int) -> str:
    partes = [f"{estados[k]} {txt}" for k, txt in ROTULOS_VEREDICTO if estados.get(k)]
    if not partes:
        return ""
    total = sum(estados.values())
    lista = partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]
    return (
        f"De los {_cuenta(total)} que se suman a los {_cuenta(originales)} "
        f"padecimientos originales, {lista}."
    )


def build_item(data: dict[str, Any], fecha: datetime | None = None) -> dict[str, Any]:
    year, wk = data["year"], data["week"]
    hoy = fecha or datetime.now()
    periodo = _periodo(data["inicio"], data["fin"])
    total = len(publicados())
    resumen = (
        f"Boletín SINAVE de la semana {wk} ({periodo}): {_cuenta(total)} padecimientos "
        f"en las {N_ENTIDADES} entidades."
    )
    body0 = (
        f"Se integró el Boletín SINAVE hasta la <strong>semana {wk} de {year}</strong> "
        f"({periodo}) en los {_cuenta(total)} padecimientos publicados, con las {N_ENTIDADES} "
        f"entidades. Los pronósticos publicados se conservan, sin reentrenar."
    )
    body = [body0]
    estados = data.get("estados")
    if estados:
        txt = _estados_txt(estados, len(registry.legacy_published()))
        if txt:
            body.append(txt)
    return {
        "date": _fecha_es(hoy),
        "iso": hoy.strftime("%Y-%m-%d"),
        "type": "datos",
        "tag": "Datos",
        "featured": False,
        "title": f"Ya contamos con la semana epidemiológica {wk} de {year}",
        "summary": resumen,
        "body": body,
        "link": {
            "href": "Reports/index.html",
            "text": "Ver los pronósticos y su validación en la galería",
            "svg": (
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2.5"><path d="M5 12h14"/><path d="M12 5l7 7-7 7"/></svg>'
            ),
        },
    }


def upsert_news(item: dict[str, Any], news_path: Path) -> dict[str, Any]:
    """Pone la nota semanal primero, sin duplicarla. Devuelve la nota que quedó publicada.

    Si ya existe la de la misma semana (mismo título) con el mismo contenido, no se toca: la
    fecha original se conserva y el archivo no se reescribe (re-aplicar W39 no añade nada).
    """
    d = json.loads(news_path.read_text(encoding="utf-8"))
    previas: list[dict[str, Any]] = d.get("items", [])
    igual: dict[str, Any] | None = next(
        (it for it in previas if it.get("title") == item["title"]), None
    )
    clave = ("type", "tag", "featured", "title", "summary", "body", "link")
    if igual is not None and all(igual.get(k) == item.get(k) for k in clave):
        if previas and previas[0] is igual:
            return igual
        item = igual
    items = [it for it in previas if it.get("title") != item["title"]]
    d["items"] = [item] + items
    d["_generated"] = item["iso"]
    news_path.write_text(json.dumps(d, ensure_ascii=False, indent=4) + "\n", encoding="utf-8")
    return item


SUB_NEUTRAL = (
    "Se integró el Boletín SINAVE en los padecimientos publicados; el detalle por padecimiento "
    "aparece en esta sección."
)
_RE_BANNER = re.compile(
    r'(<div class="news-banner-row" id="newsBannerRow">)(.*?)(\n {8}</div>)', re.DOTALL
)


def _plain(fragmento: str) -> str:
    """Texto sin etiquetas y con blancos colapsados (espejo de `plain()` del JS)."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragmento or "")).strip()


def _summary(it: dict[str, Any]) -> str:
    """Espejo de `summary()` del JS: `summary` explícito o el primer párrafo, a 150 chars."""
    if it.get("summary"):
        return str(it["summary"])
    t = _plain(html_mod.unescape((it.get("body") or [""])[0]))
    if len(t) > 150:
        t = re.sub(r"\s+\S*$", "", t[:147]) + "…"
    return t


def _esc(x: Any) -> str:
    return html_mod.escape(str(x if x is not None else ""), quote=False)


_RE_COMBINANTES = re.compile("[\u0300-\u036f]")


def _slug(texto: Any) -> str:
    """Espejo de `slug()` de `assets/site/nota-ancla.js` (frontend): mismo resultado byte a byte."""
    t = _RE_COMBINANTES.sub(
        "", unicodedata.normalize("NFD", str(texto if texto is not None else ""))
    )
    t = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    return t[:48].rstrip("-")


def nota_ancla(it: dict[str, Any]) -> str:
    """Ancla estable de una nota en `novedades.html` (`nota-<iso>-<título>`).

    El frontend pone el mismo `id` a cada nota y la portada enlaza a él; los vectores de prueba
    son los mismos en ambos repositorios. Si dos notas comparten iso y título, ver `anclas()`.
    """
    iso = str(it.get("iso") or "")
    iso = iso if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso) else "sin-fecha"
    return f"nota-{iso}-{_slug(it.get('title')) or 'sin-titulo'}"


def anclas(items: list[dict[str, Any]]) -> list[str]:
    """Anclas de toda la lista en orden; la repetición n-ésima lleva el sufijo `-n`."""
    vistos: dict[str, int] = {}
    out = []
    for it in items:
        a = nota_ancla(it)
        vistos[a] = vistos.get(a, 0) + 1
        out.append(a if vistos[a] == 1 else f"{a}-{vistos[a]}")
    return out


def indices_portada(items: list[dict[str, Any]]) -> list[int]:
    """Las tres notas de la portada: la primera de `news.json` y las siguientes en orden, con a lo
    sumo UNA nota de datos semanales (la portada mostraba las semanas 48, 47 y 46 seguidas).

    Espejo de `portada()` de `assets/site/nota-ancla.js`: mismo resultado en ambos repositorios.
    """
    elegidos: list[int] = []
    hay_datos = False
    for i, it in enumerate(items):
        es_datos = (it.get("type") or "datos") == "datos"
        if es_datos and hay_datos:
            continue
        elegidos.append(i)
        hay_datos = hay_datos or es_datos
        if len(elegidos) == 3:
            break
    return elegidos


def render_news_banner(items: list[dict[str, Any]]) -> str:
    """HTML interior de `#newsBannerRow`: las tres notas de `indices_portada` (lead y dos minis).

    Cada enlace apunta al ancla de su nota en `novedades.html` (`nota_ancla`). El bloque y su
    marcador no cambian, así que sirve igual a la portada anterior y a la del rediseño.

    Es el fallback que se ve cuando falla el fetch de `news.json`, así que replica lo que
    pinta el JS de `home.js` para que estático y dinámico digan lo mismo. El subtítulo es el
    `summary` de la nota; una nota semanal antigua sin él lleva el subtítulo neutral.
    """
    if not items:
        raise ValueError("news.json sin items: no hay con qué escribir el fallback estático")
    todas = anclas(items)
    elegidos = indices_portada(items)
    top = [items[i] for i in elegidos]
    ids = [todas[i] for i in elegidos]
    lead = top[0]
    tipo = lead.get("type") or "datos"
    sub = SUB_NEUTRAL if tipo == "datos" and not lead.get("summary") else _summary(lead)
    partes = [
        f'          <a href="novedades.html#{ids[0]}" class="news-lead">',
        '            <div class="news-lead-meta">',
        f'              <span class="news-date">{_esc(lead.get("date"))}</span>',
        f'              <span class="news-tag news-tag--{_esc(tipo)}">{_esc(lead.get("tag"))}</span>',
        "            </div>",
        f'            <div class="news-lead-title">{_esc(lead.get("title"))}</div>',
        f'            <div class="news-lead-sub">{_esc(sub)}</div>',
        "          </a>",
        '          <div class="news-mini-list">',
    ]
    for i, it in enumerate(top[1:], start=1):
        t = it.get("type") or "datos"
        partes += [
            f'            <a href="novedades.html#{ids[i]}" class="news-mini">',
            f'              <span class="news-tag news-tag--{_esc(t)}">{_esc(it.get("tag"))}</span>',
            f'              <span class="news-mini-title">{_esc(it.get("title"))}</span>',
            f'              <span class="news-mini-date">{_esc(it.get("date"))}</span>',
            "            </a>",
        ]
    partes.append("          </div>")
    return "\n" + "\n".join(partes)


_RE_ARCHIVO = re.compile(
    r"(<!-- noticias:archivo:start -->)(.*?)(<!-- noticias:archivo:end -->)", re.S
)


def render_archivo_noticias(items: list[dict[str, Any]]) -> str:
    """Archivo estático de `novedades.html`: una nota por línea, igual que la pinta su JS (`ih`).

    Sin JavaScript la página ya no queda vacía, y cada nota lleva el `id` de `anclas()` al que
    enlazan la portada y su banner estático. El JS de la página la vuelve a pintar desde
    `news.json` con el mismo marcado; si el fetch falla, queda esta versión.
    """
    ids = anclas(items)
    filas = []
    for i, it in enumerate(items):
        # Un solo titular grande, el más reciente: 27 notas marcadas `featured` competían entre sí.
        destacada = " arch-item--featured" if i == 0 else ""
        cuerpo = "".join(f"<p>{p}</p>" for p in (it.get("body") or []))
        enlace = (it.get("link") or {}).get("href") or "#"
        rotulo = (it.get("link") or {}).get("text") or "Leer más"
        nota = (
            f'<p class="arch-nota">{it.get("nota_historica")}</p>' if it.get("historico") else ""
        )
        filas.append(
            f'<article class="arch-item{destacada}" id="{ids[i]}" tabindex="-1">'
            f'<div class="arch-meta"><span class="arch-date">{it.get("date", "")}</span>'
            f'<span class="arch-tag">{it.get("tag", "")}</span></div>'
            f'<h2 class="arch-title"><a href="{enlace}">{it.get("title", "")}</a></h2>'
            f'<div class="arch-body">{cuerpo}</div>{nota}'
            f'<a class="arch-link" href="{enlace}">{rotulo} &rarr;</a></article>'
        )
    return "\n" + "\n".join(filas) + "\n"


def reescribe_archivo(html: str, items: list[dict[str, Any]]) -> str:
    """Sustituye el bloque del archivo si la página lo lleva; la plantilla anterior (sin él) no cambia."""
    encontrados = list(_RE_ARCHIVO.finditer(html))
    if len(encontrados) > 1:
        raise ValueError("novedades.html con más de un bloque noticias:archivo")
    if not encontrados:
        return html
    m = encontrados[0]
    return html[: m.start(2)] + render_archivo_noticias(items) + html[m.end(2) :]


def reescribe_estaticos(dashboard: Path) -> list[str]:
    """Regenera sólo los respaldos estáticos (banner de la portada y archivo de novedades) desde el
    `news.json` vigente. No añade notas ni lee datos: es lo que corre quien edita `news.json` a mano."""
    items = json.loads((dashboard / "news.json").read_text(encoding="utf-8")).get("items", [])
    if not items:
        raise ValueError("news.json sin items")
    tocados = []
    portada = dashboard / "index.html"
    if portada.is_file():
        html = portada.read_text(encoding="utf-8")
        encontrados = list(_RE_BANNER.finditer(html))
        if len(encontrados) != 1:
            raise ValueError("index.html sin el bloque #newsBannerRow")
        m = encontrados[0]
        nuevo = html[: m.start(2)] + render_news_banner(items) + html[m.end(2) :]
        if nuevo != html:
            portada.write_text(nuevo, encoding="utf-8")
            tocados.append("index.html")
    nov = dashboard / "novedades.html"
    if nov.is_file():
        html = nov.read_text(encoding="utf-8")
        nuevo = reescribe_archivo(html, items)
        if nuevo != html:
            nov.write_text(nuevo, encoding="utf-8")
            tocados.append("novedades.html")
    return tocados


def _items_para_el_banner(dashboard: Path, item: dict[str, Any]) -> list[dict[str, Any]]:
    """Los items de `news.json` del destino, exigiendo que la nota semanal vaya primero."""
    news_path = dashboard / "news.json"
    if not news_path.is_file():
        raise FileNotFoundError(
            f"falta {news_path}: el fallback estático se escribe desde news.json"
        )
    items: list[dict[str, Any]] = json.loads(news_path.read_text(encoding="utf-8")).get(
        "items", []
    )
    if not items or items[0].get("title") != item["title"]:
        raise ValueError(
            "news.json no tiene la nota semanal como primer item; corre upsert_news antes"
        )
    return items


def bump_static_html(data: dict[str, Any], item: dict[str, Any], dashboard: Path) -> None:
    """Datelines 'Boletín N · AAAA' + fallback estático completo del banner.

    `dashboard` es obligatorio. Antes se ignoraba la ruta recibida por `main` y se
    escribia sobre la constante global, de modo que `news.json` iba al destino pedido
    pero `index.html` y `novedades.html` acababan siempre en el sitio real. En el
    refresh semanal eso significaba dos cosas a la vez: el sello quedaba incompleto,
    porque esos dos archivos nunca entraban en el inventario, y el sitio se modificaba
    aunque la corrida no publicara nada.

    El banner estático se reescribe ENTERO desde `news.json` (lead + minis). Antes sólo se
    sustituían fecha y subtítulo sin condición y el titular sólo si ya era una nota semanal:
    con el CALASS destacado a mano, W33 salió a producción con titular del CALASS, fecha y
    subtítulo de W33 y la lista secundaria sin actualizar (2-sep-2026).
    """
    wk, year = data["week"], data["year"]
    for name in ("index.html", "novedades.html"):
        p = dashboard / name
        if not p.exists():
            continue
        html = p.read_text(encoding="utf-8")
        # Cabecera «Boletín N · AAAA» (mesa del 1-dic-2026); acepta la forma anterior
        # «Edición de la semana N, AAAA» para que un sitio sin migrar también se actualice.
        html = re.sub(
            r"(?:Edición de la semana \d+, |Boletín \d+ · )\d{4}", f"Boletín {wk} · {year}", html
        )
        if name == "novedades.html":
            html = reescribe_archivo(html, _items_para_el_banner(dashboard, item))
        if name == "index.html":
            bloque = render_news_banner(_items_para_el_banner(dashboard, item))
            encontrados = list(_RE_BANNER.finditer(html))
            n = len(encontrados)
            if n == 1:
                m = encontrados[0]
                html = html[: m.start(2)] + bloque + html[m.end(2) :]
            if n != 1:
                raise ValueError(
                    'index.html sin el bloque <div class="news-banner-row" id="newsBannerRow">: '
                    "no se puede escribir el fallback estático"
                )
        p.write_text(html, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dashboard", type=Path, default=DASHBOARD)
    ap.add_argument(
        "--boletin",
        type=Path,
        default=REPO_ROOT / "data/processed/dataset_boletin_epidemiologico.csv",
    )
    ap.add_argument(
        "--seguimiento", type=Path, default=PROD_DETAILS / "seguimiento_post_corte.json"
    )
    ap.add_argument(
        "--catalogo", type=Path, default=PROD_DETAILS / "catalogo_canonico_counts.json"
    )
    ap.add_argument("--agregado", type=Path, default=PROD_DETAILS / "agregado_estatal_neuro.json")
    ap.add_argument("--fecha", default=None, help="AAAA-MM-DD de la nota (por defecto, hoy)")
    ap.add_argument(
        "--solo-estaticos",
        action="store_true",
        help="sólo reescribe el banner de la portada y el archivo de novedades desde news.json",
    )
    ap.add_argument("--evidencia", type=Path, default=None, help="JSON con entradas y hashes")
    args = ap.parse_args(argv)
    if args.solo_estaticos:
        tocados = reescribe_estaticos(args.dashboard)
        print("estáticos de noticias:", ", ".join(tocados) or "sin cambios")
        return 0

    data = compute_data(args.boletin, args.seguimiento, args.catalogo, args.agregado)
    fecha = datetime.strptime(args.fecha, "%Y-%m-%d") if args.fecha else None
    item = upsert_news(build_item(data, fecha), args.dashboard / "news.json")
    bump_static_html(data, item, args.dashboard)
    if args.evidencia is not None:
        args.evidencia.write_text(
            json.dumps(
                {
                    "semana": f"{data['year']}-W{data['week']:02d}",
                    "corte": data["corte"],
                    "semanas_evaluadas": data["semanas_evaluadas"],
                    "graficos": data["graficos"],
                    "procedencia": data["procedencia"],
                    "nota": item["title"],
                    "fecha_nota": item["iso"],
                    "lee_tableau": False,
                },
                ensure_ascii=False,
                indent=1,
            )
            + "\n",
            encoding="utf-8",
        )
    print(
        f"  news.json -> sem {data['week']}/{data['year']} · corte {data['corte']} · "
        f"{data['graficos']} gráficos · nota del {item['iso']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
