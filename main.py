"""
main.py
--------
Ponto de entrada da simulação de armazém inteligente.

Fluxo principal:
  1. Inicializa o ambiente com o grid 2D.
  2. Cria o Agente LLM (cérebro via Ollama) e o Agente Clássico (guloso).
  3. Roda o loop de turnos até a condição de parada.
  4. Imprime o estado e resultado de cada turno no terminal.
  5. Exibe o relatório final de métricas.

Uso:
    python main.py
"""

import sys
import time

import config
from environment import WarehouseEnv
from agents.llm_agent import LLMAgent
from agents.classical_agent import ClassicalAgent
from utils.render import render_header, render_initial_state, render_turn
from utils.metrics import print_final_metrics


def main() -> None:
    # ── Cabeçalho ─────────────────────────────────────────────────────────────
    render_header()

    print(f"\n  Carregando configuração...")
    print(f"  Ollama URL:  {config.OLLAMA_URL}")
    print(f"  Modelo LLM:  {config.OLLAMA_MODEL}")
    print(f"  Grid:        {config.GRID_WIDTH}×{config.GRID_HEIGHT}")
    print(f"  Pacotes:     {config.NUM_PACKAGES}")
    print(f"  Obstáculos:  {config.NUM_OBSTACLES}")
    print(f"  Turnos máx:  {config.MAX_TURNS}")
    print(f"  Raio visão:  {config.VISION_RADIUS}")
    print(f"  Debug LLM:   {config.DEBUG_LLM}")

    # ── Inicialização ─────────────────────────────────────────────────────────
    env = WarehouseEnv(seed=42)
    env.reset()

    llm_agent = LLMAgent(agent_name="LLM")
    classical_agent = ClassicalAgent(agent_name="CLK")

    print("\n  Ambiente inicializado. Estado inicial:")
    render_initial_state(env)

    input("\n  Pressione ENTER para iniciar a simulação...")

    # ── Loop principal ────────────────────────────────────────────────────────
    stop_reason = "Limite de turnos atingido"

    while not env.is_done():
        env.advance_turn()
        turn = env.turn
        results = []

        # ── Agente LLM escolhe e executa ação ─────────────────────────────────
        try:
            llm_action = llm_agent.choose_action(env)
        except Exception as exc:
            print(f"  [ERRO] Agente LLM falhou ao escolher ação: {exc}")
            llm_action = "RIGHT"  # fallback de emergência

        llm_result = env.step("LLM", llm_action)
        results.append(llm_result)

        # ── Agente Clássico escolhe e executa ação ────────────────────────────
        try:
            clk_action = classical_agent.choose_action(env)
        except Exception as exc:
            print(f"  [ERRO] Agente Clássico falhou ao escolher ação: {exc}")
            clk_action = "RIGHT"

        clk_result = env.step("CLK", clk_action)
        results.append(clk_result)

        # ── Renderiza o turno ─────────────────────────────────────────────────
        render_turn(env, results, turn)

        # Verifica condição de parada após os movimentos
        if env.packages_remaining <= 0:
            stop_reason = "Todos os pacotes foram coletados!"
            break

        # Pequena pausa para leitura (remova se quiser velocidade máxima)
        time.sleep(0.3)

    # ── Resultado final ───────────────────────────────────────────────────────
    print_final_metrics(env, stop_reason)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Simulação interrompida pelo usuário.")
        sys.exit(0)
