import google.generativeai as genai


def init_ai(api_key):
    genai.configure(api_key=api_key)


def create_chat_session(rules, history):
    """Initializes the model and format the history for Gemini SDK."""
    model = genai.GenerativeModel("gemini-2.5-flash", system_instruction=rules)

    formatted_history = []
    for msg in history:
        formatted_history.append({"role": msg["role"], "parts": [msg["text"]]})

    return model.start_chat(history=formatted_history)


def extract_history(chat_session):
    """Re-extracts history from the chat object to save it."""
    new_history = []
    for msg in chat_session.history:
        new_history.append({"role": msg.role, "text": msg.parts[0].text})
    return new_history
