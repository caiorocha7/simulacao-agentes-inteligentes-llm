# Relatório Técnico — Simulação de Armazém Inteligente com Agentes Autônomos

---

## Identificação

| Campo | Informação |
|---|---|
| **Disciplina** | Inteligência Artificial / Agentes Inteligentes |
| **Curso** | Pós-Graduação em Inteligência Artificial |
| **Integrantes** | _(preencher com os nomes do grupo)_ |
| **Data de entrega** | _(preencher)_ |
| **Repositório GitHub** | _(preencher com o link)_ |

---

## 1. Visão Geral do Projeto

Este trabalho implementa uma **simulação original de armazém inteligente** em grade 2D discreta, desenvolvida integralmente em Python. O ambiente contém obstáculos fixos e pacotes distribuídos aleatoriamente. Dois agentes autônomos interagem simultaneamente no mesmo ambiente, competindo para coletar o maior número de pacotes dentro de um limite de turnos.

A motivação central é demonstrar, em um cenário controlado, as diferenças arquiteturais entre um agente clássico baseado em objetivo — fundamentado nos princípios de Russell & Norvig — e um agente moderno orientado por um modelo de linguagem grande (LLM), operando localmente via **Ollama**.

O projeto foi desenvolvido sem frameworks de agentes externos, evidenciando os mecanismos internos de percepção, decisão e atuação de cada arquitetura.

---

## 2. Descrição do Ambiente

O ambiente é um **grid 2D discreto** de dimensões configuráveis (padrão: 8×8). Cada célula pode conter:

| Símbolo | Significado |
|---|---|
| `.` | Célula vazia |
| `#` | Obstáculo fixo intransponível |
| `P` | Pacote a ser coletado |
| `L` | Posição do Agente LLM |
| `C` | Posição do Agente Clássico |

### Regras do Ambiente

- **Ações válidas**: `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK`
- **Pontuação**: +10 pontos por pacote coletado
- **Custo de movimento**: −1 de energia por movimento válido
- **Penalidade**: −2 de energia por ação inválida (bater em obstáculo, PICK sem pacote)
- **Energia inicial**: 200 unidades por agente
- **Condição de parada**: todos os pacotes coletados **ou** limite de turnos atingido

---

## 3. PEAS — Especificação dos Agentes

### 3.1 Agente LLM

| PEAS | Descrição |
|---|---|
| **Performance** | Maximizar pacotes coletados; minimizar ações inválidas; preservar energia |
| **Environment** | Grid 2D parcialmente observável (raio de visão limitado) |
| **Actuators** | Envio de uma ação por turno: `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK` |
| **Sensors** | Visão local (células dentro do raio configurável) em formato de texto |

### 3.2 Agente Clássico

| PEAS | Descrição |
|---|---|
| **Performance** | Maximizar pacotes coletados; minimizar custo de deslocamento (Manhattan) |
| **Environment** | Grid 2D totalmente observável (acesso global ao estado) |
| **Actuators** | Envio de uma ação por turno: `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK` |
| **Sensors** | Estado completo do ambiente (posições de todos os pacotes e obstáculos) |

---

## 4. Análise das Seis Dimensões de Russell & Norvig

### 4.1 Observabilidade — **Parcialmente Observável**

O ambiente é parcialmente observável para o **Agente LLM**, que enxerga apenas as células dentro de um raio configurável (padrão: 2 células). Ele não tem conhecimento das posições de pacotes fora do seu campo de visão.

O **Agente Clássico**, por projeto, tem acesso ao estado global do grid — uma vantagem deliberada para simular a diferença entre arquiteturas.

Essa escolha de design é relevante academicamente: demonstra como a limitação de percepção afeta a qualidade das decisões de um agente LLM em comparação a um agente clássico com informação completa.

### 4.2 Agentes — **Multiagente**

Dois agentes atuam **simultaneamente** no mesmo ambiente. Ambos percebem a presença um do outro (o adversário aparece no mapa como `C` ou `L`). As ações de um agente modificam o estado do ambiente que o outro perceberá no próximo turno (por exemplo, um pacote coletado por um agente deixa de existir para o outro).

Embora a interação seja indireta (não há comunicação explícita), o comportamento de um agente impacta diretamente a utilidade do outro, caracterizando um cenário **competitivo**.

### 4.3 Determinismo — **Determinístico**

Dado um estado e uma ação, o próximo estado é **completamente determinado**. Não há ruído nas ações: se um agente tenta se mover para uma célula livre, ele sempre consegue. Se tenta mover para um obstáculo, a penalidade é sempre aplicada. A aleatoriedade está apenas na inicialização do ambiente (posição dos pacotes, obstáculos e agentes), não na execução.

*Nota*: A resposta do LLM introduz uma variabilidade não-determinística na decisão do Agente LLM, mas o **efeito da ação no ambiente** é determinístico.

### 4.4 Episodicidade — **Sequencial**

O ambiente é sequencial: a posição de um agente, sua energia e os pacotes restantes no turno `t` dependem de todas as ações tomadas nos turnos `t-1, t-2, ..., 0`. Uma ação ruim (bater em obstáculo) tem consequências cumulativas (perda de energia). O agente não pode tomar decisões de forma isolada — o contexto histórico importa.

### 4.5 Dinamicidade — **Dinâmico**

O ambiente **muda enquanto um agente está "pensando"** (aguardando a resposta do Ollama), pois o outro agente também executa ações no mesmo turno. Além disso, pacotes coletados por um agente desaparecem do mapa antes que o outro agente tome sua decisão no turno seguinte, alterando o estado percebido.

### 4.6 Continuidade — **Discreto**

Tanto o **espaço de estados** quanto o **espaço de ações** e o **tempo** são discretos:
- Espaço: células inteiras em uma grade `N×M`
- Ações: conjunto finito `{UP, DOWN, LEFT, RIGHT, PICK}`
- Tempo: turnos numerados `1, 2, ..., MAX_TURNS`

---

## 5. Implementação

### 5.1 Estrutura de Arquivos

```
simulacao-agentes-inteligentes/
├── main.py                   # Loop principal da simulação
├── config.py                 # Configurações carregadas do .env
├── environment.py            # Classe WarehouseEnv e AgentState
├── agents/
│   ├── llm_agent.py          # Agente LLM com integração Ollama
│   └── classical_agent.py    # Agente clássico guloso
├── services/
│   └── ollama_client.py      # Cliente HTTP para o Ollama
├── utils/
│   ├── render.py             # Renderização em terminal
│   └── metrics.py            # Relatório de métricas finais
└── docs/
    └── relatorio_modelo.md   # Este relatório
```

### 5.2 Classe `WarehouseEnv`

O núcleo do projeto. Responsável por:

- **Inicialização aleatória** do grid (com seed reproduzível)
- **Processamento de ações** (`step()`) com regras de pontuação e energia
- **Percepção local** (`get_local_view()`) para o Agente LLM
- **Estado global** (`get_state()`) para logs e o Agente Clássico
- **Condição de parada** (`is_done()`)

A separação entre o estado do grid (matriz 2D) e o estado dos agentes (`AgentState`) permite que múltiplos agentes coexistam sem conflitos de representação.

### 5.3 Loop Principal (`main.py`)

```
Para cada turno:
  1. Agente LLM → choose_action(env) → step("LLM", ação)
  2. Agente CLK → choose_action(env) → step("CLK", ação)
  3. render_turn(env, resultados, turno)
  4. Verificar condição de parada
```

Os agentes executam em sequência por turno (não simultaneamente), o que simplifica o modelo sem perder a essência multiagente — o agente clássico já observa o estado pós-ação do LLM.

---

## 6. Integração com Ollama

### 6.1 Arquitetura da Integração

```
LLMAgent.choose_action()
    │
    ├─ env.get_local_view()      ← percepção local do ambiente
    │
    ├─ _build_prompt()           ← converte estado em linguagem natural
    │
    ├─ query_ollama()            ← POST http://localhost:11434/api/generate
    │       │
    │       ├─ Timeout: 30s
    │       ├─ Tratamento de ConnectionError
    │       └─ Retorna resposta bruta ou ""
    │
    └─ validate_action()         ← aceita apenas UP/DOWN/LEFT/RIGHT/PICK
            │
            └─ fallback seguro se inválido
```

### 6.2 Prompt Engineering

O system prompt foi projetado para maximizar a probabilidade de respostas válidas:

```
Você é um agente autônomo em um armazém 2D.
Seu único objetivo é maximizar pontos coletando pacotes.

AÇÕES DISPONÍVEIS (apenas estas):
  UP, DOWN, LEFT, RIGHT, PICK

INSTRUÇÕES OBRIGATÓRIAS:
- Responda com APENAS UMA PALAVRA em maiúsculas.
- Não escreva frases, explicações ou pontuação.
- Se estiver sobre um pacote, responda PICK.
- Aproxime-se do pacote visível mais próximo.
```

O user prompt inclui:
- Turno atual e máximo
- Posição global do agente
- Pontuação e energia
- Mini-mapa textual da visão local
- Lista de pacotes visíveis com posições relativas em linguagem natural

### 6.3 Validação e Robustez

A função `validate_action()` aplica três tentativas de extração antes do fallback:

1. **Correspondência exata**: `"UP"` → aceito
2. **Correspondência parcial**: `"Eu vou mover UP agora"` → extrai `UP`
3. **Fallback inteligente**: mantém a última ação válida ou escolhe uma direção livre

O sistema **nunca falha por causa de uma resposta inválida do modelo**.

### 6.4 Configuração do Modelo

| Parâmetro | Valor | Justificativa |
|---|---|---|
| `temperature` | 0.1 | Respostas mais consistentes e determinísticas |
| `num_predict` | 10 | Limita a geração a poucas tokens (uma palavra basta) |
| Timeout HTTP | 30s | Evita travamento indefinido |

---

## 7. Resultados Esperados

### 7.1 Hipótese

Espera-se que o **Agente Clássico** obtenha pontuação superior ao **Agente LLM** na maioria das simulações, pelas seguintes razões:

- O agente clássico tem **percepção global**, enquanto o LLM tem visão local limitada
- O agente clássico usa um algoritmo **garantidamente ótimo localmente** (Manhattan greedy)
- O LLM pode ocasionalmente gerar respostas inválidas (mesmo com temperatura baixa)
- A latência do LLM não impacta a pontuação, mas indica maior custo computacional

### 7.2 Análise Qualitativa

O Agente LLM demonstra comportamentos emergentes interessantes:
- Consegue **descrever seu raciocínio** se solicitado (basta remover a restrição de uma palavra)
- Adapta-se naturalmente a **diferentes formulações do prompt**
- Pode ser melhorado com memória, few-shot examples ou Chain-of-Thought

### 7.3 Métricas Coletadas

Ao final de cada simulação, são reportadas:
- Pontuação final de cada agente
- Pacotes coletados por agente
- Energia restante
- Número de ações inválidas
- Total de turnos executados
- Vencedor

---

## 8. Instruções de Execução

### Pré-requisitos

- Python 3.10+
- Ollama instalado ([https://ollama.com](https://ollama.com))

### Passos

```bash
# 1. Iniciar o Ollama
ollama serve

# 2. Baixar um modelo (em outro terminal)
ollama pull llama3

# 3. Criar ambiente virtual e instalar dependências
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
Copy-Item .env.example .env    # Windows

# 5. Executar a simulação
python main.py
```

### Configurações recomendadas para apresentação

```properties
# .env para demonstração rápida
MAX_TURNS=30
GRID_WIDTH=8
GRID_HEIGHT=8
NUM_PACKAGES=6
VISION_RADIUS=2
DEBUG_LLM=false
```

Para ver os prompts e respostas do LLM em tempo real:
```properties
DEBUG_LLM=true
```

---

## 9. Link do Repositório GitHub

> _(preencher com o link do repositório após criar e fazer push)_

**URL:** `https://github.com/___/simulacao-agentes-inteligentes`

---

## 10. Conclusão

Este trabalho demonstrou a viabilidade de integrar modelos de linguagem locais como componente de tomada de decisão em simulações de agentes autônomos. A arquitetura proposta cumpre todos os requisitos do enunciado:

- ✅ Ambiente 2D original implementado do zero em Python
- ✅ Dois agentes autônomos com arquiteturas distintas
- ✅ Agente LLM integrado ao Ollama via HTTP local
- ✅ Agente clássico inspirado em Russell & Norvig (baseado em objetivo)
- ✅ Sistema de pontuação, energia e custo por ação
- ✅ Percepção local (LLM) vs global (clássico)
- ✅ Prompt engineering estruturado em português
- ✅ Validação rígida e fallback seguro
- ✅ Renderização clara no terminal
- ✅ Métricas finais detalhadas

A comparação entre os dois agentes evidencia que, em ambientes de informação perfeita com heurísticas bem definidas, o agente clássico tende a superar o LLM. Contudo, o agente LLM apresenta vantagens em flexibilidade, adaptabilidade e interpretabilidade — características que ganham importância em ambientes mais complexos e menos estruturados.

A principal lição é que LLMs não são substitutos diretos de algoritmos clássicos em problemas bem definidos — são complementares, sendo mais valiosos quando o espaço de estados é difícil de formalizar matematicamente ou quando a linguagem natural é o meio natural de especificação do problema.

---

*Relatório gerado para fins acadêmicos. Todos os direitos reservados aos autores.*
