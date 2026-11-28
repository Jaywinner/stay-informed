import os
import json
from google import genai

def analyze_article(title: str, summary: str, source: str, topic: str):
    """
    Analyzes news articles using Google Gemini AI (powered by the user's GOOGLE_API_KEY).
    Produces brutal de-spin analysis, cui bono, brutal reality, and conversation cheat sheet.
    Uses the new google.genai SDK.
    """
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            models_to_try = ["gemini-3.5-flash"]
            
            prompt = f"""You are a cynical, brilliant political strategist, elite lobbyist, and investigative insider.
Analyze this news story with zero PR filter:
Source: {source}
Topic: {topic}
Title: {title}
Summary: {summary}

Respond ONLY in valid JSON format with the following keys:
- "overview": A punchy summary of what the development is about.
- "spin": The PR spin and surface narrative (what they want the public to believe).
- "gainers": Who stands to gain financially or politically.
- "losers": Who stands to lose or bear the cost.
- "brutal_truth": The behind-the-scenes brutal reality and unsaid truth.
- "cheat_sheet": An object containing:
    - "hot_take": A killer dinner party line exposing the incentive.
    - "killer_question": An incisive question to ask others.
    - "trap_to_avoid": What shallow argument to avoid."""

            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(model=model_name, contents=prompt)
                    text = response.text.strip()
                    # Clean markdown code blocks if present
                    if "```json" in text:
                        text = text.split("```json")[1].split("```")[0].strip()
                    elif "```" in text:
                        text = text.split("```")[1].split("```")[0].strip()
                        
                    data = json.loads(text)
                    if all(k in data for k in ["overview", "spin", "gainers", "losers", "brutal_truth", "cheat_sheet"]):
                        return data
                except Exception as inner_e:
                    print(f"Analyzer model {model_name} error: {inner_e}")
        except Exception as e:
            print(f"Gemini analyzer error: {e}, using dynamic fallback.")

    # Fallback if API call fails
    return {
        "overview": f"According to {source}, the core development is: {title}. {summary}",
        "spin": f"The public narrative around '{title}' is carefully packaged to project authority and urgency while masking underlying incentives.",
        "gainers": "Institutional stakeholders and early insiders positioned ahead of the public announcement.",
        "losers": "Everyday observers who take the headline at face value and bear downstream friction.",
        "brutal_truth": f"Behind the PR spin for '{title}': This story is timed to distract from concurrent structural shifts or manufacture consent.",
        "cheat_sheet": {
            "hot_take": f"If you look past the headline on {title[:30]}..., this is classic misdirection. Follow the capital and leverage.",
            "killer_question": "Why are they releasing this exact detail now instead of when negotiations concluded?",
            "trap_to_avoid": "Do not argue about whether personalities are good or bad. Stay strictly focused on incentives."
        }
    }
