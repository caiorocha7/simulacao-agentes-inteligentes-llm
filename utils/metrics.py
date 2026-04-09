"""
utils/metrics.py
-----------------
Funções auxiliares para calcular e imprimir métricas ao final da simulação.
"""

from __future__ import annotations

from typing import Dict

from environment import WarehouseEnv

SEP_WIDTH = 60


def print_final_metrics(env: WarehouseEnv, stop_reason: str) -> None:
    """
    Imprime o relatório final da simulação com métricas de cada agente
    e o vencedor da partida.

    Parâmetros:
        env:         Ambiente ao final da simulação.
        stop_reason: Motivo do encerramento ("Pacotes esgotados" ou "Limite de turnos").
    """
    agents = env.agents
    llm = agents.get("LLM")
    clk = agents.get("CLK")

    print("\n" + "╔" + "═" * (SEP_WIDTH - 2) + "╗")
    print("║" + " RESULTADO FINAL DA SIMULAÇÃO ".center(SEP_WIDTH - 2) + "║")
    print("╠" + "═" * (SEP_WIDTH - 2) + "╣")

    # Condição de parada
    print(f"║  Motivo do encerramento: {stop_reason:<32}║")
    print(f"║  Turnos executados:      {env.turn:<32}║")
    print(f"║  Pacotes restantes:      {env.packages_remaining:<32}║")

    print("╠" + "═" * (SEP_WIDTH - 2) + "╣")

    # Tabela de agentes
    _print_agent_row("Agente", "Score", "Pacotes", "Energia", "Inválidas", header=True)
    print("║" + "─" * (SEP_WIDTH - 2) + "║")

    for ag in [llm, clk]:
        if ag is None:
            continue
        label = "LLM [L]" if ag.name == "LLM" else "Clássico [C]"
        _print_agent_row(
            label,
            str(ag.score),
            str(ag.packages_collected),
            str(ag.energy),
            str(ag.invalid_actions),
        )

    print("╠" + "═" * (SEP_WIDTH - 2) + "╣")

    # Determinar vencedor
    winner_line = _determine_winner(llm, clk)
    print(f"║  {winner_line:<{SEP_WIDTH - 4}}║")

    print("╚" + "═" * (SEP_WIDTH - 2) + "╝\n")


def _print_agent_row(
    name: str,
    score: str,
    packages: str,
    energy: str,
    invalids: str,
    header: bool = False,
) -> None:
    """Imprime uma linha formatada da tabela de resultados."""
    row = (
        f"  {name:<14}│ {score:>7} pts │ {packages:>7} pkgs │"
        f" {energy:>6} eng │ {invalids:>8} inv"
    )
    print(f"║{row:<{SEP_WIDTH - 2}}║")


def _determine_winner(llm, clk) -> str:
    """Determina e formata a mensagem do vencedor."""
    if llm is None or clk is None:
        return "Dados insuficientes para determinar vencedor."

    if llm.score > clk.score:
        return f"🏆 VENCEDOR: Agente LLM [L]  ({llm.score} pts vs {clk.score} pts)"
    elif clk.score > llm.score:
        return f"🏆 VENCEDOR: Agente Clássico [C]  ({clk.score} pts vs {llm.score} pts)"
    else:
        return f"🤝 EMPATE!  Ambos com {llm.score} pontos."


def build_summary(env: WarehouseEnv) -> Dict:
    """
    Retorna um dicionário com o resumo final da simulação.
    Útil para testes ou exportação de dados.
    """
    return {
        "turns":              env.turn,
        "packages_remaining": env.packages_remaining,
        "agents": {
            name: {
                "score":              ag.score,
                "packages_collected": ag.packages_collected,
                "energy":             ag.energy,
                "actions_taken":      ag.actions_taken,
                "invalid_actions":    ag.invalid_actions,
            }
            for name, ag in env.agents.items()
        },
    }
