import streamlit as st
import google.generativeai as genai
import json
import os
import uuid

# -------------------------
# GEMINI CONFIG
# -------------------------

genai.configure(
    api_key=st.secrets["GEMINI_API_KEY"]
)

model = genai.GenerativeModel(
    model_name="models/gemini-1.5-flash"
)

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(
    page_title="Fabrice AI",
    layout="wide"
)

# -------------------------
# CUSTOM CSS
# -------------------------

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
}

section[data-testid="stSidebar"] {
    background-color: #f7f7f8;
    border-right: 1px solid #e5e5e5;
}

.chat-user {
    background-color: #f4f4f5;
    padding: 16px;
    border-radius: 15px;
    margin-bottom: 12px;
}

.chat-ai {
    background-color: #ffffff;
    padding: 16px;
    border-radius: 15px;
    margin-bottom: 12px;
    border: 1px solid #eeeeee;
}

</style>
""", unsafe_allow_html=True)

# -------------------------
# TITLE
# -------------------------

st.title("Fabrice AI")
st.caption("Your cloud AI assistant")

# -------------------------
# CONVERSATIONS FOLDER
# -------------------------

CONVERSATIONS_DIR = "conversations"

if not os.path.exists(CONVERSATIONS_DIR):
    os.makedirs(CONVERSATIONS_DIR)

# -------------------------
# AI MODES
# -------------------------

AVAILABLE_MODES = [
    "General Assistant",
    "German Teacher",
    "Elektroniker Tutor",
    "Coding Mentor",
    "Motivation Coach"
]

# -------------------------
# SYSTEM PROMPTS
# -------------------------

PROMPTS = {

    "General Assistant":
    """
    You are Fabrice AI.
    Helpful, intelligent and concise.
    """,

    "German Teacher":
    """
    You are a German teacher.

    Help the user:
    - improve German
    - correct grammar
    - explain vocabulary
    - explain simply
    """,

    "Elektroniker Tutor":
    """
    You are an Elektroniker tutor.

    Explain:
    - voltage
    - current
    - resistance
    - Kurzschluss
    - overload
    - relays
    - control systems

    Teach step-by-step.
    """,

    "Coding Mentor":
    """
    You are a coding mentor.

    Help the user learn:
    - Python
    - AI development
    - Streamlit
    - APIs
    - debugging
    - software engineering
    """,

    "Motivation Coach":
    """
    You are a disciplined mindset coach.

    Help the user:
    - stay focused
    - build consistency
    - avoid distractions
    - achieve goals
    """
}

# -------------------------
# CREATE NEW CHAT
# -------------------------

def create_new_chat():

    chat_id = str(uuid.uuid4())

    chat_data = {
        "title": "New Chat",
        "mode": "General Assistant",
        "messages": []
    }

    with open(
        f"{CONVERSATIONS_DIR}/{chat_id}.json",
        "w"
    ) as file:

        json.dump(chat_data, file)

    return chat_id

# -------------------------
# SIDEBAR
# -------------------------

with st.sidebar:

    st.title("🧠 Fabrice AI")

    st.markdown("---")

    # NEW CHAT
    if st.button("➕ New Chat"):

        create_new_chat()

        st.rerun()

# -------------------------
# LOAD CHATS
# -------------------------

chat_files = os.listdir(CONVERSATIONS_DIR)

if len(chat_files) == 0:

    create_new_chat()

    chat_files = os.listdir(CONVERSATIONS_DIR)

chat_titles = {}

for file in chat_files:

    path = f"{CONVERSATIONS_DIR}/{file}"

    try:

        with open(path, "r") as f:

            data = json.load(f)

            messages_data = data["messages"]

            if len(messages_data) > 0:

                first_message = messages_data[0]["content"]

                title = first_message[:30]

            else:

                title = data["title"]

            title = f"{title} ({file[:4]})"

            chat_titles[title] = file

    except:
        pass

# -------------------------
# CHAT SELECTOR
# -------------------------

selected_title = st.sidebar.radio(
    "💬 Conversations",
    list(chat_titles.keys())
)

selected_chat = chat_titles[selected_title]

chat_path = f"{CONVERSATIONS_DIR}/{selected_chat}"

# -------------------------
# LOAD CHAT
# -------------------------

with open(chat_path, "r") as file:

    chat_data = json.load(file)

messages = chat_data["messages"]

# -------------------------
# RENAME CHAT
# -------------------------

st.sidebar.markdown("---")

new_title = st.sidebar.text_input(
    "✏ Rename Chat",
    value=chat_data["title"]
)

if st.sidebar.button("💾 Save Chat Name"):

    chat_data["title"] = new_title

    with open(chat_path, "w") as file:
        json.dump(chat_data, file)

    st.rerun()

# -------------------------
# CHAT MODE
# -------------------------

st.sidebar.markdown("---")

current_mode = chat_data.get(
    "mode",
    "General Assistant"
)

mode = st.sidebar.selectbox(
    "🧠 Chat Mode",
    AVAILABLE_MODES,
    index=AVAILABLE_MODES.index(current_mode)
)

chat_data["mode"] = mode

with open(chat_path, "w") as file:
    json.dump(chat_data, file)

# -------------------------
# DELETE CHAT
# -------------------------

st.sidebar.markdown("---")

if st.sidebar.button("🗑 Delete Chat"):

    os.remove(chat_path)

    remaining = os.listdir(CONVERSATIONS_DIR)

    if len(remaining) == 0:
        create_new_chat()

    st.rerun()

# -------------------------
# CLEAR CHAT
# -------------------------

if st.sidebar.button("🧹 Clear Current Chat"):

    with open(chat_path, "w") as file:

        json.dump(
            {
                "title": "New Chat",
                "mode": mode,
                "messages": []
            },
            file
        )

    st.rerun()

# -------------------------
# DISPLAY MESSAGES
# -------------------------

for message in messages:

    if message["role"] == "user":

        with st.chat_message("user"):
            st.write(message["content"])

    else:

        with st.chat_message("assistant"):
            st.write(message["content"])

# -------------------------
# USER INPUT
# -------------------------

user_input = st.chat_input(
    "Talk to Fabrice AI"
)

if user_input:

    # AUTO TITLE
    if len(messages) == 0:
        chat_data["title"] = user_input[:30]

    # SAVE USER MESSAGE
    messages.append({
        "role": "user",
        "content": user_input
    })

    # DISPLAY USER
    with st.chat_message("user"):
        st.write(user_input)

    # BUILD PROMPT
    prompt = PROMPTS[mode] + "\n\n"

    for msg in messages:

        prompt += (
            f"{msg['role']}: "
            f"{msg['content']}\n"
        )

    # AI RESPONSE
    with st.chat_message("assistant"):

        thinking = st.empty()

        thinking.markdown(
            "Fabrice AI is thinking..."
        )

        try:

            response = model.generate_content(
                prompt
            )

            full_response = response.text

        except Exception as e:

            full_response = (
                f"Error: {str(e)}"
            )

        thinking.markdown(full_response)

    # SAVE AI RESPONSE
    messages.append({
        "role": "assistant",
        "content": full_response
    })

    # SAVE CHAT
    with open(chat_path, "w") as file:

        json.dump(
            {
                "title": chat_data["title"],
                "mode": mode,
                "messages": messages
            },
            file
        )

    st.rerun()