# 🤖 Simulação de Armazém Inteligente

> **Trabalho de Pós-Graduação em Inteligência Artificial**  
> Tema: Simulação e Agentes Inteligentes

**Grupo:**

| Integrante | Contribuição |
|---|---|
| Caio Vinicius Carvalho da Rocha | Arquitetura geral, `environment.py`, `ollama_client.py`, `llm_agent.py` |
| José Lucas de Vasconcelos Lucena | `classical_agent.py`, heurística de Manhattan, testes de validação |
| João Vitor Melo | `render.py`, `metrics.py`, renderização do terminal, README |
| Gabriel Felipe Baia Gentil | `config.py`, `.env`, `main.py`, testes de integração, documentação |

🔗 **Repositório:** [github.com/caiorocha7/simulacao-agentes-inteligentes-llm](https://github.com/caiorocha7/simulacao-agentes-inteligentes-llm.git)

---

## 📋 Visão Geral

Este projeto implementa uma **simulação de armazém inteligente** em grade 2D onde dois agentes autônomos competem para coletar pacotes espalhados pelo mapa. O ambiente é discreto, parcialmente observável (para o agente LLM) e multiagente.

A simulação é completamente implementada em **Python puro**, sem frameworks de agentes externos, e integra um **modelo de linguagem local via Ollama** como "cérebro" de um dos agentes.

```
╔══════════════════════════════════════════════════════════╗
║         SIMULAÇÃO DE ARMAZÉM INTELIGENTE                 ║
║    Agente LLM (Ollama) vs Agente Clássico (Guloso)       ║
╚══════════════════════════════════════════════════════════╝

    ┌────────┐
  0 │.#..P..P│   L = Agente LLM
  1 │..L..#..│   C = Agente Clássico
  2 │P.....C.│   P = Pacote
  3 │.#....#.│   # = Obstáculo
  4 │..P.P...│   . = Vazio
    └────────┘
```

---

## 🎯 Objetivo Acadêmico

Demonstrar na prática os conceitos de:

- **Agentes autônomos** e suas arquiteturas (reativo, baseado em objetivo, LLM-driven)
- **Ambiente de simulação** discreto, sequencial e multiagente
- **Integração de LLMs** como componente de tomada de decisão
- **Percepção local vs global** em sistemas multiagente
- **Análise comparativa** entre arquiteturas clássicas e baseadas em linguagem

---

## 🏗️ Arquitetura dos Agentes

### Agente 1 — LLM Agent `[L]`

| Característica | Detalhe |
|---|---|
| Backend | Ollama (LLM local) |
| Percepção | **Local** — visão limitada por raio configurável |
| Decisão | Prompt engineering em linguagem natural |
| Ações válidas | `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK` |
| Fallback | Ação segura automática se resposta inválida |
| Temperatura | 0.1 (respostas determinísticas) |

**Fluxo de decisão:**
```
Estado percebido → Prompt em PT-BR → Ollama → Validação → Ação
                                                    ↓ (inválida)
                                               Fallback seguro
```

O agente LLM recebe apenas a **visão local** (células dentro do raio de visão), simulando um agente com percepção limitada — uma escolha deliberada de design que torna o problema mais desafiador e realista.

### Agente 2 — Classical Agent `[C]`

| Característica | Detalhe |
|---|---|
| Arquitetura | Baseado em objetivo (Russell & Norvig) |
| Percepção | **Global** — enxerga o mapa inteiro |
| Estratégia | Gulosa — distância de Manhattan ao pacote mais próximo |
| Tomada de decisão | Determinística, sem aleatoriedade |
| Fallback | Movimento aleatório seguro se bloqueado |

**Fluxo de decisão:**
```
1. Está sobre pacote? → PICK
2. Encontrar pacote mais próximo (Manhattan)
3. Mover na direção que reduz a distância
4. Se bloqueado → movimento aleatório livre
```

---

## 🌍 Classificação do Ambiente (Russell & Norvig)

| Dimensão | Classificação | Justificativa |
|---|---|---|
| **Observabilidade** | Parcialmente observável | O agente LLM tem visão restrita por raio; o clássico tem acesso global |
| **Agentes** | Multiagente | Dois agentes atuam simultaneamente no mesmo ambiente |
| **Determinismo** | Determinístico | As ações têm efeitos previsíveis e fixos; sem ruído |
| **Episodicidade** | Sequencial | Ações anteriores afetam o estado futuro (energia, posição, pacotes) |
| **Dinamicidade** | Dinâmico | O ambiente muda entre as decisões (o outro agente também age) |
| **Continuidade** | Discreto | Grid 2D com passos discretos de tempo e espaço |

---

## 📁 Estrutura do Projeto

```
simulacao-agentes-inteligentes/
├── main.py                   # Ponto de entrada
├── config.py                 # Configurações via .env
├── environment.py            # Ambiente 2D (grid, agentes, regras)
├── agents/
│   ├── __init__.py
│   ├── llm_agent.py          # Agente baseado em LLM (Ollama)
│   └── classical_agent.py    # Agente clássico guloso
├── services/
│   ├── __init__.py
│   └── ollama_client.py      # Cliente HTTP para o Ollama
├── utils/
│   ├── __init__.py
│   ├── render.py             # Renderização do grid no terminal
│   └── metrics.py            # Relatório final de métricas
├── docs/
│   └── relatorio_modelo.md   # Relatório técnico acadêmico
├── .env.example              # Exemplo de variáveis de ambiente
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Pré-requisitos

- **Python 3.10+**
- **Ollama** instalado e rodando localmente
- Um modelo LLM baixado (ex: `llama3`, `mistral`, `qwen2.5-coder`)

---

## 🚀 Como Instalar e Executar

### 1. Instalar o Ollama

Acesse [https://ollama.com/download](https://ollama.com/download) e baixe o instalador para o seu sistema.

**Windows:** execute o `.exe` e reinicie o terminal. O Ollama inicia automaticamente como serviço — **não é necessário rodar `ollama serve` manualmente**.

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve   # manter rodando em um terminal separado
```

### 2. Baixar um modelo LLM

```bash
# ✅ Recomendado — mais leve (~400 MB), rápido para demonstração
ollama pull qwen2.5:0.5b

# Alternativas mais capazes (requerem mais RAM/disco)
ollama pull qwen2.5:1.5b   # ~1 GB
ollama pull gemma3:1b       # ~800 MB
ollama pull mistral         # ~4.1 GB
ollama pull llama3          # ~4.7 GB
```

Confirme o download:
```bash
ollama list
```

### 3. Clonar / abrir o projeto

```bash
cd simulacao-agentes-inteligentes
```

### 4. Criar e ativar o ambiente virtual

```bash
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Linux / macOS
python -m venv .venv
source .venv/bin/activate
```

### 5. Instalar dependências

```bash
pip install -r requirements.txt
```

### 6. Configurar variáveis de ambiente

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# Linux / macOS
cp .env.example .env
```

Edite o arquivo `.env` conforme necessário:

```properties
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=qwen2.5:0.5b
GRID_WIDTH=8
GRID_HEIGHT=8
NUM_PACKAGES=8
NUM_OBSTACLES=6
MAX_TURNS=50
VISION_RADIUS=2
DEBUG_LLM=false
```

### 7. Executar a simulação

```bash
python main.py
```

---

## 🖥️ Exemplo de Saída

```
╔══════════════════════════════════════════════════════════╗
║         SIMULAÇÃO DE ARMAZÉM INTELIGENTE                 ║
║    Agente LLM (Ollama) vs Agente Clássico                ║
╚══════════════════════════════════════════════════════════╝
  Carregando configuração...
  Ollama URL:  http://localhost:11434/api/generate
  Modelo LLM:  qwen2.5:0.5b
  Grid:        8×8

════════════════════════════════════════════════════════════
  TURNO   3  │  Pacotes restantes: 6
════════════════════════════════════════════════════════════
    ┌────────┐
  0 │.#..P..P│
  1 │..L..#..│
  2 │P.....C.│
  3 │.#....#.│
  4 │..P.P...│
    └────────┘
     01234567

  Agente LLM [L]        │ Pos (1,2) │ Score:   10 │ Energia: [████████░░]  167
  Agente Clássico [C]   │ Pos (2,6) │ Score:   20 │ Energia: [████████░░]  165

  Ações executadas:
    [LLM] ✔  UP     → Moveu UP → (0,2)
    [CLK] ✔  PICK   → Pacote coletado em (2,6)! +10 pts
────────────────────────────────────────────────────────────

╔══════════════════════════════════════════════════════════╗
║             RESULTADO FINAL DA SIMULAÇÃO                 ║
╠══════════════════════════════════════════════════════════╣
║  Motivo do encerramento: Todos os pacotes foram coletados!║
║  Turnos executados:      31                              ║
║  Pacotes restantes:      0                               ║
╠══════════════════════════════════════════════════════════╣
║  Agente         │    Score │  Pacotes │  Energia │  Inválidas ║
║────────────────────────────────────────────────────────────║
║  LLM [L]        │   30 pts │    3 pkgs│  142 eng │     2 inv ║
║  Clássico [C]   │   50 pts │    5 pkgs│  138 eng │     0 inv ║
╠══════════════════════════════════════════════════════════╣
║  🏆 VENCEDOR: Agente Clássico [C]  (50 pts vs 30 pts)   ║
╚══════════════════════════════════════════════════════════╝
```

---

## 🤖 Por que o Agente LLM está aderente ao enunciado?

1. **Uso de Ollama local**: A integração é feita via `requests` para `http://localhost:11434/api/generate`, sem depender de APIs pagas.

2. **Prompt Engineering estruturado**: O system prompt define rigorosamente o papel do agente, as ações disponíveis e o formato de resposta esperado.

3. **Percepção em linguagem natural**: O estado percebido é convertido em texto descritivo (incluindo mini-mapa, posições relativas de pacotes, energia e pontuação) antes de ser enviado ao modelo.

4. **Validação rígida da resposta**: A função `validate_action()` aceita apenas `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK`. Qualquer outra resposta aciona um fallback seguro.

5. **Autonomia real**: O agente decide por conta própria, baseado apenas na sua visão local — não há intervenção humana no loop de decisão.

6. **Temperatura baixa (0.1)**: Garante respostas mais consistentes e seguiras do modelo.

---

## 🔧 Variáveis de Ambiente

| Variável | Padrão | Descrição |
|---|---|---|
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Endpoint do Ollama |
| `OLLAMA_MODEL` | `qwen2.5:0.5b` | Modelo a utilizar |
| `GRID_WIDTH` | `8` | Largura do grid |
| `GRID_HEIGHT` | `8` | Altura do grid |
| `NUM_PACKAGES` | `8` | Número de pacotes |
| `NUM_OBSTACLES` | `6` | Número de obstáculos |
| `MAX_TURNS` | `50` | Limite de turnos |
| `VISION_RADIUS` | `2` | Raio de visão do agente LLM |
| `DEBUG_LLM` | `false` | Exibe prompt e resposta do LLM |

---

## 💡 Possíveis Melhorias

- **Pathfinding para o agente clássico**: Substituir a heurística gulosa por BFS/A* para evitar becos sem saída.
- **Memória para o agente LLM**: Manter um histórico das últimas ações e resultados no prompt, permitindo raciocínio mais contextualizado.
- **Interface gráfica**: Adicionar visualização com `pygame` ou `tkinter`.
- **Modo cooperativo**: Fazer os agentes colaborarem em vez de competirem.
- **Mais agentes**: Adicionar agentes adicionais com diferentes estratégias.
- **Avaliação estatística**: Rodar múltiplas simulações e gerar gráficos comparativos.
- **Fine-tuning do prompt**: Explorar diferentes estilos de prompt (Chain-of-Thought, few-shot) e medir o impacto na pontuação.
- **Agente reativo baseado em regras**: Adicionar um terceiro agente com arquitetura puramente reativa para comparação.
- **Exportação de logs**: Salvar cada turno em JSON para análise posterior.

---

## 📚 Referências

- Russell, S. & Norvig, P. (2022). *Artificial Intelligence: A Modern Approach* (4ª ed.). Pearson.
- [Ollama — Run LLMs locally](https://ollama.com)
- [Ollama API Documentation](https://github.com/ollama/ollama/blob/main/docs/api.md)
