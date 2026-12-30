"""Interface do Escudo. Rode com: python -m streamlit run app.py"""
import streamlit as st

from ia import perguntar
from regras import analisar_links

st.set_page_config(page_title="Escudo contra golpes", page_icon="🛡️")
st.title("🛡️ Escudo")
st.caption("Cole uma mensagem ou envie o print. A análise pode errar.")

historico = st.session_state.setdefault("historico", [])

with st.sidebar:
    st.metric("Alertas de risco alto",
              sum(1 for i in historico if i["ia"] and i["ia"].risco == "alto"))
    st.caption("CPF, cartão, e-mail e telefone digitados são escondidos antes "
               "do envio. Prints vão como estão: corte dados pessoais.")
    if st.button("Limpar conversa"):
        historico.clear()
        st.rerun()


def mostrar(item):
    with st.chat_message("user"):
        st.text(item["texto"] or "Print enviado")
        if item["imagem"]:
            st.image(item["imagem"], width=280)
    with st.chat_message("assistant"):
        ia = item["ia"]
        if not ia:
            st.warning("Não consegui responder agora. Tente de novo. "
                       "Na dúvida, não clique e não pague nada.")
        else:
            caixas = {"baixo": st.info, "médio": st.warning, "alto": st.error}
            if ia.risco in caixas:
                caixas[ia.risco](f"Risco {ia.risco}")
            # st.text não transforma o link do golpe em algo clicável
            st.text(ia.resposta)
            for sinal in ia.sinais:
                st.text(f"• {sinal}")
        for alerta in analisar_links(item["texto"]):
            st.text(f"🔗 {alerta}")


for item in historico:
    mostrar(item)

entrada = st.chat_input("Converse, cole a mensagem ou anexe o print",
                        accept_file=True, file_type=["png", "jpg", "jpeg"])
if entrada:
    arquivo = entrada.files[0] if entrada.files else None
    imagem = arquivo.getvalue() if arquivo else None
    with st.spinner("Analisando..."):
        ia = perguntar(historico, entrada.text, imagem,
                       arquivo.type if arquivo else None)
    historico.append({"texto": entrada.text, "imagem": imagem, "ia": ia})
    st.rerun()
