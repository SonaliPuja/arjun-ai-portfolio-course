import os
from pathlib import Path
import streamlit as st
from virtual_arjun import prepare_knowledge, ask_virtual_arjun
from lead_capture import send_lead

st.set_page_config(page_title="Arjun | Python & AI Developer",
                   page_icon="🚀", layout="wide")

style = Path(__file__).with_name("portfolio.css").read_text(encoding="utf-8")
st.markdown(f"<style>{style}</style>", unsafe_allow_html=True)
st.caption("AI OUTLIER EMPIRE · STUDENT SHOWCASE")
left, right = st.columns([3, 2], vertical_alignment="center")
with left:
    st.title("Hi, I'm Arjun 👋")
    st.subheader("Python & AI Developer")
    st.write("I build practical AI applications and automation tools for everyday problems.")
    st.markdown("[Explore projects](#featured-projects) · [Ask Virtual Arjun](#meet-virtual-arjun) · [Get in touch](#let-s-work-together)")
with right:
    st.image(str(Path(__file__).with_name("Arjun.jpg")), width="stretch")

st.divider()
st.header("My story")
st.write("I'm a self-taught developer from Bangalore. I began learning Python "
         "at my family's electronics shop. Now I build useful applications.")
st.header("My skills")
st.markdown("- Python and APIs\n- RAG and chatbots\n- n8n and webhooks\n- Streamlit")

st.divider()
st.header("Featured projects")
projects = [
    {"title": "AI Shop Chatbot", "problem": "Repeated product questions",
     "description": "Answers customer questions.", "tech": "Python, Groq, Streamlit"},
    {"title": "WhatsApp Automation", "problem": "Repeated morning messages",
     "description": "Confirmation menu and tested webhook.", "tech": "PyWhatKit, n8n"},
    {"title": "RAG Study Buddy", "problem": "Finding useful notes",
     "description": "Searches notes and explains with sources.", "tech": "MiniLM, Groq"}
]
columns = st.columns(3)
for i, project in enumerate(projects):
    with columns[i]:
        with st.container(border=True):
            st.subheader(project["title"])
            st.write(project["problem"])
            st.write(project["description"])
            st.caption(project["tech"])

@st.cache_resource
def get_knowledge():
    return prepare_knowledge()

st.divider()
st.header("Meet Virtual Arjun")
st.caption("I'm an AI portfolio assistant. Ask about Arjun's projects and skills.")
with st.sidebar:
    st.header("Instructor practice")
    api_key = None
    if os.getenv("PUBLIC_SHOWCASE", "1") != "1":
        api_key = st.text_input("Optional Groq key for local practice", type="password")
    st.caption("When a key is available, Groq receives the question and retrieved facts. "
               "Otherwise the app previews retrieved facts.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("sources"):
            with st.expander("Source facts"):
                for source in message["sources"]:
                    st.write(source)

question = st.container().chat_input("Ask something about Arjun", max_chars=500)
if question and len(st.session_state.messages) >= 24:
    st.info("Start a new conversation to keep the demo responsive.")
elif question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        sources = []
        try:
            with st.spinner("Finding relevant portfolio facts..."):
                model, notes = get_knowledge()
                answer, sources = ask_virtual_arjun(question, model, notes, api_key)
            st.write(answer)
            with st.expander("Source facts"):
                for score, note in sources:
                    st.write(f"{note['topic']} · {score:.2f}")
                    st.write(note["text"])
        except Exception:
            answer = "The assistant is temporarily unavailable. Please try again later."
            st.warning(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer,
        "sources": [f"{note['topic']} · {score:.2f}: {note['text']}" for score, note in sources]})

st.divider()
st.header("Let's work together")
st.write("Interested in working with Arjun? Share only the details you choose.")
with st.form("contact_form"):
    name = st.text_input("Your name", max_chars=80)
    company = st.text_input("Company", max_chars=100)
    interest = st.selectbox("Interested in", ["Hiring", "Freelance work", "Collaboration"])
    contact = st.text_input("Email or phone", max_chars=150)
    consent = st.checkbox("I agree to share these details with Arjun so he can contact me.")
    submitted = st.form_submit_button("Send inquiry")

if submitted:
    if not name.strip() or not contact.strip():
        st.warning("Please enter your name and contact.")
    elif not consent:
        st.warning("Please confirm your consent.")
    elif st.session_state.get("inquiry_sent"):
        st.info("You've already sent an inquiry this session.")
    elif not os.getenv("N8N_WEBHOOK_URL") or not os.getenv("N8N_SECRET"):
        st.warning("The contact workflow is not configured.")
    else:
        try:
            with st.spinner("Sending inquiry..."):
                success = send_lead(name.strip(), company.strip(), interest, contact.strip())
            if success:
                st.session_state.inquiry_sent = True
                st.success("Inquiry submitted successfully!")
            else:
                st.warning("The workflow could not be confirmed.")
        except Exception:
            st.warning("We couldn't confirm your inquiry. Please try again later.")
