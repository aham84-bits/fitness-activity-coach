MAX_MESSAGE_LENGTH = 2000


def validate_user_input(message):
    """Return (is_valid, message_or_error)."""
    if not isinstance(message, str):
        return False, "Please enter text."

    message = message.strip()

    if not message:
        return False, "Your message is empty. Please type something."

    if len(message) > MAX_MESSAGE_LENGTH:
        return False, "Your message is too long. Please shorten it."

    return True, message


def validate_bot_output(reply):
    """Return a safe reply to display."""
    if not isinstance(reply, str) or not reply.strip():
        return "Sorry, I could not create a reply. Please try again."

    reply = reply.strip()

    if len(reply) > MAX_MESSAGE_LENGTH:
        reply = reply[:MAX_MESSAGE_LENGTH] + "..."

    return reply
