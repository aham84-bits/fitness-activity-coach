
def unsupported_request_reply():
    """Reply when the app does not support the user's request."""
    return (
        "I can help with fitness goals and activities. "
        "Please ask me about setting a goal, logging activity, "
        "checking progress, or getting a weekly summary."
    )


def handle_error(error):
    """Return a simple message instead of showing a technical error."""
    if isinstance(error, (ValueError, TypeError)):
        return "I couldn't use those details. Please check them and try again."

    if isinstance(error, (TimeoutError, ConnectionError)):
        return "The service is temporarily unavailable. Please try again shortly."

    return "Something went wrong. Please try again."
