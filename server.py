import os
import json
import time
import re
import logging
import feedparser
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stay-informed")

app = FastAPI(
    title="Stay Informed - Live AI Intelligence Center",
    description="Live AI analysis powered by Google Gemini AI with automatic rate limit handling."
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

def resolve_api_key(client_key: Optional[str] = None) -> Optional[str]:
    """Resolves API key from client header first, then environment variable."""
    if client_key and client_key.strip():
        return client_key.strip()
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    return env_key.strip() if env_key else None

def get_genai_model(api_key: str):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-3.5-flash")

def call_gemini_with_retry(model, prompt: str, max_retries: int = 3):
    """
    Executes generate_content with backoff and retry handling for 429 rate limit.
    Extracts recommended delay seconds if provided in the error message.
    """
    for attempt in range(max_retries):
        try:
            return model.generate_content(prompt)
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "ResourceExhausted" in err_msg or "Quota exceeded" in err_msg:
                # Look for retry delay in seconds from error text
                match = re.search(r'retry in (\d+(?:\.\d+)?)s', err_msg, re.IGNORECASE)
                if not match:
                    match = re.search(r'seconds:\s*(\d+)', err_msg)
                
                wait_time = float(match.group(1)) if match else (10 * (attempt + 1))
                # Add safety margin
                wait_time = min(wait_time + 2, 45)
                logger.warning(f"Rate limit 429 hit. Waiting {wait_time}s before attempt {attempt+1}/{max_retries}...")
                time.sleep(wait_time)
            else:
                raise e
    # Final try
    return model.generate_content(prompt)

class KeyVerifyRequest(BaseModel):
    api_key: str

@app.post("/api/verify-key")
def verify_key(req: KeyVerifyRequest):
    if not req.api_key or not req.api_key.strip():
        raise HTTPException(status_code=400, detail="API key is required.")
    
    clean_key = req.api_key.strip()
    try:
        # Fast verification: validate key via model metadata endpoint (~200ms)
        # Does not consume the 5 requests-per-minute generate_content free tier quota!
        genai.configure(api_key=clean_key)
        models_gen = genai.list_models()
        first_model = next(iter(models_gen), None)
        if first_model:
            return {"status": "valid", "message": "Gemini API key verified instantly."}
        raise HTTPException(status_code=400, detail="Unable to retrieve Gemini models with this key.")
    except Exception as e:
        logger.error(f"API key verification failed: {e}")
        err_msg = str(e)
        if "API_KEY_INVALID" in err_msg or "400" in err_msg or "invalid" in err_msg.lower():
            raise HTTPException(status_code=400, detail="Invalid API key. Please check your Google AI Studio key.")
        raise HTTPException(status_code=400, detail=f"Gemini verification error: {err_msg}")

# --- PURE AI ENGINES (NO HARDCODED MOCKS) ---
def analyze_radar_item_with_ai(title: str, summary: str, source: str, domain: str, api_key: str):
    model = get_genai_model(api_key)
    prompt = f"""You are Lead Intelligence Analyst at a high-stakes strategy firm.
Analyze this news item with zero filter:
Domain: {domain} | Source: {source}
Title: {title}
Summary: {summary}

Respond ONLY with a valid raw JSON object (no markdown, no backticks) containing strictly these keys:
{{
  "headline_verdict": "5-word punchy takeaway",
  "mainstream_spin": "What the public is conditioned to believe about this",
  "underground_reality": "The unsaid power dynamic, financial incentive, or structural truth",
  "gainers": "Who actually profits from this narrative",
  "losers": "Who absorbs the friction, tax, or cost",
  "tactical_angle": "A sharp provocative question or non-obvious observation"
}}"""

    res = call_gemini_with_retry(model, prompt)
    txt = res.text.strip()
    if "```json" in txt:
        txt = txt.split("```json")[1].split("```")[0].strip()
    elif "```" in txt:
        txt = txt.split("```")[1].split("```")[0].strip()
    
    data = json.loads(txt)
    for k in ["headline_verdict", "mainstream_spin", "underground_reality", "gainers", "losers", "tactical_angle"]:
        if k not in data:
            raise ValueError(f"AI response missing key {k}")
    return data

def simulate_debate_with_ai(topic: str, api_key: str):
    model = get_genai_model(api_key)
    prompt = f"""Simulate a fierce, high-level debate between two brilliant strategists regarding: "{topic}"
Persona 1: The Cynical Lobbyist (focuses entirely on capital, leverage, political corruption, and hidden incentives).
Persona 2: The Pragmatic Technocrat (focuses on systems engineering, macroeconomic reality, and structural constraints).

Provide a 4-turn clash formatted strictly as a raw JSON array of objects (no markdown, no backticks):
[
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}},
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}}
]"""

    res = call_gemini_with_retry(model, prompt)
    txt = res.text.strip()
    if "```json" in txt:
        txt = txt.split("```json")[1].split("```")[0].strip()
    elif "```" in txt:
        txt = txt.split("```")[1].split("```")[0].strip()
    return json.loads(txt)

def agent_chat_with_ai(query: str, persona: str, context: str, api_key: str):
    model = get_genai_model(api_key)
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

    res = call_gemini_with_retry(model, prompt)
    return res.text.strip()

# --- DATA FETCHING ---
def fetch_feed(domain: str):
    feeds = DOMAINS.get(domain, DOMAINS["politics"])
    items = []
    for f in feeds:
        try:
            parsed = feedparser.parse(f["url"])
            # Take top 1 from each source (2 total per domain) to respect Free Tier 5 RPM limit
            for entry in parsed.entries[:1]:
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

@app.get("/api/key-status")
def check_key_status(x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    return {"configured": bool(key)}

@app.get("/api/radar/{domain}")
def get_radar(domain: str, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard to run AI analysis.")
    
    items = fetch_feed(domain)
    if not items:
        return {"domain": domain, "items": []}
    
    enriched = []
    for idx, item in enumerate(items):
        try:
            # Add a slight pacing pause between items to stay well within 5 RPM
            if idx > 0:
                time.sleep(2)
            intel = analyze_radar_item_with_ai(item["title"], item["summary"], item["source"], domain, key)
            enriched.append({**item, "intel": intel})
        except Exception as e:
            logger.error(f"Live AI analysis failed on item '{item['title']}': {e}")
            err_msg = str(e)
            if "429" in err_msg:
                raise HTTPException(status_code=429, detail="Free Tier rate limit (5 RPM) hit. Waiting a moment before retrying.")
            raise HTTPException(status_code=502, detail=f"AI Analysis Failed: {err_msg}")
            
    return {"domain": domain, "items": enriched}

@app.post("/api/analyze-custom")
def analyze_custom(req: IntelRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")
    
    try:
        intel = analyze_radar_item_with_ai(req.title, req.summary, req.source, req.domain, key)
        return {"title": req.title, "summary": req.summary, "source": req.source, "domain": req.domain, "link": "#", "intel": intel}
    except Exception as e:
        logger.error(f"Custom AI analysis failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Analysis Failed: {err_msg}")

@app.post("/api/debate")
def run_debate(req: DebateRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")
    
    try:
        turns = simulate_debate_with_ai(req.topic, key)
        return {"topic": req.topic, "turns": turns}
    except Exception as e:
        logger.error(f"AI Debate generation failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Debate Failed: {err_msg}")

@app.post("/api/chat")
def chat_endpoint(req: ChatRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")
    
    try:
        reply = agent_chat_with_ai(req.query, req.persona, req.context, key)
        return {"reply": reply}
    except Exception as e:
        logger.error(f"AI Chat failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Chat Failed: {err_msg}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=True)
