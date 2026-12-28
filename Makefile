# Application seule  :  make app      (crée .venv au premier lancement, aucune installation requise)
# Pipeline complet   :  make all      (après : conda activate genom)
# Étape par étape    :  make download / ingest / spark / analyses / graph / gnn / cvae / powerbi
SHELL := /bin/bash
PY := python
# Python de l'application : le .venv du projet s'il existe, sinon le python actif.
APP_PY := $(shell .venv/bin/python -c "" 2>/dev/null && echo .venv/bin/python || command -v python3 || echo python)
export PYTORCH_ENABLE_MPS_FALLBACK=1
export PYSPARK_PYTHON := $(shell which python)

.PHONY: env download ingest spark analyses enrich graph gnn cvae powerbi app app-env all clean check

env:            ## crée l'environnement conda
	mamba env create -f environment.yml || conda env create -f environment.yml

check:          ## vérifie l'installation
	$(PY) -c "import pyspark, torch, torch_geometric, xgboost, shap, gseapy, streamlit; \
	print('pyspark', pyspark.__version__, '| torch', torch.__version__, '| MPS', torch.backends.mps.is_available())"
	java -version

download:       ## Étape 1 — téléchargement (~1,2 Go)
	bash scripts/download_all.sh

ingest:         ## Étape 1 — conversion en parquet standard
	$(PY) src/a_ingest/01_geo_to_parquet.py
	$(PY) src/a_ingest/02_gtex_to_parquet.py

spark:          ## Outil A — harmonisation + statistiques PySpark
	$(PY) src/a_ingest/03_spark_harmonize.py

analyses:       ## Étapes 2 à 5 — Outil B
	$(PY) src/b_analysis/04_sex_de.py
	$(PY) src/b_analysis/05_hormone_de.py
	$(PY) src/b_analysis/06_chromosome.py
	$(PY) src/b_analysis/07_fcg_interaction.py

enrich:         ## Outil B — enrichissements (Internet requis)
	$(PY) src/b_analysis/08_enrichment.py

graph:          ## Outil C — graphe de régulation
	$(PY) src/c_graph/09_build_graph.py

gnn:            ## Outil C — GAT vs GCN vs XGBoost + SHAP
	$(PY) src/c_graph/10_train_gnn.py --device cpu --seeds 5

cvae:           ## Outil E — VAE conditionnel (GPU Apple MPS)
	$(PY) src/e_cvae/11_cvae.py --device mps --epochs 400
	$(PY) src/e_cvae/13_validate_cvae.py

powerbi:        ## Outil D — export CSV pour Power BI
	$(PY) src/d_powerbi/12_export_powerbi.py

app-env:        ## crée .venv avec les seules dépendances de l'application (~1 min)
	python3 -m venv --clear .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -r requirements-app.txt
	@echo ""
	@echo "  ✓ Environnement prêt. Lancez maintenant :  make app"

app:            ## Application de visualisation (installe .venv au besoin)
	@$(APP_PY) -c "import streamlit" 2>/dev/null || { \
	  echo ""; \
	  echo "  streamlit n'est pas installé — création de l'environnement du projet…"; \
	  echo ""; \
	  $(MAKE) app-env; }
	@test -f results/de_sex.parquet || { \
	  echo ""; \
	  echo "  ⚠ Le dossier results/ est vide : l'application s'ouvrira sans données."; \
	  echo "    Lancez d'abord le pipeline (make download ingest spark analyses),"; \
	  echo "    ou copiez le dossier results/ depuis la machine où il a déjà tourné."; \
	  echo ""; }
	@RUN=$$(.venv/bin/python -c "" 2>/dev/null && echo .venv/bin/python || echo "$(APP_PY)"); \
	 echo "  → $$RUN -m streamlit run app/app.py"; echo ""; \
	 exec $$RUN -m streamlit run app/app.py

all: download ingest spark analyses enrich graph gnn cvae powerbi

clean:          ## supprime les résultats (garde les données brutes)
	rm -rf data/processed/* data/harmonized/* results/* powerbi/*.csv
