## Orden vigente del autor: cierre sincronizado en main (5-nov-2026)

El autor ordenó: «no dejar nada en ramas, todo siempre sincronizado». Aplica a
EpiForecast-MX y EpiForecast-IMSS-Dashboard y prevalece sobre recetas históricas
que terminaban dejando el checkout en una rama de trabajo.

- Las ramas y worktrees de desarrollo son temporales. El trabajo terminado debe
  quedar integrado en `main` y enviado a `origin/main`; ambos checkouts principales
  deben terminar en `main`, sin cambios pendientes de la tarea y sin divergencia.
- Antes de integrar, inventariar ramas, worktrees, stashes y cambios locales.
  Respaldar y verificar por hash los cambios ajenos; resolver los conflictos sin
  descartarlos. Nunca usar `reset --hard`, `clean`, force-push ni borrar trabajo
  único para aparentar sincronización. Un stash o una etiqueta de respaldo no
  equivalen a integración ni a cierre.
- Tras integrar y verificar CI, retirar las ramas locales y remotas ya contenidas
  en `main` y los worktrees temporales propios; conservar antes sus runs y evidencia.
  Las ramas con commits únicos requieren revisión e integración; no se borran ni
  se fusionan a ciegas. No abandonar silenciosamente cambios ajenos pendientes.
- Verificar con red `fetch --prune`, `HEAD == main == origin/main`, el SHA real de
  `refs/heads/main` en origin, estado del árbol, ramas restantes y CI del SHA final.
  Comprobar backend y frontend como un par; el despliegue público requiere además
  comprobar la versión servida. No confundir una referencia remota local con red.
- Si falta red, acceso o una decisión sobre cambios ajenos, el cierre queda
  bloqueado con el motivo y los pendientes exactos. No afirmar «todo sincronizado»
  ni «cerrado» por tener una PR fusionada o por conservar una copia en /tmp.
- La sincronización no autoriza reentrenar, reabrir 2025, cambiar criterios de
  aceptación, publicar otro padecimiento ni modificar artefactos sellados.

## Créditos y afiliaciones personales — 4-dic-2026

Orden del autor: EpiForecast-MX es un **proyecto académico independiente**; el IMSS no es patrocinador ni socio, sólo
afiliación personal (Juan Carlos Pérez Nava). Los generadores de páginas (`genera_bitacora.py`,
`genera_validacion_semanal.py`, la plantilla de `reporte_resultados` y `comparison_html.py`) ya no estampan «IMSS ×
Tec» ni «IMSS 2026»; `tests/unit/publication/test_sin_encuadre_institucional.py` impide que regresen. Los créditos, el
contador de visitas y el escáner del sitio viven en el Dashboard (`assets/site/creditos.json`, función `visitas`;
sección del 4-dic-2026 en su `CLAUDE.md`). El fixture `tests/fixtures/site_shell/` se refrescó con el pie nuevo.

**Registro INDAUTOR (5-dic-2026):** la obra «EpiForecast-MX Plataforma de inteligencia epidemiológica predictiva para salud pública» está inscrita con el número `03-2026-101911124400-01` (6-nov-2026, programas de
computación; autores y titulares Barceló, Pérez Hernández, Pérez Nava, Rebull y Sánchez). Vive en `creditos.json` del
Dashboard (sección `#registro`, pie, portada y EpiBot); el fixture del shell se refrescó con el pie que lo incluye.

# AGENTS.md: Guia de Desarrollo EpiForecast-MX

> Espejo generado de `CLAUDE.md`: no editar aquí. Editar `CLAUDE.md` y correr `make sync-instrucciones`.

## Paso semanal vigente: boletín 50 — 29-dic-2026

Prevalece sobre la sección del boletín 49. El boletín 50 (`2026_sem50.pdf`, sha256 `b2c6b1d5…ecf8ec`, primera
disponibilidad comprobada 2026-12-29T15:58:20Z) avanzó una semana a los 146 publicados sin cambiar ningún veredicto: 97
`CONTROL_ONLY`, 26 `PASS` y 19 `FAIL` (los FAIL siguen publicados como «Validación prospectiva NO superada»). Covid-19:
emisión `2026-W50`. **Quince cuadros de vigilancia especial** (tuberculosis, VIH, sífilis congénita, tos ferina,
coqueluchoide, ESAVI y otros) traen guion en las 32 entidades y el mismo acumulado que el boletín 49, como en los cierres de
2021 a 2025: se conserva lo impreso (0 en la serie), sin imputar ni excluir, y el sitio lo avisa en el radar, la portada, las 15 fichas y
el EpiBot (`scripts/radar_sin_avance.mjs` del Dashboard, que lo pone y lo quita solo cada semana). El EpiBot calcula sólo hasta
la última semana con cifra (`epibot/js/sin_cifra.js`). Esas semanas quedan **guardadas por fecha** en
`epibot/js/aviso_semana.js`, que el mismo guion genera con el histórico del radar: no se borran cuando la cifra vuelve, si quedan
menos de diez cuadros detenidos o si cambia el año. Una semana detenida nueva sólo se marca si el paro empezó con diez
categorías o más en el mismo boletín; los episodios de 2021 a 2025 no se tocan. Base del paso siguiente
(semana fuente 51): `planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W50/candidato_completo/`
(sha256 `24f5b2def5dd87a8084b17fe79f622e53286ba45aaada4af82a1b9ac90b87ba8`). El expediente de COMIA 2027 pasó al
corte del boletín 50 (sombras con seis semanas y sensibilidad a los guiones). Evidencia: `planes/boletin_2026_sem50_2026-12-29/`.

## Paso semanal anterior: boletín 49 — 21-dic-2026

Prevalece sobre la sección del boletín 48. El boletín 49 (`2026_sem49.pdf`, sha256 `07b2123e…40bd`, primera
disponibilidad comprobada 2026-12-21T22:08:41Z por el scraper del CI) avanzó una semana a los 146 publicados sin cambiar
ningún veredicto: 97 `CONTROL_ONLY`, 26 `PASS` y 19 `FAIL` (los FAIL siguen publicados como «Validación prospectiva NO
superada»). Covid-19: emisión `2026-W49`. Base del paso siguiente (semana fuente 50):
`planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W49/candidato_completo/`
(sha256 `8f3317f49c57a790290fc8c6f846f3640fecd7a976c450af3fed9d6e514e8adc`). El expediente de COMIA 2027
(`docs/paper_comia2027/`) y el manuscrito pasaron al corte del boletín 49 (sombras con cinco semanas). Evidencia: `planes/boletin_2026_sem49_2026-12-21/`.

## Paso semanal anterior: boletín 48, los 142 con veredicto final — 16-dic-2026

Prevalece sobre la sección del boletín 47, cuya regla de FAIL publicable sigue vigente. El boletín 48
(`2026_sem48.pdf`, sha256 `29be83f6…bc10`, primera disponibilidad comprobada 2026-12-15T11:33:30Z) completó las cuatro
semanas de los 142 del runner: 97 `CONTROL_ONLY`, 26 `PASS` y 19 `FAIL`; no queda ningún `INCOMPLETE`. Los nueve FAIL
nuevos (envenenamiento por analgésicos X60, gonocócica A54, herida por arma de fuego W32, herpes genital A60.0,
intoxicación por alcohol F10.0, neumococo A40, objeto cortante X78, salto de lugar elevado X80 y violencia intrafamiliar
Y07) siguen publicados como «Validación prospectiva NO superada». Publicados: **146 en el sitio y 142 del runner**.
Integrado en backend PR #123 y Dashboard PR #188. Base del paso siguiente (semana fuente 49):
`planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W48/candidato_completo/`
(sha256 `a562eb99ffa921092f350ce5a755e157c9cb1424757b9af93d9364f19cf6016a`). Al cambiar un veredicto, correr en el
Dashboard `node scripts/textos_validacion.mjs --write`, que pone al día el texto fijo de portada y fichas.
Evidencia: `planes/boletin_2026_sem48_2026-12-16/`.

## Paso semanal anterior: boletín 47 y FAIL publicable — 9-dic-2026

Prevalece sobre la sección del boletín 46. El boletín 47 (`2026_sem47.pdf`, sha256 `845d9177…5902`, primera
disponibilidad comprobada 2026-12-08T03:39:19Z por el scraper del CI) dejó a los 142 del runner en 59 `INCOMPLETE`,
53 `CONTROL_ONLY`, 20 `PASS` y 10 `FAIL`. **Regla nueva, por orden del autor («Publicar con FAIL»; «si cambia las
reglas»): FAIL es publicable** (`VERDICTS_PUBLICABLES` en `src/epiforecast/publication/status.py` y en
`epibot/scripts/lib/candidate.mjs` del Dashboard), rotulado «Validación prospectiva NO superada (n/4 semanas)» en
todas las superficies y nunca como validado; un FAIL ya no detiene la semana. Los diez FAIL (alimentaria A05, calor
T67, hipertensivos del embarazo O10, hepatitis A B15, mal del pinto A67, otras hepatitis B17, paratifoidea A01.1,
shigelosis A03, vehículos V20, vulvovaginitis N76) siguen publicados. Publicados: **146 en el sitio y 142 del
runner**. Integrado en backend PR #119 (`004d555d`) y Dashboard PR #187 (`add454a5`). Base del paso siguiente
(semana fuente 48): `planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W47/candidato_completo/`
(sha256 `90ad8eeedf7fecd40661aa88ca9cb86c9ddb197d3b727d9bbeb03fd89109e1af`). Pendiente del autor: P. falciparum en el
radar quedó con exploratorio plano en 0 porque el boletín 47 rectificó dos casos (acumulado de 6 a 5). Métricas de
los FAIL, decisión y evidencia: `planes/boletin_2026_sem47_2026-12-09/`.

## Paso semanal vigente: boletín 46 y retiro de seis — 1-dic-2026

Prevalece sobre la sección del boletín 45 y sobre los conteos «152 en el sitio / 148 del runner». El boletín 46
(`2026_sem46.pdf`, sha256 `a19acfc4…8b18594`, en gob.mx desde el 30-nov-2026 20:08Z según `Last-Modified`) dejó a
los 148 del runner en 118 `INCOMPLETE`, 13 `PASS`, 11 `CONTROL_ONLY` y seis `FAIL` (diabetes tipo I y II, tumor maligno del cuerpo
del útero, de tráquea, bronquios y pulmón, linfoma de Hodgkin y leucemia). Por decisión del autor («Retirar los 6 y
publicar») los seis quedan **retirados hacia adelante** (`lifecycle: trained`, `channels: []`, puntero
`active=False`), conservando release, observaciones (`dvc push` hecho) y veredicto. Publicados: **146 en el sitio y
142 del runner**. Base del paso siguiente (semana fuente 47):
`planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W46/candidato_completo/`
(sha256 `6d5af8de08af588de086f0adcf769aa3e9de5e8dec6cb09f28a50ea4b6a677d4`). En el radar 2026-w46, dos totales
impresos «######» (IAAS y gingivitis, acumulado 2025) se suplen con la suma de las 32 entidades por disposición del
autor, acotada al sha256 del PDF. Métricas, decisiones y evidencia: `planes/boletin_2026_sem46_2026-12-01/`; plan de
la mesa sobre el automatismo (fases B y C, no iniciadas): `planes/mesa_semana46_2026-12-01/PLAN_CONSOLIDADO.md`.

## Paso semanal vigente: boletín 45 integrado (28-nov-2026)

Prevalece sobre la frase «El paso siguiente usa la semana fuente 45» del checkpoint alta_b44. El boletín 45
(`2026_sem45.pdf`, sha256 `285d5450…`) está integrado en ambos repositorios: backend PR #107 (`6b9ab22a`: observación
de los 148 del runner, 147 `INCOMPLETE` y Obesidad `PASS`, y emisión Covid-19 `2026-W45`, con las 148 observaciones en
DVC y `dvc push` hecho) y Dashboard PR #165 (`88c21370`: vistas W45, radar `2026-w45`, EpiBot). **La base del paso
siguiente (semana fuente 46)** es `planes/oneplus_actualizacion_2026-10-01/sesion_20261002T141558/ingestion_observado_W45/candidato_completo/`
(sha256 `7d2679f06d48399bb4b60c30a143dec7b16516dd5245b8fdd96b258d92db8cec`). El índice RAG del Dashboard ya cubre
el corpus W45 (PR #166, `4d33e63f`, 28-nov) y el sitio servido incluye el boletín 45 desde el despliegue del 30-nov-2026
(ver la sección siguiente). Estado y evidencia: `planes/boletin_2026_sem45_2026-11-26/ESTADO.md`.

## Sitio y EpiBot (repositorio Dashboard): desplegado el 30-nov-2026

En `EpiForecast-IMSS-Dashboard`, **lo servido** (sitio y EpiBot) es `main` `6c469f20` (PR #113 a #171, `app.js?v=281`),
desplegado el 30-nov-2026 tras reponer los créditos de Netlify (del 24 al 29-nov los builds salieron «Skipped» por consumo
de la cuenta); verificado en vivo por contenido (catálogo, boletín 45, `knowledge.json` y `rag_index.json` byte-idénticos,
función `rag` con `gemini:true`). Los PR #113 a #131 incluyen el EpiBot conversacional y agéntico (calculadora determinista, preguntas compuestas,
planificador detrás de `?agente=1`, verificador de cifras e interruptor ante el 402 de la API de Gemini), el sistema común
de gráficas, la galería con tema oscuro y las áreas clínicas con iconos. Reglas para agentes: sección «EpiBot y sitio:
checkpoint 24/25-nov-2026» del `CLAUDE.md` del Dashboard. Del lado del backend, el cambio de este tema fue el PR #104
(`7cedf8f4`): los cuatro generadores de páginas emiten `<meta name="color-scheme" content="only light">`. Actas y evidencia:
`/Users/haowei/Documents/Integrador/planes/mesa_*_2026-11-2*/` (carpeta del espacio de trabajo, fuera de los repositorios).

## Rescate de los controles: naive coherente y sombra v4 — 22-nov-2026

Por orden del autor se buscó cómo meter los 97 publicados sólo con el control. Mesa de cuatro expertos
y banco de rescate con la compuerta completa (nacional, bases y 111 productos) sólo en años de
desarrollo. Método: **naive coherente** (`src/epiforecast/banco/coherente.py`): bases = naive lag 52,
forma nacional = mediana de formas de naive, nivel × perfil, ETS y media 3 años al nivel de 52 sem,
reparto semanal multiplicativo acotado (los ceros siguen en cero) y redondeo controlado. Rescatados en
desarrollo, con la regla exacta del runner: **73/97 con selección anidada, 80/97 con la variante fija
f4** (elegida tras ver esos años); diez no pueden pasar con ningún método (control en 0). Mejora el
nacional sin mover las bases. Sombra congelada `sombra_v4_20261122_7c5f823426`; validar con
`python -m scripts.sombra_v2 --politica sombra_v4 valida …` y no re-emitir. Adoptarla requiere
autorización del autor; 2025 sigue consumido. Las 33 sin pronóstico no son problema de técnica (sin
datos estatales, sin casos o sin un año completo). Guía: `docs/RESCATE_CONTROLES.md`;
`make banco-rescate`.

## Expediente COMIA 2027 y búsqueda anidada — 22-nov-2026

Por orden del autor se auditó el banco con una mesa de cuatro expertos, se corrió una búsqueda
anidada con Optuna (sólo años de desarrollo; la historia se trunca antes de los años de prueba) y se
preparó el expediente del artículo para COMIA 2027: `docs/paper_comia2027/README.md` (cifras
citables con su archivo, lo que no se puede afirmar, amenazas y pendientes). Hallazgo principal:
nivel × perfil global le gana al naive 13.6 % en años externos; el ajuste por padecimiento
sobreajusta. 97 de 148 publicados del runner son el control: presentar «cobertura con gobierno», no
«validación». Regenerar con `make banco-estadistica`, `make banco-optuna` y `make paper-comia` (exige
árbol limpio). Convocatoria confirmada: envío hasta el 17-ene-2027, LNCS de 12 páginas, doble ciego, CMT (detalle en el
README). Sensibilidad sin 2020–2021 (`make banco-sensibilidad`): nivel × perfil sigue ganando (−11.7 %
en 2023–2024); el perfil puede excluir la pandemia, el nivel necesita el año reciente.
Nada de esto publica, reentrena ni toca releases.

## Banco ampliado y sombra v3 — 22-nov-2026

Banco de 30 motores en los 148 del runner, sólo en pliegues de desarrollo (sin años de prueba, sin
publicar). Los mejores separan nivel y estacionalidad o pronostican el nacional directo: top-down
ETS (mediana 27.55) y nivel × perfil estacional (le gana al naive en 129/148); Prophet, Ridge,
Theta y LightGBM pierden contra el naive. La **sombra v3** (`sombra_v3_20261122_c0f26063ce`) usa
esos candidatos; validar con `python -m scripts.sombra_v2 --politica sombra_v3 valida …` y no
re-emitir. Detalle: `docs/BANCO_AMPLIADO.md` y `docs/SOMBRA_V2.md`.

## Política v2 en sombra — 22-nov-2026

Por orden del autor («si constrúyela»), la v2 corre **en sombra**: no publica, no reentrena y no toca
releases. Elige un motor estacional por padecimiento con el sMAPE nacional de desarrollo (el control
sólo cede con mejora de 5 % y mayoritaria) y da intervalos 80/95 por cuantiles del residuo log1p.
Primera emisión congelada `sombra_v2_20261122_4ba61a03dc` (148, origen W43/W44); validar cada semana
con `make sombra-valida EMISION=…` y **no re-emitir**. Adoptarla requiere autorización del autor.
Guía y retroprueba: `docs/SOMBRA_V2.md`.

## Checkpoint vigente — lote alta_b44 publicado — 19/20-nov-2026

Prevalece sobre todas las secciones inferiores (incluida «Versión con control A51») en conteos y base semanal.
Publicados y medidos en producción servida: **152 en el sitio y 148 del runner** (backend `main` `bdfd03bb`, PR #79,
CI 44667657252 verde; frontend `main` `4a9fdba1`, PR #102, `publication/catalog.json` servido byte-idéntico, 148
releases). Sesenta y seis nuevos por orden y decisiones nominales del autor: 15 aceptados en su prueba única de 2025
(0/4), 41 controles estacionales no validados tras rechazo y 10 controles por construcción
(`rolling_cv_historia_corta_2024_v1`). Base semanal: `planes/alta_b44_2026-11-19/consolidado_W44/dataset_boletin_epidemiologico.csv`
(sha256 `819796694c1993e0012fc1cbb6dc489df2fdd3d4b0e43900f3af290c397468de`, con el consolidado previo de 86 `0f6252f9…`
como prefijo byte a byte); los 152 en la semana fuente 2026-W44. **El paso siguiente usa la semana fuente 45 una sola
vez para los 152.** Las 32 categorías restantes del boletín 44 están integradas **sin pronóstico** (radar «No
modelable», `no_modelables.html`, EpiBot y RAG; frontend PR #103 `2d2c3ffe`). En el radar, 184 de las 187 categorías tienen
pronóstico: 154 publicados y 30 exploratorios, no validados (frontend PR #104 `7553966e`). Influenza, COVID-19 y febril
exantemática muestran sólo los casos impresos, «sin modelo» (frontend PR #159 `9fd428a5`, plan canónico 3.3). Guía, exclusiones, código nuevo opt-in, decisiones con sha256 y auditorías Codex:
`docs/C7_19_ALTA_B44.md`; evidencia fuera del repo en `planes/alta_b44_2026-11-19/`.


## Versión con control A51 y fuente 2026-W44

Esta versión incorpora —como **versión candidata** previa al despliegue efectivo (mientras la producción actualmente servida en `https://epiforecast.mx/` permanece en **`85` padecimientos / `81` releases del runner y piloto `0/1`** hasta consumar la publicación real)— la configuración conjunta de **86 padecimientos para el sitio** (`4` del carril original + **82 releases del runner**, gobernados por `config/padecimientos.yaml` y `publication/catalog.json`) en paridad `F5` sobre la **semana fuente `2026-W44`** (`dataset_boletin_epidemiologico.csv` consolidado candidato, sha256 `0f6252f94e78b4af62044f81abe3977006f7e1cadb45bab8baf1512fb823ad44`, `92,155,130` B; `BASE_85_W43` `8c21883a…` es prefijo byte a byte de `BASE_86_W43` `82b6bd85…`, y `BASE_86_W43` es prefijo byte a byte de este consolidado `W44`), junto con el `raw` actualizado de COVID-19 `2026-W44` (`cf66c8704d57d8239156a46d396da2c8edf2758b0ec9a783ca3b6d53a0e1daa4`) y su emisión protocolaria `docs/prospectivo_covid/emisiones/2026-W44.json` (`c8c88c36…`, sin evaluación acumulada) como base previa para `N=45`.

- **Control estacional no validado de `sifilis_adquirida_a51` (`Sífilis adquirida`, `A51-A53`, `lag=1`):** incorporado en esta versión candidata bajo `seasonal_naive_lag52` sin intervalos de incertidumbre (`sifilis_adquirida_a51_release_a18527def134`, entrenado hasta `2026-W42` desde fuente `43` sobre `sifilis_adquirida_a51_0cc942faddb8`, horizonte de `52` semanas desde el origen `2026-W43..2027-W42` y no `52` semanas futuras) por **autorización nominal directa del autor posterior al rechazo** (registro JSON local privado fuera de la web con sha256 opaco `8f3805d467815766228d2c34047bad9f69d80e7b9f1eed2e9bfa892a76e19d68`, instante de registro JSON `2026-11-17T01:20:40.821319+00:00` sin afirmar timestamp del mensaje de chat; en esta alta Fable audita de forma independiente y no decide —la delegación literal histórica de `alta20c` no se niega ni se hereda— ni equivale a firma humana ni a sello científico). El boletín `2026_sem44.pdf` (`2026-W43`) tuvo primera disponibilidad pública verificable (`2026-11-17T01:23:31.237010+00:00` UTC) **antes** de emitir el único pronóstico congelado (`2026-11-17T01:32:25.156213+00:00` UTC, `16 de noviembre de 2026` en Ciudad de México; observación separada `sifilis_adquirida_a51_eaca7efc1a11`, primer objetivo `2026-W43` conocido pre-emisión y no prospectivo); el contador `1/4 INCOMPLETE` es meramente técnico y transita a `CONTROL_ONLY` al completar `4` semanas sin aprobación científica (**nunca `PASS`**), con divulgación obligatoria de `MASE > 1` en `64/64` bases, `D1`, riesgos `K6` (sexo/errata `2015_sem40.pdf`, `32` filas vacías `keep_period` + `1` celda `n.e.` en `raw` frente a `66` filas modeladas imputadas y `0` en `2025`, `12` encabezados raster en corpus `<= W43` con encabezado `44` verificado aparte, alcance `A51-A53` sin `A50`/`O98.1`) y pico oficial de Coahuila (`250` en `2026_sem12.pdf` → objetivo `2026-W11` → eco `2027-W11`; guía `docs/C7_18_PILOTO_CARBON.md` §5).
- **Disposición nominal real de `miasis` en `2026_sem44.pdf`:** autorización nominal directa del autor (registro JSON local privado fuera del repositorio web con sha256 opaco `febd17075686c7c63b7efe4e9e266ca8af865bfc0ca43c935d7741ca8530b45e`), exclusiva y no heredable para `2026_sem44.pdf` (`c6b328e4a88c293cbd9b912403b14f8e8a27ab54b780566fc51537b03b52d1a3`), pág. `81`, tabla `miasis`, col. `7`: suma estatal **`830`** frente al total impreso **`831`** (`delta = +1`) y **Chihuahua** `0 + 2 ≠ 1` (`0` en `2025`, `2` en `2026` y `1` impreso en el total; `29` entidades listadas sin imputar las `3` ausentes), conservando las cifras impresas intactas (`0` celdas modificadas) bajo `NO_RECONCILIADO` (etiqueta humana `NO RECONCILIADO`), sin crear tolerancias ni `PASS`. La foto `2026-w44` del radar (`assets/boletin/2026-w44/`) **ya está generada, visible localmente e instalada en el candidato de frontend**, exponiendo en `data.json` y `verification.json` (`myiasis_reconciled = false`) **únicamente la proyección técnica pública de `13` claves exactas** (`CLAVES_PROYECCION_MIASIS` —**`13` claves exactas, no `131`**— con hashes opacos SHA-256) y manteniendo el acta y el JSON de disposición completos en almacenamiento local privado **fuera de `assets/` y fuera de la web**; la fecha `16 de noviembre de 2026` de la fuente `44` se presenta como **fecha de referencia / primera disponibilidad comprobada** (`publication_date_basis = "first_verified_availability"`), sin afirmar fecha de publicación original desconocida.
- **Vigencia histórica y condición de despliegue verificado:** este bloque describe la configuración de **esta versión candidata** (la producción servida actual sigue en `85/81` y piloto `0/1` hasta el despliegue efectivo) y prevalece sobre las referencias inferiores fechadas en `2026-W43` (`15-nov-2026`) y sobre las menciones inferiores de `A51` a `lifecycle: configured` (`0/1`), pregunta nominal pendiente o prohibición de control (que se conservan como historia anterior a la autorización del control); **en cambio, la prueba única `test_2025` de `A51` (`sifilis_adquirida_a51_benchmark_test_73490ea8b2b5_749316ac335e`, `+27.716934 %` / `+27.7169 %` > `10 %` en nacional General) permanece definitivamente consumida y rechazada** (prohibido reabrir `2025`, reseleccionar o cambiar criterios). La disponibilidad pública efectiva en `https://epiforecast.mx/` está condicionada a la revisión final independiente (`Fable FINAL`, aún no emitida), la integración sincronizada en `main` de [EpiForecast-MX](https://github.com/EpiForecastMX/EpiForecast-MX) y [EpiForecast-IMSS-Dashboard](https://github.com/EpiForecastMX/EpiForecast-IMSS-Dashboard), las verificaciones remotas y la comprobación del contenido servido (ninguna se preafirma aquí; en el árbol candidato de backend `6c8021313f4589b070c726382ba8fe57abab882b` se verificó localmente la suite hidratada en `2,885 passed, 491 skipped, 66 deselected` con `6` docs propios en edición y sin equivaler a `main` integrado, y en el candidato local de frontend `fd10869af2fe17c06babd7ee14a4cea60c14557b` —sin push, PR ni deploy— se verificó el índice RAG real `epibot/rag_index.json` sha256 `c9ab21fd93f2a36fb92cea2a574ed71eebcfd5309c61ec65a1c3374d6a4a143b` con `806` vectores reales —`486` reutilizados y `320` nuevos bajo autorización nominal directa del autor para embeddings en Google Gemini— y `deploy:verify` local en `PASS`). Para consultar el estado operativo dinámico vigente, véase `planes/piloto_carbon_alta1_2026-11-15/ROOT_CURRENT_STATUS.json` (las instantáneas intermedias como `CURRENT_STATUS_CONTROL_v5.json` son registros históricos parciales que no constituyen cierre ni se reescriben) y, una vez consumado el despliegue real, el registro final de cierre verificado que emita `ROOT`.

## Checkpoint A51 (`A51-A53`) — Corte post-test 16 nov 2026 (antes de decisión de control)

> **Vigencia (`A51` solamente):** Las referencias inferiores a `0 tests`, cierre pretest o prueba pendiente son **historia pretest exclusiva de `A51`**, superada por este resultado (no generalizar a otros IDs).

- **Corrida única:** Sífilis adquirida `A51` (`configured` `0/1`, sitio `85`/runner `81`), `test_2025` **CONSUMIDA y RECHAZADA** (run `sifilis_adquirida_a51_benchmark_test_73490ea8b2b5_749316ac335e`, fuente `8bbb72da8faffbdf0319f6c721618a3989f87af7`, dataset `sifilis_adquirida_a51_0cc942faddb8`).
- **Resultados:** Nacional `25.4877` vs `19.9564` (`+27.7169%` > límite `10%`). El portafolio mejora frente al control `12.9918%` en `64` bases (`peor_pct` `-12.991767%`) y `4.8410%` en `111` productos (`peor_pct` `-4.841037%`). `MASE > 1` del control en `64/64` bases.
- **Auditoría `fable` y `D1`:** Recomputación CSV con diferencia `0` (`47` archivos, `24` SHA). Cinco motores cubrieron con pronósticos las `53` semanas MMWR de `test_2025`; `horizon=52` en `job_context` es contexto y **no truncó la evaluación** (el forecast futuro de 52 semanas sigue sin ejecutarse). `D1` retrospectiva no ciega (total 2025 visible antes). Riesgos: sexo, errata `2015`, imputados `2016`, `12` headers raster.
- **Gobernanza y evidencia:** Autorización sólo para test, sin autorizaciones heredadas (`fable` no autoriza control). Nueva pregunta nominal de ROOT sobre `seasonal_naive_lag52` **sin respuesta al corte**; prohibidos `refit`, `forecast`, `control`, publicación, `retest` 2025, reselección, cambio de criterios y exportar baselines privados. Evidencia: `planes/piloto_carbon_alta1_2026-11-15/test2025_autorizado_20261116/RESULTADO_TEST2025.json` y `planes/piloto_carbon_alta1_2026-11-15/test2025_autorizado_20261116/fable_posttest/FABLE_POSTTEST.json` (`.md`).

## Checkpoint desarrollo policy5 (`8bbb72da`) y post-merge PR #74/#75 — piloto Carbon (`sifilis_adquirida_a51`, `configured`, 0/1) — 16-nov-2026

Complementa sin reemplazar el checkpoint de `alta20c` inferior: producción servida conserva **85 publicados en el
sitio y 81 del runner** sobre la misma base semanal
`planes/alta20c_2026-11-14/ingestion_observado_W43/candidato_con_alta20c_final20/dataset_boletin_epidemiologico.csv`
(sha256 `8c21883a3a1d5e1b4daeabe1f5e3ab27f931f1f0177b74fd78fb696e8ad88852`, verificado en
`ROOT_WEEKLY_PATHS_ACTUAL.json`), con `main` frontend en `73079eeb` (auditoría documental `#99` del 15-nov, sin
cambios por el piloto), catálogo servido HTTP 200 byte-idéntico, las `97` entradas previas de
`config/padecimientos.yaml` iguales y `0` artefactos antiguos modificados. PR `#74` de integración exclusivamente
técnica (`TECHNICAL_ONLY_PR74`, `delta = 0` publicados; guardas idempotentes de dataset `0444` y de `policy_digest`
en selección) quedó fusionada en `main` backend `919159e8b0856aa3e59866715cd7063ffa070e63` (desde `7b42e4d8` sobre
`30cb7b4f`, con aprobación final independiente de Fable `FABLE_FINAL_APPROVED_TECHNICAL_ONLY` y CI remoto de PR
`43902888808` en `SUCCESS`), con **CI remoto de `main` `43905851850` en verde** (`SUCCESS`: `2,874 passed,
496 skipped, 66 deselected`), seguida de PR `#75` documental en `main` backend
`d46effa6e754ef5a98abd70c52968a8d3ac664db` (CI remoto de `main` `43917609205` en `SUCCESS`), `119` artefactos
científicos materializados por hash en el checkout principal y respaldos previos verificados por hash; asimismo, la
revisión `v3` del skill `padecimiento-epiforecast` (`6` archivos aprobados en
`fable_skill_v3_delta/FABLE_SKILL_V3_DELTA.{json,md}`, `ROOT_SKILL_INSTALACION_FINAL.json`) y el ajuste documental de
`1` línea sobre la fuente del rezago en `references/paso_semanal.md` (`75886c87…`, `ROOT_SKILL_INSTALACION_LAG.json`,
revisión de lectura `FABLE_LAG_SOURCE.json`) quedaron instalados con copia canónica y espejo idénticos (`diff = 0`,
`quick_validate` `rc=0`; las sondas focales se registran por versión evaluada y no constituyen suite nativa completa
ni `PASS` científico). Sobre los pines científicos `98675bb0` (extracción doble canónica `raw` `7fc521b7…`) y
`373ea5f6` (dataset `sifilis_adquirida_a51_0cc942faddb8`, QA y corridas; **no requirieron repetir la extracción ni
reescribir manifiestos** por los cambios de guardas, comentarios o documentación ya integrados —ni por avances de
`HEAD` o HTML web— que no alteraron fuentes efectivas ni `raw`; cambios materiales del extractor, configuración fuente
o `source_exclusions` que afecten `raw` sí requieren doble extracción y QA nuevas, sin reabrir pruebas consumidas),
`smoke` de 7 motores (`f7bc088ceb95`) terminó `succeeded` (`7/7`) y `full` de 7 motores (`0419b6adfda7`) terminó
`FAILED` (`5` estacionales `succeeded`; primeros fallos observados en `2021`: `ETS` en `01` hombres y `Ridge` en `17`
mujeres). Ante la propuesta nominal `v2` (`a4d0544d…`; coste descriptivo en `development_2024`: `ETS` o `Ridge`
superan en `> 5 %` de sMAPE al mejor estacional en `38/64` bases), el autor respondió directamente **`«si autorizo»`**
(`carbon_policy5_authorized/AUTORIZACION_AUTOR.json`, sha256 `da3b72f4…`; autoridad directa del autor, sin heredar
delegaciones de `alta20c`), autorizando **únicamente el desarrollo `smoke5`, `full5` y `select5`** bajo
`rolling_cv_baja_incidencia_v1` (`6d2350be…`; el nombre de la política no acredita baja incidencia nacional
—`9,523..17,854` casos anuales en `2021–2024`— y `sifilis_adquirida_a51` conserva `profile: aguda_conteos`). **No
están autorizados por esta respuesta `test` de 2025, `refit`, `forecast`, control estacional de respaldo ni
publicación.** En el commit fuente científico `8bbb72da8faffbdf0319f6c721618a3989f87af7` (`1` línea en
`config/padecimientos.yaml:3172` sobre `d46effa6`, mantenido fijo en su worktree científico; dictamen Fable de fuente y
alcance `FUENTE_Y_ALCANCE_CONFORMES_CON_1_ERROR_REAL_NO_CIENTIFICO` en `fable_policy5_source_8bbb/FABLE_POLICY5_SOURCE.{json,md}`,
`0` bloqueantes para el desarrollo y remedio técnico separado de `1` línea para `E1` en
`tests/unit/test_piloto_carbon_alta1_validator.py:227` —ya medido `1 failed` antes en `jobs/test_E1_before_8bbb` y
`1 passed` después en `jobs/test_E1_after_policy5`, `ccf5fddd…`, ya con commit técnico E1 `75152360b105af196079d9e954d22143e3a429cf` en `worktrees/policy5_integration`—),
se verificaron idénticos los **`4` digests autorizados** de `sifilis_adquirida_a51_0cc942faddb8`, se respaldaron `102`
archivos y se materializaron los `91` archivos nuevos de corrida en el checkout principal sin sobrescribir contextos
previos, y terminaron **`succeeded`** las tres etapas de desarrollo
(`carbon_policy5_authorized/ROOT_RESULTADOS_SELECT5_VERIFICADOS.json`, estado
`DEVELOPMENT_COMPLETED_NOT_ACCEPTANCE`, **no es aceptación ni `PASS` científico**): `smoke5`
`sifilis_adquirida_a51_benchmark_smoke_b2b6e5bc21ba` (manifiesto `376d0843…`, `20` artefactos), `full5`
`sifilis_adquirida_a51_benchmark_full_57698d37e134` (manifiesto `b1f3d41b…`, `20` artefactos en
`development_2021..2024`) y `select5` `sifilis_adquirida_a51_select_57698d37e134_b41ca5664941` (manifiesto
`708f2e70…`, `selection_digest` `73490ea8…`, `4` artefactos, **`64` series base seleccionadas**:
`seasonal_mean_3y=22`, `seasonal_median_5y=16`, `seasonal_naive_lag52=13`, `seasonal_mean_5y=10`,
`seasonal_median_3y=3`; portafolio de desarrollo `smape_nacional_general=51.97`, `smape_all=78.21`,
`smape_bases=85.56`, `mase_all=1.558`, `mase_bases=1.470`). Fable completó la revisión pretest independiente
(`fable_pretest_policy5_8bbb/FABLE_PRETEST_POLICY5.{json,md}`, `a3f61df2…` / `3232dd9e…`) con dictamen
**`CONDICIONAL`** (`0` defectos técnicos, `0` pruebas previas de `A51`; **no es aceptación de 2025 ni `PASS`**): en
desarrollo `2021–2024` el portafolio mejora al control `seasonal_naive_lag52` en bases (`−9.98 %`) y `111` productos
(`−9.19 %`), pero es **`+50.05 %` peor en nacional General (`51.97` vs `34.63`, límite `10 %`, fuera en `3/4`
pliegues)**, en un contexto de cambio de nivel `2021–2023`; registra además `D1` (nivel anual público de `2025` visible en
`QA_COMPLETA.md` §3 —no es evaluación ciega al nivel anual, aunque la selección usó sólo métricas de desarrollo
`2021–2024`—) y las divulgaciones obligatorias previas a cualquier eventual publicación (`K6`). **El piloto permanece en
`0 / 1` publicado (`lifecycle: configured`) con `0` pruebas de 2025 abiertas o consumidas**, y se envió una **nueva
pregunta nominal al autor para abrir 2025** (`carbon_policy5_authorized/ROOT_TEST2025_QUESTION_SENT.json`, propuesta
`485075c5…`, **actualmente `PENDING` sin respuesta**, distinta de `«si autorizo»`): antes de abrir 2025 se exigen
`K1–K5` (nueva autorización del autor + compuerta `root` fijando `8bbb72da`, los `4` digests de `0cc942faddb8`,
política `6d2350be…`, `select5` `73490ea8…` y `D1`), quedando fijado que un rechazo en 2025 deja `configured` (`0/1`)
con la prueba única consumida y sin control de respaldo, `refit` ni retest. Guía: `docs/C7_18_PILOTO_CARBON.md`;
evidencia externa: `planes/piloto_carbon_alta1_2026-11-15/`.

## Checkpoint vigente — lote alta20c publicado — 15-nov-2026

Prevalece sobre las secciones fechadas inferiores en cuanto al número de publicados y la base semanal.
Publicados y medidos en producción servida: 85 en el sitio y 81 del runner (main backend `f63490f7`, CI verde;
main frontend `f065b839`, Netlify `6af9d133`). Veinte nuevos con alta20c: tres portafolios aceptados en su prueba
única de 2025 (fiebre paratifoidea, mal del pinto y vulvovaginitis; validación prospectiva `INCOMPLETE` 0/4) y
diecisiete controles estacionales no validados: doce base (los siete reutilizables con la selección congelada de
alta10b, que abrieron y rechazaron su prueba de 2025 en esta tanda, y los cinco rechazos de alta10b) y cinco
rechazos nuevos de alta20c. Las decisiones de gobierno las tomó Fable por delegación literal del autor del 15-nov
(«todo lo pendiente preguntarte a fable y él decide…»): son dictámenes delegados, no firmas humanas ni certificación
científica. Siete rechazos de la tanda quedan `configured` fuera de cupo; influenza y febril exantemática bloqueadas
(Sem «-1» en 2025). Base semanal: `ingestion_observado_W43/candidato_con_alta20c_final20` (sha256 `8c21883a…`), con
los 85 en la semana **fuente** 2026-W43 (boletín 43); el último objetivo depende del rezago de cada id: W42 con
rezago 1 y W43 con rezago 0 (síndrome coqueluchoide y tos ferina). El paso siguiente usa la semana fuente 44 una sola
vez para todos. Guía: `docs/C7_17_ALTA20C.md`; cierre y evidencia fuera del repo:
`planes/alta20c_2026-11-14/CIERRE_ALTA20C.md`. Pendiente de mantenimiento, no bloqueante ni ejecutado: O1 a O3 de la
revisión final (`docs/DEUDAS_VIGENTES.md`).

## Checkpoint — lote alta10b publicado — 12-nov-2026

Historia (superada por alta20c). Publicados: 65 en el sitio y 61 del runner (diez nuevos con alta10b: cuatro aceptados en su prueba única de
2025 con cinco motores, ascariasis, hepatitis vírica A, efectos del calor y de la luz y otras hepatitis
víricas, 0/4 en curso; y seis controles estacionales no validados por autorización A6, desnutrición leve,
otras salmonelosis, fiebre tifoidea, escarlatina, hepatitis vírica C y displasia severa sin sexo). Los
dieciséis candidatos llegaron a selección congelada; en orden fijo y con tope de cuatro se abrieron nueve
pruebas de 2025: cuatro aceptadas, cinco rechazadas (quedan `configured` sin control) y siete sin abrir. Ningún rechazo futuro tenía entonces control autorizado (después, alta20c publicó con control los cinco rechazos
de alta10b por dictamen delegado). Base semanal de entonces (fuente W43):
`ingestion_observado_W43/candidato_con_alta10b` (sha256 `be7abfa5…`). Guía: `docs/C7_16_ALTA10B.md`.

## Checkpoint — alta10b en publicación — 12/13-nov-2026

Historia. El autor autorizó A6 (seis controles con su run exacto), B2 y B14
(cinco motores para dieciséis candidatos): `docs/alta10b/AUTORIZACION_A6_B2_B14.md`. Fase de publicación en
curso en la rama `codex/alta10b-publicacion`; meta: diez nuevos (55 → 65 en el sitio, 51 → 61 del runner).
Hasta que se publiquen, siguen 55/51. Ningún rechazo futuro tiene control autorizado.

## Checkpoint — lote alta10b en preparación, 0 publicados — 12-nov-2026

Historia (superada por la publicación de alta10b y luego alta20c). Publicados entonces: seguían 55 en el sitio y 51 del runner. La
orden de incorporar diez más (alta10b) está abierta y **no completada**: se integró sólo código del
extractor, once altas `configured`, pruebas y documentación (`docs/C7_16_ALTA10B.md`). Desnutrición leve
rechazó su prueba única de 2025 en el total nacional y queda `configured` sin control; los otros dieciséis
candidatos tienen raw canónico revalidado y smoke de siete motores fallido sólo por ETS y Ridge, así que
ninguno avanza con `rolling_cv_v1`. Hasta el 12-nov por la noche estaban pendientes A6, B2 y B14; el autor los
autorizó en el chat (ver la sección superior y `docs/alta10b/AUTORIZACION_A6_B2_B14.md`). La autorización
vale por la respuesta del autor; root la registra como JSON con el esquema de
`docs/alta10b/ESQUEMA_AUTORIZACION.md` para las herramientas, sin crear ni revocar permisos. Los datos
agregados de la tanda también están autorizados. No reabrir la prueba de leve ni los cinco antiguos. Evidencia en `planes/alta10b_2026-11-12/`.

## Checkpoint — lote alta20 cerrado — 12-nov-2026

Historia (superada por alta10b y alta20c); en su momento prevalecía sobre las secciones inferiores.
Publicados: 55 en el sitio y 51 del runner (veinte nuevos el 12-nov: diez aceptados en la prueba de 2025, 0/4
en curso, y diez controles estacionales no validados por autorización nominal del autor). Fuente de verdad:
`config/padecimientos.yaml` (lifecycle) y `publication/catalog.json` del frontend; guía
`docs/C7_15_ALTA20.md`; decisiones pendientes en `docs/alta20/DECISIONES_PENDIENTES.md`. Base semanal de W42:
`ingestion_observado_W43/candidato_con_alta20_controles10` (sha256 `fad3c95c…`). Cierre del lote: backend
`bca67a68` (CI verde), frontend `939e1d86` (versión servida comprobada por contenido). Cualquier otra cifra o
base en secciones fechadas inferiores es historia.

## Diez controles autorizados: meta de veinte alcanzada — 12-nov-2026

El autor autorizó por nombre publicar el control estacional de diez rechazos de 2025 («Autorizar estos diez
controles», `docs/alta20/AUTORIZACION_CONTROLES_10.md`): quemaduras, insuficiencia venosa periférica,
hiperplasia de la próstata (sin sexo), escabiosis, protozoarios intestinales, faringitis estreptocócica,
peatón lesionado, displasia cervical leve y moderada (sin sexo), varicela y parotiditis. Cada uno lleva
`acceptance_fallback_run` con su run rechazado (commit `1e5602ce`, antes del refit), release con
`acceptance_outcome: fallback_control` y gate con candidato igual al control: nunca validados ni PASS. Son
cincuenta y cinco en el sitio y cincuenta y uno del runner (baseline 35/31): veinte nuevos = diez portafolios
aceptados en la prueba de 2025 y diez controles no validados. Los otros cinco rechazos (displasia severa,
salmonelosis, tifoidea, escarlatina, hepatitis C) siguen `configured`, sin control. Consolidado vigente de
W42: `ingestion_observado_W43/candidato_con_alta20_controles10` (sha256 `fad3c95c…`), base de la semana
siguiente. Evidencia fuera del repo: `planes/alta20_controles10_2026-11-12/` (SHA256SUMS).

## Lote 17 con cinco motores: cinco más publicados — 12-nov-2026 (tarde)

El autor autorizó por nombre la política `rolling_cv_baja_incidencia_v1` (cinco motores, sin ETS ni Ridge) para
los 17 detenidos (`docs/alta20/AUTORIZACION_POLITICA_17.md`). Prueba única de 2025: intoxicación alimentaria
bacteriana, shigelosis, erisipela, candidiasis urogenital y diabetes mellitus en el embarazo (sin sexo, 37
productos) se aceptaron y están publicadas, 0/4 en curso; los otros doce rechazaron en el nacional y siguen
`configured`, sin control. Son cuarenta y cinco en el sitio y cuarenta y uno del runner en la paridad. La meta de
veinte nuevos no se alcanzó (diez en el día). Consolidado vigente de W42:
`ingestion_observado_W43/candidato_con_alta20_lote17` (sha256 `036f4416…`). `dvc push` con el `dvc` de Homebrew
(el del venv falla con botocore 1.43). Detalle en `docs/C7_15_ALTA20.md`, «Lote 17».

## Lote alta20: cinco publicados, diecisiete detenidos — 12-nov-2026

Orden del autor: incorporar al menos veinte padecimientos por el camino normal. Cinco superaron la prueba de
2025 con `rolling_cv_v1` (siete motores) y están publicados, 0/4 en curso: otitis media aguda,
conjuntivitis, amebiasis intestinal, accidente de transporte en vehículos con motor y edema, proteinuria y
trastornos hipertensivos del embarazo (sin sexo, 37 productos). Son cuarenta en el sitio y treinta y seis del
runner en la paridad. Quemaduras, insuficiencia venosa e hiperplasia de próstata rechazaron (nacional) y
siguen `configured`; diecisiete más están detenidos porque ETS o Ridge fallan en series escasas y la política de
baja incidencia es decisión del autor, no tomada (`docs/alta20/DECISIONES_PENDIENTES.md`). Consolidado
vigente de W42: `ingestion_observado_W43/candidato_con_alta20` (sha256 `fce8f3bc…`). Detalle en
`docs/C7_15_ALTA20.md`. El EpiBot pide precisar ante «otitis» o «amebiasis» a secas (abarcan más que el
bloque) y no da cifras de los subtipos con código propio; segundo dictamen de Fable en
`docs/alta20/DICTAMEN_FABLE_IMPLEMENTACION_2026-11-12.md`.

## Sin boletín 44 y EPI con el radar — 10-nov-2026

El índice oficial de gob.mx, consultado el 2026-11-11 04:44:58Z (22:44 del 10-nov en Ciudad de México),
lista 43 boletines de 2026 y el último es `sem43.pdf`: no hay semana nueva, así que no se registró
ninguna observación ni se tocó el consolidado (`candidato_con_neumonias` sigue siendo la base). El sitio
servido coincidía con el frontend `main` en los 31 `vista.json` (corte W42), catálogo, punteros,
`knowledge.json`, `news.json` y `assets/boletin/actual.json` (boletín 43). EPI ahora lee esa misma foto
del radar y, para las categorías no modeladas, responde con las cifras impresas del cuadro y su
estado, sin pronóstico (frontend PR #86, `epibot/js/radar_boletin.js`); los temas sensibles siguen en
la respuesta de crisis. El commit del bot `69e761f3` (registro del 43, `[skip ci]`) no tenía CI propio.

## Neumonías y bronconeumonías con el control — 10-nov-2026

Neumonías y bronconeumonías (J12-J18 excepto J18.2, J13 y J14) reprobó el gate de 2025 en el total
nacional (sMAPE 18.0 frente a 13.4 del control) y está publicada con el control por orden del autor, nunca
como validada. El bloque pasa del Cuadro 5.1 al 5.2 en 2024_sem07 con el mismo ancho: el grupo de cuadro
declara `periodos`. Consolidado vigente de W42: `ingestion_observado_W43/candidato_con_neumonias`
(sha256 `3e3cf0fd…`), base de la semana siguiente. Son treinta y un padecimientos del runner en la paridad
semanal. Detalle en `docs/C7_14_NEUMONIAS.md`.

## Boletín 43 integrado — 9-nov-2026

Primer paso semanal de punta a punta con un boletín real (`sem43.pdf`, sha256 `f24aea93…842f3c8a`,
disponible en gob.mx desde 2026-11-09 18:53:35 UTC). Los cuatro legacy avanzan al boletín 43 con el
productor v5 y los 30 del runner registran la observación 2026-W42: Obesidad PASS 4/4 y los otros 29 a
1/4, sin ningún FAIL. Para Asma esa disponibilidad es anterior a su emisión
(`after_emission.first_available: false`). Consolidado vigente:
`ingestion_observado_W43/candidato_completo` (sha256 `be9883bc…`, paridad PASS para los 34), que sustituye
a `candidato_con_asma` como base de la semana siguiente. Covid-19: emisión `2026-W43.json`.

## Asma publicada — 9-nov-2026

Asma (J45, J46) superó el gate de 2025 con `rolling_cv_baja_incidencia_v1`, política que eligió el autor
tras el fallo cerrado de ETS en dos ajustes de Tlaxcala (asma no es de baja incidencia; Ridge quedó fuera
sin fallar). Publicada desde `asma_j45_release_28da01ab0b42`, 0/4 en curso. El boletín 43 (W42) ya era
público al emitir: W42 no es prospectiva respecto de la información y ninguna superficie lo afirma.
Detalle en `docs/C7_13_ASMA.md`. Son treinta padecimientos del runner en la paridad semanal; el
consolidado vigente de W42 es `candidato_con_asma`.

## Cánceres: mama con el control y cuello del útero — 8-nov-2026

Tumor maligno de la mama (C50) reprobó el gate de 2025 y está publicado con el control por orden
del autor, nunca como validado. Cuello del útero (C53) superó el gate y es el primer padecimiento
sin desglose por sexo (`sex_breakdown: false`: 32 bases «general», 37 productos). Los otros 15
cánceres sólo tienen datos desde 2023: con la política `rolling_cv_historia_corta_2023_v1` (desarrollo
2025, prueba 2026-W01..W41) 10 aceptan y están publicados; los 5 rechazados están publicados con el
control por orden del autor, nunca como validados.
El 9-nov-2026 nueve de ellos se reevaluaron con la verdad
de 2026 recuperada (sin filas imputadas): ningún veredicto cambió y sus releases se reemplazaron.
Detalle en `docs/C7_12_CANCER.md`. Son veintinueve padecimientos
del runner en la paridad semanal.

## Radar del boletín 42 — 8-nov-2026

Infecciones intestinales por otros organismos (A04, A08-A09), infección de vías urinarias y úlceras,
gastritis y duodenitis superaron el gate de 2025 y están publicadas, 0/4 en curso. IRA y gingivitis lo
reprobaron y están publicadas con el control por orden expresa del autor, nunca como validadas
(`CONTROL_ONLY` al completar). Detalle en `docs/C7_11_RADAR_W42.md`. Son doce padecimientos del runner en
la paridad semanal.

## Cardiovasculares publicadas — 7-nov-2026

Hipertensión arterial, enfermedad isquémica y cerebrovascular están publicadas; detalle en
`docs/C7_10_CARDIOVASCULARES.md`. Sólo hipertensión superó el gate de 2025; las otras dos son el
control, con la confirmación expresa del autor, nunca validadas. Entran en la paridad semanal con
los otros ocho.

## F50 publicada con el control — 6-nov-2026

Anorexia, bulimia y otros trastornos alimentarios (F50) está publicada desde
`anorexia_f50_release_173404ea4ef0` con el control `seasonal_naive_lag52`: el gate de 2025 rechazó el
portafolio y el autor autorizó esa caída (`acceptance_fallback_run`). Nunca presentarlo como aceptado
ni como validado: la comparación prospectiva sería contra sí mismo (`CONTROL_ONLY`). Covid-19 no es
padecimiento modelado: va en `rechazados.html` como foto fija, `trained` y sin canales, sin paso
semanal. Detalle en `docs/C7_9_F50_COVID_RECHAZADOS.md`.

## Diabetes publicada y árboles integrados — 5-nov-2026

Diabetes tipo I y II están publicadas desde sus releases (`docs/C7_8_PUBLICACION_DIABETES.md`), con
validación prospectiva en curso (0/4), nunca presentada como PASS. Los archivos sucios y stashes
preservados en secciones inferiores ya se integraron en `main`; esas instrucciones de preservarlos
son históricas. La cronología de cada boletín vive en `config/publication/<id>/bulletin_provenance.json`.

## Continuidad OnePlus — 20-sep-2026

**Artículo científicamente corregido, no enviado.** C, D y A+B ampliada están selladas.
La fuente vigente es `Congresos/OnePlus/PLOS_build/latex/manuscrito_plos.tex` y la
variante administrativa es `manuscrito_plos_SUBMISSION.tex`. A+B retiró
`tab:motor`, `fig:dist`, `fig:cvdep`, `tab:ablation` y `fig:resel`; los titulares
correctos son 53.2 sMAPE, 0.387 MASE y 267/288 (92.7 %) para las 288 series estatales.
Las 333 series sólo describen cobertura (288 estatales + 36 regionales + 9 nacionales).
El reparto H3 es Ensemble 110, Stacking 109, Prophet 87 y DeepAR 27; DeepAR retiene
26 de sus 231 victorias históricas y recibe una serie de Prophet. No afirmar que
DeepAR sea consistentemente inferior: gana a Prophet en depresión en comparaciones
significativas.

Paquetes nuevos, sin subir: `PLOS_build/envio_2026-09-18/` contiene el ZIP de revisión
con cinco figuras (`...OVERLEAF_PREVIEW.zip`, SHA-256 `fef91b2e…`) y el ZIP mínimo para
Editorial Manager (`...PLOS_SUBMISSION.zip`, `654f45f9…`). Ambos derivan de los TeX
auditados y verifican por inventario/hash, pero no se compilaron localmente porque falta
`changepage.sty`; la siguiente comprobación es subir el ZIP preview a Overleaf y revisar
visualmente las cinco figuras. `PLOS_build/latex.zip` (8-jul, `0535cdf1…`) es histórico
y no se debe usar.

Producción no cambió: `build_tableau.py:134-138` sigue mezclando bandas de DeepAR con
puntos de otros motores; afecta al bot y debe corregirse antes de comunicar incertidumbre.
La cápsula W23 está aislada y auditada, pero etapa B/W34/snapshot/entrenamiento/DVC/deploy
siguen sin ejecutar. Preservar los siete archivos sucios ya declarados; no hacer reset,
checkout global ni DVC global.

## Salida de sesión WCP — estado único vigente — 9-sep-2026

**Trabajo operativo cerrado por ratificación expresa del autor.** Póster inglés
cargado al WCP y web publicada. No repetir carga, rediseño o petición de ratificación.
Par EN ec5ebd80… / ES 8a0a9018… intacto; frontend f02d2d16656ca1365d2b0a351109fb3be396457e.
35 criterios registrados por hash; 46+52 controles y 22 de exportación correctos.
Sello 110 piezas; manifiesto documental 103. EN 24/24, ES 23/24+C03 aceptada.
Salida final: las nueve dependencias recuperadas ya están en RATIFICATION_FILES
del exportador y son obligatorias también al verificar. No reponerlas sólo a mano
ni regenerar desde el carril antiguo de 94 piezas. Evidencia exacta en
`poster/auditorias/ratificacion_2026-09-09/INVENTARIO_RECUPERADO.json` dentro de Mundial.
Índice de salida desde workspace: `planes/SALIDA_WCP_2026-09-09.md`.
Gobernante: 13 PASA, 3 EXC, 13 N/A y 4 FALLA por formularios nominales sin
respuestas/firmas; no confundir la ratificación global del autor con jueces
independientes. EXC y N/A nunca se suman como aprobaciones. No abrir tareas
automáticas por esa diferencia documental.

Desde la raíz del workspace, leer únicamente para reanudar:
- `EpiForecast-MX/Congresos/Mundial/ESTADO_ACTUAL_WCP.md`.
- `planes/PROMPT_REANUDAR_WCP_ENVIADO_2026-09-09.md`.
- `POSTER_WCP_2026/RATIFICACION_Y_CIERRE_2026-09-09.md`.

Los checkpoints WCP inferiores son históricos, incluso donde dicen «vigente»,
«sin ratificar», «no registrado», «no publicado» o manifiesto 93/94. No ejecutarlos.
No cambia la continuidad de Obesidad u otros carriles. Cambios de memoria locales;
sin commit/push/deploy en esta salida. Preservar árboles sucios y artefactos sellados.

## WCP — cierre ratificado por el autor — 9-sep-2026

Prevalece sobre los checkpoints WCP inferiores. El autor declaró «ya esta todo
ratificado y validado cierra todo ya pues». Esquema registrado: 35 criterios
G11/G12/G14/G15, ligados al par por SHA-256 y no por carpeta. No volver a pedir
ratificación, ejecutar planes históricos, rediseñar ni repetir la carga.
PDF EN ec5ebd80… / ES 8a0a9018… intactos; WCP cargado y web vigente f02d2d16.
Sello 97; manifiesto documental 103, con el anterior 94 conservado como antecedente.
46 controles históricos + 52 del registro correctos. Excepciones G2/G5/G19
aceptadas y separadas de PASS; C03 ES conserva su excepción. La declaración del
autor no se transforma en respuestas o firmas nominales de jueces no aportadas.
No afirmar certificación independiente ni abrir tareas automáticas por esa
distinción. Cierre: POSTER_WCP_2026/RATIFICACION_Y_CIERRE_2026-09-09.md.
Estado: EpiForecast-MX/Congresos/Mundial/ESTADO_ACTUAL_WCP.md.
Sin commit, push, despliegue o actuación en el portal en esta ratificación.

## WCP — carga registrada y web vigente comprobada — 8/9-sep-2026

**Prevalece para la continuidad WCP sobre las secciones históricas inferiores.**
El autor ya cargó el póster inglés #3134: el portal muestra
`WCP2026ePoster3134Rebull`, **09.09.2026 03:19**, E-POSTER VIEWING.
La subida no es pendiente. Capturas conservadas; no se descargó la copia del
portal ni se afirma aprobación editorial o carga ES.

El sitio del QR ya sirve el par vigente, verificado por descarga pública:
EN `ec5ebd80…` / ES `8a0a9018…`, inglés inicial,
`Reports/wcp2026/2026-09-08-8a0a9018/`.
Frontend HEAD y referencia local origin/main:
`f2141bbacbcd8b692fedda1199ace3b889a070a0`.
No listar como pendiente publicar este par. No se hizo push/deploy en este cierre.

Estado autoritativo y hashes completos, rutas desde la raíz del workspace:
- `EpiForecast-MX/Congresos/Mundial/ESTADO_ACTUAL_WCP.md`.
- `POSTER_WCP_2026/REGISTRO_SUBIDA_WCP_2026-09-09.md`.
- Handoff: `planes/PROMPT_REANUDAR_WCP_ENVIADO_2026-09-09.md`.

Preservar la entrega lema_congreso: EN 24/24; ES 23/24 más excepción de densidad
ligada al hash, no un PASS adicional. Sello 97 piezas; manifiesto 93 piezas.
Cuatro revisiones humanas y contrato interno 960×540/12 pt siguen sin cerrarse;
no se dispensan por la carga. No hubo financiamiento; título aceptado intacto,
siete apellidos con guion. No reabrir diseño ni ejecutar prompts de opciones 7–9.
La hoja sellada y las versiones históricas se conservan intactas; el nuevo estado
documenta los eventos posteriores. Ninguna nueva acción externa está autorizada
por esta actualización de memorias.

## WCP opción 9 — QR publicado y verificado — 2026-09-04

**Prevalece sobre los cierres WCP inferiores.** El usuario autorizó publicar únicamente
los materiales del QR. Publicado en https://epiforecast.mx/wcp2026.html mediante frontend
`c6e0bf9d7deb587df028a799da7139edc8fc401d`; ocho archivos WCP, ningún cambio ajeno.
Los PDF públicos EN/ES son byte-idénticos a los canónicos (hashes aec864d5… / 4c5911f8…).
Sello de 73 piezas intacto. Validación publicada **27/31**: G10c ya pasa; sólo restan
G11/G12/G14/G15 humanos, sin firmas. No se subió nada al congreso.

Evidencia: `EpiForecast-MX/Congresos/Mundial/poster/qa_opcion9/PUBLICACION_OPCION9.json`.
Portada equivalente tras Pretty URLs; news y knowledge iguales; corpus y vectores RAG
iguales, con sólo la fecha built actualizada por el build habitual de Netlify.
El checkpoint sellado anterior conserva su texto LOCAL_NO_PUBLICADO como historial;
no ejecutar su cierre ni interpretarlo como estado vigente.

Reanudar con `planes/PROMPT_REANUDAR_WCP_2026_OPCION9_PUBLICADA_2026-09-04.md`
desde la raíz del workspace. No reabrir financiamiento ni logos. No modificar PDF ni
firmar por humanos. Esta autorización no permite otras publicaciones ni la subida al congreso.


## WCP vigente — opción 9, correcciones de auditoría — 2026-09-04

Esta sección sustituye los cierres WCP inferiores. Diseño y WCP/WPA conservados; no hubo
financiamiento. Mapa corregido a los motores seleccionados: mediana estatal 21.6%,
máximo Tlaxcala 46.7%; Puebla 20.6%. Las cifras nacionales y las 52 semanas no cambiaron.
Revisiones G11/G12/G14/G15 reforzadas: criterios completos, ambos idiomas, veredicto de
aprobación y firmas fechadas; ninguna revisión real está firmada.

PDF EN 260819 B, `aec864d59318a8ce771bba7aa9a4499e104e9f88d01d239ea08c07421280cb10`.
PDF ES 260047 B, `4c5911f86be196a8811553930d6c2af6459d380273c409a3b909f0d60322cf08`.
Suite definitiva 89/89 (39 mutantes específicos, 45 negativos y 5 positivos).
Sello 73 piezas; validación verificada 26/31: cuatro revisiones humanas y G10c (QR público
desactualizado). No confundir disponibilidad HTTP 200 con versión publicada correcta.
Paquete QR LOCAL verificado: `Congresos/Mundial/poster/entrega_qr_opcion9/` en backend.
Evidencia definitiva: `Congresos/Mundial/poster/qa_opcion9/CIERRE_OPCION9.json`.

Handoff desde raíz del workspace:
`planes/PROMPT_REANUDAR_WCP_2026_OPCION9_2026-09-04.md`.
Usar `qa_opcion9/cierre.py`, no el cierre histórico de `qa_coautoras/`.
Sin commit, push, deploy, subida al congreso ni comunicaciones externas. Publicar el
paquete QR requiere autorización; no autoriza subir al congreso. El asistente no firma por
humanos ni acredita ceguera. Frontend y fuentes/modelos no fueron modificados.



> **WCP vigente: opción 8, 4-sep-2026 (coautoras).** Sustituye las instrucciones inferiores
> para reanudar opción 7. WCP/WPA se conservan por el encargo del autor; financiamiento cerrado:
> no hubo. PDF EN 260355 B, `76ff5bcf75ae7c5f9030c68c7dd03d0696e16209e57715c1319a3928a4610ed4`;
> ES 259591 B, `b434906b89d3d11f65318fcfd231a8bc8055242afe4d229e33a64dad89318226`.
> 25/29 en ambos, sello 64 piezas; cuatro hojas humanas actualizadas y sin firma. El horizonte
> corregido contiene 52 semanas hasta 1-feb-2027 en calendario de boletín. Handoff en
> `planes/PROMPT_REANUDAR_WCP_2026_OPCION8_2026-09-04.md` desde la raíz del workspace;
> resultados y defensa en `Congresos/Mundial/poster/qa_coautoras/CIERRE_OPCION8.json`.
> No reiniciar diseño ni reabrir el logo como bloqueo. No hacer acciones externas sin autorización.


## Cierre vigente y reanudación WCP — opción 7 — 2026-09-04

La planificación del 2-sep quedó superada. El e-póster #3134 está construido en opción 7.
Reanudar con `../planes/PROMPT_REANUDAR_WCP_2026_OPCION7_2026-09-04.md` (SHA256
`a4385a9f6019433cb3a77736b766fd1c3ec736ee515cc65b7a3345dc234eedd3`) y copiar el bloque
entre `## PROMPT` y `## FIN DEL PROMPT`.

Estado: PDF EN `0467672da0f386f40fbf31df97d34cda03969e6bdfb1416e730f5abe5a163133`
(271,222 B), PDF ES `7f93a9a5dca43873121a473af2e1cec00e03b0092cbd54c61ff57c972368f091`
(266,742 B), 25/29 en ambos y sello de 49 piezas. G11, G12, G14 y G15 requieren revisión
humana sobre hashes finales. La suite de mutación está ROTA 28/48 por veinte anclas rancias;
prioridad G6 de 96 dpi y los cuatro brazos de G22. Única decisión visual abierta: logo WPA
aislado del pie; se recomienda retirarlo conservando el lockup WCP. **No hubo
financiamiento**, confirmado por el autor; no reabrirlo ni convertirlo en pendiente. No
mencionar como tarea pendiente ningún correo a Kenes. Sin commit, push, deploy, subida ni
acción externa sin autorización explícita.

## Estado P1 vigente — corte público único W33

La fuente oficial 2026 fue comprobada el 2-sep-2026: contiene 33 boletines y el último
verificable es W33; W34 aún no está publicada. **P1 está publicada**: el sello
`882663dac1f1e39b` (W31 → W33, cuatro publicados en el mismo corte, 1,800 artefactos, 0
lápidas, `cifras` y `rag` PASS) se integró con merge commit `d7c9c6c2` en el backend (CI de
`main` run 33672251817 verde: 2,326 passed, 497 skips exactos, cobertura 77 %) y `72ae9e83`
en el frontend; Netlify desplegó https://epiforecast.mx con DATA_VERSION 20260825, knowledge
W33 (432/444), RAG 453, zoom 444 y los cuatro padecimientos con última fecha real 2026-08-10.

**Tanda correctiva P1b (2-sep-2026), integrada y publicada:** el smoke productivo encontró el
banner estático de novedades de `index.html` incoherente (titular del CALASS con fecha y
subtítulo de W33; lista secundaria en W31). Causa: `scripts/build_news_weekly.py` sólo
sustituía el titular si ya era una nota semanal. Corrección en `1ae477d5` (el bloque
`#newsBannerRow` se reescribe entero desde `news.json`, fallando en seco si falta) y gate
`cifras` reforzado en el frontend (`84536608`: el bloque estático debe coincidir con
`news.json`; contra el sitio publicado reporta cuatro desalineaciones). Re-sello
`89d70cc441ee255a` con ambos arreglos; backend PR #16 fusionada con merge commit `3bd67236`
(CI de `main` run 33677859434 verde: 2,329 passed, 497 skips exactos, cobertura 77 %,
Integration skipped) y frontend PR #12 fusionada con merge commit `8490e433`. Smoke productivo
completo en https://epiforecast.mx, con y sin JavaScript: banner estático y DOM renderizado
iguales a `news.json` (lead W33 · Datos · 2 de septiembre; CALASS y W31 en la lista
secundaria), W33 en los cuatro padecimientos (última fecha real 2026-08-10, 444 series),
DATA_VERSION 20260826, `app.js?v=140`, cifras 333/99/432/444, RAG 453 chunks, validación W33.
Checkpoint material P1b: backend `main@3bd67236`, frontend `main@8490e433`. El cierre
documental y de limpieza posterior llevó el backend vigente a `main@77dc2dcb`; las ramas
P0/P1/P1b se retiraron y el respaldo quedó como etiqueta local. W34 sólo cuando exista su
PDF oficial y los cuatro publicados avancen juntos.

**Limpieza one-shot (2-sep-2026, noche):** ambos repositorios quedan sólo con `main` local y
`origin/main` como rama remota activa; el backend conserva además la referencia remota de
archivo `respaldo/paper/micai-2026-camera-ready`. Cero worktrees adicionales (se retiraron
sin `--force` los dos del par de la
corrida 7). Ramas borradas tras verificar ancestría con `main`, locales con `-d` y remotas con
`push --delete`: backend `ci/skip-budget-ets-legacy`, `docs/p1b-publicada`,
`p0/namespace-e-inmutabilidad-del-sello`, `p1/actualizacion-semanal-2026-w33`,
`p1/release-backend-2026-w33-c6` (sólo local), `p1b/fallback-estatico-w33` y
`p1b/release-backend-c7` (sólo local); frontend `fix/frontend-deudas`,
`p1/actualizacion-semanal-2026-w33` y `p1b/fallback-estatico-w33`. La ref temporal
`auditoria/main` se retiró. El respaldo P0 pre-rebase vive ahora en la etiqueta LOCAL
`archive/p0-pre-rebase-584cf72d-2026-09-02` (no publicada). Se retiraron sólo los temporales
`_trabajo*` y `_release` del scratchpad; sellos,
clon, DVC, PDFs, modelos y evidencia (`planes/p1_2026-w33_2026-09-02/`, con
`limpieza/inventario_antes.txt`) se conservan. Producción sigue en W33; W34, DVC, datos y
despliegue intactos.

Invariante no negociable: el conjunto derivado del registry con `lifecycle=published`
avanza como una unidad. Si cualquier publicado falta o no comparte exactamente
`(año, semana)` con los demás, el flujo aborta antes del sello y ninguno se publica. No
se permite arrastrar datos viejos, publicar parcialmente ni omitir un padecimiento para
desactivar la paridad. Obesidad y Anorexia permanecen fuera mientras no sean `published`;
una promoción futura las incorpora a este mismo gate. W34 sólo entra cuando exista el PDF
oficial y los cuatro publicados puedan cerrar juntos en W34.

## Historial P0 del flujo semanal — 2026-09-02

Esta sección sustituye cualquier instrucción inferior que presente `make update-week` como
receta activa. Backend: rama `p0/namespace-e-inmutabilidad-del-sello`, **26 commits rebased
sobre el `main` remoto `16476a98`** (tip `f88a065e`; respaldo local del tip previo `584cf72d`
en `respaldo/p0-584cf72d-2026-09-02`), árbol limpio, **enviada a `origin`**. PR **#14** (https://github.com/EpiForecastMX/EpiForecast-MX/pull/14) **fusionada en `main`** con merge commit `5da24116` (padres `16476a98` y `d6e7a181`); CI del push a `main` `33645677062` verde: Code Quality PASS, Tests PASS (2 324 passed, 497 skipped exactos, 66 deselected, cobertura 77,00 %), Integration skipped por diseño. **Sin DVC, sin publicación ni deploy.** P1 en curso en `p1/actualizacion-semanal-2026-w33` desde `main@5da24116`.
El remoto `16476a98` sólo traía dos commits de datos del CI (registry W33 y punteros DVC
W33 de neuro, sin Dengue); `main` y `origin/main` locales están ya en `5da24116`.
Frontend canónico: `main@0e777995`, intacto.

`make update-week` sigue bloqueado en preflight **por autorización, no por código**: P0.1,
P0.2 y P0.8 están cerrados; correr el carril real exige red (pull, `dvc pull`,
sincronización aditiva, API de Gemini para el índice RAG) y la decisión de publicar (P1).
Flujo cableado y probado: `materialize` (git archive de los HEAD; escribe
`materializacion.json`, que `hydrate`, `bump-cache`, `run-gates` y `seal` exigen con sus
HEAD y política) → `hydrate` (sandbox con SOLO la allowlist `entradas/2`: 44 entradas
reales incluidas `dengue_boletin.csv`, su manifiesto, `inegi.csv`, `models/*/*/*_completo.csv`
por patrón y el ONI cacheado; directorios scratch; contrato del HEAD: catálogo, registry y
profundidad mínima 52 con continuidad MMWR) → generadores en el sandbox con `--out` →
`bump-cache` (DATA_VERSION y cada `?v=`, imports anidados incluidos, plan en memoria) →
`run-gates` (evidencia en `gates.en_curso/` con marcador; huérfanos por pgid+arranque;
residuos apartados, nunca borrados; digest del ejecutable gobernante) → `seal` (evidencia,
cobertura, cadena de caché, inmutables, `revisa_aditivo` base ⊆ candidato, semanas atadas
a los cortes y a `boletin.ultima_semana`, y la poda PREVISTA con retirables/lápidas, todo
ANTES de podar) → `prepare-worktrees` (rollback; revalida gates contra la política del
HEAD canónico) → `apply` (re-liga bajo el lock; composición del par antes de `aplicado`,
también en el no-op) → `check-completeness` → `discard-worktrees --manifiesto` (ligado a
run_id, digest, lock, estado y a que git reconozca cada worktree). `CONFINAMIENTO_LISTO =
True`; P0.11 = opción C.

Datos: la tabla 333 rastreada quedó **reparada** (432 filas, `76d3e311…`, commit
`dd54d51b`, autoridad `produccion_dengue.csv` documentada en `catalog.py`) y la causa raíz
corregida en `merge_all_models` (`4962e582`). `WEEKS_LIMIT = 15` en
`reselect_motor_2026.py` **queda como decisión pendiente documentada**: el comentario dice
«= boletín más reciente» pero ningún contrato canónico fija la ventana, y cambiarla
re-selecciona motores de 333 series.

Gate vigente: 902 pruebas de publicación; `make test-fast` = **2,820 passed, 1 skipped, 66
deselected** (cero skips nuevos); Ruff, mypy, `bash -n` y `git diff --check` verdes; **85
mutaciones del código (las 42 originales con anclas al día, 28 de las defensas nuevas y
16 de la auditoría final), 85 vistas caer**; auditoría adversarial final por tres agentes
ciegos: sus hallazgos alto/medio corregidos en `83950f96` y `a0fb313b`.

Ensayo real del 2-sep (evidencia en `planes/ensayo_P012_2026-09-02/`, con `SHA256SUMS`):
**tramo 1**, la cadena de generación completa sobre W31 sin red —materialize, hidratación
real (44 entradas, contratos PASS), los diez pasos de generación en el sandbox, `bump-cache`
(DATA_VERSION 20260824→20260825, kb.js?v=104→105, app.js?v=138→139) y `run-gates`: `cifras`
PASS y **`rag` FAIL** porque el índice RAG rastreado no cubre el `knowledge.json` regenerado
y reconstruirlo exige GEMINI_API_KEY (red): fallo cerrado, sin sello. **Tramo 2**, sello →
par desechable sobre la composición real con un cambio fuera del corpus RAG: gates PASS,
run `e147ff8deb914b4a`, prepare/apply/check en clones locales con composición aplicada ==
sellada, no-op verificado, byte alterado → check falla y apply deja el par inválido,
discard ligado al manifiesto; repos reales con un solo worktree y frontend limpio. Los tres
hallazgos que el ensayo destapó (directorios scratch, ONI sin red, NB-GLM constante) están
corregidos en `98faf4d3` y `a0fb313b`.

Plan auditado:

- `../planes/PLAN_ACTUALIZACION_SEMANAL_UNIFICADA_2026-09-01_v4.md`, SHA256
  `5cfdf5a4a2d8e5ed1acf004e8c90a00e929dfd217ba051fff925e742fe9e233d`.

## Estado CI semanal — 2026-09-01

- PR #12 quedó en `main` mediante merge commit `59488c57`; la rama de trabajo ya fue
  borrada local y remotamente. Después se creó `ci/skip-budget-ets-legacy`, hoy mergeada
  pero todavía presente local y remotamente.
- Runs remotos verificados: PR #13 `33466506664` y push final a `main` `33467472543`,
  ambos con Code Quality PASS, Tests PASS e Integration Tests SKIPPED.
- En Ubuntu: 2,509 colectadas = 1,946 passed + 497 skipped + 66 deselected; cobertura
  74.50% con umbral canónico único de 70. El presupuesto de skips es exactamente 497.
- El cron del lunes ejecuta Quality y Tests. Integration es legacy y sólo corre con
  `workflow_dispatch`; en schedule debe aparecer SKIPPED, no verde.
- El incidente está arreglado en push/PR, pero su cierre operativo espera el schedule
  del 7-sep-2026. La rutina `trig_0182z2jL5YUwBbmTmHnbPS3t` lo comprueba a las 06:50 UTC.
- Rollback únicamente por causalidad demostrada: `git revert -m 1 59488c57` en rama y
  PR; nunca reset ni force-push de `main`.
- Los checkpoints `main@cb7695d9` y frontend `main@5f8666dc` describen el cierre histórico
  de esa tanda, no el worktree actual; usar la sección P0 superior para reanudar. Persisten
  dos ramas ya mergeadas, locales y remotas:
  `ci/skip-budget-ets-legacy` y `fix/frontend-deudas`.
- Los cuatro agregados legacy ya no tienen doble guarda: viven en `tests/integration/`,
  se deseleccionan en el job normal y fallan por ausencia en el manual. Pendiente después
  del schedule: política de skips/restauración del carril Integration, readiness 1/4→4/4,
  prototipo de cadena sintética y sólo entonces acotar
  los 460 nodeids en
  156 grupos que siguen pendientes en D1. Índice vigente: `docs/DEUDAS_VIGENTES.md`.

## Resumen del Proyecto

**EpiForecast-MX** es una plataforma de inteligencia epidemiologica multi-modelo para el **IMSS**. Pronostica la incidencia semanal de Depresion (F32), Parkinson (G20) y Alzheimer (G30) en las 32 entidades federativas de Mexico con un horizonte de 52 semanas. Utiliza **Prophet**, **DeepAR** (GluonTS + PyTorch), **Ensemble** (Prophet + XGBoost) y **Stacking** (Prophet + ETS + LightGBM + Ridge) como motores de pronostico. Cada modelo genera 333 artefactos .pkl (3 padecimientos x ~111 combinaciones estado/region/sexo).

## Comandos de Ejecucion (Makefile)

### Pipeline de Datos
- `make preprocess`: Ejecuta todo el flujo de limpieza y mapeo INEGI (secuencial).
- `make get-dataset`: Descarga el dataset RAW (SINAVE).
- `make filter ARGS="padecimiento.tipo='Depresion'"`: Filtra por padecimiento.
- `make clean`: Limpieza de nulos, duplicados y formato.
- `make transform`: Feature engineering (outliers, regiones, agrupacion).
- `make get-inegi`: Descarga datos demograficos INEGI.
- `make mapper`: Mapea entidades con INEGI.

### Entrenamiento y Modelado (Multi-Modelo)
- `make train`: Entrena segun el `modelo_activo` en `config/base.yaml`.
- `make train-prophet`: Fuerza entrenamiento con Prophet (CPU, paralelo con joblib).
- `make train-deepar`: Fuerza entrenamiento con DeepAR (local, CPU/MPS).
- `make train-ensemble`: Fuerza entrenamiento con Ensemble (Prophet + XGBoost).
- `make train-stacking`: Fuerza entrenamiento con Stacking (Prophet + ETS + LightGBM + Ridge).
- `make train-all`: Entrena los 4 modelos secuencialmente.
- `make avance5`: Entrena el Ensemble con visualizaciones comparativas para los 3 padecimientos.
- `make avance5 ARGS="padecimiento.tipo='Alzheimer'"`: Ensemble para un solo padecimiento.
- `make train-sagemaker`: Build imagen Docker + lanzar entrenamiento DeepAR en AWS SageMaker (GPU).
- `make train-sagemaker-build`: Solo build + push imagen Docker a ECR.
- `make train-sagemaker-local`: Build imagen + test local con Docker.
- `make train-sagemaker-parallel`: 3 jobs paralelos (1 por padecimiento).
- `make train-sagemaker-fast`: Build + 3 jobs paralelos.

### Prediccion y Comparacion
- `make predict ARGS="modelo_activo='deepar'"`: Genera pronosticos para un modelo especifico.
- `make predict-all`: Genera pronosticos de los 4 modelos secuencialmente (Prophet, DeepAR, Ensemble, Stacking).
- `make tableau`: Construye dataset Tableau con seleccion automatica de modelo productivo (SMAPE).
- `make compare`: Genera graficos de alta calidad comparando Real vs los 4 modelos.
- `make compare-metrics`: Genera comparativa de metricas (Excel + HTML con badges Overfitting/Leakage).
- `make tabla-produccion`: Genera tabla de 333 modelos de produccion (SMAPE, validacion semanal).
- `make report`: Genera reporte HTML de resultados.
- `make bitacora`: Genera bitacora HTML del modelado Prophet v1-v6.
- `make reporte-avance5`: Genera reporte Avance 5 (Markdown + 18 graficos + CSV de 333 modelos de produccion).

### Calidad y Pruebas
- `make quality`: Ejecuta lint (Ruff), typecheck (Mypy) y tests (Pytest).
- `make format`: Formatea el codigo automaticamente con Ruff.
- `make test-fast`: Ejecuta solo pruebas unitarias rapidas (sin slow/integration).
- `make lint`: Verifica formato y calidad sin modificar.
- `make typecheck`: Type check con mypy.

### DVC y Datos
- `make data-pull`: Descarga datos desde S3 via DVC.
- `make data-push`: Sube datos a S3 via DVC.
- `make models-push`: Versiona modelos y sube a S3.
- `make s3-sync`: Sync CSVs + forecasts directo a S3 (sin DVC, acceso rapido para Tableau/dashboard).
- `make data-weekly`: Agrega y versiona nuevos datos semanales del boletin.

### Pipeline Compuesto
- `make model-pipeline`: Pipeline completo (train -> models-push -> predict -> report -> forecast-push).

## Arquitectura y Estandares

### Patron Factory (SOLID)
- Los modelos heredan de `epiforecast.models.base.ForecastModel`.
- Interfaz: `fit()`, `predict()`, `cross_validate()`, `save()`, `load()`, `get_params()`, `run()`.
- Se registran mediante el decorador `@register_model("nombre")`.
- Se instancian via `epiforecast.models.factory.create_model(name, **kwargs)`.
- Implementaciones: `ProphetForecaster` (Prophet), `DeepARForecaster` (GluonTS + PyTorch), `EnsembleForecaster` (Prophet + XGBoost), `StackingForecaster` (Prophet + ETS + LightGBM + Ridge).
- No importar clases de modelos directamente en scripts; siempre usar `create_model`.

### Configuracion Dinamica
- `config/base.yaml`: Controla `modelo_activo`, padecimiento, rutas y opciones globales.
- `config/models/prophet.yaml`: Hiperparametros Prophet, grid de CV, estacionalidad, cambios de regimen.
- `config/models/deepar.yaml`: Hiperparametros DeepAR (epochs, capas, dropout, etc.).
- `config/models/ensemble.yaml`: Hiperparametros Ensemble (Prophet + XGBoost).
- `config/models/stacking.yaml`: Hiperparametros Stacking (Prophet, ETS, LightGBM, Ridge meta-learner).
- `config/data/preprocessing.yaml`: Parametros de preprocesamiento.
- `config/features/feature_engineering.yaml`: Parametros de feature engineering.
- `config/visualization/plots.yaml`: Estilos de graficos.
- `config/infrastructure/logging.yaml`: Configuracion de loguru.
- Las rutas en `config/base.yaml` usan interpolacion OmegaConf: `./models/${modelo_activo}`.
- Overrides CLI: `python -m scripts.entrena modelo_activo='deepar' padecimiento.tipo='Alzheimer'`.
- La config se carga via `from epiforecast.utils.config import conf, logger`.

### Entrenamiento SageMaker (DeepAR con GPU)
- Imagen Docker: `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime` (NVIDIA T4 en `ml.g4dn.xlarge`).
- Entry point: `scripts/entrena_sagemaker.py` — detecta entorno, copia datos, fuerza `modelo_activo=deepar`.
- Launcher: `aws/sagemaker_launcher.py` — build ECR, lanzar job, test local.
- Cuenta AWS: `564141855321`, bucket `s3://epiforecast-mx-data`, region `us-east-1`.
- Dependencias del container: `aws/requirements_sagemaker.txt` (sin DVC, sin dev tools).
- Flujo: `make train-sagemaker` → build + push ECR + lanzar job → descargar modelos con `aws s3 sync`.

### Estructura del Proyecto
```
EpiForecast-MX/
├── aws/                          # Infraestructura SageMaker (Dockerfile, launcher)
├── config/                       # Configuracion YAML unificada
│   ├── base.yaml                 #   Modelo activo, rutas, padecimiento
│   ├── models/                   #   Hiperparametros por algoritmo
│   ├── data/                     #   Preprocesamiento
│   ├── features/                 #   Feature engineering
│   ├── visualization/            #   Estilos de graficos
│   └── infrastructure/           #   Logging
├── src/epiforecast/              # Paquete Python principal
│   ├── models/                   #   Factory + Prophet + DeepAR + Ensemble + Stacking + base
│   ├── data/                     #   Extraccion PDF, ingestion INEGI, preprocesamiento
│   ├── evaluation/               #   Metricas (RMSE, MAE, MAPE, SMAPE, MASE)
│   ├── visualization/            #   Graficos estilo IMSS
│   ├── features/                 #   Feature engineering demografico
│   ├── utils/                    #   Config, paths, helpers
│   └── pipelines/                #   Pipeline base
├── epi_modules/                  # Consola interactiva EPI
│   ├── engine.py                 #   EpiEngine (Makefile, traduccion Gemini, ejecucion)
│   ├── intent.py                 #   Clasificador de intents, typos, fuzzy matching
│   ├── theme.py                  #   Tema Rich IMSS (PANTONE verde, dorado, guinda)
│   ├── features/                 #   Modulos de funcionalidad
│   │   ├── ai_chat.py            #     Chat con KnowledgeBase local + Gemini fallback
│   │   ├── dashboard.py          #     Dashboard multi-panel Rich Layout
│   │   ├── data_cache.py         #     Cache lazy-loading de datos del proyecto
│   │   ├── data_explorer.py      #     Explorador interactivo del boletin
│   │   ├── forecast_viewer.py    #     Visor de pronosticos con sparklines
│   │   ├── knowledge_base.py     #     Base de conocimiento local (sin IA externa)
│   │   └── model_browser.py      #     Navegador paginado de 333 modelos
│   └── views/                    #   Modulos de presentacion
│       ├── approval.py           #     Gate de aprobacion por nivel de riesgo
│       ├── banner.py             #     Banner ASCII de bienvenida
│       ├── common.py             #     Logs, pipeline, stats, scripts, historial
│       ├── health.py             #     Dashboard de salud del sistema
│       ├── help_menu.py          #     Menu de ayuda multi-seccion
│       └── targets.py            #     Navegador de targets Makefile
├── scripts/                      # Entry points CLI (~24 scripts)
├── tests/                        #   unit/ + integration/ (136 archivos test, 2,509 colectados)
├── data/                         # raw/ → interim/ → processed/ (DVC)
├── models/                       # Artefactos .pkl (DVC, 4x333 = 1332 modelos)
├── reports/                      # Graficos, reportes HTML, forecasts, ProdDetails/
├── epi.py                        # Entry point de la consola interactiva EPI
└── Makefile                      # Orquestacion MLOps (~55 targets)
```

### Consola Interactiva EPI
- Entry point: `python epi.py`. REPL con Rich TUI y tema IMSS 2026.
- Flujo: entrada → `normalize_typos()` → `classify_intent()` → router a handler o `engine.translate()`.
- **Intent classifier** (`epi_modules/intent.py`): 17+ intents (saludo, salir, limpiar, banner, dashboard, chat, datos, modelos, pronostico, scripts, ayuda, targets, stats, logs, pipeline, salud, historial).
- **KnowledgeBase** (`epi_modules/features/knowledge_base.py`): Responde con datos reales del proyecto (metricas, boletin, modelos, equipo, semanas epidemiologicas). 18+ handlers en cadena de prioridad.
- **Chat IA** (`epi_modules/features/ai_chat.py`): KnowledgeBase local primero, Gemini como fallback con contexto enriquecido e historial conversacional.
- **Dashboard** (`epi_modules/features/dashboard.py`): Panel multi-seccion con datos del boletin, inventario de modelos, metricas forecast, stats de sesion.
- **Data explorer** (`epi_modules/features/data_explorer.py`): Navegador del boletin con filtros y barras Unicode.
- **Model browser** (`epi_modules/features/model_browser.py`): Tabla paginada de 333 modelos con SMAPE color-coded y badges diagnosticos.
- **Forecast viewer** (`epi_modules/features/forecast_viewer.py`): Sparklines de pronosticos a 52 semanas.
- **Aprobacion** (`epi_modules/views/approval.py`): Gate de confirmacion con clasificacion de riesgo (safe/modify/destructive).
- **Historial persistente**: Ultimos 100 comandos en `.epi_history.json`.
- **Logging**: `logs/epi.log` con timestamps ISO.

### Visualizacion
- Los graficos comparativos se guardan en `reports/forecasts/comparacion_modelos/`.
- Los graficos del Avance 5 (18 PNGs) se guardan en `reports/figures/ModeloFinal/`.
- Paneles individuales (barras, zoom, produccion) en subcarpetas de `comparacion_modelos/`.
- Usan la zona horaria `America/Mexico_City` (UTC-6) para las marcas de tiempo.
- Estilo: Historial Real (Gris grueso), Prophet (Teal #004d40 dash-dot), DeepAR (Vino #880e4f dashed), Ensemble (Naranja #FF6F00), Stacking (Indigo #1A237E).
- La ficha tecnica al pie de cada grafico forecast muestra el nombre real del modelo (detectado desde `meta_modelo` del CSV).
- Todos los reportes siguen la paleta IMSS 2026.

### Seleccion de Modelo de Produccion
- `scripts/genera_tabla_produccion.py` genera la base inicial de `reports/ProdDetails/tabla_333_modelos_produccion.xlsx` por SMAPE de validacion cruzada.
- **`scripts/reselect_motor_2026.py` (canónico desde 2026-04-30)**: re-selecciona el motor productivo usando SMAPE sobre realidad reciente del Boletin SINAVE 2026.
  - Regla 1: serie con >=10 sem reales 2026 y total >=10 casos -> SMAPE 2026 real es criterio primario; MASE como desempate.
  - Regla 2: serie con >=10 sem pero <10 casos (ruidosa, divisiones cercanas a cero infladas) -> forzar Ensemble como default seguro.
  - Regla 3: serie con <10 sem reales (4 regiones agregadas y huecos puntuales) -> respetar asignacion CV anterior.
  - Genera `reports/ProdDetails/auditoria_motores_2026.xlsx` con auditoria de los 333 combos: motor anterior, motor nuevo, SMAPE **y MASE** de los 4 motores en 2026 real (MASE = naive estacional lag 52 sobre la historia previa), criterio de seleccion.
  - Distribucion productiva actual (post 2026-04-30, 227 cambios sobre los 333): Prophet 126, Ensemble 95, DeepAR 78, Stacking 34. `motor_ganador` global = Prophet.
- **Hoja 1 (Produccion)**: 333 filas x ~50 columnas. Metricas por modelo, diagnosticos, comparativa historica + 13 columnas de auditoria 2026 (9 originales + 4 `mase_2026_*`).
  - `casos_52_semanas_futuro`: suma de yhat del horizonte futuro (entero).
  - `smape_prod/mase_prod/rmse_prod/mae_prod`: metricas CV del modelo seleccionado (recalculadas tras la re-asignacion).
  - `overfitting`: ratio smape_test/smape_train — Alto (>2x), Moderado (>1.3x), OK.
  - `leakage`: smape_train < 0.5% = Sospechoso, else OK.
  - `casos_prev_52_semanas_real / _pronos`: comparativa historica (enteros).
  - `precision_historica`: ratio pronos/real como porcentaje.
  - `pron_sem_previa / realidad_sem_previa`: ultima semana para validar con boletin nuevo.
  - `modelo_produccion`, `tipo_modelo`, `region_asignada` (n/a si propio), `justificacion`.
  - `n_semanas_real_2026`, `total_real_2026`, `smape_2026_{prophet,deepar,ensemble,stacking}`, `mase_2026_{prophet,deepar,ensemble,stacking}`, `smape_real_2026_ganador`, `motor_anterior`, `criterio_seleccion`.
- Series con incidencia cero o baja confianza (<5 casos/52sem) se reasignan al modelo regional.
- Predicciones redondeadas a enteros. Formato Excel con paleta IMSS 2026, filtros y paneles congelados.
- Graficos embebidos: `scripts/excel_produccion_charts.py` genera 6 PNGs con paleta IMSS.
- Formateo: `scripts/excel_produccion_fmt.py` aplica estilos institucionales.
- **Pipeline canonico tras nuevo boletin**: `make tabla-produccion` -> `python3 scripts/reselect_motor_2026.py` -> `python3 scripts/build_tableau.py` -> `python3 scripts/build_web_knowledge.py` -> `python3 scripts/genera_validacion_semanal.py` -> `make compare` (PNGs).
- **Cuadros de rendimiento 2026 en el EpiBot**: `build_web_knowledge.py` emite la seccion `rendimiento_2026` en `knowledge.json` (por padecimiento × motor: SMAPE y MASE mediana/promedio + fila Productivo). Neuro (Alzheimer/Depresion/Parkinson) desde `auditoria_motores_2026.xlsx`; **Dengue** (cohorte propia, motores DeepAR/Prophet/NBGLM) desde `produccion_dengue.csv`, que ahora guarda `mase_real_<motor>` (via `produccion_dengue.py`, mismo naive estacional lag 52). Agregacion robusta a MASE degenerado (`_MASE_CAP=20`: en Dengue año-bajo una serie casi-cero puede disparar el MASE a miles y contaminar el promedio). El EpiBot los dibuja con `answerRendimientoPorPadecimiento` (+ `_cuadroDengue`); disparadores: "rendimiento por padecimiento", "smape y mase por padecimiento", "cuadro de dengue". Se regenera solo en `make update-week` (paso 4 reselect, paso 7 dengue-produccion, paso 9 knowledge). Validado por recomputo independiente from-scratch (metricas propias) contra lo desplegado: 0 discrepancias.

### Validacion Semanal
- `scripts/genera_validacion_semanal.py` genera `reports/ProdDetails/validacion_semanal.html`.
- Compara pronosticos de los 4 modelos vs datos reales del boletin SINAVE mas reciente.
- Desglose por sexo (Nacional y Regional) para cada padecimiento.
- Actualiza columna `realidad_sem_previa` en el Excel de produccion.

### Validacion Prospectiva OOS (pronostico congelado)
- `scripts/pronostico_congelado.py` (`make congela-pronostico` / `make valida-prospectivo`), cubre los 4 padecimientos (neuro via tabla_333 + Dengue via produccion_dengue.csv).
- Existe porque `smape_real_2026` (la metrica de seleccion de motor) es IN-SAMPLE: el modelo se entrena sobre la serie completa incluyendo 2026 H1 y se puntua su ajuste in-sample. Ver `docs/research/hallazgos/DENGUE_AUDITORIA_LEAKAGE.md`.
- `freeze`: guarda el pronostico del motor productivo por serie SOLO para la cola futura (ds > corte = no vista) en `reports/ProdDetails/congelado/forecast_congelado_<fecha>.csv` + puntero `forecast_congelado_latest.txt`. Snapshot inicial (2026-06-05): corte W20, 396 series, 16,032 filas.
- `validar`: confronta el congelado vs el boletin vigente, reporta SMAPE/MAE OOS por serie y nacional en `reports/ProdDetails/validacion_prospectiva.html` (+ `.csv`). Solo puntua semanas posteriores al corte (genuinamente no vistas).
- **Operacion:** correr `make valida-prospectivo` tras cada boletin nuevo ANTES de re-entrenar, para acumular desempeno OOS honesto. NO re-congelar cada semana (reiniciaria la prueba); re-congelar solo para fijar un nuevo punto de partida. Criterio: si OOS se mantiene ~ in-sample, la seleccion es valida; si OOS > 2x in-sample, migrar la seleccion a `smape_prod` (CV rolling) o a forecast bloqueado corte fin-2025.

### Tableau y Modelo Productivo
- `scripts/build_tableau.py` genera `data/processed/tableau.csv` con datos de los 4 modelos.
- Seleccion automatica de `modelo_productivo` basada en SMAPE por grupo (padecimiento, entidad, modo).
- Columnas: `yhat` (mejor prediccion, entero), `modelo_productivo`, `yhat_{modelo}` (enteros), `{metrica}_{modelo}`, metricas standalone.
- Todas las columnas `yhat*` se redondean a enteros antes de guardar (no existen fracciones de caso).
- Metricas calculadas in-situ desde `y_real` vs `yhat_{modelo}` (no depende de `*_completo.csv`).

### MLflow (Experiment Tracking)
- Integracion opcional: `pip install -e ".[mlflow]"`. No-op si no esta instalado.
- `epiforecast/utils/mlflow_logger.py`: wrapper que registra cada run de entrenamiento (metricas, parametros, tiempo).
- Se invoca automaticamente en `scripts/entrena.py` despues de cada modelo entrenado.
- Runs almacenados en `mlruns/` (local, no requiere servidor). Visualizar con `mlflow server --backend-store-uri ./mlruns`.
- Naming: `{modelo}_{padecimiento}_{entidad}` (ej: `stacking_Depresion_Baja California`).
- Metricas registradas: rmse, mae, mape, smape, mase, elapsed_seconds.

### CI/CD (GitHub Actions)
- `ci.yml`: `quality` (ruff+mypy) → `test` (todo lo no `slow/integration`, con cobertura)
  → `integration`.
  Los dos primeros corren en push a main/refactor/*, PRs y el cron de los **lunes 06:00 UTC**.
  **`integration` SOLO con `workflow_dispatch`**: es el carril legacy, exige la cadena sellada
  de `runs/` (gitignored) y en un runner limpio se salta el 87% de sus pruebas; aparece como
  **omitido** en las corridas programadas en vez de reportar un verde que no se comprueba.
  `concurrency` agrupa por `event_name` y **exime al `schedule` de la cancelación**, para que un
  push a main no se lleve por delante el run semanal.
- `scrape_boletines.yml`: Scraping diario automatizado de boletines SINAVE (Selenium + Chrome).
- `process_boletines.yml`: Procesamiento de PDFs con Camelot, merge al dataset consolidado.
- `gsheets.yml`: Publicacion de datos Tableau a Google Sheets (service account).

### Dengue (4.o padecimiento, EN PRODUCCION)
> Estado: COMPLETO y en vivo. Serie 2018-2026, 4 motores cohort-aware, productivos DeepAR+Prophet, web en epiforecast.mx/dengue y EpiBot responde Dengue (handler `answerDengue`). Detalles abajo.
- **Cohorte:** `epiforecast.constants.NEURO_CONDITIONS` = [Depresion, Parkinson, Alzheimer] es la cohorte neurologica de produccion (333 modelos). Dengue se incorpora con pipeline propio. Usar `epiforecast.utils.cohorts.is_neuro(pad)` / `filter_neuro(df)` para distinguir (NO repetir `df.isin(NEURO_CONDITIONS)`). Los flujos neuro (filter modo "General", entrena, reselect_motor_2026, genera_validacion_semanal, build_web_knowledge, build_tableau) filtran a la cohorte neuro; Dengue se entrena solo con `padecimiento.tipo='Dengue'` explicito.
- **Extraccion:** Dengue vive en una tabla aparte del boletin (Cuadro 7.2, 3 severidades A97.0/A97.1/A97.2) que `dengue_extractor.py` agrega en un solo "Dengue". Soporte esquema OMS 2009 (A97.x) con dos layouts segun el año: **producción 2020+** (12 col, "acum. año anterior" por severidad) e **histórico 2018-W27..2019** (10 col, "acum. año anterior" solo en la 1ª severidad, etiquetas M/F; ver `dengue_historico.py`); el branch por año en `extract_dengue_from_pdf` conmuta reshape/validación. Serie resultante: **2018-W27..2026 (~391 sem nacionales)**. El esquema viejo OMS 1997 (A90/A91, 2014→2018-W26) usa otra tabla (por estatus de caso Confirmados/En Estudio, layouts de 2 bloques en 2014-2015 y 3 en 2016-2018H1) y NO se mergea al pipeline de producción (cambia taxonomía y definición). `_SOURCE_CORRECTIONS` corrige erratas de fuente conocidas (Zacatecas 2024-W41).
- **Serie histórica A90/A91 SEPARADA (contexto/EDA, NO entrena):** `dengue_historico_a9091.py` extrae Dengue **confirmado por sexo** del esquema viejo por **posición** (pdfplumber: camelot/extract_table fallan porque el espacio es separador de miles). Agrupa palabras en renglones por hueco vertical y en columnas por banda de x; suma SOLO las columnas con encabezado M/F (confirmados del año en curso, excluye año anterior y "En Estudio"); valida vs el renglón TOTAL impreso. `make dengue-historico-a9091` -> `scripts/extrae_dengue_a9091.py` -> `data/interim/dengue_a90a91_{historico,nacional,manifest}.csv` (gitignored, regenerables; `Padecimiento="Dengue_A90A91"`). Cobertura validada ~226/235 sem 2014-2018H1.
- **Pipeline Dengue (Makefile):** `make dengue-extract` -> `make dengue-merge` (+ dvc add/push del consolidado + commit .dvc) -> `make dengue-prep` (lee del CONSOLIDADO via override `data.raw_data_file`, NO del data_raw.csv neuro) -> `make dengue-train-estatal MODELO=<prophet|deepar|ensemble|stacking>` (los 4) -> `make predict-all ARGS="padecimiento.tipo='Dengue' padecimiento.modelado_hibrido=False"` -> `make dengue-produccion` (selector DeepAR/Prophet) -> `make dengue-web`. **`make dengue-web` tambien regenera `knowledge.json` (via `build_web_knowledge.py`, que incluye la seccion `dengue` del EpiBot) y lo copia a `epibot/knowledge.json`** — el EpiBot ya responde sobre Dengue (handler `answerDengue`) y asi no queda stale tras un boletin nuevo; si tocas `kb.js`/`entities.js` sube el cache-bust `?v=N`. O `make dengue-pipeline` (extract+merge+prep). El `Makefile` ya usa `.venv/bin/python` por default (`PYTHON ?=`); ya NO hace falta pasar `PYTHON=.venv/bin/python` (override con `make ... PYTHON=python3` si tu venv ya está activo).
- **Helper de cohorte:** `epiforecast.utils.cohorts.is_count_log_cohort(pad)` (hoy = Dengue) centraliza el literal: la cohorte de conteos-log activa log_transform, desactiva normalizar_tasa, acota con el clamp estacional e invierte el log en predict. Usar este helper, NO `== "Dengue"` repetido.
- **Modelado Dengue (per-cohorte, neuro intacto):** grid `dengue` en `prophet.yaml` (multiplicativo, `changepoint_prior_scale=0.05` FIJO) + `_GRID_KEY_MAP`. SIN holiday COVID, cv_weights uniformes, SIN fallback regional ("si es 0, es 0"). **Prophet Dengue va CON log_transform y SIN normalizar_tasa** (cohort-aware en `prophet/model.py`: `is_neuro(pad) or pad=="Dengue"`): sin log la tendencia multiplicativa colapsa a ~0 al extrapolar, y la tasa/100k comprime la señal en log → ratio yhat/real nacional 0.00 → 1.01 con el fix. La inversión expm1 en predict requiere que `ForecastModelLoader` reciba `padecimiento` (predice.py lo pasa SOLO para Dengue; neuro conserva su path histórico padecimiento=None, byte-idéntico).
- **Prophet Dengue lleva regresor El Niño/ONI** (`src/epiforecast/data/enso.py`, cohort-gated `is_count_log_cohort`; neuro byte-idéntico). El ciclo inter-anual del dengue sigue a ENSO (señal ausente en los conteos): backtest leave-one-epidemic-out nacional SMAPE 102→76 (pico 2024 ratio 1.61→0.87). ONI futuro = observado + persistencia amortiguada hacia neutral (o `data/external/oni_forecast.csv` IRI). Config `enso_regressor`/`enso_lag_weeks=16` en `prophet.yaml`.
- **Nuevo motor `nbglm` (Negative-Binomial GLM + Fourier + ONI), `src/epiforecast/models/nbglm/`:** count-correcto, extrapola sin divergencia (Fourier paramétrico), determinista, con regresor El Niño. **El mejor del estudio** (backtest leave-one-epidemic-out SMAPE 52 vs Prophet+ENSO 76 vs Prophet 102). `predict()` emite ajuste in-sample + futuro (producción evalúa el ajuste 2026 H1); fallback constante para series degeneradas. Probados y DESCARTADOS por empeorar: bridge a 2014 (otra definición/régimen) y NegBin en DeepAR.
- **Ronda W37 (ENMIENDA_DENGUE_NBGLM_W37, 13-oct-2026): NBGLM SUSPENDIDO** por inestabilidad recursiva (45/99 pronósticos W37 > 3× el máximo histórico o en el tope 50000). Elegibles: Prophet y DeepAR; asignación fuera de muestra W28–W37 = DeepAR 53 / Prophet 46. Los generadores públicos derivan los motores productivos de `produccion_dengue.csv`; la comparación de la galería excluye NBGLM y rotula Ensemble/Stacking como no elegibles. Lo que sigue es el histórico previo.
- **Producción Dengue = DeepAR + Prophet + NBGLM** (selector `scripts/produccion_dengue.py`, por serie vía SMAPE 2026 real alineado por semana ISO; **distribución DeepAR 46 / NBGLM 31 / Prophet 22, Nacional=DeepAR** — NBGLM gana 31 series, el nacional sigue DeepAR porque 2026 es año bajo y los motores con ENSO anticipan más magnitud). Ensemble y Stacking siguen FUERA (árboles no extrapolan). **Ensemble y Stacking quedan FUERA**: los árboles (XGBoost/LightGBM) no extrapolan la dinámica epidémica a 52 sem (divergen ~33x/99x) y el log1p amplifica el overshoot. Guard `forecast_guards.clamp_seasonal_envelope` (cohort-aware Dengue) los acota a la envolvente estacional histórica (33x/99x→~10x) pero NO se eligen como productivos.
- **CAVEAT de leakage en la selección (auditoría 2026-06-05, ver `docs/research/hallazgos/DENGUE_AUDITORIA_LEAKAGE.md`):** la métrica `smape_real_2026` con la que `produccion_dengue.py`/`reselect_motor_2026.py` eligen motor es **in-sample**, no OOS: el modelo final se entrena sobre la serie COMPLETA incluyendo 2026 H1 (`run()` hace `self.fit(self.serie)`; el corte `FECHA_CORTE_ENTRENAMIENTO=2025-01-01` solo parte train/test para CV) y `predict()` emite el ajuste in-sample de 2026; la selección compara ese ajuste vs el real 2026 → optimista + sesgo de selección (mejor de 3-4 motores sobre el mismo periodo). **Mismo patrón en neuro (333 series).** El **backtest** NBGLM (`dengue_backtest.py`, leave-one-epidemic-out, ONI `as_of=cutoff`) SÍ es limpio: la afirmación "NBGLM es el mejor" se sostiene. Decisión 2026-06-05: NO corregir, validar prospectivo OOS en las próximas 4-8 semanas no vistas (pendiente: congelar el forecast vigente antes del re-entrenamiento semanal). Fix futuro si OOS>2x in-sample: seleccionar por `smape_prod` (CV rolling, ya honesta) o por forecast bloqueado corte fin-2025.
- **Horizonte Dengue: 1 año productivo (52 sem), sin proyección multi-año.** DeepAR no puede más (`past_length=context+lags+pred_length > 390 sem de datos`). La antigua proyección NB-GLM a 5 años (`build_dengue_forecast_web.py`, `predict(freeze_trend=True)` ajustado durante el build) y el escenario El Niño (`dengue_pronostico_nino.py`) se **retiraron del producto público en la ronda W37** (ENMIENDA_DENGUE_NBGLM_W37, 13-oct-2026): son el mismo predictor recursivo suspendido, congelar la tendencia no elimina su realimentación y no tienen validación propia. `dengue_forecast.json` sólo trae `historico`, `historico_contexto` y `pronostico` (52 sem); `make dengue-web` ya no invoca el escenario, que se niega a escribir sin `--escenario-no-validado`.
- **DeepAR Dengue:** bloque `short_series` en `deepar.yaml` (cohort-aware via `is_neuro`): cohortes de menor historia que la neuro usan context_length=104, lags acotados (`max_lag=53`, conserva el lag anual), CV ligera (2x26) y `gap_fill=interpolate` (semanas sin boletin se interpolan; semana real con 0 se conserva en 0). DeepAR usa CUDA (SageMaker) > CPU; MPS (Apple Silicon) queda DESHABILITADO por defecto (ops de muestreo StudentT no implementados en MPS + riesgo de deadlock con procesos concurrentes); forzar con `deepar.allow_mps: true`. NO correr dos entrenamientos DeepAR locales concurrentes.

### Carril E66 / Obesidad (runner genérico aislado — NO productivo, NO-GO)
> **Obesidad (E66) es NO-GO**: no se entrena de verdad, publica, `git push`, `dvc add/push` ni se marca `published` sin **OK formal explícito**. Este carril vive APARTE del pipeline neuro/Dengue (no lo toca; legacy byte-idéntico). Desde **2026-08-18 el carril vive en `main`**: ambos repos convergieron a una sola rama y la rama `feat/registry-padecimientos-obesidad` se borró tras quedar contenida en main (CI verde). **Integrar el código NO publica Obesidad**: lo que la mantiene invisible es el gate de lifecycle (`trained` + `gallery_enabled: false`), que es configuración y viaja con el código; verificado en vivo (0 menciones en el sitio). Cada micro-commit se revisa por diff.

- **Datos nuevos (`src/epiforecast/data/`)**, sin tocar el legacy:
  - `epi_calendar.py`: calendario **MMWR** (semana dom→sáb; `weeks_in_year`, `week_start`, `shift`, `ds_for`, `target_period(observation_lag_weeks)`). Semanas verificadas: 2020/2025=53, 2021-24=52.
  - `epi_geo_exposure.py`: catálogo geográfico TRACKEADO `config/geografia/entidades_mx.csv` (32 entidades; `macroregion_id` identidad ≠ `macroregion_name` display, sin slugify) + snapshot de exposición `inegi_cpv2020_static` (`config/exposicion.yaml`, join estricto 1:1 + digest). `GeoCatalog`: resolve/entity/cve_ents/macroregion_ids/states_in_macroregion/macroregion_of.
  - `epi_reconcile.py`: reconciliación causal H+M=total (deltas de acumulados, fallbacks, imputación).
  - `epi_dataset.py`: `build_epi_dataset_v2(disease)` → **41,792 filas** (32 estados × 2 sexos × 653 periodos, 2014-W01..2026-W26), versionado en `runs/<dataset_id>/`.
  - `epi_aggregate.py`: `build_products` deriva **111 productos** (64 base + 32 estado-general + 12 región[4×3sexos] + 3 nacional) SOLO de las 64 bases; reconciliación con **tolerancia cero**.
- **Runner genérico (`src/epiforecast/runner/`)**:
  - `contracts.py`: **único** `SeriesKey` + `TrainingSpec` (solo 64 bases) + validadores `ForecastFrame`/`EvaluationFrame`/`MetricFrame` (fila-a-fila; intervalos conjuntamente nulos/válidos, no negativos; NaN+flag nunca inf).
  - `manifest.py`: `DatasetManifest` (`runs/<dataset_id>/`) + `RunManifest` v1 (`runs/<run_id>/`, dir DISTINTO). `dataset_id`=digest del dataset; `run_id`=digest(dataset+comando+stage+política+motores+seed+commit). Escritura atómica.
  - `policy.py` + `config/evaluation/rolling_cv_v1.yaml`: backtest OOS rolling-origin declarativo (folds dev 2021-24 de 52 sem, ≥260 previas; test 2025/stress 2020/prospective 2026 solo reporte). **sMAPE principal**; MASE lag-52 **train-only**.
  - `evaluation.py`: derivación 64→111 de pronósticos (recon `atol=1e-9`) + alineación verdad↔pred + métricas zero-safe (sMAPE/MASE/MAE/RMSE/WAPE**%**/bias firmado).
  - `engines/` = **harness compartido** (`harness.py`) + motores; cada motor solo aporta su `PredictFn(SeriesRequest)->SeriesForecast`. `SeriesRequest` lleva el **`TrainingSpec` real** (SeriesKey, fold, digests dataset/política, seed, horizonte, `TransformContract`, params, límites) + `train` **cortado estrictamente en `fold.train_end`** (ningún predictor ve el holdout: la invariancia post-origen es estructural) + holdout + origen. El harness valida por serie: cobertura EXACTA del holdout, casos finitos y no negativos → si no, rc≠0. `SeriesForecast.diagnostics` (opcional) → `fit_diagnostics.csv` (una fila por serie/fold, con `n_train` + `transform_digest` + `config_digest`). `spec.json` registra `engine_params`/`resource_limits`/`transform`/`transform_digest`/`config_digest`/`n_diagnostics`. Registrados: `seasonal_naive_lag52`, `seasonal_{mean,median}_{3,5}y` (`config/engines/seasonal_windows.yaml`), `ets_add_damped_log1p` (`config/engines/ets.yaml`) y `ridge_harmonic_log1p` (`config/engines/ridge_harmonic.yaml`). Adapters declaran `supports()` (solo benchmark; refit/forecast → **rc=3**). Invariantes compartidos, una sola implementación: `harness.train_series` (contigüidad MMWR del train, fail-closed) y `evaluation.smape_percent` (fórmula única de sMAPE, la usan el MetricFrame y la validación interna de los motores).
  - **Motor ETS `ets_add_damped_log1p`** (primero que AJUSTA de verdad: 64×4 = **256 ajustes OOS**): statsmodels Holt-Winters, tendencia aditiva **amortiguada** + estacionalidad aditiva periodo 52, init estimada, optimizado, sin `remove_bias`. log1p/expm1 **gobernados por el `TransformContract`**, nunca hardcodeados. Reintento **único** declarado (variante sin tendencia) si la primaria no converge, emite `ConvergenceWarning` o su pronóstico no es usable; si ninguna variante da conteos finitos no negativos → `EtsFitError` → **rc≠0** (sin clipping, sin redondeo, **sin fallback a cero/Seasonal Naive**: por eso NO se reutiliza el `ETSExpert` legacy, que devuelve ceros). Fail-closed también ante hueco en el train o < 2 estaciones. Limitación declarada: periodo 52 fijo → los años MMWR de 53 semanas (2014/2020/2025) desplazan la fase una semana.
  - **Motor Ridge armónico `ridge_harmonic_log1p`** (primero que SELECCIONA hiperparámetros): `sklearn.Ridge` solver **svd** (cerrado, determinista) sobre log1p; diseño = tendencia lineal estandarizada + armónicos de Fourier del **ds MMWR** (periodo 365.25 d), **sin lags**. **Selección temporal interna**: las últimas 52 semanas del train exterior son inner-validation, la rejilla (orders [2,4,6] × alphas [0.1,1,10] = 9) se ajusta sobre el inner-train, se puntúa con **sMAPE en casos** y se desempata por **menor orden → mayor alpha**; luego refit sobre TODO el train exterior. El escalador se ajusta con el set de ajuste de cada fit: **el holdout nunca entra en la selección**. Candidato con conteos negativos/no finitos = inválido (se descarta, **no se recorta**); sin candidatos válidos o refit inutilizable → `RidgeFitError` → **rc≠0**. Diagnóstico: orden, alpha, sMAPE interna, `n_inner_train`/`n_inner_validation`, candidatos totales/válidos, norma de coeficientes e intercepto; `spec.json` registra la versión de scikit-learn.
  - **Motores Prophet `prophet_{count,rate}_log1p`** (`config/engines/prophet.yaml`; NO es el `config/models/prophet.yaml` legacy): dos perfiles idénticos salvo su `TransformContract` — conteo+log1p frente a **tasa/100k+log1p** (escala del registry). Ajuste **MAP** (`uncertainty_samples=0`, `mcmc_samples=0`), crecimiento lineal, estacionalidades nativas **desactivadas** y una sola declarada `annual_mmwr` de 365.25 d sobre el ds MMWR. **Sin ENSO, sin holidays COVID, sin regresores**; no reutiliza CV, pesos ni fallbacks del `ProphetForecaster` legacy. Hiperparámetros **congelados por el comando `tune`**: el benchmark nunca reabre la rejilla y sin `frozen` falla cerrado. Pronóstico negativo/no finito o ajuste fallido → rc≠0. `spec.json` guarda las versiones de prophet y cmdstanpy.
  - **Comando `tune`** (`runner/tuning.py`, genérico): congela hiperparámetros ANTES del benchmark, sobre el mismo corte causal (reutiliza `harness.series_requests`). **Centinelas deterministas**: media semanal del TRAIN del fold (nunca el holdout), orden por (media, `geography_id`), y por sexo mínimo/mediana superior/máximo → en E66 hombres 29/31/15 y mujeres 29/11/15. Rejilla completa sobre los 6 centinelas; una configuración es válida solo si las 6 dan pronóstico utilizable. Selección **declarativa**: mediana → media de sMAPE y luego los desempates del YAML del motor. Sin ninguna válida → rc≠0 (jamás congela un default mudo). Artefactos: `sentinels.csv`, `tuning_results.csv`, `selected_config.json`, `tuning_spec.json`.
  - **Exposición**: `SeriesRequest` lleva `train_exposure` y `holdout_exposure` por periodo. La del holdout SÍ viaja (es el denominador poblacional del periodo objetivo, no una observación futura del target); los casos del holdout nunca. Si el contrato requiere exposición, el harness exige cobertura exacta y valores finitos positivos.
  - **Telemetría ≠ resultados**: la duración por serie es wall-clock y no puede ser byte-reproducible, así que vive en `jobs/<engine>.fit_timing.csv` (**sin digest**, no es artefacto) y no debilita el gate "mismos digests entre corridas". Los subprocess de motor se lanzan con **un solo thread numérico** (OMP/OPENBLAS/MKL/NUMEXPR/VECLIB=1).
  - `report.py`: `comparison.csv` (mediana sMAPE/MASE bases/111/nacional + runtime + mejora vs baseline; **no elige ganador**).
- **CLI `python -m scripts.disease_run`** (todo bajo `runs/<...>/`, gitignored):
  - `validate-data Obesidad` → dataset + 111 productos (FUNCIONAL, rc0).
  - `benchmark Obesidad --stage smoke|full [--engines a,b] [--allow-dirty]` → un subprocess LIMPIO por motor; el run oficial exige **árbol trackeado limpio** (`--allow-dirty` para dev). Reanudación solo si el job está succeeded + artefactos **re-verificados en disco** (un .pkl no cuenta).
  - `tune Obesidad --stage smoke|full --engines a,b` → congela hiperparámetros por motor (centinelas + rejilla); solo lo soportan los motores que lo declaran (el resto → **rc=3**).
- **Baselines canónicos** (commits limpios): Seasonal Naive `obesidad_benchmark_full_7952e226c10a` @ `cf97301b`; run conjunto 5 motores `obesidad_benchmark_full_fc70f5f15b7b` @ `1e0709fd`; run 6 motores `6ff688593915` @ `52fc07af`; run 7 motores `b0c4b6e18c50` @ `7ff41b04`; **run vigente 9 motores `obesidad_benchmark_full_301981b4c42c` @ `08d554cd`**. Mediana sMAPE_all: naive 39.5 · median_3y 36.7 · mean_3y 32.5 · **prophet_count 31.9** · ETS 30.0 · **prophet_rate 28.5** · median_5y 28.3 · **mean_5y 28.02** · **Ridge 28.00 (−29.07%)**; en las 64 bases: mean_5y 28.99 < Ridge 29.70 ≈ median_5y 29.71 < prophet_rate 30.24 < ETS 30.50 < prophet_count 32.09. `prophet_rate` es el **mejor en nacional General (19.58) y en MASE_all (0.81)**. Cada motor: 13,312 predicciones base / 23,088 derivadas / 444 métricas / **solo 64 modeladas** / `n_train` por fold 366/418/470/522; los cuatro que ajustan emiten 256 diagnósticos. **Tuning oficial** de Prophet: `obesidad_tune_smoke_3398a12d14c8` @ `a72acf27` (36 configs × 6 centinelas = 216 ajustes por perfil, 36/36 válidas; ambos perfiles congelan additive · cp=0.01 · sp=0.5 · Fourier=5). Los 7 motores previos conservan `metrics.csv` **byte-idéntico**. Verificado reproducible: mismo `run_id` y los 40 artefactos con el mismo digest en otro `runs_root`. **Sigue sin elegirse ganador** (la selección por SeriesKey con umbral de 5% es C5).
- **Registry**: Obesidad declara `training_engines=(prophet,deepar,ensemble,stacking)` (legacy, NO gobierna el benchmark) y `selection_policy=rolling_cv_v1`, `exposure_source_id=inegi_cpv2020_static`, **`lifecycle=trained`** (C5 cerrado; nunca `published`).

### Carril N+1 — Anorexia F50 (C6: demostración, NO productiva)

> **F50 es una DEMOSTRACIÓN de N+1**: se dio de alta **sin una línea de Python**, para probar que el
> runner absorbe un padecimiento nuevo por configuración. `lifecycle=configured`, `channels: []`,
> `training_engines: []`, invisible en todo filtro `published_only`. NO-GO como Obesidad.

- **Alta por configuración** (`c5803acd`): perfil `baja_incidencia_semanal` en `config/padecimientos.yaml`
  (conteos, `rate_scale` disponible pero **ningún motor en tasa**, y TODOS los traits legacy apagados —
  sin log1p/COVID/ENSO/clamp/short_series y **sin `fallback_regional`**, que en baja incidencia sería lo
  peor) + entrada `anorexia_f50` (CIE F50, alias clínicos incl. TCA/bulimia, grupo `trastornos_nutricion`,
  exposición `inegi_cpv2020_static`, política **`rolling_cv_v1` reutilizada intacta**). En
  `config/data/cuadros.yaml` cambia **solo** `onboard: false → true`: F50 es el **bloque 1** del cuadro
  14.1, co-ubicado con Obesidad (bloque 0).
- **Extracción** (`scripts/extrae_cuadro --disease anorexia_f50`): 654 PDFs → **653 ok**, único fallido
  `2014_sem01.pdf` (`no_page`); **20,896 filas**, 32 entidades por boletín, 0 duplicados, fuente
  2014-W02…2026-W27; layouts **53** de 3 columnas y **600** de 4; una sola ausencia de `Casos_semana`
  (Querétaro 2016-W50) y 1,696 ausencias esperadas de año anterior. **Determinista**: dos corridas
  independientes dan `sha256 2a7bb815…` byte a byte. Copiado tal cual a `data/raw/data_raw_Anorexia_F50.csv`
  (sin `merge_cuadro.py`, sin tocar el consolidado, sin operaciones DVC).
- **Guard anti-confusión de bloque** (imprescindible): como F50 y Obesidad salen del MISMO cuadro, todos
  los conteos del gate pasarían igual leyendo el bloque equivocado. Contraste directo: **0.2%** de celdas
  coinciden (35 de 20,896) y los totales difieren 160× (**47,143** vs 7,542,552).
- **Dataset** `anorexia_f50_05a3b9cfde27`: 41,792 filas base / 64 series / 653 obs por serie
  (2014-W01…2026-W26), 72,483 filas y 111 productos, 47 derivados; 1 total estado-periodo imputado
  (Querétaro) → 2 filas base; cero negativos o nulos; general=H+M, Σ estados=región, Σ regiones=nacional.
  **57.3% de ceros**: son datos de baja incidencia, nunca faltantes.
- **Smoke OOS** `anorexia_f50_benchmark_smoke_06ee26150ba1` @ `7c374d49` (checkpoint funcional C6.2):
  fold único `development_2024`, rc=0, **64 series base modeladas** y **cero series derivadas modeladas
  directamente** (los 47 productos derivados SÍ se materializan, por suma de las bases), 3,328
  predicciones base, 5,772 filas de evaluación sobre los 111 productos, 111 métricas, `n_fallback=0`,
  `disease_id=anorexia_f50` en todo artefacto y
  mismo `run_id`+digests en otro `runs_root`. **Sin umbral de sMAPE**: C6 demuestra reutilización
  funcional, no calidad productiva (la mediana sale ~93, esperable en series casi-cero).
- **Preservación verificada**: el diff de C6 toca `config/`, `tests/` y `CLAUDE.md` (documentación) —
  cero cambios en `src/`, `scripts/`, frontend y `rolling_cv_v1.yaml` (digest `dd6d4a02…` intacto);
  los 4 agregados legacy
  byte-idénticos; runs canónicos C5 de Obesidad intactos; estado dirigido de DVC sin cambios.


### Convenciones de Codigo
- **Imports**: Agrupar stdlib, luego terceros, luego locales (isort via Ruff).
- **Tipado**: Uso estricto de `mypy`. Retornos de funciones deben estar tipados.
- **Logging**: Usar `loguru.logger` para trazas de depuracion y errores.
- **Lint**: Ruff con line-length=99, target Python 3.12.
- **SRP**: Maximo 300 lineas por modulo. Unica excepcion documentada: `models/deepar/model.py` (complejidad inherente de GluonTS). Los God-modules de visualizacion se particionaron (metodo cubrir->partir, con tests smoke/estructurales de red): `comparison_builders.py` -> `comparison_panels` + `comparison_metrics` + `comparison_builders`; `comparison_bars.py` -> `comparison_bars_helpers` + `comparison_prod_bars` + `comparison_bars`; `avance5_charts.py` -> `avance5_panels` + `avance5_metric_charts` + `avance5_charts`; `avance5_tables.py` -> `avance5_data` (carga/merge/win-rate) + `avance5_tables` (markdown).
- **Tests**: Pytest con cuatro marcadores — `unit` (funciones puras), `contract` (contrato entre
  componentes o estado trackeado del repo), `slow` e `integration`. `--strict-markers` está activo:
  usar un marcador sin registrarlo en `pyproject.toml` es un **error**, no un aviso.
  **Gate de cobertura: `fail_under = 70` en `[tool.coverage.report]` es la ÚNICA cifra.** `--cov`
  ya NO viaja en `addopts`: la cobertura se declara en el *call site* (job `Tests` y `make test`),
  porque el piso global se aplicaba a cualquier invocación midiera lo que midiera — y eso tuvo el
  cron en rojo 12 lunes con cero pruebas fallidas. `scripts/compliance_check.py` queda fuera a
  propósito (`--cov-fail-under=0`): es diagnóstico con sus propios mínimos, no un consumidor del gate.
  2,509 tests colectados en 136 archivos test; el último CI previo a los cuatro controles nuevos
  colectó 2,505 y obtuvo cobertura **74.5%** (selección `not slow and not
  integration`, medida en runner limpio). Ojo: en local, con `runs/` y el bundle restaurados, la
  cifra sube varios puntos y los skips caen de ~500 a ~1 — **no confundir esa medición con la de CI**.
- **Pre-commit**: Ruff check + format, mypy, trailing whitespace, YAML/TOML check.

### Dependencias Clave
- **Core**: pandas, numpy, omegaconf, loguru, scikit-learn, rich, pydantic.
- **Prophet**: prophet, cmdstanpy.
- **DeepAR**: gluonts[torch], torch (PyTorch).
- **Visualizacion**: matplotlib, seaborn, plotly, kaleido.
- **Datos**: camelot-py, pypdf, reportlab, openpyxl.
- **Infraestructura**: boto3, sagemaker (opcional), dvc[s3] (opcional), mlflow (opcional).
- **Ensemble**: xgboost.
- **Stacking**: lightgbm, statsmodels.
- **EPI Console**: rich, google-generativeai.
- **Dev**: pytest, ruff, mypy, pre-commit.
- Instalar: `pip install -e ".[dev]"`. DVC opcional: `pip install -e ".[dvc]"`. MLflow opcional: `pip install -e ".[mlflow]"`.

### Scripts Adicionales
- `scripts/compliance_check.py`: Auditoria de calidad (Cookiecutter DS + SOLID + MLOps).
- `scripts/excel_produccion_charts.py`: Graficos embebidos para Excel de produccion (6 PNGs).
- `scripts/excel_produccion_fmt.py`: Formateo IMSS 2026 para workbook de produccion.
- `scripts/genera_paneles_barras_prod.py`: Barras individuales del modelo productivo ganador.
- `scripts/genera_paneles_barras_semana.py`: Paneles de barras semanales (2x2 grids).
- `scripts/genera_paneles_zoom.py`: Paneles con zoom desde 2020.
- `scripts/genera_validacion_semanal.py`: Validacion semanal Real vs Forecast (HTML).
- `scripts/patch_train_metrics.py`: Parche metricas train en CSVs sin re-entrenar.
- `scripts/scrape_boletines.py`: Scraper SINAVE (Selenium).
- `scripts/ci_process_boletines.py`: Procesamiento CI/CD de boletines (Camelot).
- `scripts/publish_gsheets.py`: Publicacion a Google Sheets.

### Modulos SRP (archivos extraidos para cumplir limite de 300 lineas)
- `prophet/data_prep.py`: Funciones de preparacion de datos extraidas de `prophet/model.py`.
- `ensemble/helpers.py`: Feature engineering, preparacion de datos y metricas extraidas de `ensemble/model.py`.
- `stacking/experts.py`: Expertos individuales (ProphetExpert, ETSExpert, LGBMExpert) extraidos de `stacking/model.py`.
- `stacking/meta_learner.py`: Meta-learner Ridge/ElasticNet con pesos no negativos extraido de `stacking/model.py`.
- `visualization/comparison_report.py`: Generacion de reporte HTML extraida de `comparison_plots.py`.
- `visualization/comparison_html.py`: Templates HTML del reporte comparativo (tablas, badges, hero, footer).
- `visualization/comparison_css.py`: Estilos CSS del reporte comparativo (paleta IMSS 2026, badges diagnosticos).
- `visualization/chart_constants.py`: Constantes de estilo (tamaños, margenes, alphas) extraidas de `forecast_chart.py`.
- `visualization/chart_renderer.py`: Renderizado de series (capas, bandas, COVID, outliers) extraido de `forecast_chart.py`.
- `visualization/chart_annotations.py`: Anotaciones (divisores, zona CV, ficha tecnica con deteccion automatica de modelo) extraidas de `forecast_chart.py`.
- `visualization/avance5_data.py` + `avance5_tables.py`: carga de metricas + merge N-way + win-rate (data) y generacion de tablas/Markdown del Avance 5 (tables).
- `visualization/avance5_charts.py` + `avance5_metric_charts.py` + `avance5_panels.py`: 6 builders puros de graficos del Avance 5 (tendencia/residuales en charts; importancia/barras/boxplots/heatmap en metric_charts; primitivas de capa en panels).
- `visualization/comparison_{panels,metrics,builders}.py` y `comparison_{bars_helpers,prod_bars,bars}.py`: builders de comparacion multi-modelo particionados (capas, metricas/residuales, small-multiples/overlay, barras semanales y panel del ganador).
- `features/demographic.py`: Feature builder demografico extraido para SRP.
- `utils/mlflow_logger.py`: Wrapper opcional de MLflow para tracking de experimentos (no-op sin mlflow).

### Articulos y Congresos (`Congresos/`, gitignored)
- Los papers del proyecto viven bajo `Congresos/` y **NO estan en git** (`.gitignore` excluye `Congresos/`). Cuatro tracks: **MICAI** (`Congresos/MICAI/`, metodologico, depresion sola, LNCS ingles), **PLOS ONE** (`Congresos/OnePlus/`, sistemas/utilidad, 3 padecimientos, espanol), **WCP/Mundial** (`Congresos/Mundial/`) e **IMSS/Protocolo**.
- **PLOS ONE:** manuscrito en `Congresos/OnePlus/PLOS_build/latex/manuscrito_plos.tex`; envio generado con `scripts/build_submission.py`; guard de integridad cientifica `scripts/verify_ruta_b.py` (de-escalada Ruta B: la comparacion entre motores no es homogenea y las metricas CV de DeepAR son in-sample). Estado detallado, decisiones y pendientes: en la memoria del asistente (`project_plos_one_submission.md`), no aqui.
- **No duplicar entre papers:** MICAI (depresion, metodo) y PLOS (3 padecimientos, sistema) comparten el hallazgo "el ganador in-sample no persiste OOS"; enmarcar distinto y declarar el relacionado en Editorial Manager (ver `Congresos/OnePlus/COMPARACION_MICAI_PLOS.md`).
