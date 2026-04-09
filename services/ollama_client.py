"""
services/ollama_client.py
--------------------------
Cliente HTTP para o servidor Ollama local.

Responsabilidades:
  - Enviar prompts para o endpoint /api/generate do Ollama.
  - Retornar a resposta limpa (string).
  - Tratar erros de conexão com mensagem clara.
  - Validar a ação retornada pelo modelo.
  - Aplicar fallback seguro caso a resposta seja inválida.
  - Logar prompt e resposta se DEBUG_LLM=true.
"""

from __future__ import annotations

import json
import re
import sys
from typing import Optional

import requests

import config

# Ações aceitas pelo ambiente
VALID_ACTIONS = {"UP", "DOWN", "LEFT", "RIGHT", "PICK"}

# Timeout da requisição HTTP (segundos)
HTTP_TIMEOUT = 30


def query_ollama(system_prompt: str, user_prompt: str) -> str:
    """
    Envia um prompt para o Ollama e retorna a resposta bruta do modelo.

    Em caso de falha de conexão ou timeout, retorna a string vazia ""
    para que o chamador aplique o fallback.

    Parâmetros:
        system_prompt: Instruções do sistema (papel do agente, regras).
        user_prompt:   Estado atual percebido pelo agente.

    Retorna:
        Resposta em texto do modelo, ou "" em caso de erro.
    """
    payload = {
        "model":  config.OLLAMA_MODEL,
        "prompt": f"{system_prompt}\n\nUsuário:\n{user_prompt}",
        "stream": False,
        "options": {
            "temperature": 0.1,   # baixa temperatura → respostas mais determinísticas
            "num_predict": 10,    # limita tokens gerados (queremos apenas 1 palavra)
        },
    }

    if config.DEBUG_LLM:
        print("\n" + "─" * 60)
        print("[DEBUG LLM] PROMPT ENVIADO:")
        print(payload["prompt"])
        print("─" * 60)

    try:
        response = requests.post(
            config.OLLAMA_URL,
            json=payload,
            timeout=HTTP_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        raw = data.get("response", "").strip()

        if config.DEBUG_LLM:
            print(f"[DEBUG LLM] RESPOSTA BRUTA: '{raw}'")
            print("─" * 60 + "\n")

        return raw

    except requests.exceptions.ConnectionError:
        _print_ollama_error("Não foi possível conectar ao Ollama.")
        return ""
    except requests.exceptions.Timeout:
        _print_ollama_error(f"Timeout após {HTTP_TIMEOUT}s esperando o Ollama.")
        return ""
    except requests.exceptions.HTTPError as exc:
        _print_ollama_error(f"Erro HTTP do Ollama: {exc}")
        return ""
    except (json.JSONDecodeError, KeyError) as exc:
        _print_ollama_error(f"Resposta inesperada do Ollama: {exc}")
        return ""


def validate_action(raw_response: str, fallback: str = "RIGHT") -> str:
    """
    Valida e normaliza a resposta do LLM.

    Estratégia:
      1. Converte para maiúsculas e remove espaços extras.
      2. Verifica se é exatamente uma ação válida.
      3. Tenta extrair uma ação válida do texto (caso o modelo tenha adicionado pontuação).
      4. Se nada funcionar, aplica o fallback.

    Parâmetros:
        raw_response: Texto bruto retornado pelo modelo.
        fallback:     Ação segura a usar se a resposta for inválida.

    Retorna:
        Uma ação válida (string).
    """
    if not raw_response:
        return fallback

    # Normaliza
    cleaned = raw_response.strip().upper()

    # Tentativa 1: correspondência exata
    if cleaned in VALID_ACTIONS:
        return cleaned

    # Tentativa 2: a resposta contém uma ação válida (ex: "UP." ou "Mover UP")
    for action in VALID_ACTIONS:
        pattern = r'\b' + re.escape(action) + r'\b'
        if re.search(pattern, cleaned):
            return action

    # Fallback: resposta inválida
    print(f"  [LLM] Resposta inválida: '{raw_response[:80]}' → usando fallback '{fallback}'")
    return fallback


def _print_ollama_error(message: str) -> None:
    """Imprime um aviso de erro do Ollama no terminal."""
    print(f"\n  ⚠ [OLLAMA] {message}", file=sys.stderr)
    print(
        "  ⚠ Verifique se o Ollama está rodando: ollama serve",
        file=sys.stderr,
    )
    print(
        f"  ⚠ E se o modelo está instalado: ollama pull {config.OLLAMA_MODEL}\n",
        file=sys.stderr,
    )
