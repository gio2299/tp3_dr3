# ✈️ Assistente Inteligente de Viagens (Agente ReAct + LangChain)

Projeto desenvolvido para o **TP3 – Agentes, ReAct, memória conversacional e ferramentas externas**.

## Problema, objetivo e solução

**Problema:** planejar uma viagem exige consultar diversos sites diferentes (previsão do tempo, cotação de moedas, guias turísticos), copiar dados e cruzar todas as informações manualmente, o que consome tempo e aumenta o risco de erros de cálculo ou desatualização.

**Objetivo:** desenvolver um assistente conversacional capaz de interpretar perguntas em linguagem natural sobre planejamento de viagens, decidir autonomamente quais ferramentas consultar, encadear ações e manter o contexto da conversa para entregar respostas precisas e consolidadas.

**Público-alvo:** viajantes e planejadores que desejam consultar rapidamente destino, orçamento convertido e condições climáticas em um único lugar.

**Funcionalidades planejadas:**
- Consulta em tempo real de temperatura, vento e precipitação de cidades (`consultar_clima`).
- Conversão monetária atualizada entre moedas internacionais (`converter_moeda`).
- Busca de resumos informativos sobre destinos e pontos turísticos (`buscar_informacoes_local`).
- Raciocínio interativo transparente no padrão ReAct (exibindo ações e observações na interface).
- Memória conversacional por sessão para compreender referências de turnos anteriores.

## Arquitetura

- **LLM:** Gemini (`gemini-3.5-flash-lite`) via `langchain-google-genai`
- **Framework:** LangChain / LangGraph (`create_agent`)
- **Raciocínio:** padrão **ReAct** (Raciocinar → Agir → Observar → repetir)
- **Memória:** `InMemorySaver` (checkpointer) identificado por `thread_id`
- **Interface:** Streamlit (`app.py`) ou linha de comando (`cli.py`)

```
agente-viagem/
├── agent/
│   ├── tools.py        # 3 ferramentas externas integradas ao LangChain
│   └── agent.py        # Configuração do LLM, padrão ReAct e memória
├── prints/             # Capturas de tela dos casos de uso testados
├── tests/
│   └── test_tools.py   # Testes unitários das ferramentas com mocks
├── app.py              # Interface web interativa (Streamlit)
├── cli.py              # Interface de linha de comando (terminal)
├── .env.example        # Modelo de variável de ambiente
└── requirements.txt    # Dependências do projeto
```

## Ferramentas

| Nome | Descrição | API |
|---|---|---|
| `consultar_clima` | Temperatura, vento e precipitação atuais de uma cidade | Open-Meteo (sem chave) |
| `converter_moeda` | Converte valores entre moedas com cotação atual | Frankfurter (sem chave) |
| `buscar_informacoes_local` | Resumo de um destino/ponto turístico | Wikipédia (sem chave) |

## Como executar

```bash
git clone https://github.com/gio2299/tp3_dr3.git
cd agente-viagem
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
# Edite o arquivo .env e adicione sua GOOGLE_API_KEY (obtida gratuitamente em aistudio.google.com)
streamlit run app.py             # Ou execute via terminal: python cli.py
```

Para executar os testes automatizados das ferramentas (sem necessidade de internet ou cota da API):

```bash
pytest
```

## Casos de uso testados e resultados

As evidências visuais de execução (incluindo o painel *"Ver raciocínio do agente (ReAct)"*) estão salvas na pasta `prints/`.

| # | Entrada | Tools esperadas | Resultado observado |
|---|---|---|---|
| 1 | Qual o clima em Lisboa agora? | `consultar_clima` | Chamou `consultar_clima({'cidade': 'Lisboa'})` e retornou **10,0°C**, vento de **4,6 km/h** e precipitação de **0,0 mm**. |
| 2 | Quanto são 500 euros em reais? | `converter_moeda` | Chamou `converter_moeda({'moeda_origem': 'EUR', 'valor': 500, 'moeda_destino': 'BRL'})` e retornou **R$ 3.012,30** (cotação de 2026-11-27). |
| 3 | Vou para Roma com R$ 5.000. Quanto tenho em euros e como está o clima lá? | `converter_moeda` + `consultar_clima` (encadeamento ReAct) | Encadeou as duas ferramentas na mesma requisição e retornou **829,93 EUR** junto ao clima atual de Roma (**4,8°C**, vento **4,7 km/h**, **0,0 mm**). |
| 4 | Turno 1: "Me fale sobre o Coliseu"<br>Turno 2: "E o clima lá?" | `buscar_informacoes_local` e depois `consultar_clima` (memória: lá = Roma) | No 1º turno buscou o resumo do Coliseu (localizado em Roma); no 2º turno utilizou a memória conversacional para inferir que "lá" era Roma e consultou o clima (**4,8°C**). |
| 5 | Qual o clima em Xablauópolis? | Tratamento de erro / recusa educada | Chamou `consultar_clima({'cidade': 'Xablauópolis'})`, recebeu `Cidade 'Xablauópolis' não encontrada.` e respondeu educadamente que o local não consta nos registros, sem inventar dados. |

## Reflexão: agente vs. abordagem manual

Sem o agente, o usuário precisaria abrir manualmente um serviço de meteorologia, um conversor de câmbio e uma enciclopédia, copiar os valores, calcular a conversão e cruzar as informações por conta própria. Com o agente ReAct, **uma única pergunta** em linguagem natural dispara as consultas necessárias na ordem correta e devolve a resposta consolidada em segundos.

Nos testes práticos, a maior vantagem observada foi a combinação entre encadeamento de ferramentas (como converter o orçamento e checar o clima do destino em uma só interação) e a memória conversacional, que permitiu perguntas de acompanhamento naturais (`"E o clima lá?"`) sem repetir o contexto. Além disso, o expansor *"Ver raciocínio do agente (ReAct)"* traz transparência sobre cada ação e observação, facilitando auditar se os dados vieram de fontes reais. Como limitação, observou-se a dependência da disponibilidade e das cotas das APIs externas (como o limite diário do plano gratuito de alguns modelos do Gemini), o que reforça a importância do tratamento de erros implementado no projeto.

## Boas práticas aplicadas

- **Arquitetura modular:** separação clara entre ferramentas (`agent/tools.py`), lógica do agente (`agent/agent.py`), interfaces (`app.py` e `cli.py`) e testes (`tests/test_tools.py`).
- **Documentação semântica nas tools:** docstrings claras e objetivas usadas pelo LLM para decidir quando e como acionar cada ferramenta.
- **Robustez e tratamento de erros:** uso de `timeout` e blocos `try/except` nas chamadas HTTP e na invocação do agente, evitando falhas abruptas.
- **Segurança:** gerenciamento de chaves sensíveis via `.env` (ignorado no `.gitignore`).
- **Testes automatizados:** suíte de testes unitários com `pytest` validando as ferramentas de forma isolada.

## Uso de IA

Este projeto foi desenvolvido com auxílio das ferramentas de IA **Claude (Anthropic)** e **Gemini (Google)** para apoiar na estruturação do código base, diagnóstico de ajustes de ambiente/modelos e revisão da documentação. Todo o código foi executado, validado e testado por mim nos casos de uso apresentados. O agente da aplicação utiliza o modelo **Gemini (`gemini-3.5-flash-lite`)** via API do Google.