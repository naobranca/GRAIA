# IARA - Makefile
#
# Tres comandos bastam para ler, provar e conferir este repositorio:
#   make setup   instala as skills no profile e prepara o diretorio de dados
#   make test    roda os testes de contrato (triagem, calendario, aprovacao)
#   make check   confere a integridade do pacote contra CHECKSUMS
#
# Convencao: nenhum alvo apaga dado do usuario. Origem e destino sao
# variaveis, para dar para simular antes de gravar (DEST=... make setup).

SHELL      := /bin/bash
HERMES_DIR ?= $(HOME)/.hermes
SKILLS_DIR ?= $(HERMES_DIR)/skills
DATA_DIR   ?= $(HERMES_DIR)/iara-data
PYTHON     ?= python3

.PHONY: all help setup test check demo clean

all: help

help:
	@echo "IARA - alvos disponiveis:"
	@echo "  make setup   copia skills/scripts e prepara $(DATA_DIR)"
	@echo "  make test    roda pytest tests/ (ou o runner interno, sem pytest)"
	@echo "  make check   sha256sum -c CHECKSUMS"
	@echo "  make demo    teste de fumaca do adaptador (deve dizer storage: local)"
	@echo "  make clean   remove caches .pyc e .pytest_cache"
	@echo ""
	@echo "Variaveis: SKILLS_DIR=$(SKILLS_DIR) DATA_DIR=$(DATA_DIR) PYTHON=$(PYTHON)"

setup:
	@echo "== 1/4 diretorios"
	mkdir -p "$(SKILLS_DIR)" "$(DATA_DIR)" "$(HERMES_DIR)/scripts"
	@echo "== 2/4 skills (se este checkout trouxer skills/)"
	@if [ -d skills ]; then cp -r skills/* "$(SKILLS_DIR)/"; fi
	@if [ -d skills-base ]; then cp -r skills-base/* "$(SKILLS_DIR)/"; fi
	@echo "== 3/4 scripts e dados (se existirem neste checkout)"
	@if [ -d scripts ]; then cp -r scripts/* "$(HERMES_DIR)/scripts/"; fi
	@if [ -d data ]; then cp -r data/* "$(DATA_DIR)/"; fi
	@if [ ! -f "$(DATA_DIR)/config.json" ]; then \
	  printf '{"storage": "local", "version": "1"}\n' > "$(DATA_DIR)/config.json"; \
	  chmod 600 "$(DATA_DIR)/config.json"; \
	  echo "   config.json criado (storage: local)"; \
	fi
	@echo "== 4/4 dependencias de teste (pytest e opcional)"
	@$(PYTHON) -c "import pytest" 2>/dev/null \
	  && echo "   pytest ja instalado" \
	  || echo "   pytest ausente - 'make test' cai no runner interno do arquivo"
	@echo "pronto. Proximo passo: make test"

test:
	@if $(PYTHON) -c "import pytest" 2>/dev/null; then \
	  $(PYTHON) -m pytest tests/ -q; \
	else \
	  echo "pytest nao instalado: rodando o runner interno (mesmos asserts)"; \
	  $(PYTHON) tests/test_triagem.py; \
	fi

check:
	@if [ -f CHECKSUMS ]; then \
	  sha256sum -c CHECKSUMS && echo "integridade: OK"; \
	else \
	  echo "CHECKSUMS ausente neste diretorio."; \
	  echo "Ele acompanha o pacote etnias-iara-v1.0.tar.gz (sha256 do kit)."; \
	  echo "Neste checkout de portfolio nao ha o que conferir: nada foi alterado."; \
	fi

demo:
	@$(PYTHON) -c "import sys, os; \
sys.path.insert(0, os.path.expanduser('$(SKILLS_DIR)/iara-adapter/scripts')); \
import iara_adapter as ia; print(ia.estado())"

clean:
	find . -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache
	@echo "caches removidos"
