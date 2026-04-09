"""
agents/llm_agent.py
--------------------
Agente autônomo cujo "cérebro" é um modelo de linguagem (LLM) rodando
localmente via Ollama.

Fluxo:
  1. Recebe a visão local do ambiente (raio configurável).
  2. Constrói um prompt em linguagem natural descrevendo o estado.
  3. Envia para o Ollama via services/ollama_client.py.
  4. Valida a resposta (apenas UP/DOWN/LEFT/RIGHT/PICK são aceitas).
  5. Aplica fallback seguro se a resposta vier inválida.
"""

from __future__ import annotations

from typing import Dict, List

from environment import PACKAGE, OBSTACLE, WarehouseEnv, VALID_ACTIONS, ACTION_DELTA
from services.ollama_client import query_ollama, validate_action

# ── System Prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """\
Você é um agente autônomo operando em um armazém 2D.
Seu único objetivo é maximizar pontos coletando pacotes.

REGRAS:
- O mapa é uma grade 2D. Você está na posição (0,0) relativa da sua visão local.
- Células com '#' são obstáculos intransponíveis.
- Células com 'P' contêm pacotes que valem 10 pontos ao coletar.
- Células com '.' estão vazias.
- 'L' é você. 'C' é o agente adversário.

AÇÕES DISPONÍVEIS (apenas estas):
  UP    → mover para cima (linha - 1)
  DOWN  → mover para baixo (linha + 1)
  LEFT  → mover para esquerda (coluna - 1)
  RIGHT → mover para direita (coluna + 1)
  PICK  → coletar pacote na sua posição atual

INSTRUÇÕES OBRIGATÓRIAS:
- Responda com APENAS UMA PALAVRA em maiúsculas.
- Não escreva frases, explicações ou pontuação.
- Se você estiver sobre um pacote (célula atual = P), responda PICK.
- Aproxime-se do pacote visível mais próximo.
- Evite obstáculos e bordas do mapa.
- Exemplo de resposta correta: UP
- Exemplo de resposta INCORRETA: "Vou mover para cima" ou "up"
"""


class LLMAgent:
    """
    Agente baseado em LLM local (Ollama).

    Usa percepção local (raio de visão limitado) para decidir ações,
    simulando um agente com conhecimento parcial do ambiente.
    """

    def __init__(self, agent_name: str = "LLM") -> None:
        self.name = agent_name
        self._last_action: str = "RIGHT"  # memória da última ação (fallback inteligente)

    # ── Interface pública ─────────────────────────────────────────────────────

    def choose_action(self, env: WarehouseEnv) -> str:
        """
        Constrói o prompt com a visão local, consulta o Ollama e
        retorna uma ação válida.
        """
        local_view = env.get_local_view(self.name)
        user_prompt = self._build_prompt(local_view)

        # Consulta ao modelo LLM via Ollama
        raw_response = query_ollama(SYSTEM_PROMPT, user_prompt)

        # Valida e normaliza a resposta
        action = validate_action(raw_response, fallback=self._smart_fallback(env))
        self._last_action = action
        return action

    # ── Construção de prompt ──────────────────────────────────────────────────

    def _build_prompt(self, view: Dict) -> str:
        """
        Constrói o prompt de usuário com o estado percebido em linguagem natural.
        """
        row, col = view["position"]
        lines: List[str] = []

        lines.append(f"=== TURNO {view['turn']} / {view['max_turns']} ===")
        lines.append(f"Sua posição global: linha {row}, coluna {col}")
        lines.append(f"Pontuação atual: {view['score']} pontos")
        lines.append(f"Energia restante: {view['energy']}")
        lines.append(f"Pacotes restantes no mapa: {view['packages_remaining']}")

        # Indicador direto se está sobre pacote
        if view["on_package"]:
            lines.append("⚠ ATENÇÃO: Você está SOBRE UM PACOTE agora!")

        lines.append("")
        lines.append("Mapa da sua visão local (você está em [0,0] relativo):")

        # Construir mini-mapa textual a partir das células visíveis
        lines.append(self._render_local_map(view["visible_cells"]))

        # Listar pacotes visíveis com distâncias relativas
        packages_visible = [
            c for c in view["visible_cells"] if c["cell"] == PACKAGE
        ]
        if packages_visible:
            lines.append("Pacotes visíveis e suas posições relativas:")
            for p in packages_visible:
                direction = self._relative_description(p["rel_row"], p["rel_col"])
                lines.append(
                    f"  - Pacote a {direction} (deslocamento: linha {p['rel_row']:+d}, col {p['rel_col']:+d})"
                )
        else:
            lines.append("Nenhum pacote visível no seu raio de visão.")

        lines.append("")
        lines.append("Qual é a sua próxima ação? Responda com UMA ÚNICA PALAVRA.")

        return "\n".join(lines)

    def _render_local_map(self, visible_cells: List[Dict]) -> str:
        """Renderiza o mini-mapa da visão local como string de texto."""
        if not visible_cells:
            return "(sem visão)"

        # Determinar dimensões
        rows = sorted(set(c["rel_row"] for c in visible_cells))
        cols = sorted(set(c["rel_col"] for c in visible_cells))

        cell_map = {(c["rel_row"], c["rel_col"]): c for c in visible_cells}

        map_lines = []
        for r in rows:
            row_str = ""
            for c in cols:
                if (r, c) in cell_map:
                    cell = cell_map[(r, c)]
                    if r == 0 and c == 0:
                        row_str += "L"  # posição do agente LLM
                    elif cell["agent"]:
                        row_str += "C"
                    else:
                        row_str += cell["cell"]
                else:
                    row_str += " "
            map_lines.append("  " + row_str)

        return "\n".join(map_lines)

    def _relative_description(self, dr: int, dc: int) -> str:
        """Converte deltas em descrição cardinal legível."""
        parts = []
        if dr < 0:
            parts.append(f"{abs(dr)} célula(s) acima")
        elif dr > 0:
            parts.append(f"{dr} célula(s) abaixo")
        if dc < 0:
            parts.append(f"{abs(dc)} célula(s) à esquerda")
        elif dc > 0:
            parts.append(f"{dc} célula(s) à direita")
        return " e ".join(parts) if parts else "mesma posição"

    # ── Fallback ──────────────────────────────────────────────────────────────

    def _smart_fallback(self, env: WarehouseEnv) -> str:
        """
        Fallback inteligente: tenta continuar na mesma direção ou
        escolhe uma direção livre aleatória.
        """
        import random
        ag = env.agents[self.name]

        # Se houver um pacote na posição atual, PICK
        from environment import PACKAGE as PKG
        if env.grid[ag.row][ag.col] == PKG:
            return "PICK"

        # Tenta manter a última ação se for válida
        if self._last_action in ACTION_DELTA:
            dr, dc = ACTION_DELTA[self._last_action]
            nr, nc = ag.row + dr, ag.col + dc
            if env.is_free(nr, nc):
                return self._last_action

        # Escolhe uma direção livre aleatória
        free = [
            action
            for action, (dr, dc) in ACTION_DELTA.items()
            if env.is_free(ag.row + dr, ag.col + dc)
        ]
        return random.choice(free) if free else "PICK"
