"""Interface web (Streamlit) para o agente de viagens."""
import uuid

import streamlit as st

from agent.agent import criar_agente, perguntar

st.set_page_config(page_title="Assistente de Viagens", page_icon="✈️")
st.title("✈️ Assistente Inteligente de Viagens")
st.caption("Clima, câmbio e informações de destinos, com memória da conversa.")

# Guarda o agente e o id da conversa entre interações
if "agente" not in st.session_state:
    try:
        st.session_state.agente = criar_agente()
    except Exception as e:
        st.error(f"Não foi possível iniciar o agente. Verifique sua GOOGLE_API_KEY no .env.\n\n{e}")
        st.stop()
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.historico = []

if st.sidebar.button("Nova conversa"):
    st.session_state.thread_id = str(uuid.uuid4())  # novo thread = memória zerada
    st.session_state.historico = []
    st.rerun()

st.sidebar.markdown(
    "**Exemplos**\n- Qual o clima em Lisboa agora?\n- Quanto são 500 euros em reais?\n"
    "- Vou para Roma com R$ 5.000. Quanto tenho em euros e como está o clima?\n"
    "- Me fale sobre o Coliseu / E o clima lá?"
)

# Reexibe o histórico
for msg in st.session_state.historico:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("passos"):
            with st.expander("Ver raciocínio do agente (ReAct)"):
                for p in msg["passos"]:
                    st.write(p)

if pergunta := st.chat_input("Pergunte sobre sua viagem..."):
    st.session_state.historico.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    with st.chat_message("assistant"):
        with st.spinner("Pensando..."):
            resposta, passos = perguntar(
                st.session_state.agente, pergunta, st.session_state.thread_id
            )
        st.markdown(resposta)
        if passos:
            with st.expander("Ver raciocínio do agente (ReAct)"):
                for p in passos:
                    st.write(p)

    st.session_state.historico.append(
        {"role": "assistant", "content": resposta, "passos": passos}
    )
