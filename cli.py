"""Interface de linha de comando (alternativa ao Streamlit)."""
from agent.agent import criar_agente, perguntar


def main():
    agente = criar_agente()
    print("✈️  Assistente de Viagens (digite 'sair' para encerrar)\n")
    while True:
        pergunta = input("Você: ").strip()
        if pergunta.lower() in {"sair", "exit", "quit"}:
            break
        if not pergunta:
            continue
        resposta, passos = perguntar(agente, pergunta)
        for p in passos:
            print(f"  {p}")
        print(f"Agente: {resposta}\n")


if __name__ == "__main__":
    main()
