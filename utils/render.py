"""
utils/render.py
---------------
Funções de renderização do ambiente no terminal.

Símbolos utilizados:
  L  → Agente LLM
  C  → Agente Clássico
  P  → Pacote
  #  → Obstáculo
  .  → Célula vazia

Layout de cada turno:
  - Cabeçalho com número do turno e pacotes restantes
  - Grid 2D desenhado com bordas
  - Painel lateral com status dos agentes
  - Resultado das ações executadas no turno
"""

from __future__ import annotations

from typing import Dict, List

from environment import WarehouseEnv

# Paleta de símbolos
SYM_LLM      = "L"
SYM_CLK      = "C"
SYM_PACKAGE  = "P"
SYM_OBSTACLE = "#"
SYM_EMPTY    = "."

# Largura do separador
SEP_WIDTH = 60


def render_turn(
    env: WarehouseEnv,
    results: List[Dict],
    turn: int,
) -> None:
    """
    Imprime o estado do ambiente após um turno.

    Parâmetros:
        env:     Ambiente atual.
        results: Lista de resultados das ações (um por agente).
        turn:    Número do turno atual.
    """
    print("\n" + "═" * SEP_WIDTH)
    print(f"  TURNO {turn:>3}  │  Pacotes restantes: {env.packages_remaining}")
    print("═" * SEP_WIDTH)

    # Grid
    _print_grid(env)

    # Status dos agentes
    print()
    _print_agent_status(env)

    # Resultados das ações
    print()
    print("  Ações executadas:")
    for res in results:
        icon = "✔" if res["success"] else "✘"
        print(f"    [{res['agent']}] {icon}  {res['action']:<6} → {res['message']}")

    print("─" * SEP_WIDTH)


def _print_grid(env: WarehouseEnv) -> None:
    """Imprime o grid com borda e posições dos agentes sobrepostas."""
    grid = env.get_grid_with_agents()

    # Cabeçalho de colunas
    col_indices = "".join(str(c % 10) for c in range(env.width))
    print(f"    ┌{'─' * env.width}┐")

    for r, row in enumerate(grid):
        row_str = "".join(row)
        print(f" {r:2d} │{row_str}│")

    print(f"    └{'─' * env.width}┘")
    print(f"     {col_indices}")


def _print_agent_status(env: WarehouseEnv) -> None:
    """Imprime uma linha de status para cada agente."""
    agent_labels = {"LLM": "Agente LLM [L]", "CLK": "Agente Clássico [C]"}
    for name, ag in env.agents.items():
        label = agent_labels.get(name, name)
        bar = _energy_bar(ag.energy)
        print(
            f"  {label:<22} │ Pos ({ag.row},{ag.col}) │ "
            f"Score: {ag.score:>4} │ Energia: {bar} {ag.energy:>3}"
        )


def _energy_bar(energy: int, max_energy: int = 200, width: int = 10) -> str:
    """Retorna uma barra de energia visual."""
    filled = max(0, min(width, int(energy / max_energy * width)))
    return "[" + "█" * filled + "░" * (width - filled) + "]"


def render_header() -> None:
    """Imprime o cabeçalho inicial da simulação."""
    print("\n" + "╔" + "═" * (SEP_WIDTH - 2) + "╗")
    print("║" + " SIMULAÇÃO DE ARMAZÉM INTELIGENTE ".center(SEP_WIDTH - 2) + "║")
    print("║" + " Agente LLM (Ollama) vs Agente Clássico ".center(SEP_WIDTH - 2) + "║")
    print("╚" + "═" * (SEP_WIDTH - 2) + "╝")


def render_initial_state(env: WarehouseEnv) -> None:
    """Imprime a configuração inicial do ambiente."""
    import config
    print(f"\n  Grid: {env.width}×{env.height}  │  "
          f"Pacotes: {env.packages_remaining}  │  "
          f"Obstáculos: {config.NUM_OBSTACLES}  │  "
          f"Turnos máx: {env.max_turns}")
    print(f"  Modelo LLM: {config.OLLAMA_MODEL}  │  "
          f"Raio de visão do LLM: {env.vision_radius}")
    print()
    _print_grid(env)
    print()
    _print_agent_status(env)
    print("─" * SEP_WIDTH)
