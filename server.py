import os
import json
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI(
    title="Stay Informed - Intelligence Command Center",
    description="Agentic de-spin, dual-persona debate arena, and deep power-dynamic analysis powered by Google Gemini AI."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- SOURCES ---
DOMAINS = {
    "politics": [
        {"name": "BBC Politics", "url": "http://feeds.bbci.co.uk/news/politics/rss.xml"},
        {"name": "Politico", "url": "https://www.politico.com/rss/politicopulls.xml"}
    ],
    "football": [
        {"name": "Sky Sports Football", "url": "https://skysports.com/rss/12040"},
        {"name": "ESPN FC", "url": "https://www.espn.com/espn/rss/soccer/news"}
    ],
    "tech": [
        {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
        {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"}
    ],
    "finance": [
        {"name": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex"},
        {"name": "Nairametrics", "url": "https://nairametrics.com/feed/"}
    ],
    "culture": [
        {"name": "Variety", "url": "https://variety.com/feed/"},
        {"name": "Hollywood Reporter", "url": "https://www.hollywoodreporter.com/feed/"}
    ]
}

def get_gemini():
    key = os.getenv("GOOGLE_API_KEY")
    if not key:
        return None
    # Configure the Gemini SDK with the API key
    genai.configure(api_key=key)
    # Return a GenerativeModel ready for Gemini 3.5 Flash
    return genai.GenerativeModel("gemini-3.5-flash")
# --- AI ENGINES ---
def analyze_radar_item(title: str, summary: str, source: str, domain: str):
    client = get_gemini()
    prompt = f"""You are Lead Intelligence Analyst at a high-stakes geopolitical and cultural strategy firm.
Analyze this headline with zero filter:
Domain: {domain} | Source: {source}
Title: {title}
Summary: {summary}

Respond ONLY in valid JSON with these keys:
- "headline_verdict": 5-word punchy takeaway.
- "mainstream_spin": What the public is conditioned to believe.
- "underground_reality": The unsaid power dynamic, financial incentive, or structural truth.
- "gainers": Who profits from this narrative.
- "losers": Who absorbs the friction or cost.
- "tactical_angle": A brilliant dinner-party talking point or strategic question."""

    if client:
        try:
            res = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
            txt = res.text.strip()
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()
            data = json.loads(txt)
            if all(k in data for k in ["headline_verdict", "mainstream_spin", "underground_reality", "gainers", "losers", "tactical_angle"]):
                return data
        except Exception as e:
            print(f"Gemini analysis error: {e}")

    return {
        "headline_verdict": "Classic Misdirection & Leverage Play",
        "mainstream_spin": f"The public narrative around '{title}' is packaged to project authority and urgency.",
        "underground_reality": "Behind the scenes, this timing coordinates with capital allocation shifts or regulatory smoke.",
        "gainers": "Institutional insiders and early movers.",
        "losers": "Observers who take the headline at face value.",
        "tactical_angle": "Ask why this specific detail was released today instead of last quarter."
    }

def simulate_debate(topic: str):
    client = get_gemini()
    prompt = f"""Simulate a fierce, high-level debate between two brilliant strategists regarding: "{topic}"
Persona 1: The Cynical Lobbyist (focuses entirely on capital, corruption, leverage, and hidden incentives).
Persona 2: The Pragmatic Technocrat (focuses on systems engineering, macroeconomic reality, and structural constraints).

Provide a 3-turn intellectual clash in valid JSON format with a list of turns:
[
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}},
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}}
]"""

    if client:
        try:
            res = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
            txt = res.text.strip()
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()
            return json.loads(txt)
        except Exception as e:
            print(f"Debate error: {e}")

    return [
        {"speaker": "Cynical Lobbyist", "statement": f"Let's be real about {topic}: Follow the money. Every public announcement is designed to protect incumbent balance sheets."},
        {"speaker": "Pragmatic Technocrat", "statement": f"That's too simplistic. {topic} is driven by structural bottlenecks and compliance frameworks that require systemic engineering."},
        {"speaker": "Cynical Lobbyist", "statement": "Systemic engineering is just PR for who gets the government subsidy."},
        {"speaker": "Pragmatic Technocrat", "statement": "Without frameworks, capital has nowhere to deploy safely. Both incentives and structure matter."}
    ]

def agent_chat(query: str, persona: str, context: str):
    client = get_gemini()
    persona_prompts = {
        "strategist": "You are a cynical, brilliant political strategist and elite lobbyist. Focus on leverage, power, and capital.",
        "contrarian": "You are an aggressive intellectual contrarian. Challenge every consensus view immediately with brutal logic.",
        "futurist": "You are a high-speed technological and financial futurist. Focus on second-order effects and structural disruption."
    }
    system_prompt = persona_prompts.get(persona, persona_prompts["strategist"])
    prompt = f"""{system_prompt}
Context: "{context}"
User Query: "{query}"

Respond concisely and sharply (2 paragraphs max). Zero fluff."""

    if client:
        try:
            res = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
            if res and res.text:
                return res.text.strip()
        except Exception as e:
            print(f"Chat error: {e}")

    return f"Regarding '{query}': In every high-stakes environment, look past the noise. The real game is about who holds asymmetric leverage."

# --- DATA FETCHING ---
def fetch_feed(domain: str):
    feeds = DOMAINS.get(domain, DOMAINS["politics"])
    items = []
    for f in feeds:
        try:
            parsed = feedparser.parse(f["url"])
            for entry in parsed.entries[:4]:
                title = entry.get("title", "Untitled")
                link = entry.get("link", "#")
                summary = entry.get("summary", entry.get("description", ""))
                if summary:
                    summary = BeautifulSoup(summary, "html.parser").get_text()
                items.append({
                    "title": title,
                    "link": link,
                    "source": f["name"],
                    "summary": summary[:220] + "..." if len(summary) > 220 else summary,
                    "domain": domain
                })
        except Exception as e:
            print(f"Feed error {f['name']}: {e}")
    
    if not items:
        items = [
            {"title": f"Major Strategic Shift Unfolds Across Global {domain.capitalize()} Markets", "link": "#", "source": "Global Intelligence Wire", "summary": f"Key stakeholders announce sweeping adjustments impacting {domain} frameworks and capital flows.", "domain": domain}
        ]
    return items

# --- MODELS ---
class IntelRequest(BaseModel):
    title: str
    summary: str
    source: str
    domain: str

class DebateRequest(BaseModel):
    topic: str

class ChatRequest(BaseModel):
    query: str
    persona: str = "strategist"
    context: str = ""

# --- ROUTES ---
@app.get("/", response_class=HTMLResponse)
def dashboard():
    path = os.path.join("templates", "index.html")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Intelligence Command Center Active</h1>"

@app.get("/api/radar/{domain}")
def get_radar(domain: str):
    items = fetch_feed(domain)
    enriched = []
    for item in items:
        intel = analyze_radar_item(item["title"], item["summary"], item["source"], domain)
        enriched.append({**item, "intel": intel})
    return {"domain": domain, "items": enriched}

@app.post("/api/analyze-custom")
def analyze_custom(req: IntelRequest):
    intel = analyze_radar_item(req.title, req.summary, req.source, req.domain)
    return {"title": req.title, "summary": req.summary, "source": req.source, "domain": req.domain, "link": "#", "intel": intel}

@app.post("/api/debate")
def run_debate(req: DebateRequest):
    turns = simulate_debate(req.topic)
    return {"topic": req.topic, "turns": turns}

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest):
    reply = agent_chat(req.query, req.persona, req.context)
    return {"reply": reply}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8080, reload=True)
