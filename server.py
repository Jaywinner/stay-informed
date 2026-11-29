import os
import json
import logging
import feedparser
from bs4 import BeautifulSoup
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stay-informed")

app = FastAPI(
    title="Stay Informed - Intelligence Command Center",
    description="De-spin, dual-persona debate arena, and deep power-dynamic analysis powered by Google Gemini AI."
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

def get_model():
    key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not key:
        logger.warning("No GOOGLE_API_KEY or GEMINI_API_KEY found in environment variables.")
        return None
    genai.configure(api_key=key)
    # Using gemini-1.5-flash which is standard and reliable across google-generativeai
    return genai.GenerativeModel("gemini-1.5-flash")

# --- AI ENGINES ---
def analyze_radar_item(title: str, summary: str, source: str, domain: str):
    model = get_model()
    prompt = f"""You are Lead Intelligence Analyst at a high-stakes geopolitical and cultural strategy firm.
Analyze this headline with zero filter:
Domain: {domain} | Source: {source}
Title: {title}
Summary: {summary}

Respond ONLY with a valid JSON object without markdown formatting, containing exactly these keys:
{{
  "headline_verdict": "5-word punchy takeaway",
  "mainstream_spin": "What the public is conditioned to believe",
  "underground_reality": "The unsaid power dynamic, financial incentive, or structural truth",
  "gainers": "Who profits from this narrative",
  "losers": "Who absorbs the friction or cost",
  "tactical_angle": "A brilliant dinner-party talking point or strategic question"
}}"""

    if model:
        try:
            res = model.generate_content(prompt)
            txt = res.text.strip()
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()
            data = json.loads(txt)
            if all(k in data for k in ["headline_verdict", "mainstream_spin", "underground_reality", "gainers", "losers", "tactical_angle"]):
                return data
        except Exception as e:
            logger.error(f"Gemini analysis error: {e}")

    # Fallback only when API call fails or key is missing
    return {
        "headline_verdict": f"Strategic Analysis: {title[:30]}...",
        "mainstream_spin": f"The standard media narrative focuses on surface-level updates regarding '{title}'.",
        "underground_reality": "Underlying leverage and institutional positioning dictate the real outcomes.",
        "gainers": "Key market stakeholders and early actors.",
        "losers": "Late reacting participants.",
        "tactical_angle": f"Analyze who controls the narrative distribution in {domain}."
    }

def simulate_debate(topic: str):
    model = get_model()
    prompt = f"""Simulate a fierce, high-level debate between two brilliant strategists regarding: "{topic}"
Persona 1: The Cynical Lobbyist (focuses entirely on capital, corruption, leverage, and hidden incentives).
Persona 2: The Pragmatic Technocrat (focuses on systems engineering, macroeconomic reality, and structural constraints).

Provide a 4-turn clash formatted strictly as a JSON array of objects:
[
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}},
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}}
]"""

    if model:
        try:
            res = model.generate_content(prompt)
            txt = res.text.strip()
            if "```json" in txt:
                txt = txt.split("```json")[1].split("```")[0].strip()
            elif "```" in txt:
                txt = txt.split("```")[1].split("```")[0].strip()
            return json.loads(txt)
        except Exception as e:
            logger.error(f"Gemini debate error: {e}")

    return [
        {"speaker": "Cynical Lobbyist", "statement": f"Let's be real about {topic}: Follow the money. Every public announcement is designed to protect incumbent balance sheets."},
        {"speaker": "Pragmatic Technocrat", "statement": f"That's too simplistic. {topic} is driven by structural bottlenecks and compliance frameworks that require systemic engineering."},
        {"speaker": "Cynical Lobbyist", "statement": "Systemic engineering is just PR for who gets the government subsidy."},
        {"speaker": "Pragmatic Technocrat", "statement": "Without frameworks, capital has nowhere to deploy safely. Both incentives and structure matter."}
    ]

def agent_chat(query: str, persona: str, context: str):
    model = get_model()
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

    if model:
        try:
            res = model.generate_content(prompt)
            if res and res.text:
                return res.text.strip()
        except Exception as e:
            logger.error(f"Gemini chat error: {e}")

    return f"Regarding '{query}': In every high-stakes environment, look past the noise. The real game is about who holds asymmetric leverage."

# --- DATA FETCHING ---
def fetch_feed(domain: str):
    feeds = DOMAINS.get(domain, DOMAINS["politics"])
    items = []
    for f in feeds:
        try:
            parsed = feedparser.parse(f["url"])
            for entry in parsed.entries[:3]:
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
            logger.error(f"Feed error {f['name']}: {e}")
    
    if not items:
        items = [
            {"title": f"Major Strategic Shift Across {domain.capitalize()}", "link": "#", "source": "Wire", "summary": f"Key stakeholders announce adjustments impacting {domain} frameworks.", "domain": domain}
        ]
    return items

# --- MODELS ---
class IntelRequest(BaseModel):
    title: str
    summary: str
    source: str = ""
    domain: str = ""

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
    return "<h1>Stay Informed Intelligence Center Active</h1>"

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
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=True)
