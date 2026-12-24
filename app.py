import streamlit as st
from PIL import Image
from pymongo.errors import PyMongoError

from database_panel import load_latest_conversation, save_conversation_messages
from login import render_login_page

logo = Image.open("static/logo.png")
st.set_page_config(
    page_title="KA",
    page_icon=logo,
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --page: #0b0d12;
        --panel-hover: #202438;
        --line: rgba(255, 255, 255, 0.1);
        --text: #f5f3fb;
        --muted: #a6a8b7;
        --accent: #c8aaff;
    }

    .stApp, [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 50% -20%, rgba(123, 91, 190, 0.2), transparent 48%),
            var(--page);
        color: var(--text);
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stSidebar"] {
        background: rgba(12, 14, 20, 0.96);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: var(--muted);
    }
    [data-testid="stMainBlockContainer"] {
        max-width: 1040px;
        padding: 2.5rem 2rem 8rem;
    }
    .brand {
        display: flex;
        align-items: center;
        gap: 11px;
        color: var(--text);
        font-size: 1.1rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        margin: 0.3rem 0 1.5rem;
    }
    .brand-mark {
        display: grid;
        place-items: center;
        width: 36px;
        height: 36px;
        border: 1px solid rgba(255, 255, 255, 0.28);
        border-radius: 13px;
        color: #17131e;
        background: linear-gradient(145deg, #e5d7ff, #a889ed);
        box-shadow: 0 5px 18px rgba(165, 132, 240, 0.22);
        font-size: 1.05rem;
        font-weight: 800;
    }
    .eyebrow {
        display: inline-block;
        color: #d4c0ff;
        background: rgba(195, 166, 255, 0.09);
        border: 1px solid rgba(195, 166, 255, 0.17);
        border-radius: 999px;
        padding: 0.42rem 0.75rem;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }
    .hero-title {
        color: var(--text);
        font-size: clamp(2.65rem, 6vw, 4.15rem);
        font-weight: 720;
        letter-spacing: -0.075em;
        line-height: 1.04;
        margin: 1.1rem 0 0;
    }
    .hero-title span {
        color: var(--accent);
    }
    .hero-copy {
        color: var(--muted);
        font-size: 1.02rem;
        line-height: 1.75;
        max-width: 570px;
        margin: 1rem auto 0;
    }
    .welcome {
        text-align: center;
        padding: 2rem 0 2.2rem;
    }
    .chat-heading {
        text-align: center;
        margin: 0.25rem 0 2.2rem;
    }
    .chat-heading h1 {
        color: var(--text);
        font-size: 1.35rem;
        font-weight: 650;
        letter-spacing: -0.035em;
        margin: 0.8rem 0 0;
    }
    .section-label {
        color: #d8d4e4;
        font-size: 0.78rem;
        font-weight: 650;
        letter-spacing: 0.02em;
        margin: 0.5rem 0 0.9rem;
    }
    [data-testid="stChatMessage"] {
        background: linear-gradient(145deg, rgba(23, 26, 38, 0.96), rgba(16, 18, 27, 0.96));
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 1rem 1.25rem;
        margin: 0 auto 1rem;
        max-width: 820px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
    }
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {
        color: #e9e7f0;
        line-height: 1.75;
    }
    [data-testid="stChatInput"] {
        border: 1px solid rgba(215, 204, 242, 0.18);
        border-radius: 20px;
        background: rgba(19, 21, 30, 0.96);
        box-shadow: 0 14px 45px rgba(0, 0, 0, 0.28);
        transition: border-color 150ms ease, box-shadow 150ms ease;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: rgba(200, 170, 255, 0.65);
        box-shadow: 0 0 0 3px rgba(200, 170, 255, 0.1), 0 14px 45px rgba(0, 0, 0, 0.28);
    }
    [data-testid="stChatInput"] textarea {
        color: var(--text);
    }
    .stButton > button {
        min-height: 60px;
        width: 100%;
        border: 1px solid var(--line);
        border-radius: 17px;
        background: linear-gradient(145deg, rgba(25, 28, 40, 0.96), rgba(18, 20, 29, 0.96));
        color: #e9e6f1;
        text-align: left;
        white-space: normal;
        font-weight: 550;
        transition: border-color 150ms ease, background 150ms ease, transform 150ms ease;
    }
    .stButton > button:hover {
        border-color: rgba(200, 170, 255, 0.55);
        background: var(--panel-hover);
        color: white;
        transform: translateY(-1px);
    }
    .stButton > button[kind="primary"] {
        border-color: transparent;
        background: linear-gradient(110deg, #b493f3, #8664d8);
        color: #171321;
        font-weight: 700;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(110deg, #c3a8ff, #9677e8);
        color: #171321;
    }
    .sidebar-note {
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 16px;
        padding: 14px;
        background: linear-gradient(145deg, rgba(22, 25, 35, 0.96), rgba(16, 18, 26, 0.96));
        color: var(--muted);
        font-size: 0.8rem;
        line-height: 1.65;
    }
    .mode-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #76d9ae;
        box-shadow: 0 0 12px rgba(118, 217, 174, 0.5);
        margin-right: 8px;
        vertical-align: 1px;
    }
    [data-testid="stSidebar"] .stButton > button {
        min-height: 44px;
        border-radius: 13px;
    }
    [data-testid="stForm"] {
        padding: 1.25rem;
        border: 1px solid var(--line);
        border-radius: 22px;
        background: rgba(17, 19, 28, 0.7);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        color: var(--muted);
    }
    .stTabs [aria-selected="true"] {
        color: var(--text);
    }
    .stTextInput [data-baseweb="input"] {
        border-radius: 12px;
        background: rgba(10, 12, 18, 0.7);
    }
    .auth-heading {
        margin: 0.4rem 0 1.4rem;
    }
    .auth-heading h1 {
        color: var(--text);
        font-size: clamp(2rem, 4vw, 2.8rem);
        font-weight: 700;
        letter-spacing: -0.065em;
        line-height: 1.08;
        margin: 0.9rem 0 0.55rem;
    }
    .auth-heading p {
        color: var(--muted);
        line-height: 1.65;
        margin: 0;
    }
    @media (max-width: 700px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1.5rem 1rem 7rem;
        }
        .welcome {
            padding: 1.8rem 0;
        }
        .hero-title {
            font-size: clamp(2.4rem, 12vw, 3.4rem);
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if st.session_state.get("authenticated_user") is None:
    render_login_page()
    st.stop()

if not st.session_state.get("conversation_loaded", False):
    try:
        conversation = load_latest_conversation(
            st.session_state.authenticated_user["id"]
        )
    except RuntimeError as error:
        st.error(str(error))
        st.stop()
    except PyMongoError:
        st.error("Could not load your conversations. Please try again.")
        st.stop()

    if conversation is None:
        st.session_state.conversation_id = None
        st.session_state.messages = []
    else:
        st.session_state.conversation_id, st.session_state.messages = conversation
    st.session_state.conversation_loaded = True

def add_message(prompt: str) -> bool:
    new_messages = [
        {"role": "user", "content": prompt},
        {
            "role": "assistant",
            "content": (
                "Your message is in this demo conversation. Connect a language "
                "model or chat API in  `app.py` to enable generated responses."
            ),
        },
    ]
    try:
        conversation_id = save_conversation_messages(
            st.session_state.authenticated_user["id"],
            st.session_state.conversation_id,
            new_messages,
        )
    except RuntimeError as error:
        st.error(str(error))
        return False
    except PyMongoError:
        st.error("Could not save your message. Please try again.")
        return False

    st.session_state.conversation_id = conversation_id
    st.session_state.messages.extend(new_messages)
    return True


with st.sidebar:
    st.markdown(
        '<div class="brand"><span class="brand-mark">K</span> KA</div>',
        unsafe_allow_html=True,
    )
    st.caption(f"Signed in as {st.session_state.authenticated_user['email']}")
    if st.button("＋  New conversation", type="primary", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_id = None
        st.rerun()

    st.write("")
    st.markdown(
        '<div class="sidebar-note"><span class="mode-dot"></span><strong>Saved to your account</strong><br>'
        "Your conversations stay available when you return.</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    st.caption("AI replies are currently in demo mode.")
    st.write("")
    if st.button("Log out", use_container_width=True):
        st.session_state.authenticated_user = None
        for key in ("messages", "conversation_id", "conversation_loaded"):
            st.session_state.pop(key, None)
        st.rerun()

if st.session_state.messages:
    st.markdown(
        '<div class="chat-heading"><span class="eyebrow">YOUR WORKSPACE</span>'
        '<h1>Conversation</h1></div>',
        unsafe_allow_html=True,
    )
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
else:
    st.markdown(
        '<div class="welcome"><span class="eyebrow">A SPACE FOR YOUR IDEAS</span>'
        '<h1 class="hero-title">What would you like to<br><span>explore?</span></h1>'
        '<p class="hero-copy">Start with a question, shape an idea, or take the first step '
        'on something new. Your conversations are saved automatically.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="section-label">A few ideas to get you started</div>', unsafe_allow_html=True)
    prompt_columns = st.columns(3)
    starter_prompts = [
        "Help me brainstorm fresh ideas",
        "Explain a complex topic simply",
        "Help me plan a project",
    ]
    for column, suggestion in zip(prompt_columns, starter_prompts):
        with column:
            if st.button(suggestion, key=f"starter_{suggestion}"):
                if add_message(suggestion):
                    st.rerun()

prompt = st.chat_input("Message Kiran Chat...")
if prompt and prompt.strip():
    if add_message(prompt.strip()):
        st.rerun()