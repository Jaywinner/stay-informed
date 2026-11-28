import os
from google import genai

def brutal_chat_response(query: str, context: str = ""):
    """
    Powered by Google Gemini AI (using the user's GOOGLE_API_KEY).
    Uses the new google.genai SDK.
    """
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        client = genai.Client(api_key=api_key)
        prompt = f"""You are a cynical, brilliant political strategist, elite lobbyist, and investigative insider.
You cut through PR spin, corporate messaging, and public relations theater.
You focus entirely on leverage, power dynamics, financial incentives, and behind-the-scenes truth.
The user is discussing this context: "{context}"
User message: "{query}"

Respond naturally, intelligently, and directly to what the user said (2-3 paragraphs max). Zero fluff, zero rigid templates. Give them real insider perspective or answer their banter/questions directly."""

        models_to_try = ["gemini-flash-latest", "gemini-3.5-flash", "gemini-3.8-flash"]
        for m_name in models_to_try:
            try:
                response = client.models.generate_content(model=m_name, contents=prompt)
                if response and response.text:
                    return response.text.strip()
            except Exception as e:
                print(f"Gemini model {m_name} error: {e}, trying next...")

    # Fallback if API keys or models are unavailable
    return f"Let's look past the PR spin on '{query}': In every major headline or discussion, the real game is about who controls leverage and capital. What's your gut take on this?"
