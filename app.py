import streamlit as st

from session import get_user_id, get_chat_history, add_message, clear_chat
from validators import validate_user_input, validate_bot_output
from error_handler import handle_error, unsupported_request_reply

from check_llm import load_generator
from src.memory import FileSystemMemory
from src.orchestrator import ConversationOrchestrator
from src.tool_registry import execute_tool


@st.cache_resource
def create_chatbot():
    generator = load_generator()
    memory = FileSystemMemory()

    return ConversationOrchestrator(
        generate=generator,
        memory=memory,
        execute_tool=execute_tool,
    )


st.set_page_config(page_title="Fitness Chatbot", page_icon="🏃")
st.title("🏃 Fitness Chatbot")
st.write("Ask about your fitness goals and activities.")

user_id = get_user_id()
chatbot = create_chatbot()

if st.button("Clear chat"):
    clear_chat()
    st.rerun()

for message in get_chat_history():
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_message = st.chat_input("Type your message here...")

if user_message is not None:
    is_valid, clean_message = validate_user_input(user_message)

    if not is_valid:
        st.warning(clean_message)
    else:
        add_message("user", clean_message)

        try:
            result = chatbot.process_message(user_id, clean_message)

            if result.get("intent") == "UNKNOWN":
                bot_reply = unsupported_request_reply()
            else:
                bot_reply = result.get(
                    "response",
                    "Sorry, I couldn't prepare a reply."
                )

        except Exception as error:
            bot_reply = handle_error(error)

        bot_reply = validate_bot_output(bot_reply)
        add_message("assistant", bot_reply)
        st.rerun()
