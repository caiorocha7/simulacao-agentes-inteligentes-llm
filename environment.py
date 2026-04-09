"""
environment.py
--------------
Implementação do ambiente de armazém 2D discreto.

Elementos do grid:
  EMPTY    → célula vazia
  OBSTACLE → obstáculo fixo
  PACKAGE  → pacote a ser coletado

Agentes são rastreados separadamente (não fazem parte da matriz do grid)
para permitir múltiplos agentes na mesma célula sem conflito de representação.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import config

# ── Constantes de célula ──────────────────────────────────────────────────────
EMPTY    = "."
OBSTACLE = "#"
PACKAGE  = "P"

# ── Ações válidas ─────────────────────────────────────────────────────────────
VALID_ACTIONS = {"UP", "DOWN", "LEFT", "RIGHT", "PICK"}

# Deltas de movimento (linha, coluna)
ACTION_DELTA: Dict[str, Tuple[int, int]] = {
    "UP":    (-1,  0),
    "DOWN":  ( 1,  0),
    "LEFT":  ( 0, -1),
    "RIGHT": ( 0,  1),
}


@dataclass
class AgentState:
    """Estado de um agente dentro do ambiente."""
    name: str                    # identificador legível
    row: int                     # posição linha
    col: int                     # posição coluna
    score: int = 0               # pontuação acumulada
    energy: int = config.INITIAL_ENERGY  # energia restante
    actions_taken: int = 0       # total de ações executadas
    invalid_actions: int = 0     # total de ações inválidas
    packages_collected: int = 0  # pacotes coletados


class WarehouseEnv:
    """
    Ambiente de armazém inteligente em grade 2D.

    Responsabilidades:
    - Manter o estado do grid (obstáculos, pacotes)
    - Registrar e atualizar o estado dos agentes
    - Processar ações e aplicar regras de pontuação/energia
    - Fornecer percepção local por agente
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        self.width  = config.GRID_WIDTH
        self.height = config.GRID_HEIGHT
        self.max_turns = config.MAX_TURNS
        self.vision_radius = config.VISION_RADIUS
        self._seed = seed
        self._rng  = random.Random(seed)

        # Grid e agentes são inicializados em reset()
        self.grid: List[List[str]] = []
        self.agents: Dict[str, AgentState] = {}
        self.turn: int = 0
        self.packages_remaining: int = 0

    # ── Inicialização ─────────────────────────────────────────────────────────

    def reset(self) -> None:
        """Reinicia o ambiente com novo estado aleatório."""
        self._rng = random.Random(self._seed)
        self.turn = 0

        # Grade vazia
        self.grid = [
            [EMPTY for _ in range(self.width)]
            for _ in range(self.height)
        ]

        # Posições já ocupadas (usadas para evitar sobreposição)
        occupied: set = set()

        # Colocar obstáculos
        for _ in range(config.NUM_OBSTACLES):
            pos = self._random_free_cell(occupied)
            if pos:
                r, c = pos
                self.grid[r][c] = OBSTACLE
                occupied.add(pos)

        # Colocar pacotes
        self.packages_remaining = 0
        for _ in range(config.NUM_PACKAGES):
            pos = self._random_free_cell(occupied)
            if pos:
                r, c = pos
                self.grid[r][c] = PACKAGE
                occupied.add(pos)
                self.packages_remaining += 1

        # Posicionar agentes
        self.agents = {}
        for name in ("LLM", "CLK"):
            pos = self._random_free_cell(occupied)
            if pos is None:
                # fallback: canto superior/inferior
                pos = (0, 0) if name == "LLM" else (self.height - 1, self.width - 1)
            r, c = pos
            occupied.add(pos)
            self.agents[name] = AgentState(name=name, row=r, col=c)

    def _random_free_cell(self, occupied: set) -> Optional[Tuple[int, int]]:
        """Retorna uma célula aleatória livre, ou None se não houver."""
        candidates = [
            (r, c)
            for r in range(self.height)
            for c in range(self.width)
            if self.grid[r][c] == EMPTY and (r, c) not in occupied
        ]
        if not candidates:
            return None
        return self._rng.choice(candidates)

    # ── Consultas de estado ───────────────────────────────────────────────────

    def is_done(self) -> bool:
        """Retorna True se a simulação deve encerrar."""
        return self.packages_remaining <= 0 or self.turn >= self.max_turns

    def is_free(self, row: int, col: int) -> bool:
        """Retorna True se a célula existe e não é obstáculo."""
        if not (0 <= row < self.height and 0 <= col < self.width):
            return False
        return self.grid[row][col] != OBSTACLE

    def get_state(self) -> Dict:
        """Retorna um snapshot completo do ambiente (para render/logs)."""
        return {
            "turn":               self.turn,
            "max_turns":          self.max_turns,
            "packages_remaining": self.packages_remaining,
            "agents":             {
                name: {
                    "row":                ag.row,
                    "col":                ag.col,
                    "score":              ag.score,
                    "energy":             ag.energy,
                    "packages_collected": ag.packages_collected,
                }
                for name, ag in self.agents.items()
            },
        }

    def get_grid_with_agents(self) -> List[List[str]]:
        """
        Retorna uma cópia do grid com as posições dos agentes sobrepostas.
        Útil apenas para renderização.
        """
        display = [row[:] for row in self.grid]
        for name, ag in self.agents.items():
            symbol = name[0]  # "L" ou "C"
            display[ag.row][ag.col] = symbol
        return display

    def get_local_view(self, agent_name: str) -> Dict:
        """
        Retorna a visão local do agente dentro do raio de visão configurado.
        Formato estruturado para facilitar a construção de prompts.
        """
        ag = self.agents[agent_name]
        r, c = ag.row, ag.col
        radius = self.vision_radius

        visible: List[Dict] = []
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < self.height and 0 <= nc < self.width):
                    continue
                cell = self.grid[nr][nc]
                # verifica se outro agente está nessa célula
                agent_here = None
                for oname, oag in self.agents.items():
                    if oname != agent_name and oag.row == nr and oag.col == nc:
                        agent_here = oname
                visible.append({
                    "rel_row": dr,
                    "rel_col": dc,
                    "abs_row": nr,
                    "abs_col": nc,
                    "cell":    cell,
                    "agent":   agent_here,
                })

        return {
            "agent_name":   agent_name,
            "position":     (r, c),
            "score":        ag.score,
            "energy":       ag.energy,
            "turn":         self.turn,
            "max_turns":    self.max_turns,
            "on_package":   self.grid[r][c] == PACKAGE,
            "visible_cells": visible,
            "packages_remaining": self.packages_remaining,
        }

    # ── Execução de ações ─────────────────────────────────────────────────────

    def step(self, agent_name: str, action: str) -> Dict:
        """
        Processa uma ação de um agente e atualiza o estado do ambiente.

        Retorna um dicionário com o resultado da ação.
        """
        ag = self.agents[agent_name]
        result = {
            "agent":   agent_name,
            "action":  action,
            "success": False,
            "message": "",
            "reward":  0,
        }

        ag.actions_taken += 1

        if action == "PICK":
            result = self._handle_pick(ag, result)
        elif action in ACTION_DELTA:
            result = self._handle_move(ag, action, result)
        else:
            # Ação totalmente inválida (não deveria chegar aqui por causa do fallback)
            ag.energy -= config.COST_INVALID
            ag.invalid_actions += 1
            result["message"] = f"Ação desconhecida '{action}'. Penalidade aplicada."
            result["reward"]  = -config.COST_INVALID

        return result

    def _handle_pick(self, ag: AgentState, result: Dict) -> Dict:
        """Tenta coletar um pacote na posição atual do agente."""
        if self.grid[ag.row][ag.col] == PACKAGE:
            self.grid[ag.row][ag.col] = EMPTY
            self.packages_remaining -= 1
            ag.score  += config.SCORE_PACKAGE
            ag.energy -= config.COST_MOVE
            ag.packages_collected += 1
            result["success"] = True
            result["message"] = f"Pacote coletado em ({ag.row},{ag.col})! +{config.SCORE_PACKAGE} pts"
            result["reward"]  = config.SCORE_PACKAGE - config.COST_MOVE
        else:
            ag.energy -= config.COST_INVALID
            ag.invalid_actions += 1
            result["message"] = "PICK sem pacote. Penalidade aplicada."
            result["reward"]  = -config.COST_INVALID
        return result

    def _handle_move(self, ag: AgentState, action: str, result: Dict) -> Dict:
        """Move o agente se a célula de destino for livre."""
        dr, dc = ACTION_DELTA[action]
        nr, nc = ag.row + dr, ag.col + dc

        if self.is_free(nr, nc):
            ag.row, ag.col = nr, nc
            ag.energy -= config.COST_MOVE
            result["success"] = True
            result["message"] = f"Moveu {action} → ({nr},{nc})"
            result["reward"]  = -config.COST_MOVE
        else:
            ag.energy -= config.COST_INVALID
            ag.invalid_actions += 1
            reason = "fora dos limites" if not (
                0 <= nr < self.height and 0 <= nc < self.width
            ) else "obstáculo"
            result["message"] = f"Movimento inválido {action} ({reason}). Penalidade."
            result["reward"]  = -config.COST_INVALID
        return result

    def advance_turn(self) -> None:
        """Avança o contador de turno."""
        self.turn += 1
