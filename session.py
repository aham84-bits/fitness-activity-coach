import streamlit as st
from uuid import uuid4


def get_user_id():
    """Return this browser session's user ID, creating one if needed."""
    if "user_id" not in st.session_state:
        st.session_state.user_id = str(uuid4())
    return st.session_state.user_id


def get_chat_history():
    """Return this session's chat messages."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    return st.session_state.messages


def add_message(role, content):
    """Save one message in this session's chat history."""
    get_chat_history().append({
        "role": role,
        "content": content,
    })


def clear_chat():
    """Clear this session's chat messages."""
    st.session_state.messages = []
