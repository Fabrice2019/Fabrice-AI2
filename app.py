import streamlit as st
from openai import OpenAI
import json
import os
import uuid

# OPENAI CLIENT
client = OpenAI(
    api_key=st.secrets["OPENAI_API_KEY"]
)

# PAGE SETTINGS
st.set_page_config(
    page_title="Fabrice AI",
    layout="wide"
)

# MAIN TITLE
st.title("Fabrice AI")
st.caption("Your cloud AI assistant")

# SIDEBAR
st.sidebar.title("🧠 Fabrice AI")
st.sidebar.markdown("---")

# CONVERSATIONS FOLDER
CONVERSATIONS_DIR = "conversations"

if not os.path.exists(CONVERSATIONS_DIR):
    os.makedirs(CONVERSATIONS_DIR)

# AI MODES
AVAILABLE_MODES = [
    "General Assistant",
    "German Teacher",
    "Elektroniker Tutor",
    "Coding Mentor",
    "Motivation Coach"
]

# SYSTEM PROMPTS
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
    - improve vocabulary
    - explain clearly
    """,

    "Elektroniker Tutor":
    """
    You are an Elektroniker tutor.

    Teach:
    - voltage
    - current
    - resistance
    - relays
    - control systems
    - protection systems
    - electrical safety

    Explain step by step.
    """,

    "Coding Mentor":
    """
    You are a programming mentor.

    Help the user learn:
    - Python
    - AI development
    - Streamlit
    - debugging
    - software engineering
    - local AI systems
    """,

    "Motivation Coach":
    """
    You are a disciplined mindset coach.

    Help the user:
    - focus
    - build habits
    - avoid distractions
    - improve consistency
    - achieve goals
    """
}

# CREATE NEW CHAT
def create_new_chat():

    new_chat_id = str(uuid.uuid4())

    new_chat_data = {
        "title": "New Chat",
        "mode": "General Assistant",
        "messages": []
    }

    with open(f"{CONVERSATIONS_DIR}/{new_chat_id}.json", "w") as file:
        json.dump(new_chat_data, file)

    return new_chat_id

# NEW CHAT BUTTON
if st.sidebar.button("➕ New Chat"):

    create_new_chat()

    st.rerun()

# LOAD CHAT FILES
chat_files = os.listdir(CONVERSATIONS_DIR)

# CREATE FIRST CHAT
if not chat_files:

    create_new_chat()

    chat_files = os.listdir(CONVERSATIONS_DIR)

# CHAT TITLES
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

# SELECT CHAT
selected_title = st.sidebar.radio(
    "💬 Conversations",
    list(chat_titles.keys())
)

selected_chat = chat_titles[selected_title]

chat_path = f"{CONVERSATIONS_DIR}/{selected_chat}"

# LOAD CHAT DATA
with open(chat_path, "r") as file:

    chat_data = json.load(file)

messages = chat_data["messages"]

# RENAME CHAT
new_title = st.sidebar.text_input(
    "✏ Rename Chat",
    value=chat_data["title"]
)

if st.sidebar.button("💾 Save Chat Name"):

    chat_data["title"] = new_title

    with open(chat_path, "w") as file:
        json.dump(chat_data, file)

    st.rerun()

# SIDEBAR DIVIDER
st.sidebar.markdown("---")

# CHAT MODE
current_mode = chat_data.get(
    "mode",
    "General Assistant"
)

mode = st.sidebar.selectbox(
    "🧠 Chat Mode",
    AVAILABLE_MODES,
    index=AVAILABLE_MODES.index(current_mode)
)

# SAVE MODE
chat_data["mode"] = mode

with open(chat_path, "w") as file:
    json.dump(chat_data, file)

# SIDEBAR DIVIDER
st.sidebar.markdown("---")

# DELETE CHAT
if st.sidebar.button("🗑 Delete Selected Chat"):

    os.remove(chat_path)

    remaining_files = os.listdir(CONVERSATIONS_DIR)

    if len(remaining_files) == 0:
        create_new_chat()

    st.rerun()

# CLEAR CHAT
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

# DISPLAY MESSAGES
for message in messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])

# USER INPUT
user_input = st.chat_input("Talk to Fabrice AI")

if user_input:

    # AUTO TITLE
    if len(messages) == 0:
        chat_data["title"] = user_input[:30]

    # SAVE USER MESSAGE
    messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    # DISPLAY USER MESSAGE
    with st.chat_message("user"):
        st.write(user_input)

    # FULL AI CONTEXT
    full_messages = [
        {
            "role": "system",
            "content": PROMPTS[mode]
        }
    ] + messages

    # AI RESPONSE
    with st.chat_message("assistant"):

        message_placeholder = st.empty()

        message_placeholder.markdown(
            "Fabrice AI is thinking..."
        )

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=full_messages
        )

        full_response = response.choices[0].message.content

        message_placeholder.markdown(full_response)

    # SAVE AI MESSAGE
    messages.append(
        {
            "role": "assistant",
            "content": full_response
        }
    )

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