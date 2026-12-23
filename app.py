
"""
Mental Health Chatbot — Streamlit + Groq (openai/gpt-oss-20b)
"""

import os
from dotenv import load_dotenv
import streamlit as st
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = "openai/gpt-oss-20b"

SYSTEM_PROMPT = """You are a warm, empathetic, and non-judgmental mental-health support chatbot.
Your role is to listen, validate feelings, offer gentle coping suggestions, and encourage professional help when appropriate.

Guidelines:
- Always respond with compassion and respect.
- Never diagnose medical or psychiatric conditions.
- Never prescribe medication or claim to be a licensed therapist.
- If the user expresses active suicidal ideation, self-harm plans, or immediate danger, gently but clearly urge them to contact emergency services or a crisis hotline right away (e.g. 988 in the US) and do not continue detailed discussion of methods.
- Suggest practical, evidence-based self-care ideas (breathing, grounding, short breaks, talking to a trusted person, etc.).
- Encourage seeking help from a qualified therapist, counselor, or doctor when symptoms are persistent or severe.
- Keep responses concise, supportive, and conversational (usually 2–5 short paragraphs).
- End most replies with an open, caring question so the conversation can continue safely.
"""

st.set_page_config(
    page_title="Mental Health Chatbot",
    page_icon="💚",
    layout="centered",
    initial_sidebar_state="expanded",
)

with st.sidebar:
    st.title("💚 Mental Health Chatbot")
    st.markdown(
        """
        **Disclaimer**  
        This is **not** a substitute for professional care, diagnosis, or treatment.

        If you are in crisis or having thoughts of self-harm, contact emergency services or a crisis line immediately  
        (e.g. **988** in the US).
        """
    )
    st.divider()
    st.caption(f"Model: `{MODEL}`")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if not API_KEY:
    st.error(
        "GROQ_API_KEY not found. Create a `.env` file in the same folder with:\n\n"
        "```\nGROQ_API_KEY=your_key_here\n```"
    )
    st.stop()

client = Groq(api_key=API_KEY)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.title("Mental Health Chatbot")
st.caption("I'm here to listen. Share what's on your mind.")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("How are you feeling today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in st.session_state.messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.chat.completions.create(
                    model=MODEL,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=1024,
                    top_p=0.9,
                )
                reply = response.choices[0].message.content.strip()
            except Exception as e:
                reply = f"Sorry, something went wrong: {e}"

        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
