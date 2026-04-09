# Relatório Técnico — Trabalho Prático: Simulação e Agência Inteligente

**Disciplina:** Inteligência Artificial
**Curso:** Pós-Graduação em Inteligência Artificial
**Data de entrega:** 09 de abril de 2026

---

## 1. Identificação

**Integrantes do grupo e contribuições individuais:**

| Integrante | Contribuição Principal |
|---|---|
| Caio Vinicius Carvalho da Rocha | Arquitetura geral do projeto, implementação do ambiente (`environment.py`), integração com Ollama (`ollama_client.py`) e agente LLM (`llm_agent.py`) |
| José Lucas de Vasconcelos Lucena | Implementação do agente clássico (`classical_agent.py`), definição da heurística de Manhattan, testes de validação das ações e verificação do comportamento do agente em cenários com obstáculos |
| João Vitor da Resenha | Desenvolvimento dos módulos utilitários (`render.py` e `metrics.py`), design da renderização do grid no terminal, formatação do relatório de métricas finais e elaboração do README |
| Gabriel Felipe Baia Gentil | Configuração do ambiente de execução (`config.py`, `.env`, `requirements.txt`), integração e testes do fluxo completo da simulação (`main.py`), validação da instalação do Ollama e documentação técnica do relatório |

**Repositório Git:** https://github.com/caiorocha7/simulacao-agentes-inteligentes-llm.git

---

## 2. Visão Geral do Projeto

Este trabalho implementa uma simulação original de **armazém inteligente** em grade 2D discreta, desenvolvida integralmente em Python. O ambiente é composto por obstáculos fixos e pacotes distribuídos aleatoriamente no mapa. Dois agentes autônomos operam simultaneamente, competindo para coletar o maior número de pacotes dentro de um limite de turnos.

O diferencial central do projeto é a **integração real com um modelo de linguagem grande (LLM) rodando localmente** via **Ollama** — ferramenta que permite executar modelos como `qwen2.5`, `llama3` e `mistral` sem dependência de APIs externas pagas. Um dos agentes tem seu processo de tomada de decisão inteiramente mediado por esse modelo, recebendo descrições textuais do ambiente e respondendo com ações válidas.

O segundo agente utiliza uma **arquitetura clássica baseada em objetivo**, inspirada diretamente nos fundamentos de Russell & Norvig (2022, cap. 2), operando por heurística gulosa com distância de Manhattan.

Os agentes implementados são:

- **Agente LLM `[L]`:** toma decisões a partir de uma percepção local do ambiente, convertida em linguagem natural e enviada ao modelo via HTTP. A resposta é validada e normalizada antes de ser executada no ambiente.
- **Agente Clássico `[C]`:** opera com percepção global do mapa, identifica o pacote mais próximo pela distância de Manhattan e executa movimentos determinísticos em sua direção.

---

## 3. Especificação da Tarefa (PEAS)

A especificação PEAS é apresentada separadamente para cada agente, pois possuem capacidades perceptivas distintas.

### 3.1 Agente LLM `[L]`

| Componente | Descrição |
|---|---|
| **Performance** | Maximizar pacotes coletados (+10 pts/pacote); minimizar ações inválidas (-2 energia); preservar energia (-1 por movimento); superar o adversário em pontuação final |
| **Environment** | Grade 2D discreta; obstáculos fixos; pacotes coletáveis; agente adversário; limite de turnos; parcialmente observável (raio de visão configurável) |
| **Actuators** | `UP` (linha -1), `DOWN` (linha +1), `LEFT` (coluna -1), `RIGHT` (coluna +1), `PICK` (coletar pacote) |
| **Sensors** | Células no raio de visão local (vazio, obstáculo, pacote, adversário); posição absoluta; pontuação; energia; número do turno |

### 3.2 Agente Clássico `[C]`

| Componente | Descrição |
|---|---|
| **Performance** | Maximizar pacotes coletados; minimizar distância percorrida; minimizar ações inválidas |
| **Environment** | Grade 2D discreta com percepção **global** — acesso ao estado completo do mapa |
| **Actuators** | `UP`, `DOWN`, `LEFT`, `RIGHT`, `PICK` |
| **Sensors** | Estado completo do grid (todos os pacotes e obstáculos); posição do adversário; energia e pontuação próprias |

---

## 4. Análise do Ambiente

O ambiente foi classificado segundo as seis dimensões propostas por Russell & Norvig (2022, cap. 2).

### 4.1 Totalmente Observável vs. Parcialmente Observável — PARCIALMENTE OBSERVÁVEL

O Agente LLM percebe apenas as células dentro de um raio configurável (padrão: 2 células). Pacotes e obstáculos fora desse raio são completamente invisíveis para ele, exigindo que o modelo infira a melhor ação com informação incompleta. O Agente Clássico, por decisão de projeto, recebe o estado global do grid. Essa assimetria intencional demonstra como a limitação perceptiva afeta a qualidade das decisões e justifica o uso de um LLM — capaz de raciocinar sob incerteza — para o agente com visão restrita.

### 4.2 Agente Único vs. Multiagente — MULTIAGENTE

Dois agentes autônomos e independentes atuam no mesmo ambiente a cada turno. Não há comunicação direta entre eles, mas suas ações geram interferência indireta: um pacote coletado por um agente desaparece do mapa para o outro. O Agente LLM percebe o adversário quando ele entra em seu campo de visão (símbolo `C` no mini-mapa do prompt). Trata-se de um cenário multiagente competitivo com interação indireta.

### 4.3 Determinístico vs. Estocástico — DETERMINÍSTICO

O efeito de cada ação no ambiente é completamente previsível: mover para uma célula livre sempre resulta em deslocamento; tentar mover para um obstáculo sempre resulta em penalidade. Não há ruído, falhas de atuação ou elementos probabilísticos no modelo de transição de estados. A variabilidade nas respostas do LLM (quando a temperatura é maior que zero) não torna o ambiente estocástico — apenas a decisão do agente pode variar, não o efeito da ação executada.

### 4.4 Episódico vs. Sequencial — SEQUENCIAL

O ambiente é sequencial porque o resultado de cada ação afeta permanentemente o estado do sistema. A posição do agente, sua energia acumulada e os pacotes restantes no turno `t` dependem de todas as ações anteriores. Uma sequência de movimentos inválidos pode deixar o agente sem energia para alcançar pacotes distantes. Não é possível tomar decisões ótimas sem considerar o contexto histórico da simulação.

### 4.5 Estático vs. Dinâmico — DINÂMICO

O ambiente se modifica entre o momento em que um agente inicia seu processo de decisão e o momento em que executa sua ação. Enquanto o Agente LLM aguarda a resposta do modelo (latência da chamada HTTP ao Ollama), o estado pode ter sido alterado pela ação do Agente Clássico no mesmo turno. Pacotes coletados desaparecem imediatamente do mapa, alterando o estado percebido pelo agente na sequência.

### 4.6 Discreto vs. Contínuo — DISCRETO

O espaço de estados, o espaço de ações e o tempo são todos discretos. O mapa é uma grade N×M de células inteiras; as ações pertencem ao conjunto finito `{UP, DOWN, LEFT, RIGHT, PICK}`; e o tempo avança em turnos numerados. Não há posições intermediárias nem grandezas contínuas no modelo.

---

## 5. Implementação

### 5.1 Tecnologias Utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python 3.10+ | Linguagem principal de implementação |
| Ollama | Servidor local de modelos LLM (sem API externa ou custo) |
| `qwen2.5:0.5b` | Modelo LLM padrão (~400 MB, executado 100% localmente) |
| `requests` | Comunicação HTTP com o servidor Ollama |
| `python-dotenv` | Gerenciamento de variáveis de ambiente via arquivo `.env` |

### 5.2 Estrutura de Arquivos

```
simulacao-agentes-inteligentes/
├── main.py                 # Loop principal da simulação
├── config.py               # Configurações carregadas do .env
├── environment.py          # Classe WarehouseEnv, AgentState e regras
├── agents/
│   ├── llm_agent.py        # Agente LLM com integração ao Ollama
│   └── classical_agent.py  # Agente clássico guloso (Manhattan)
├── services/
│   └── ollama_client.py    # Cliente HTTP para Ollama + validação
├── utils/
│   ├── render.py           # Renderização do grid no terminal
│   └── metrics.py          # Relatório de métricas finais
└── docs/
    └── relatorio_modelo.md
```

### 5.3 Implementação do Ambiente

O ambiente é implementado na classe `WarehouseEnv`, que mantém uma matriz 2D (`grid`) e um dicionário de objetos `AgentState` — um por agente. A separação entre o estado do grid e o estado dos agentes permite que múltiplos agentes coexistam sem conflito de representação.

O método `step(agent_name, action)` processa cada ação, aplica as regras e retorna o resultado. O método `get_local_view(agent_name)` retorna somente as células dentro do raio de visão, sendo utilizado exclusivamente pelo Agente LLM.

**Regras de pontuação e energia:**

| Evento | Efeito |
|---|---|
| Movimento válido | -1 de energia |
| Coleta de pacote (`PICK`) | +10 pontos, -1 de energia |
| Ação inválida (obstáculo ou `PICK` sem pacote) | -2 de energia |
| Energia inicial | 200 unidades por agente |

### 5.4 Agente Clássico — Arquitetura Baseada em Objetivo

O `ClassicalAgent` implementa um agente baseado em objetivo com função de utilidade implícita. Seu ciclo de decisão por turno é:

1. Se houver pacote na célula atual → executa `PICK`.
2. Calcula a distância de Manhattan até cada pacote no mapa e seleciona o mais próximo.
3. Entre as células livres adjacentes, escolhe aquela que mais reduz a distância ao alvo.
4. Se todas as direções úteis estiverem bloqueadas → movimento aleatório para célula livre (fallback).

O agente é determinístico, eficiente e serve como linha de base para comparação com o Agente LLM.

### 5.5 Agente LLM — Arquitetura Baseada em Modelo de Linguagem

O `LLMAgent` delega a tomada de decisão a um modelo de linguagem executado localmente via **Ollama**. A integração ocorre via chamada HTTP ao endpoint `http://localhost:11434/api/generate`, sem nenhuma dependência externa.

**Fluxo de decisão por turno:**

```
1. get_local_view()    → percepção local (células no raio de visão)
2. _build_prompt()     → converte o estado em texto natural (PT-BR)
3. query_ollama()      → POST HTTP ao Ollama (system prompt + user prompt)
4. validate_action()   → valida a resposta; aplica fallback se inválida
5. env.step()          → executa a ação no ambiente
```

**Prompt engineering:** o system prompt define o papel do agente, lista as cinco ações válidas e exige resposta de uma única palavra em maiúsculas. O user prompt inclui mini-mapa textual da visão local, posição global, pontuação, energia e lista de pacotes visíveis com direções em linguagem natural.

**Validação e robustez:** a função `validate_action()` aplica três níveis antes do fallback:

1. Correspondência exata com o conjunto `{UP, DOWN, LEFT, RIGHT, PICK}`.
2. Extração por expressão regular dentro do texto retornado (ex: "Vou mover UP" → `UP`).
3. Fallback inteligente: mantém a última direção válida ou escolhe uma célula livre aleatória.

O sistema nunca interrompe a execução por causa de resposta inválida do modelo ou falha de conexão.

**Parâmetros do modelo:**

| Parâmetro | Valor | Justificativa |
|---|---|---|
| Modelo padrão | `qwen2.5:0.5b` | Mais leve (~400 MB), adequado para demonstração |
| Temperatura | 0.1 | Respostas mais consistentes e previsíveis |
| Tokens máximos | 10 | Uma palavra é suficiente; limita custo de geração |
| Timeout HTTP | 30 s | Evita travamento indefinido por lentidão do modelo |

---

## 6. Resultados Esperados

A simulação permite comparar quantitativamente as duas arquiteturas no mesmo ambiente controlado:

- O **Agente Clássico** tende a apresentar pontuação superior devido à percepção global e à otimalidade local da heurística de Manhattan.
- O **Agente LLM** demonstra maior flexibilidade e interpretabilidade — seu raciocínio pode ser lido diretamente no prompt —, mas está sujeito à latência do modelo e à limitação da visão local.
- A taxa de ações inválidas do Agente LLM é um indicador direto da qualidade do prompt e da capacidade do modelo de seguir instruções estruturadas.

Métricas coletadas ao final de cada simulação: pontuação total, pacotes coletados, energia restante, ações executadas, ações inválidas e vencedor.

---

## 7. Repositório

**Link do repositório Git:**
https://github.com/caiorocha7/simulacao-agentes-inteligentes-llm.git

---

## 8. Instruções de Execução

### Pré-requisitos

- Python 3.10 ou superior
- Ollama instalado (https://ollama.com/download)

### Passo a passo

```powershell
# 1. Baixar o modelo após instalar o Ollama
ollama pull qwen2.5:0.5b

# 2. Criar e ativar o ambiente virtual (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar variáveis de ambiente
Copy-Item .env.example .env

# 5. Executar a simulação
python main.py
```

> No Windows, o Ollama inicia automaticamente como serviço após a instalação — não é necessário executar `ollama serve` manualmente.
>
> Para exibir os prompts e respostas do modelo em tempo real, defina `DEBUG_LLM=true` no arquivo `.env`.

---

## 9. Conclusão

Este trabalho demonstrou a viabilidade de integrar modelos de linguagem grandes como componente de tomada de decisão em simulações de agentes autônomos, utilizando exclusivamente ferramentas locais e gratuitas.

A comparação entre os dois agentes evidencia um trade-off fundamental: o Agente Clássico é mais eficiente e previsível em ambientes bem definidos; o Agente LLM é mais flexível e interpretável — bastaria alterar o prompt para modificar completamente seu comportamento, sem reescrever código.

O projeto atende às exigências do enunciado: implementa uma simulação original em Python, dois agentes com arquiteturas distintas, integração real com Ollama via HTTP local, e análise do ambiente segundo as seis dimensões de Russell & Norvig. A execução local do modelo elimina dependências externas, garante reprodutibilidade e demonstra que agentes baseados em LLM podem operar em ambientes controlados sem custos de infraestrutura.

---

## Referências

- Russell, S. & Norvig, P. (2022). *Artificial Intelligence: A Modern Approach* (4ª ed.). Pearson.
- Ollama. *Run Large Language Models Locally*. Disponível em: https://ollama.com. Acesso em: abril de 2026.
- Ollama. *API Reference*. Disponível em: https://github.com/ollama/ollama/blob/main/docs/api.md. Acesso em: abril de 2026.
