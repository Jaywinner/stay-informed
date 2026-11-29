import os
import json
import argparse
import google.generativeai as genai

# Initialize Gemini model

def get_gemini():
    key = os.getenv("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_API_KEY environment variable not set")
    genai.configure(api_key=key)
    return genai.GenerativeModel("gemini-3.5-flash")

def analyze(title: str, summary: str, source: str = "", domain: str = "") -> dict:
    client = get_gemini()
    prompt = f"""You are Lead Intelligence Analyst at a high‑stakes geopolitical and cultural strategy firm.

Analyze this headline with zero filter:
Domain: {domain} | Source: {source}
Title: {title}
Summary: {summary}

Respond ONLY in valid JSON with these keys:
- \"headline_verdict\": 5‑word punchy takeaway.
- \"mainstream_spin\": What the public is conditioned to believe.
- \"underground_reality\": The unsaid power dynamic, financial incentive, or structural truth.
- \"gainers\": Who profits from this narrative.
- \"losers\": Who absorbs the friction or cost.
- \"tactical_angle\": A brilliant dinner‑party talking point or strategic question.
"""
    response = client.generate_content(prompt)
    txt = response.text.strip()
    if "```json" in txt:
        txt = txt.split("```json")[1].split("```")[0].strip()
    elif "```" in txt:
        txt = txt.split("```")[1].split("```")[0].strip()
    return json.loads(txt)

def debate(topic: str) -> list:
    client = get_gemini()
    prompt = f"""Simulate a fierce, high‑level debate between two brilliant strategists regarding: \"{topic}\"

Persona 1: The Cynical Lobbyist (focuses entirely on capital, corruption, leverage, and hidden incentives).
Persona 2: The Pragmatic Technocrat (focuses on systems engineering, macroeconomic reality, and structural constraints).

Provide a 3‑turn intellectual clash in valid JSON format with a list of turns:
[
  {{\"speaker\": \"Cynical Lobbyist\", \"statement\": \"...\"}},
  {{\"speaker\": \"Pragmatic Technocrat\", \"statement\": \"...\"}},
  {{\"speaker\": \"Cynical Lobbyist\", \"statement\": \"...\"}},
  {{\"speaker\": \"Pragmatic Technocrat\", \"statement\": \"...\"}}
]
"""
    response = client.generate_content(prompt)
    txt = response.text.strip()
    if "```json" in txt:
        txt = txt.split("```json")[1].split("```")[0].strip()
    elif "```" in txt:
        txt = txt.split("```")[1].split("```")[0].strip()
    return json.loads(txt)

def chat(query: str, persona: str = "strategist", context: str = "") -> str:
    client = get_gemini()
    persona_prompts = {
        "strategist": "You are a cynical, brilliant political strategist and elite lobbyist. Focus on leverage, power, and capital.",
        "contrarian": "You are an aggressive intellectual contrarian. Challenge every consensus view immediately with brutal logic.",
        "futurist": "You are a high‑speed technological and financial futurist. Focus on second‑order effects and structural disruption."
    }
    system_prompt = persona_prompts.get(persona, persona_prompts["strategist"])
    prompt = f"""{system_prompt}\nContext: {context}\nUser Query: {query}\n\nRespond concisely and sharply (2 paragraphs max). Zero fluff."""
    response = client.generate_content(prompt)
    return response.text.strip()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simple AI utilities using Gemini")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Analyze command
    a_parser = subparsers.add_parser("analyze", help="Analyze a headline")
    a_parser.add_argument("--title", required=True, help="Headline title")
    a_parser.add_argument("--summary", required=True, help="Summary text")
    a_parser.add_argument("--source", default="", help="Source name")
    a_parser.add_argument("--domain", default="", help="Domain/category")

    # Debate command
    d_parser = subparsers.add_parser("debate", help="Simulate a debate on a topic")
    d_parser.add_argument("--topic", required=True, help="Debate topic")

    # Chat command
    c_parser = subparsers.add_parser("chat", help="Persona‑based chat")
    c_parser.add_argument("--query", required=True, help="User query")
    c_parser.add_argument("--persona", default="strategist", choices=["strategist", "contrarian", "futurist"], help="Persona to adopt")
    c_parser.add_argument("--context", default="", help="Optional context string")

    args = parser.parse_args()

    if args.command == "analyze":
        result = analyze(args.title, args.summary, args.source, args.domain)
        print(json.dumps(result, indent=2))
    elif args.command == "debate":
        result = debate(args.topic)
        print(json.dumps(result, indent=2))
    elif args.command == "chat":
        result = chat(args.query, args.persona, args.context)
        print(result)
