"""Registries fijados para pruebas: el previo a la activación C7.7 y el de C7.7 publicado.

Registry previo a la activación C7.7, para las pruebas del carril CANDIDATO.

El carril candidato (C7.2–C7.6: readiness, compilación ``candidate``, Tableau staging) describe por
definición un release que todavía no está publicado. Desde el 4-nov-2026 el registry real declara
Obesidad ``published`` con canales ``[web, epibot, reports]``; estas pruebas siguen ejercitando el
estado anterior —``trained`` con los cuatro canales candidatos— sobre el MISMO yaml real, cambiando
sólo esas dos líneas del bloque de Obesidad. Todo lo demás (perfiles, release_id, F50) es el real.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
import tempfile

from epiforecast import registry

_YAML_REAL = Path(__file__).resolve().parents[2] / "config" / "padecimientos.yaml"
_CANALES_C77 = "channels: [web, epibot, reports]"
_CANALES_CANDIDATOS = "channels: [web, epibot, reports, tableau]"


def _bloque_obesidad(texto: str, de: tuple[str, str], a: tuple[str, str]) -> str:
    cabeza, separador, resto = texto.partition("\n  - id: obesidad\n")
    if not separador:
        raise AssertionError("el registry real ya no declara el bloque de Obesidad")
    bloque, siguiente, cola = resto.partition("\n  - id: ")
    bloque = bloque.replace(f"lifecycle: {de[0]}", f"lifecycle: {a[0]}", 1)
    bloque = bloque.replace(de[1], a[1], 1)
    return cabeza + separador + bloque + siguiente + cola


# Lote alta_b44 (19-nov-2026): 58 releases del runner publicados juntos en la semana fuente 2026-W44,
# más vih_b20 (control autorizado), publicado después en el mismo lote, lote6 (tuberculosis
# respiratoria aceptada y cinco controles autorizados), y paludismo_vivax_b51 (control
# autorizado): 66.
ALTA_B44 = (
    "alacran_t63",
    "mordedura_perro_w54",
    "mordedura_mamiferos_w55",
    "toxoplasmosis_b58",
    "teniasis_b68",
    "cisticercosis_b69",
    "triquinosis_b75",
    "conjuntivitis_hemorragica_b303",
    "tracoma_a71",
    "hipotermia_t68",
    "tetanos_a34",
    "viruela_simica_b04",
    "vph_b97",
    "gonococica_a54",
    "linfogranuloma_a55",
    "chancro_blando_a57",
    "herpes_genital_a600",
    "tricomoniasis_a590",
    "paralisis_flacida_u98",
    "iaas_sc",
    "intox_alcohol_f100",
    "alcoholica_higado_k70",
    "anencefalia_q00",
    "encefalocele_q01",
    "microcefalia_q02",
    "espina_bifida_q05",
    "labio_paladar_q35",
    "viuda_negra_u602",
    "violinista_u603",
    "otras_aranas_t633",
    "abeja_u604",
    "avispa_u605",
    "otros_artropodos_t634",
    "otros_ponzonosos_t631",
    "mordedura_cascabel_u600",
    "mordedura_coral_u601",
    "mordedura_otras_serpientes_t630",
    "cirrosis_alcoholica_k703",
    "chikungunya_a920",
    "envenenamiento_analgesicos_x60",
    "envenenamiento_psicotropicos_x61",
    "ahorcamiento_x70",
    "disparo_arma_corta_x72",
    "objeto_cortante_x78",
    "salto_lugar_elevado_x80",
    "intento_suicidio_z915",
    "ideacion_suicida_r458",
    "violencia_intrafamiliar_y07",
    "tuberculosis_otras_formas_a171",
    "chagas_aguda_b570",
    "tifo_murino_a752",
    "sifilis_congenita_a50",
    "esavi_y58",
    "meningococica_a39",
    "neumococo_a40",
    "haemophilus_a41",
    "herida_arma_fuego_w32",
    "chagas_cronica_b572",
    # Control autorizado de VIH, publicado después en el mismo lote (DECISIONES_AUTOR_8.json).
    "vih_b20",
    # Lote6: portafolio aceptado (DECISIONES_AUTOR_9.json) y cinco controles autorizados
    # (DECISIONES_AUTOR_10.json), publicados después en el mismo lote.
    "tuberculosis_respiratoria_a15",
    "meningitis_tuberculosa_a170",
    "lepra_a30",
    "otras_rickettsiosis_a79",
    "fiebre_manchada_a770",
    "leishmaniasis_cutanea_b551",
    # Control autorizado de paludismo por P. vivax (DECISIONES_AUTOR_12.json), publicado después
    # en el mismo lote.
    "paludismo_vivax_b51",
)


def _sin_publicar(texto: str, ids: tuple[str, ...]) -> str:
    """Devuelve a ``trained`` y sin canales los bloques ``published`` de ``ids``."""
    for disease_id in ids:
        cabeza, separador, resto = texto.partition(f"\n  - id: {disease_id}\n")
        if not separador:
            continue
        bloque, siguiente, cola = resto.partition("\n  - id: ")
        bloque = bloque.replace("lifecycle: published", "lifecycle: trained", 1)
        bloque = bloque.replace(_CANALES_C77, "channels: []", 1)
        texto = cabeza + separador + bloque + siguiente + cola
    return texto


# Retirados el 2-dic-2026 tras su FAIL prospectivo 4/4 (boletín 46). Los estados históricos
# (86 publicados de A51) los tenían publicados: se reponen sólo en esas reconstrucciones.
RETIRADOS_W46 = (
    "diabetes_t1",
    "diabetes_t2",
    "cancer_cuerpo_utero_c54",
    "cancer_pulmon_c33",
    "linfoma_hodgkin_c81",
    "leucemia_c91",
)
_RETIRO_W46 = "    lifecycle: trained\n    channels: []\n"


def _republicar(texto: str, ids: tuple[str, ...]) -> str:
    """Devuelve a ``published`` con sus canales los bloques retirados de ``ids``."""
    for disease_id in ids:
        cabeza, separador, resto = texto.partition(f"\n  - id: {disease_id}\n")
        if not separador:
            continue
        bloque, siguiente, cola = resto.partition("\n  - id: ")
        bloque = bloque.replace(_RETIRO_W46, f"    lifecycle: published\n    {_CANALES_C77}\n", 1)
        texto = cabeza + separador + bloque + siguiente + cola
    return texto


def _diabetes_sin_publicar(texto: str) -> str:
    """Las pruebas C7.7 describen un solo release publicado: Diabetes vuelve a ``trained``."""
    texto = _sin_publicar(texto, ALTA_B44)
    for disease_id in (
        "anorexia_f50",
        "diabetes_t1",
        "diabetes_t2",
        "hipertension_i10",
        "isquemica_i20",
        "cerebrovascular_i60",
        "intestinales_a04",
        "ira_j00",
        "ivu_n39",
        "gingivitis_k05",
        "asma_j45",
        "ulceras_k25",
        "cancer_mama_c50",
        "cancer_cuello_utero_c53",
        "cancer_pulmon_c33",
        "cancer_estomago_c16",
        "cancer_colon_c18",
        "linfoma_hodgkin_c81",
        "linfoma_no_hodgkin_c82",
        "leucemia_c91",
        "cancer_pancreas_c26",
        "cancer_encefalo_c70",
        "cancer_cuerpo_utero_c54",
        "cancer_ovario_c56",
        "cancer_rinon_c64",
        "cancer_prostata_c61",
        "cancer_huesos_c40",
        "cancer_higado_c22",
        "cancer_esofago_c15",
        "neumonias_j12",
        "otitis_h65",
        "faringitis_j02",
        "conjuntivitis_h10",
        "amebiasis_a06",
        "protozoarios_a07",
        "enterobiasis_b80",
        "ascariasis_b77",
        "salmonelosis_a02",
        "alimentaria_a05",
        "giardiasis_a071",
        "tifoidea_a01",
        "shigelosis_a03",
        "escabiosis_b86",
        "erisipela_a46",
        "escarlatina_a38",
        "parotiditis_b26",
        "varicela_b01",
        "alacran_t63",
        "peaton_v01",
        "vehiculos_v20",
        "candidiasis_b37",
        "hepatitis_a_b15",
        "hepatitis_b_b16",
        "hepatitis_c_b17",
        "quemaduras_t20",
        "mordedura_perro_w54",
        "mordedura_mamiferos_w55",
        "reumatica_i00",
        "ivp_i87",
        "displasia_leve_n87",
        "displasia_severa_n87",
        "desnutricion_leve_e441",
        "calor_t67",
        "otras_hepatitis_b17",
        "brucelosis_a23",
        "bocio_e01",
        "rotavirus_a080",
        "absceso_hepatico_a064",
        "leptospirosis_a27",
        "helmintiasis_b65",
        "desnutricion_moderada_e440",
        "desnutricion_severa_e40",
        "paratifoidea_a011",
        "mal_del_pinto_a67",
        "vulvovaginitis_n76",
        "coqueluchoide_u99",
        "plaguicidas_t60",
        "tos_ferina_a37",
        "sindrome_meningeo_g00",
        "monoxido_t58",
        "hiperplasia_prostata_n40",
        "embarazo_hipertensivos_o10",
        "embarazo_diabetes_o24",
        "sifilis_adquirida_a51",
    ):
        cabeza, separador, resto = texto.partition(f"\n  - id: {disease_id}\n")
        if not separador:
            continue
        bloque, siguiente, cola = resto.partition("\n  - id: ")
        bloque = bloque.replace("lifecycle: published", "lifecycle: trained", 1)
        bloque = bloque.replace(_CANALES_C77, "channels: []", 1)
        texto = cabeza + separador + bloque + siguiente + cola
    return texto


def yaml_pre_c77(texto: str | None = None) -> str:
    """El yaml real con Obesidad devuelta a ``trained`` y a sus cuatro canales candidatos."""
    texto = _YAML_REAL.read_text(encoding="utf-8") if texto is None else texto
    texto = _diabetes_sin_publicar(texto)
    return _bloque_obesidad(texto, ("published", _CANALES_C77), ("trained", _CANALES_CANDIDATOS))


def yaml_c77(texto: str | None = None) -> str:
    """El yaml real con Obesidad ``published`` en sus canales C7.7.

    Las pruebas de lo que C7.7 añadió (nota con cinco publicados, hidratación del manifiesto)
    fijan este estado en vez de leer el registry vivo: así siguen ejercitando ese código aunque
    el rollback de la guía devuelva Obesidad a ``trained`` (y sin cambiar el número de skips).
    """
    texto = _YAML_REAL.read_text(encoding="utf-8") if texto is None else texto
    texto = _diabetes_sin_publicar(texto)
    return _bloque_obesidad(texto, ("trained", _CANALES_CANDIDATOS), ("published", _CANALES_C77))


def _carga(texto: str) -> registry._Registry:
    with tempfile.TemporaryDirectory() as tmp:
        ruta = Path(tmp) / "padecimientos.yaml"
        ruta.write_text(texto, encoding="utf-8")
        return registry.load_registry(ruta)


def registro_pre_c77() -> registry._Registry:
    return _carga(yaml_pre_c77())


@contextmanager
def registry_pre_c77() -> Iterator[registry._Registry]:
    """Instala el registry pre-C7.7 como el cacheado y restaura el real al salir."""
    anterior = registry._CACHE
    registro = registro_pre_c77()
    registry._CACHE = registro
    try:
        yield registro
    finally:
        registry._CACHE = anterior


@contextmanager
def registry_c77() -> Iterator[registry._Registry]:
    """Instala el registry con Obesidad publicada (C7.7) y restaura el real al salir."""
    anterior = registry._CACHE
    registro = _carga(yaml_c77())
    registry._CACHE = registro
    try:
        yield registro
    finally:
        registry._CACHE = anterior


def yaml_sin_alta_b44(texto: str | None = None) -> str:
    """El yaml real (o ``texto``) con los 59 de alta_b44 devueltos a ``trained``."""
    texto = _YAML_REAL.read_text(encoding="utf-8") if texto is None else texto
    return _sin_publicar(_republicar(texto, RETIRADOS_W46), ALTA_B44)


@contextmanager
def registry_sin_alta_b44() -> Iterator[registry._Registry]:
    """Registry real con los 59 de alta_b44 devueltos a ``trained`` (estado de 86 publicados)."""
    anterior = registry._CACHE
    registro = _carga(yaml_sin_alta_b44())
    registry._CACHE = registro
    try:
        yield registro
    finally:
        registry._CACHE = anterior
