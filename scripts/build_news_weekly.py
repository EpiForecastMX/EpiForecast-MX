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
from scripts.news_archivo import TIPOS, es_semanal, render_archivo

from epiforecast import registry
from epiforecast.data.epi_geo_exposure import load_geo_catalog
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
    """La última semana del boletín con las 32 entidades, común a todos los publicados.

    Cuenta las entidades por clave del catálogo geográfico, no por nombre distinto: un nombre
    desconocido detiene la nota y una semana sólo vale si trae exactamente las 32 claves.
    """
    df = pd.read_csv(boletin, usecols=["Anio", "Semana", "Entidad", "Padecimiento"])
    catalogo = load_geo_catalog()
    claves = {n: catalogo.resolve(n) for n in df["Entidad"].dropna().unique()}
    df["cve"] = df["Entidad"].map(claves)
    esperadas = set(catalogo.cve_ents())
    n = (
        df.groupby(["Padecimiento", "Anio", "Semana"])["cve"]
        .agg(lambda c: set(c) == esperadas)
        .reset_index(name="completa")
    )
    completas = n[n["completa"]]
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
    (
        "PASS",
        ("cuenta con un modelo que superó", "cuentan con modelos que superaron"),
        "la validación prospectiva",
    ),
    (
        "FAIL",
        ("cuenta con un modelo que no superó", "cuentan con modelos que no superaron"),
        "la validación prospectiva",
    ),
    ("INCOMPLETE", ("sigue", "siguen"), "en validación prospectiva"),
    (
        "CONTROL_ONLY",
        (
            "se presenta mediante un control estacional no validado",
            "se presentan mediante controles estacionales no validados",
        ),
        "",
    ),
)


def estados_publicados() -> dict[str, int]:
    """Veredicto prospectivo declarado de cada publicado desde un release, contado una vez."""
    conteo: dict[str, int] = {}
    for d in registry.release_published():
        v = load_declared_status(d.id).status.verdict
        conteo[v] = conteo.get(v, 0) + 1
    desconocidos = set(conteo) - {r[0] for r in ROTULOS_VEREDICTO}
    if desconocidos:
        raise ValueError(f"veredictos sin rótulo en la nota: {sorted(desconocidos)}")
    return conteo


_NUMERO = {
    1: "uno",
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
    """«Además de los cuatro padecimientos originales, 26 cuentan con modelos que superaron…»."""
    partes = []
    for k, (uno, varios), objeto in ROTULOS_VEREDICTO:
        n = estados.get(k, 0)
        if not n:
            continue
        if k == "FAIL" and estados.get("PASS"):
            # Ya se nombró la validación prospectiva: «19 con modelos que no la superaron».
            frase = (
                "con un modelo que no la superó" if n == 1 else "con modelos que no la superaron"
            )
            partes.append(f"{_cuenta(n)} {frase}")
            continue
        partes.append(f"{_cuenta(n)} {uno if n == 1 else varios} {objeto}".strip())
    if not partes:
        return ""
    lista = partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1]
    return f"Además de los {_cuenta(originales)} padecimientos originales, {lista}."


def build_item(data: dict[str, Any], fecha: datetime | None = None) -> dict[str, Any]:
    year, wk = data["year"], data["week"]
    hoy = fecha or datetime.now()
    periodo = _periodo(data["inicio"], data["fin"])
    total = len(publicados())
    resumen = (
        f"Boletín de la semana {wk} (del {periodo}), integrado en los {_cuenta(total)} "
        f"padecimientos publicados y las {N_ENTIDADES} entidades."
    )
    body0 = (
        f"Se incorporaron los datos del Boletín Epidemiológico del SINAVE de la "
        f"<strong>semana {wk} de {year}</strong> (del {periodo}) en los {_cuenta(total)} "
        f"padecimientos publicados, con las {N_ENTIDADES} entidades. La última semana con casos "
        "notificados puede variar según el padecimiento. Los pronósticos publicados se conservan "
        "sin volver a entrenar los modelos."
    )
    body = [body0]
    estados = data.get("estados")
    if estados:
        txt = _estados_txt(estados, len(registry.legacy_published()))
        if txt:
            body.append(txt)
    item: dict[str, Any] = {
        "iso": hoy.strftime("%Y-%m-%d"),
        "date": _fecha_es(hoy),
        "type": "semanal",
        "tag": TIPOS["semanal"],
        "year": year,
        "week": wk,
        "title": f"EpiForecast incorpora el boletín de la semana {wk} de {year}",
        "summary": resumen,
        "body": body,
        "link": {
            "href": "Reports/index.html",
            "text": "Consultar los pronósticos y su estado de validación",
            "svg": (
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2.5"><path d="M5 12h14"/><path d="M12 5l7 7-7 7"/></svg>'
            ),
        },
    }
    # El ancla se fija al publicarse: corregir el título después ya no rompe los enlaces.
    return {"id": nota_ancla(item), **item}


def _misma_nota(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """Una nota semanal se reconoce por su año y semana; las demás, por su título."""
    if es_semanal(a) and es_semanal(b) and a.get("week") is not None:
        return (a.get("year"), a.get("week")) == (b.get("year"), b.get("week"))
    return a.get("title") == b.get("title")


# Lo que una corrección nunca cambia: identidad, fecha de publicación y advertencias históricas.
_PROTEGIDOS = ("id", "iso", "date", "historico", "nota_historica")


def upsert_news(item: dict[str, Any], news_path: Path) -> dict[str, Any]:
    """Escribe la nota semanal sin duplicarla y devuelve la que quedó publicada.

    - Semana nueva: entra en su lugar por fecha (la más reciente arriba).
    - Semana ya publicada con el mismo contenido: no se toca nada (re-aplicar W39 no añade nada).
    - Semana ya publicada con contenido distinto: se corrige EN SU POSICIÓN, conservando `id`,
      fecha de publicación y advertencias. Re-aplicar la semana 47 con la 48 vigente ya no la
      sube a la portada (auditoría de Astra, 20-dic-2026).
    """
    d = json.loads(news_path.read_text(encoding="utf-8"))
    previas: list[dict[str, Any]] = d.get("items", [])
    iguales = [i for i, it in enumerate(previas) if _misma_nota(it, item)]
    if len(iguales) > 1:
        raise ValueError(
            f"news.json trae {len(iguales)} notas de la misma semana: {item['title']}"
        )
    if iguales:
        i = iguales[0]
        anterior = previas[i]
        corregida = {**anterior, **item, **{k: anterior[k] for k in _PROTEGIDOS if k in anterior}}
        if corregida == anterior:
            return anterior
        previas[i] = corregida
        item = corregida
    else:
        pos = next(
            (j for j, it in enumerate(previas) if str(it.get("iso") or "") < item["iso"]),
            len(previas),
        )
        previas.insert(pos, item)
        d["_generated"] = item["iso"]
    d["items"] = previas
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


_ID_VALIDO = re.compile(r"nota-[a-z0-9-]+")


def nota_ancla(it: dict[str, Any]) -> str:
    """Ancla estable de una nota en `novedades.html` (`nota-<iso>-<título>`).

    El frontend pone el mismo `id` a cada nota y la portada enlaza a él; los vectores de prueba
    son los mismos en ambos repositorios. Si dos notas comparten iso y título, ver `anclas()`.
    Desde el 20-dic-2026 la nota guarda su ancla en `id` y ésa manda.
    """
    if _ID_VALIDO.fullmatch(str(it.get("id") or "")):
        return str(it["id"])
    iso = str(it.get("iso") or "")
    iso = iso if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso) else "sin-fecha"
    return f"nota-{iso}-{_slug(it.get('title')) or 'sin-titulo'}"


def anclas(items: list[dict[str, Any]]) -> list[str]:
    """Anclas de toda la lista en orden; la repetición n-ésima de un ancla calculada lleva `-n`.

    Un `id` fijo nunca se renumera (ya está enlazado): si se repite, o si un ancla calculada
    coincide con él, la generación se detiene en lugar de publicar dos notas con el mismo `id`.
    """
    fijos = [str(it["id"]) for it in items if _ID_VALIDO.fullmatch(str(it.get("id") or ""))]
    repetidos = sorted({a for a in fijos if fijos.count(a) > 1})
    if repetidos:
        raise ValueError(f"id fijo repetido en news.json: {repetidos}")
    vistos: dict[str, int] = {}
    out = []
    for it in items:
        a = nota_ancla(it)
        if _ID_VALIDO.fullmatch(str(it.get("id") or "")):
            out.append(a)
            continue
        vistos[a] = vistos.get(a, 0) + 1
        a = a if vistos[a] == 1 else f"{a}-{vistos[a]}"
        if a in fijos:
            raise ValueError(f"el ancla calculada {a} choca con un id fijo")
        out.append(a)
    return out


def indices_portada(items: list[dict[str, Any]]) -> list[int]:
    """Las tres notas de la portada, en el orden de `news.json`.

    1. La nota semanal vigente (la primera semanal) tiene su lugar reservado.
    2. Las demás, de la más reciente a la más antigua, prefiriendo una categoría que todavía no
       esté en la portada; si no alcanza, se completa en orden.
    Las notas sin fecha (información permanente) nunca entran. Espejo de `portada()` de
    `assets/site/nota-ancla.js`: mismo resultado en ambos repositorios.
    """
    fechadas = [
        i
        for i, it in enumerate(items)
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(it.get("iso") or ""))
    ]
    semanal = next((i for i in fechadas if es_semanal(items[i])), None)
    elegidos: list[int] = [] if semanal is None else [semanal]
    otras = [i for i in fechadas if not es_semanal(items[i])]
    tipos: set[Any] = set()
    for i in otras:
        if len(elegidos) == 3:
            break
        if items[i].get("type") not in tipos:
            elegidos.append(i)
            tipos.add(items[i].get("type"))
    for i in otras:
        if len(elegidos) == 3:
            break
        if i not in elegidos:
            elegidos.append(i)
    return sorted(elegidos)


def _fecha_banner(it: dict[str, Any], clase: str) -> str:
    iso = str(it.get("iso") or "")
    return f'<time class="{clase}" datetime="{_esc(iso)}">{_esc(it.get("date"))}</time>'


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
    tipo = lead.get("type") or "semanal"
    sub = SUB_NEUTRAL if es_semanal(lead) and not lead.get("summary") else _summary(lead)
    partes = [
        f'          <a href="novedades.html#{ids[0]}" class="news-lead">',
        '            <div class="news-lead-meta">',
        f"              {_fecha_banner(lead, 'news-date')}",
        f'              <span class="news-tag news-tag--{_esc(tipo)}">{_esc(lead.get("tag"))}</span>',
        "            </div>",
        f'            <div class="news-lead-title">{_esc(lead.get("title"))}</div>',
        f'            <div class="news-lead-sub">{_esc(sub)}</div>',
        "          </a>",
        '          <div class="news-mini-list">',
    ]
    for i, it in enumerate(top[1:], start=1):
        t = it.get("type") or "semanal"
        partes += [
            f'            <a href="novedades.html#{ids[i]}" class="news-mini">',
            f'              <span class="news-tag news-tag--{_esc(t)}">{_esc(it.get("tag"))}</span>',
            f'              <span class="news-mini-title">{_esc(it.get("title"))}</span>',
            f"              {_fecha_banner(it, 'news-mini-date')}",
            "            </a>",
        ]
    partes.append("          </div>")
    return "\n" + "\n".join(partes)


_RE_ARCHIVO = re.compile(
    r"(<!-- noticias:archivo:start -->)(.*?)(<!-- noticias:archivo:end -->)", re.S
)


def render_archivo_noticias(items: list[dict[str, Any]]) -> str:
    """Archivo estático de `novedades.html`, agrupado (ver `scripts/news_archivo.py`)."""
    return render_archivo(items, anclas(items))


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
    """Los items de `news.json` del destino, exigiendo que traigan la nota semanal escrita."""
    news_path = dashboard / "news.json"
    if not news_path.is_file():
        raise FileNotFoundError(
            f"falta {news_path}: el fallback estático se escribe desde news.json"
        )
    items: list[dict[str, Any]] = json.loads(news_path.read_text(encoding="utf-8")).get(
        "items", []
    )
    clave = (item.get("year"), item.get("week"))
    if not any(
        it.get("type") in ("semanal", "datos") and (it.get("year"), it.get("week")) == clave
        for it in items
    ):
        raise ValueError("news.json no tiene la nota semanal; corre upsert_news antes")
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
    if not any((dashboard / n).exists() for n in ("index.html", "novedades.html")):
        return
    items = _items_para_el_banner(dashboard, item)
    vigente = max(
        ((int(it["year"]), int(it["week"])) for it in items if es_semanal(it) and it.get("week")),
        default=(year, wk),
    )
    for name in ("index.html", "novedades.html"):
        p = dashboard / name
        if not p.exists():
            continue
        html = p.read_text(encoding="utf-8")
        # Cabecera «Boletín N · AAAA» (mesa del 1-dic-2026); acepta la forma anterior
        # «Edición de la semana N, AAAA» para que un sitio sin migrar también se actualice.
        # Sólo la semana vigente cambia la cabecera: corregir una semana vieja no la retrocede.
        if (year, wk) >= vigente:
            html = re.sub(
                r"(?:Edición de la semana \d+, |Boletín \d+ · )\d{4}",
                f"Boletín {wk} · {year}",
                html,
            )
        if name == "novedades.html":
            html = reescribe_archivo(html, items)
        if name == "index.html":
            bloque = render_news_banner(items)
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
                    "estados": data.get("estados"),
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
