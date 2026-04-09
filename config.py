"""
config.py
---------
Carrega as variáveis de ambiente do arquivo .env e expõe as configurações
do projeto com valores padrão seguros.
"""

import os
from dotenv import load_dotenv

# Carrega o arquivo .env (se existir)
load_dotenv()


def _get_int(key: str, default: int) -> int:
    """Lê uma variável de ambiente como inteiro, com fallback para o padrão."""
    try:
        return int(os.getenv(key, str(default)))
    except ValueError:
        return default


def _get_bool(key: str, default: bool) -> bool:
    """Lê uma variável de ambiente como booleano."""
    return os.getenv(key, str(default)).lower() in ("true", "1", "yes")


# ── Ollama ────────────────────────────────────────────────────────────────────
OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3")

# ── Grid ──────────────────────────────────────────────────────────────────────
GRID_WIDTH: int  = _get_int("GRID_WIDTH",  8)
GRID_HEIGHT: int = _get_int("GRID_HEIGHT", 8)

# ── Simulação ─────────────────────────────────────────────────────────────────
NUM_PACKAGES: int  = _get_int("NUM_PACKAGES",  8)
NUM_OBSTACLES: int = _get_int("NUM_OBSTACLES", 6)
MAX_TURNS: int     = _get_int("MAX_TURNS",     50)

# ── Percepção ─────────────────────────────────────────────────────────────────
VISION_RADIUS: int = _get_int("VISION_RADIUS", 2)

# ── Debug ─────────────────────────────────────────────────────────────────────
DEBUG_LLM: bool = _get_bool("DEBUG_LLM", False)

# ── Pontuação / Energia ───────────────────────────────────────────────────────
SCORE_PACKAGE: int    = 10   # pontos ganhos ao coletar um pacote
COST_MOVE: int        = 1    # custo de energia por movimento
COST_INVALID: int     = 2    # penalidade por ação inválida (bater em obstáculo)
INITIAL_ENERGY: int   = 200  # energia inicial de cada agente
