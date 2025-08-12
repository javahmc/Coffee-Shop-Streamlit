import streamlit as st
from datetime import datetime
from openai import OpenAI

st.set_page_config(page_title="Java's Coffee Chat ☕", page_icon="☕", layout="wide")

# --- tiny coffee theme ---
st.markdown("""
<style>
:root {
  --bg:#1e1e1e;         /* dark espresso */
  --panel:#262626;      /* bar top */
  --accent:#c49a6c;     /* latte crema */
  --text:#f3efe7;       /* foam */
}
html, body, [class^="st-"] {background: var(--bg) !important; color: var(--text) !important;}
section.main div.block-container {max-width: 900px;}
h1, h2, h3 {color: var(--text) !important;}
.stChatMessage {background: var(--panel) !important; border-radius: 14px; border: 1px solid #333;}
.stButton>button {background: var(--accent) !important; color:#111 !important; border-radius:12px; font-weight:600;}
.stTextInput>div>div>input {border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("Java's Coffee Chat ☕")
st.caption("Pull up a chair, pour a cup, and ask me anything.")

# --- secrets (never hardcode keys) ---
api_key = st.secrets.get("OPENAI_API_KEY", "")
if not api_key:
    st.info("Add your OpenAI key in **Settings ▸ Secrets** as `OPENAI_API_KEY` to use the app.")
    st.stop()

client = OpenAI(api_key=api_key)

# --- simple chat state ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role":"system","content":"You are a concise, friendly assistant."},
        {"role":"assistant","content":"Hey! What can I help you with today?"}
    ]

for m in st.session_state.messages[1:]:
    with st.chat_message(m["role"]):
        st.write(m["content"])

prompt = st.chat_input("Type your question…")
if prompt:
    st.session_state.messages.append({"role":"user","content":prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        # stream the reply like a pour-over
        stream = client.chat.completions.create(
            model="gpt-4o-mini",        # fast + inexpensive
            messages=[m for m in st.session_state.messages if m["role"]!="system"]
        )
        reply = stream.choices[0].message.content
        st.write(reply)

    st.session_state.messages.append({"role":"assistant","content":reply})
