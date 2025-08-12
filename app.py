# app.py
# Java's Coffee Chat — a cozy Streamlit chat UI using OpenAI API
# Theme: dark café, latte accents. Handles rate limits/quota with friendly messages.

import os
import time
import streamlit as st

# --- OpenAI client (new SDK) ---
try:
    from openai import OpenAI, APIError, RateLimitError, APITimeoutError
except Exception:  # fallback if SDK types move
    from openai import OpenAI
    APIError = Exception
    RateLimitError = Exception
    APITimeoutError = Exception

# --- Config / Secrets ---
API_KEY = st.secrets.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
if not API_KEY:
    st.stop()

client = OpenAI(api_key=API_KEY)

# --- Page / Styles ---
st.set_page_config(page_title="Java's Coffee Chat", page_icon="☕", layout="centered")

st.markdown(
    """
    <style>
      :root {
        --bean:#1f1f1f;        /* espresso */
        --foam:#2a2a2a;        /* dark foam */
        --latte:#d7bfa3;       /* latte accent */
        --cream:#f7f0e6;       /* light text accent */
      }
      .stApp { background: linear-gradient(180deg, var(--bean) 0%, #141414 100%) !important; }
      header, .stDeployButton { visibility:hidden; }
      .coffee-title {
        font-weight:800; font-size:2.1rem; color:var(--cream);
        letter-spacing:.3px; margin: 8px 0 0 0;
      }
      .coffee-sub { color:#bba58e; opacity:.9; margin-top:2px; }
      .coffee-card {
        background: var(--foam);
        border: 1px solid #3a2f27;
        box-shadow: 0 6px 20px rgba(0,0,0,.35);
        border-radius:14px; padding:18px;
      }
      .coffee-input > div > input, textarea {
        background:#121212 !important; color:#eee !important;
        border:1px solid #3a2f27 !important; border-radius:10px !important;
      }
      .coffee-btn button {
        background: var(--latte) !important; color:#1b120a !important;
        border-radius:999px !important; font-weight:700 !important;
        border:0 !important; padding: 0.6rem 1rem !important;
      }
      .coffee-chip {
        display:inline-block; padding:4px 10px; margin: 0 6px 6px 0;
        background:#31261f; color:#d9c6b1; border:1px solid #4a3c31;
        border-radius:999px; font-size:.8rem;
      }
      .sys {
        font-size:.85rem; color:#bda68e; background:#2b231d;
        border:1px dashed #42362c; padding:8px 10px; border-radius:10px;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown("### ☕️ <span class='coffee-title'>Java’s Coffee Chat</span>", unsafe_allow_html=True)
st.markdown("<div class='coffee-sub'>Pull up a chair, drop a prompt, and let the barista (LLM) pour answers.</div>", unsafe_allow_html=True)
st.markdown("")

# --- Session state ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "You are Java's Coffee Chat: warm, concise, and practical."}
    ]

# --- Helper: safe call with friendly errors ---
def brew_reply(messages, model="gpt-4o-mini"):
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=[m for m in messages if m["role"] != "system"],
            temperature=0.7,
            stream=True,  # stream for vibes
        )
        reply_chunks = []
        for chunk in stream:
            delta = chunk.choices[0].delta.content or ""
            reply_chunks.append(delta)
            yield delta
    except RateLimitError:
        yield "\n\n🚦 **So popular right now!** The café hit a rate limit. Try again in a minute."
    except APITimeoutError:
        yield "\n\n⌛ **Slow pour!** The espresso machine timed out. Please retry."
    except APIError as e:
        # This often includes quota/exhausted cases
        yield "\n\n🥄 **Out of beans (API quota)** — the café is refilling. Check back soon."
    except Exception:
        yield "\n\n😅 **Spilled coffee** — unexpected error. Please try again."

# --- Chat history (display) ---
with st.container():
    for m in st.session_state.messages[1:]:  # hide system from transcript
        role = "🧑‍💻 You" if m["role"] == "user" else "🤖 Barista"
        st.markdown(
            f"<div class='coffee-card'><b>{role}:</b><br>{m['content']}</div>",
            unsafe_allow_html=True,
        )
        st.markdown("")

# --- Input ---
with st.form("coffee_form", clear_on_submit=True):
    prompt = st.text_area("Your message", key="user_prompt", label_visibility="collapsed", height=100)
    cols = st.columns([1,1,1,4])
    with cols[0]:
        send = st.form_submit_button("Brew ☕", use_container_width=True)
    with cols[1]:
        reset = st.form_submit_button("Clear 🧹", use_container_width=True)

if reset:
    st.session_state.messages = st.session_state.messages[:1]
    st.experimental_rerun()

if send and prompt.strip():
    st.session_state.messages.append({"role": "user", "content": prompt.strip()})

    # live stream block
    with st.container():
        placeholder = st.empty()
        streamed = ""
        for piece in brew_reply(st.session_state.messages):
            streamed += piece
            placeholder.markdown(
                f"<div class='coffee-card'><b>🤖 Barista:</b><br>{streamed}</div>",
                unsafe_allow_html=True,
            )
            time.sleep(0.01)

    st.session_state.messages.append({"role": "assistant", "content": streamed})

# --- Little tips / chips ---
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    """
    <div>
      <span class="coffee-chip">automation</span>
      <span class="coffee-chip">powershell</span>
      <span class="coffee-chip">intune</span>
      <span class="coffee-chip">ci/cd</span>
      <span class="coffee-chip">scripting</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="sys">
      <b>Heads up:</b> This demo uses the OpenAI API and may occasionally hit rate limits or quota.
      When that happens, we’ll show a friendly “the café is packed” message instead of a crash.
    </div>
    """,
    unsafe_allow_html=True,
)
