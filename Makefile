#################################################################################
# EpiForecast-MX — Makefile MLOps                                              #
#################################################################################

PROJECT_NAME = integrador
PYTHON_VERSION = 3.12
# Usar el venv del proyecto: el python3 del sistema (homebrew) no tiene epiforecast/joblib.
# Override: make <target> PYTHON=python3 si tu entorno ya está activado.
PYTHON ?= .venv/bin/python
MODELO ?= prophet
ACTIVATE := bin/activate
SRC = src/epiforecast
C7_SCRIPTS = \
	scripts/prospective_week.py \
	scripts/prospective_status.py \
	scripts/publication_readiness.py \
	scripts/publication_activate.py \
	scripts/publication_view.py \
	scripts/tableau_workbook.py
QUALITY_PATHS = src/epiforecast/ tests/ scripts/run_isolated_pytest.py $(C7_SCRIPTS)

.DEFAULT_GOAL := help

#################################################################################
# 🔧 SETUP & ENVIRONMENT                                                       #
#################################################################################

## Instalar dependencias (editable + dev)
.PHONY: requirements
requirements:
	$(PYTHON) -m pip install -U pip
	$(PYTHON) -m pip install -e ".[dev]"

## Regenerar requirements.lock desde el venv validado (correr tras cambiar dependencias)
.PHONY: lock
lock:
	$(PYTHON) -m pip check
	@{ grep '^#' requirements.lock; $(PYTHON) -m pip freeze --exclude-editable | grep '==' | LC_ALL=C sort -f; } > requirements.lock.tmp
	@mv requirements.lock.tmp requirements.lock
	@echo ">>> requirements.lock regenerado; actualiza los pines de requirements.txt y corre tests/unit/test_requirements_lock.py"

## Setup completo macOS (Ghostscript + deps + data)
.PHONY: setup
setup: setup-mac requirements data-pull
	@echo ">>> Setup completo. Proyecto listo."

## Setup completo Linux/WSL
.PHONY: setup-linux
setup-linux: setup-linux-deps requirements
	@echo ">>> Instalando DVC[s3]..."
	$(PYTHON) -m pip install -e ".[dvc]"
	$(MAKE) data-pull
	@echo ">>> Setup completo. Proyecto listo."

## Instalar dependencias sistema (macOS)
.PHONY: setup-mac
setup-mac:
	brew install ghostscript
	@echo ">>> Ghostscript instalado."

## Instalar dependencias sistema (Linux)
.PHONY: setup-linux-deps
setup-linux-deps:
	sudo apt-get install -y ghostscript
	@echo ">>> Ghostscript instalado."

## Crear entorno virtual (venv)
.PHONY: create-env
create-env:
	python$(PYTHON_VERSION) -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e ".[dev]"
	@echo ">>> venv creado. Activa con: source .venv/bin/activate"



#################################################################################
# 📊 DATA PIPELINE                                                             #
#################################################################################

## Reiniciar logs y carpetas temporales
.PHONY: reset
reset:
	@rm -rf ./logs && mkdir -p ./logs
	@rm -rf ./data/interim && mkdir -p ./data/interim
	@echo ">>> Logs e interim reiniciados."

## Obtener dataset base
.PHONY: get-dataset
get-dataset:
	$(PYTHON) -m scripts.get_dataset

## Filtrar por padecimiento (config/params.yaml)
.PHONY: filter
filter:
	@echo ">>> Filtrando dataset..."
	$(PYTHON) -m scripts.filtra_padecimiento $(ARGS)

## Limpiar dataset (nulos, duplicados, formato)
.PHONY: clean
clean:
	@echo ">>> Limpiando dataset..."
	$(PYTHON) -m scripts.limpieza_dataset $(ARGS)

## Feature engineering (outliers, regiones, agrupación)
.PHONY: transform
transform:
	@echo ">>> Transformando dataset..."
	$(PYTHON) -m scripts.realiza_prep $(ARGS)

## Descargar datos demográficos INEGI
.PHONY: get-inegi
get-inegi:
	@echo ">>> Descargando datos INEGI..."
	$(PYTHON) -m scripts.descarga_inegi

## Mapear entidades con INEGI → CSV + XLSX
.PHONY: mapper
mapper:
	@echo ">>> Mapeando entidades con INEGI..."
	$(PYTHON) -m scripts.mapea $(ARGS)

## Pipeline completo de preprocesamiento (secuencial)
.PHONY: preprocess
preprocess: reset get-dataset filter clean transform get-inegi mapper
	@echo ">>> Preprocesamiento completo."

#################################################################################
# DENGUE (en preparacion — pipeline propio, separado del neuro)                 #
#################################################################################
# El Dengue vive en una tabla aparte del boletin SINAVE (3 severidades A97.x) y se
# incorpora con su propio flujo. El prep lee del CONSOLIDADO (que ya contiene Dengue),
# NO del data_raw.csv neuro; por eso el override de data.raw_data_file=${data.boletin}
# (interpolacion OmegaConf -> fuente unica, sin duplicar la ruta del consolidado).
# `?=` para que el refresh semanal pueda redirigirlos a su staging: el flujo genera
# fuera del sitio y solo despues se instala lo sellado.
DASHBOARD_DENGUE   ?= ../EpiForecast-IMSS-Dashboard/Reports/dengue
DASHBOARD_EPIBOT   ?= ../EpiForecast-IMSS-Dashboard/epibot
DASHBOARD_MOTORES  := ../EpiForecast-IMSS-Dashboard/Reports/motores

## Donas de distribucion de motores por padecimiento neuro (EpiBot)
.PHONY: donas-motores
donas-motores:
	@echo ">>> Generando donas de motores (Depresion/Parkinson/Alzheimer)..."
	$(PYTHON) scripts/genera_donas_motores.py --out $(DASHBOARD_MOTORES)
	@echo ">>> → Reports/motores/*_motores_dona.png"

## Regenera la galeria neuro en estilo LIMPIO (real + motor productivo, como Dengue)
.PHONY: neuro-gallery
neuro-gallery:
	@echo ">>> Regenerando galeria neuro (estilo limpio, real + motor productivo)..."
	$(PYTHON) -m scripts.build_neuro_gallery --out ../EpiForecast-IMSS-Dashboard/Reports
	@echo ">>> Re-llaveando zoom por serie para el EpiBot (estado x sexo)..."
	$(PYTHON) scripts/build_epibot_zoom.py --reports ../EpiForecast-IMSS-Dashboard/Reports --out $(DASHBOARD_EPIBOT) $(if $(wildcard reports/ProdDetails/seguimiento_post_corte.csv),--seguimiento reports/ProdDetails/seguimiento_post_corte.csv)
	@echo ">>> → Reports/{Depresión,Parkinson,Alzheimer}/*/ (sobrescritos) + epibot/zoom_series.json"

## Re-llave los zoom_data_*.json de la galeria a epibot/zoom_series.json (zoom del bot por estado/sexo)
.PHONY: epibot-zoom
epibot-zoom:
	$(PYTHON) scripts/build_epibot_zoom.py --reports ../EpiForecast-IMSS-Dashboard/Reports --out $(DASHBOARD_EPIBOT) $(if $(wildcard reports/ProdDetails/seguimiento_post_corte.csv),--seguimiento reports/ProdDetails/seguimiento_post_corte.csv)

## Entrena DeepAR nativo por region de Dengue (una a la vez, ~80 min) y cachea su pronostico.
## El backtest OOS mostro que DeepAR nativo es el mejor para las regiones (MAE 460 vs 3.7k-10k de
## la agregacion). Correr antes de build_dengue_gallery para que las regiones usen DeepAR nativo.
.PHONY: dengue-deepar-regiones
dengue-deepar-regiones:
	$(PYTHON) -m scripts.build_dengue_deepar_regiones

## Extraer la serie de Dengue (agregada A97.0+A97.1+A97.2) de los boletines SINAVE
.PHONY: dengue-extract
dengue-extract:
	@echo ">>> Extrayendo Dengue de los boletines... (ARGS='--incremental' para solo los nuevos)"
	$(PYTHON) -m scripts.extrae_dengue $(ARGS)

## Serie historica A90/A91 (OMS 1997, 2014->2018-W26) SEPARADA para contexto/EDA (no entrena)
.PHONY: dengue-historico-a9091
dengue-historico-a9091:
	@echo ">>> Extrayendo serie historica Dengue A90/A91 (contexto, no se mergea)..."
	$(PYTHON) -m scripts.extrae_dengue_a9091

## Integrar la serie de Dengue al dataset consolidado (idempotente)
.PHONY: dengue-merge
dengue-merge:
	@echo ">>> Integrando Dengue al consolidado..."
	$(PYTHON) -m scripts.merge_dengue
	@echo ">>> Recuerda versionar: dvc add + dvc push del consolidado, luego commit del .dvc (push ANTES del commit)"

## Prep de Dengue (filter->clean->transform->mapper) desde el consolidado -> data_inegi_Dengue.csv
.PHONY: dengue-prep
dengue-prep:
	@echo ">>> Preprocesando Dengue (outliers off, INEGI)..."
	$(PYTHON) -m scripts.filtra_padecimiento padecimiento.tipo='Dengue' data.raw_data_file='$${data.boletin}'
	$(PYTHON) -m scripts.limpieza_dataset padecimiento.tipo='Dengue'
	$(PYTHON) -m scripts.realiza_prep padecimiento.tipo='Dengue'
	$(PYTHON) -m scripts.mapea padecimiento.tipo='Dengue'

## Entrenar Dengue NACIONAL para un motor (ARGS, p.ej. ARGS="modelo_activo=prophet")
.PHONY: dengue-train-nacional
dengue-train-nacional:
	@echo ">>> Entrenando Dengue nacional..."
	$(PYTHON) -m scripts.entrena padecimiento.tipo='Dengue' padecimiento.solo_nacional=True $(ARGS)

## Entrenar Dengue ESTATAL (los 4 motores; idempotente con entrena_modelo=False)
.PHONY: dengue-train-estatal
dengue-train-estatal:
	@echo ">>> Entrenando Dengue estatal ($(MODELO))..."
	$(PYTHON) -m scripts.entrena padecimiento.tipo='Dengue' padecimiento.solo_nacional=False modelo_activo=$(MODELO) $(ARGS)

## Seleccionar motor productivo por serie (DeepAR/Prophet) via SMAPE 2026 real
## Selector in-sample de Dengue (DeepAR/Prophet; NBGLM suspendido desde W37). Se niega a
## sobrescribir la asignación congelada de la ronda vigente salvo con ARGS=--sobrescribe-congelada.
.PHONY: dengue-produccion
dengue-produccion:
	@echo ">>> Seleccionando motor productivo de Dengue..."
	$(PYTHON) -m scripts.produccion_dengue $(ARGS)
	@echo ">>> -> reports/ProdDetails/produccion_dengue.{csv,xlsx}"

## Regenerar artefactos web de Dengue (charts + JSON tabla en vivo + galeria EDA)
.PHONY: dengue-web
dengue-web:
	@echo ">>> Regenerando web de Dengue..."
	$(PYTHON) -m scripts.build_dengue_web --out $(DASHBOARD_DENGUE) --generado $$(date +%Y-%m-%d)
	$(PYTHON) -m scripts.build_dengue_forecast_web --out $(DASHBOARD_DENGUE) --generado $$(date +%Y-%m-%d)
	$(PYTHON) -m scripts.eda_dengue_charts --out $(DASHBOARD_DENGUE)
	$(PYTHON) -m scripts.dengue_showcase_charts --out $(DASHBOARD_DENGUE)
	$(PYTHON) scripts/build_dengue_gallery.py --out $(DASHBOARD_DENGUE)
	$(PYTHON) scripts/inyecta_galeria_items.py --reports $(DASHBOARD_DENGUE)/..
	@echo ">>> Galeria por entidad generada e inyectada en Reports/index.html (DATA desde _gallery_items.json)."
	@echo ">>> Regenerando knowledge.json del EpiBot (incluye la seccion 'dengue')..."
	$(PYTHON) scripts/build_web_knowledge.py $(if $(wildcard reports/ProdDetails/seguimiento_post_corte.json),--seguimiento reports/ProdDetails/seguimiento_post_corte.json)
	cp web_dashboard/knowledge.json $(DASHBOARD_EPIBOT)/knowledge.json
	@echo ">>> EpiBot knowledge.json actualizado. Si tocaste kb.js/entities.js, sube el cache-bust (?v=N)."

## Pipeline Dengue: extract -> merge -> prep (luego: dvc push, dengue-train-nacional, dengue-web)
.PHONY: dengue-pipeline
dengue-pipeline: dengue-extract dengue-merge dengue-prep
	@echo ">>> Pipeline Dengue (extract+merge+prep) completo. Falta: dvc push, entrenamiento y web."

#################################################################################
# 🤖 MODELING                                                                  #
#################################################################################

## Entrenar modelos según config (CV + train final)
.PHONY: train
train:
	@echo ">>> Entrenando modelos..."
	$(PYTHON) -m scripts.entrena $(ARGS)

## Entrenar modelos Prophet
.PHONY: train-prophet
train-prophet:
	@echo ">>> Entrenando modelos Prophet..."
	$(PYTHON) -m scripts.entrena modelo_activo='prophet' $(ARGS)

## Entrenar modelos DeepAR
.PHONY: train-deepar
train-deepar:
	@echo ">>> Entrenando modelos DeepAR..."
	$(PYTHON) -m scripts.entrena modelo_activo='deepar' $(ARGS)

## Entrenar modelos Stacking (Prophet + ETS + LightGBM)
.PHONY: train-stacking
train-stacking:
	@echo ">>> Entrenando modelos Stacking..."
	$(PYTHON) -m scripts.entrena modelo_activo='stacking' $(ARGS)

## Entrenar modelos Ensemble (Prophet + XGBoost)
.PHONY: train-ensemble
train-ensemble:
	@echo ">>> Entrenando modelos Ensemble..."
	$(PYTHON) -m scripts.entrena modelo_activo='ensemble' $(ARGS)

## Entrenar todos los modelos (secuencial)
.PHONY: train-all
train-all: train-prophet train-deepar train-ensemble train-stacking

## Entrenar DeepAR en SageMaker (build + launch)
.PHONY: train-sagemaker
train-sagemaker:
	@echo ">>> Build imagen Docker + lanzar en SageMaker..."
	$(PYTHON) aws/sagemaker_launcher.py --build --launch

## Solo build imagen Docker para SageMaker
.PHONY: train-sagemaker-build
train-sagemaker-build:
	@echo ">>> Build imagen Docker..."
	$(PYTHON) aws/sagemaker_launcher.py --build

## 3 jobs paralelos en SageMaker (1 por padecimiento, ~15 min total)
.PHONY: train-sagemaker-parallel
train-sagemaker-parallel:
	@echo ">>> Lanzando 3 jobs en paralelo (Alzheimer, Depresion, Parkinson)..."
	$(PYTHON) aws/sagemaker_launcher.py --parallel

## Build + 3 jobs paralelos en SageMaker
.PHONY: train-sagemaker-fast
train-sagemaker-fast:
	@echo ">>> Build + 3 jobs paralelos en SageMaker..."
	$(PYTHON) aws/sagemaker_launcher.py --build --parallel

## Test local con Docker (simula SageMaker)
.PHONY: train-sagemaker-local
train-sagemaker-local:
	@echo ">>> Build + test local con Docker..."
	docker build -t epiforecast-mx-deepar -f aws/Dockerfile .
	$(PYTHON) aws/sagemaker_launcher.py --local

## Generar predicciones (52 semanas, desnormalizadas)
.PHONY: predict
predict:
	@echo ">>> Generando predicciones..."
	$(PYTHON) -m scripts.predice $(ARGS)

## Generar predicciones de los 4 modelos (Prophet, DeepAR, Ensemble, Stacking)
.PHONY: predict-all
predict-all:
	@echo ">>> Predicciones Prophet..."
	$(PYTHON) -m scripts.predice modelo_activo='prophet' $(ARGS)
	@echo ">>> Predicciones DeepAR..."
	$(PYTHON) -m scripts.predice modelo_activo='deepar' $(ARGS)
	@echo ">>> Predicciones Ensemble..."
	$(PYTHON) -m scripts.predice modelo_activo='ensemble' $(ARGS)
	@echo ">>> Predicciones Stacking..."
	$(PYTHON) -m scripts.predice modelo_activo='stacking' $(ARGS)
	@echo ">>> Predicciones completas para los 4 modelos."

## Construir dataset Tableau
.PHONY: tableau
tableau:
	@echo ">>> Construyendo dataset Tableau..."
	$(PYTHON) -m scripts.build_tableau

## Generar reporte HTML de resultados
.PHONY: report
report:
	@echo ">>> Generando reporte HTML (multi-modelo neuro + Dengue, desde tabla_333 + produccion_dengue)..."
	$(PYTHON) -m scripts.genera_reporte
	@echo ">>> → reports/forecasts/reporte_resultados.html + ../EpiForecast-IMSS-Dashboard/reporte_resultados.html"

## Generar bitácora HTML del modelado Prophet v1-v6
.PHONY: bitacora
bitacora:
	@echo ">>> Generando bitácora..."
	$(PYTHON) -m scripts.genera_bitacora
	@echo ">>> → reports/forecasts/bitacora_modelado.html"

## Comparar modelos (Real vs Prophet vs DeepAR)
.PHONY: compare
compare:
	@echo ">>> Generando comparativa de modelos..."
	$(PYTHON) -m scripts.compara_modelos
	@echo ">>> → reports/forecasts/comparacion_modelos/"

## Generar tabla de 333 modelos de producción (Excel IMSS)
.PHONY: tabla-produccion
tabla-produccion:
	@echo ">>> Generando tabla de producción (333 modelos)..."
	$(PYTHON) -m scripts.genera_tabla_produccion
	@echo ">>> → reports/ProdDetails/tabla_333_modelos_produccion.xlsx"

## Congela el pronóstico productivo vigente (snapshot OOS, 4 padecimientos)
.PHONY: congela-pronostico
congela-pronostico:
	@echo ">>> Congelando pronóstico productivo (cola futura, ds > corte)..."
	$(PYTHON) scripts/pronostico_congelado.py freeze
	@echo ">>> → reports/ProdDetails/congelado/"

## Valida el congelado contra boletines posteriores al corte (desempeño honesto OOS)
.PHONY: valida-prospectivo
valida-prospectivo:
	@echo ">>> Validando pronóstico congelado vs realidad no vista..."
	$(PYTHON) scripts/pronostico_congelado.py validar
	@echo ">>> → reports/ProdDetails/validacion_prospectiva.html"

## Comparar métricas entre modelos (Excel + HTML)
.PHONY: compare-metrics
compare-metrics:
	@echo ">>> Generando comparativa de métricas..."
	$(PYTHON) -m scripts.compara_metricas
	@echo ">>> → reports/forecasts/comparacion_modelos/comparacion_metricas.xlsx"
	@echo ">>> → reports/forecasts/comparacion_modelos/comparacion_modelos.html"

## Avance 5: Prophet Base vs Ensemble (Prophet + XGBoost)
.PHONY: avance5
avance5:
	@echo ">>> Avance 5 — Modelo Final..."
	$(PYTHON) -m scripts.avance5_modelo_final $(ARGS)
	@echo ">>> → reports/forecasts/{prophet,ensemble,comparacion_modelos}/"

## Reporte Avance 5: Modelo Final (tablas + 18 graficos + Markdown)
.PHONY: reporte-avance5
reporte-avance5:
	@echo ">>> Reporte Avance 5 — Modelo Final..."
	$(PYTHON) -m scripts.genera_reporte_avance5 $(ARGS)
	@echo ">>> → reports/ProdDetails/avance5_modelo_final.md"
	@echo ">>> → reports/figures/ModeloFinal/"

## Flujo completo de modelado
.PHONY: model-pipeline
model-pipeline: train models-push predict report forecast-push
	@echo ">>> Pipeline de modelado completo."

#################################################################################
# ✅ CODE QUALITY                                                               #
#################################################################################

## Regenerar AGENTS.md y GEMINI.md como espejos de CLAUDE.md
.PHONY: sync-instrucciones
sync-instrucciones:
	$(PYTHON) scripts/sync_instrucciones.py

## Banco ampliado: 19 motores en pliegues de desarrollo (no selecciona ni publica)
.PHONY: banco-corre
banco-corre:
	$(PYTHON) -m scripts.banco_ampliado corre

## Banco ampliado: informe frente al naive y a los simples
.PHONY: banco-reporte
banco-reporte:
	$(PYTHON) -m scripts.banco_ampliado reporte

## Pruebas estadísticas del banco (Wilcoxon + Holm, Friedman/Nemenyi, Diebold-Mariano)
.PHONY: banco-estadistica
banco-estadistica:
	$(PYTHON) -m scripts.banco_estadistica

## Sensibilidad sin 2020-2021 en la historia (usa runs/banco_optuna/v2/datos.pkl)
.PHONY: banco-sensibilidad
banco-sensibilidad:
	$(PYTHON) -m scripts.banco_sensibilidad

## Búsqueda anidada con Optuna (requiere pip install -e ".[tuning]")
.PHONY: banco-optuna
banco-optuna:
	$(PYTHON) -m scripts.banco_optuna datos
	$(PYTHON) -m scripts.banco_optuna busca --trials 500 --alcance global
	$(PYTHON) -m scripts.banco_optuna busca --trials 100 --alcance padecimiento
	$(PYTHON) -m scripts.banco_optuna evalua

## Evidencia de MLOps y paquete reproducible del artículo de COMIA 2027
.PHONY: paper-comia
paper-comia:
	$(PYTHON) -m scripts.paper_comia_prospectivo
	$(PYTHON) -m scripts.paper_comia_guiones
	$(PYTHON) -m scripts.paper_comia_paquete

## Rescate de controles: compuerta completa del naive coherente en desarrollo (no publica)
.PHONY: banco-rescate
banco-rescate:
	$(PYTHON) -m scripts.banco_ampliado corre --motor naive_coherente_f4
	$(PYTHON) -m scripts.banco_rescate

## Política v2 en sombra: retroprueba en desarrollo (no publica ni reentrena)
.PHONY: sombra-retro
sombra-retro:
	$(PYTHON) -m scripts.sombra_v2 retro

## Política v2 en sombra: emisión congelada de los publicados del runner
.PHONY: sombra-emite
sombra-emite:
	$(PYTHON) -m scripts.sombra_v2 emite

## Política v2 en sombra: validación prospectiva (make sombra-valida EMISION=sombra_v2_...)
.PHONY: sombra-valida
sombra-valida:
	$(PYTHON) -m scripts.sombra_v2 valida $(EMISION)

## Lint: verificar formato y calidad
.PHONY: lint
lint:
	$(PYTHON) -m ruff format --check $(QUALITY_PATHS)
	$(PYTHON) -m ruff check $(QUALITY_PATHS)
	@echo ">>> Lint passed."

## Format: auto-formatear código
.PHONY: format
format:
	$(PYTHON) -m ruff check --fix $(QUALITY_PATHS)
	$(PYTHON) -m ruff format $(QUALITY_PATHS)
	@echo ">>> Formatted."

## Type check con mypy
.PHONY: typecheck
typecheck:
	$(PYTHON) -m mypy src/epiforecast/
	$(PYTHON) -m mypy scripts/run_isolated_pytest.py
	@for script in $(C7_SCRIPTS); do \
		$(PYTHON) -m mypy "$$script" || exit 1; \
	done
	@echo ">>> Type check passed."

## Ejecutar tests
.PHONY: test
test:
	$(PYTHON) -m coverage erase
	$(PYTHON) -m pytest -o addopts='' --strict-markers --tb=short -q tests/ \
		-m "not slow and not integration" --cov=src/epiforecast --cov-report= --cov-fail-under=0
	$(PYTHON) scripts/run_isolated_pytest.py --coverage
	$(PYTHON) -m coverage report
	@echo ">>> Tests passed."

## Tests lentos/integración, un proceso por archivo para aislar runtimes nativos
.PHONY: test-integration
test-integration:
	$(PYTHON) scripts/run_isolated_pytest.py

## Tests rápidos (sin slow/integration)
.PHONY: test-fast
test-fast:
	$(PYTHON) -m pytest tests/ -m "not slow and not integration" -x --no-cov
	@echo ">>> Fast tests passed."

## Quality gate completo (lint + typecheck + test)
.PHONY: quality
quality: lint typecheck test
	@echo ">>> Quality gate passed."

## Instalar pre-commit hooks
.PHONY: hooks
hooks:
	pre-commit install
	@echo ">>> Pre-commit hooks instalados."

## Limpiar archivos compilados
.PHONY: clean-py
clean-py:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete
	@echo ">>> Python cache limpiado."

#################################################################################
# 📦 DATA VERSION CONTROL (DVC)                                                #
#################################################################################

## Descargar datos desde S3
.PHONY: data-pull
data-pull:
	dvc pull
	@echo ">>> Datos sincronizados."

## Subir datos a S3
.PHONY: data-push
data-push:
	dvc push
	@echo ">>> Datos subidos a S3."

## Agregar nuevo PDF semanal (uso: make data-add PDF=ruta/archivo.pdf)
.PHONY: data-add
data-add:
ifndef PDF
	$(error Uso: make data-add PDF=ruta/al/archivo.pdf)
endif
	cp "$(PDF)" data/raw_PDFs/
	dvc add data/raw_PDFs
	@echo ">>> PDF agregado. Ejecuta 'make data-commit'."

## Commitear el puntero DVC de los PDFs y subirlos a S3 (el push de git va por PR)
.PHONY: data-commit
data-commit:
	git add data/raw_PDFs.dvc
	git commit -m "data: add new weekly PDF $$(date +%Y-%m-%d)"
	dvc push
	@echo ">>> PDFs en S3 y puntero commiteado. Abre una PR para integrarlo en main."

## Flujo semanal completo (uso: make data-weekly PDF=ruta/archivo.pdf)
.PHONY: data-weekly
data-weekly: data-add data-commit
	@echo ">>> Flujo semanal completado."

.PHONY: semana-revisa semana-observa semana-vistas
## Paso semanal único del runner: revisa (la lista de publicados sale del registry)
semana-revisa:
	$(PYTHON) -m scripts.paso_semanal revisa

## Paso semanal único del runner: registra la observación de un boletín
semana-observa:
ifndef PDF
	$(error Uso: make semana-observa PDF=<ruta.pdf> SALIDA=<dir> [WRITE=1 FIRST_AVAILABLE='<ISO|evidencia>'])
endif
	$(PYTHON) -m scripts.paso_semanal observa --pdf "$(PDF)" --salida "$(or $(SALIDA),runs/semana)" \
		$(if $(WRITE),--write) $(if $(FIRST_AVAILABLE),--first-available "$(FIRST_AVAILABLE)")

## Paso semanal único del runner: regenera las vistas del frontend
semana-vistas:
ifndef N
	$(error Uso: make semana-vistas N=<boletín> FE=<checkout del frontend>)
endif
	$(PYTHON) -m scripts.paso_semanal vistas --n $(N) --frontend "$(FE)"

## BLOQUEADO hasta P1: materializa 41/41, genera, corre los gates de la politica y
## sella. El cableado esta probado con repos sinteticos, no con datos reales; faltan
## P0.1, P0.2 y P0.8. Aborta en el preflight, antes de descargar o generar nada.
.PHONY: update-week
update-week:
	bash scripts/actualiza_semanal.sh

## Instala un staging YA SELLADO, y SOLO en un par de worktrees desechables nuevos:
## los crea desprendidos en los HEAD sellados, los registra, instala bajo lock y mide la
## completitud. Nunca toca los worktrees de trabajo. Ninguna operacion DVC (P0.11, C).
##   make update-week-apply MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>
.PHONY: update-week-apply
update-week-apply:
ifndef MANIFEST
	$(error Uso: make update-week-apply MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>)
endif
ifndef DESTINOS
	$(error Uso: make update-week-apply MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>)
endif
	$(PYTHON) -m scripts.refresh_staging prepare-worktrees \
		--manifiesto "$(MANIFEST)" \
		--repo-backend . \
		--repo-dashboard ../EpiForecast-IMSS-Dashboard \
		--destinos "$(DESTINOS)"
	$(PYTHON) -m scripts.refresh_staging apply \
		--manifiesto "$(MANIFEST)" --destinos "$(DESTINOS)"
	$(PYTHON) -m scripts.refresh_staging check-completeness \
		--manifiesto "$(MANIFEST)" --destinos "$(DESTINOS)"

## Retira el par desechable de un sello, ligado a su manifiesto (run_id + digest) y solo
## si git reconoce cada destino como worktree del repositorio registrado.
##   make update-week-discard MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>
.PHONY: update-week-discard
update-week-discard:
ifndef MANIFEST
	$(error Uso: make update-week-discard MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>)
endif
ifndef DESTINOS
	$(error Uso: make update-week-discard MANIFEST=runs/_refresh/<run_id>/manifest.json DESTINOS=runs/_release/<run_id>)
endif
	$(PYTHON) -m scripts.refresh_staging discard-worktrees \
		--manifiesto "$(MANIFEST)" --destinos "$(DESTINOS)"

## Ver estado de DVC
.PHONY: data-status
data-status:
	dvc status
	dvc list . --dvc-only

## Versionar modelos y subir a S3
.PHONY: models-push
models-push:
	dvc add models/
	dvc push
	@echo ">>> Modelos versionados y subidos."

## Versionar forecast y subir a S3
.PHONY: forecast-push
forecast-push:
	@echo ">>> Versionando archivos de forecast..."
	@find reports/forecasts -name "all_forecast_*.csv" | xargs -I {} dvc add {}
	dvc push
	@echo ">>> Forecasts versionados y subidos."

## Sync CSVs directo a S3 (sin DVC, acceso rápido)
.PHONY: s3-sync
s3-sync:
	aws s3 cp data/processed/data_inegi_General.csv s3://epiforecast-mx-data/latest/
	aws s3 cp data/processed/tableau.csv s3://epiforecast-mx-data/latest/
	aws s3 sync reports/forecasts/ s3://epiforecast-mx-data/latest/forecasts/ --exclude "*.png"
	@echo ">>> CSVs disponibles en s3://epiforecast-mx-data/latest/"

#################################################################################
# WEB DASHBOARD                                                                #
#################################################################################

## Web Knowledge Base
.PHONY: web-build web-dev
web-build:
	$(PYTHON) scripts/build_web_knowledge.py

## Sirve web_dashboard en localhost:3000
web-dev: web-build
	cd web_dashboard && npx serve -l 3000

#################################################################################
# 📦 PUBLICACION (C7)                                                          #
#################################################################################

.PHONY: readiness
## Cierra el carril local de publicacion de un release y deja evidencia gitignored.
##   make readiness DISEASE=<id> RELEASE=<ruta al bundle o su .dvc>
## No usa red ni credenciales. Termina en PASS_LOCAL + BLOCKED_EXTERNAL.
readiness:
	$(PYTHON) -m scripts.publication_readiness local \
		--disease $(DISEASE) \
		--release-target $(RELEASE) \
		--evidence-root runs/readiness/$(DISEASE)

.PHONY: prospective-week
## Incorpora un boletín al carril prospectivo AISLADO (sin legacy, train, DVC ni publicación).
##   make prospective-week DISEASE=<id> PDF=<ruta.pdf>
prospective-week:
ifndef DISEASE
	$(error Uso: make prospective-week DISEASE=<id> PDF=<ruta.pdf>)
endif
ifndef PDF
	$(error Uso: make prospective-week DISEASE=<id> PDF=<ruta.pdf>)
endif
	$(PYTHON) -m scripts.prospective_week \
		--disease $(DISEASE) \
		--pdf "$(PDF)" \
		--dry-run

.PHONY: prospective-week-record
## Tras un dry-run verde, materializa la observación y actualiza el estado prospectivo declarado.
## FIRST_AVAILABLE='<ISO con zona>|<evidencia>' registra la primera disponibilidad verificable.
prospective-week-record:
ifndef DISEASE
	$(error Uso: make prospective-week-record DISEASE=<id> PDF=<ruta.pdf>)
endif
ifndef PDF
	$(error Uso: make prospective-week-record DISEASE=<id> PDF=<ruta.pdf>)
endif
	$(PYTHON) -m scripts.prospective_week \
		--disease $(DISEASE) \
		--pdf "$(PDF)" \
		$(if $(FIRST_AVAILABLE),--first-available "$(FIRST_AVAILABLE)") \
		--write

#################################################################################
# 📖 HELP                                                                      #
#################################################################################

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n' + sys.stdin.read(); \
matches = re.findall(r'\n## (.*)\n(?:## .*\n)*(?:\.PHONY.*\n)*(?:## .*\n)*([a-zA-Z0-9_-]+):', lines); \
print('EpiForecast-MX — Available commands:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

.PHONY: help
help:
	@$(PYTHON) -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)
