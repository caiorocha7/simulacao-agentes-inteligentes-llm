"""
agents/classical_agent.py
--------------------------
Agente Clássico baseado em objetivo e utilidade.

Arquitetura inspirada em Russell & Norvig — "Artificial Intelligence: A Modern
Approach" (4ª ed.).

Estratégia:
  1. Identifica todos os pacotes visíveis no mapa global.
  2. Seleciona o pacote mais próximo por distância de Manhattan.
  3. Tenta se mover em direção a ele de forma gulosa.
  4. Se estiver sobre um pacote, executa PICK imediatamente.
  5. Fallback: ação aleatória segura se estiver bloqueado.

Classificação (Russell & Norvig):
  - Agente baseado em objetivo com função de utilidade implícita
    (minimizar distância, maximizar pacotes coletados).
"""

from __future__ import annotations

import random
from typing import List, Optional, Tuple

from environment import PACKAGE, OBSTACLE, WarehouseEnv, VALID_ACTIONS, ACTION_DELTA


class ClassicalAgent:
    """
    Agente clássico guloso baseado em objetivo.

    Não usa aprendizado nem LLM — apenas lógica determinística
    sobre o estado global do ambiente.
    """

    def __init__(self, agent_name: str = "CLK") -> None:
        self.name = agent_name

    # ── Interface pública ─────────────────────────────────────────────────────

    def choose_action(self, env: WarehouseEnv) -> str:
        """
        Decide a próxima ação com base no estado atual do ambiente.

        Recebe o ambiente completo (percepção global, privilegiada para
        este agente clássico — diferente do agente LLM que usa visão local).

        Retorna uma string de ação válida.
        """
        ag = env.agents[self.name]
        row, col = ag.row, ag.col

        # 1. Se estiver sobre um pacote → PICK imediatamente
        if env.grid[row][col] == PACKAGE:
            return "PICK"

        # 2. Encontrar o pacote mais próximo (distância Manhattan)
        target = self._find_nearest_package(env, row, col)

        if target is not None:
            action = self._greedy_move_toward(env, row, col, target)
            if action:
                return action

        # 3. Fallback: ação aleatória segura
        return self._safe_random_action(env, row, col)

    # ── Lógica interna ────────────────────────────────────────────────────────

    def _find_nearest_package(
        self, env: WarehouseEnv, row: int, col: int
    ) -> Optional[Tuple[int, int]]:
        """Retorna a posição do pacote mais próximo por distância de Manhattan."""
        best_dist = float("inf")
        best_pos: Optional[Tuple[int, int]] = None

        for r in range(env.height):
            for c in range(env.width):
                if env.grid[r][c] == PACKAGE:
                    dist = abs(r - row) + abs(c - col)
                    if dist < best_dist:
                        best_dist = dist
                        best_pos = (r, c)

        return best_pos

    def _greedy_move_toward(
        self,
        env: WarehouseEnv,
        row: int,
        col: int,
        target: Tuple[int, int],
    ) -> Optional[str]:
        """
        Escolhe a ação de movimento que mais reduz a distância de Manhattan
        até o alvo, respeitando obstáculos e limites do grid.

        Retorna None se nenhuma direção útil estiver livre.
        """
        tr, tc = target

        # Candidatos ordenados pela redução de distância (maior para menor)
        candidates: List[Tuple[int, str]] = []
        for action, (dr, dc) in ACTION_DELTA.items():
            nr, nc = row + dr, col + dc
            if env.is_free(nr, nc):
                new_dist = abs(tr - nr) + abs(tc - nc)
                candidates.append((new_dist, action))

        if not candidates:
            return None

        # Ordena pela menor distância resultante
        candidates.sort(key=lambda x: x[0])
        return candidates[0][1]

    def _safe_random_action(
        self, env: WarehouseEnv, row: int, col: int
    ) -> str:
        """
        Retorna uma ação de movimento aleatória para células livres.
        Usado como fallback quando o agente está bloqueado.
        """
        free_actions = [
            action
            for action, (dr, dc) in ACTION_DELTA.items()
            if env.is_free(row + dr, col + dc)
        ]

        if free_actions:
            return random.choice(free_actions)

        # Último recurso: tentar PICK (mesmo que não tenha pacote, o env trata a penalidade)
        return "PICK"
