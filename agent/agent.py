"""Criação do agente ReAct com memória conversacional."""
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

from agent.tools import TOOLS

load_dotenv()  # lê GOOGLE_API_KEY do arquivo .env
MODELO = "gemini-3.5-flash-lite"
SYSTEM_PROMPT = """Você é um assistente de planejamento de viagens. Responda sempre em português.
Siga o padrão ReAct: pense no que falta saber, use as ferramentas disponíveis
para obter dados reais (clima, câmbio, informações de locais) e só então responda.
Nunca invente cotações ou temperaturas: use as ferramentas.
Use o histórico da conversa para entender referências como 'lá' ou 'esse lugar'.
Se a pergunta não tiver relação com viagens, explique educadamente que não pode ajudar."""


def criar_agente():
    """Monta o LLM, as tools e a memória em um único agente ReAct."""
    llm = ChatGoogleGenerativeAI(model=MODELO, temperature=0)
    return create_agent(
        model=llm,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),  # memória conversacional (por thread_id)
    )


def _texto(conteudo) -> str:
    """O Gemini às vezes devolve lista de blocos; normaliza para string."""
    if isinstance(conteudo, list):
        return "".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in conteudo
        )
    return conteudo


def perguntar(agente, pergunta: str, thread_id: str = "sessao-1"):
    """Envia uma pergunta ao agente.

    Retorna (resposta_final, passos), onde 'passos' lista as ações e
    observações do ciclo ReAct ocorridas apenas no turno atual.
    """
    try:
        config = {"configurable": {"thread_id": thread_id}}
        resultado = agente.invoke(
            {"messages": [{"role": "user", "content": pergunta}]}, config=config
        )
    except Exception as e:  # falha de rede, cota da API, chave inválida...
        return f"Desculpe, ocorreu um erro: {e}", []

    mensagens = resultado["messages"]
    ultimo_user = max(i for i, m in enumerate(mensagens) if m.type == "human")
    passos = []
    for m in mensagens[ultimo_user + 1:]:
        if m.type == "ai" and m.tool_calls:
            for c in m.tool_calls:
                passos.append(f"🔧 Ação: {c['name']}({c['args']})")
        elif m.type == "tool":
            passos.append(f"👁️ Observação: {m.content}")
    return _texto(mensagens[-1].content), passos
