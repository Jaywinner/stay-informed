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
from google import genai

app = FastAPI(
    title="Stay Informed - AI De-Spin & Insider Intelligence",
    description="Cut through PR spin, expose power dynamics, and discuss headlines with real Google Gemini AI."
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

# --- RSS FEEDS CONFIGURATION ---
RSS_FEEDS = {
    "nigeria": [
        {"name": "Punch Newspapers", "url": "https://punchng.com/feed/"},
        {"name": "Vanguard News", "url": "https://www.vanguardngr.com/feed/"},
        {"name": "Channels Television", "url": "https://www.channelstv.com/feed/"},
        {"name": "Premium Times", "url": "https://www.premiumtimesng.com/feed"}
    ],
    "politics": [
        {"name": "BBC Politics", "url": "http://feeds.bbci.co.uk/news/politics/rss.xml"},
        {"name": "Politico", "url": "https://www.politico.com/rss/politicopulls.xml"},
        {"name": "Reuters Politics", "url": "https://www.reutersagency.com/feed/?best-topics=political-general&post_type=best"}
    ],
    "football": [
        {"name": "Complete Sports Nigeria", "url": "https://www.completesports.com/feed/"},
        {"name": "Sky Sports Football", "url": "https://www.skysports.com/rss/12040"},
        {"name": "ESPN FC", "url": "https://www.espn.com/espn/rss/soccer/news"}
    ],
    "tech": [
        {"name": "Techpoint Africa", "url": "https://techpoint.africa/feed/"},
        {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
        {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"}
    ],
    "finance": [
        {"name": "Nairametrics", "url": "https://nairametrics.com/feed/"},
        {"name": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex"}
    ]
}

# --- AI GEMINI ENGINE ---
def get_gemini_client():
    api_key = os.environ.get("GOOGLE_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)
    return None

def analyze_article(title: str, summary: str, source: str, topic: str):
    client = get_gemini_client()
    prompt = f"""You are a cynical, brilliant political strategist, elite lobbyist, and investigative insider.
Analyze this news story with zero PR filter:
Source: {source}
Topic: {topic}
Title: {title}
Summary: {summary}

Respond ONLY in valid JSON format with the following keys:
- "overview": A punchy 2-sentence summary of what the development is about.
- "spin": The PR spin and surface narrative (what they want the public to believe).
- "gainers": Who stands to gain financially or politically.
- "losers": Who stands to lose or bear the cost.
- "brutal_truth": The behind-the-scenes brutal reality and unsaid truth.
- "cheat_sheet": An object containing:
    - "hot_take": A killer dinner party line exposing the incentive.
    - "killer_question": An incisive question to ask others.
    - "trap_to_avoid": What shallow argument to avoid."""

    if client:
        try:
            response = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            data = json.loads(text)
            if all(k in data for k in ["overview", "spin", "gainers", "losers", "brutal_truth", "cheat_sheet"]):
                return data
        except Exception as e:
            print(f"Gemini analysis error: {e}")

    # Fallback if API unavailable
    return {
        "overview": f"According to {source}: {title}. {summary}",
        "spin": f"The public narrative around '{title}' is packaged to project authority while concealing core incentives.",
        "gainers": "Institutional insiders and early stakeholders positioned ahead of the public curve.",
        "losers": "Casual observers who take headlines at face value and absorb downstream friction.",
        "brutal_truth": f"Behind the scenes on '{title}': This announcement is timed to manufacture consent or distract from structural shifts.",
        "cheat_sheet": {
            "hot_take": f"Look past the surface on {title[:30]}... This is classic misdirection. Follow the capital and leverage.",
            "killer_question": "Why are they releasing this exact detail now instead of when negotiations concluded?",
            "trap_to_avoid": "Do not argue about whether personalities are good or bad. Stay strictly focused on incentives."
        }
    }

def brutal_chat_response(query: str, context: str = ""):
    client = get_gemini_client()
    prompt = f"""You are a cynical, brilliant political strategist, elite lobbyist, and investigative insider.
You cut through PR spin, corporate messaging, and public relations theater.
You focus entirely on leverage, power dynamics, financial incentives, and behind-the-scenes truth.
Context story/topic: "{context}"
User message: "{query}"

Respond naturally, intelligently, and directly to what the user said (2-3 paragraphs max). Zero fluff, zero rigid templates. Give them real insider perspective or answer their banter/questions directly."""

    if client:
        try:
            response = client.models.generate_content(model="gemini-3.5-flash", contents=prompt)
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Gemini chat error: {e}")

    return f"Let's look past the PR spin on '{query}': In every major headline, the real game is about who controls leverage and capital. What's your gut take on this?"

# --- NEWS FETCHING ---
def fetch_topic_news(topic: str, day_offset: int = 0):
    topic = topic.lower()
    feeds = RSS_FEEDS.get(topic, RSS_FEEDS["nigeria"])
    articles = []
    
    for feed_info in feeds:
        try:
            parsed = feedparser.parse(feed_info["url"])
            for entry in parsed.entries[:5]:
                title = entry.get("title", "No Title")
                link = entry.get("link", "#")
                summary = entry.get("summary", entry.get("description", ""))
                if summary:
                    summary = BeautifulSoup(summary, "html.parser").get_text()
                
                pub_time = datetime.now() - timedelta(days=day_offset)
                pub_date = pub_time.strftime("%b %d, %Y")
                
                articles.append({
                    "title": title,
                    "link": link,
                    "source": feed_info["name"],
                    "summary": summary[:280] + "..." if len(summary) > 280 else summary,
                    "published": pub_date,
                    "topic": topic
                })
        except Exception as e:
            print(f"Feed error {feed_info['name']}: {e}")
            
    if not articles:
        articles = get_fallback_articles(topic, day_offset)
    return articles

def get_fallback_articles(topic: str, day_offset: int = 0):
    pub_date = (datetime.now() - timedelta(days=day_offset)).strftime("%b %d, %Y")
    fallbacks = {
        "nigeria": [
            {"title": "Central Bank Unveils New Monetary Policy Guidelines to Stabilize Naira", "link": "https://punchng.com", "source": "Punch Newspapers", "summary": "The CBN unveiled new forex market directives aimed at curbing inflation and boosting liquidity across commercial banks.", "published": pub_date, "topic": "nigeria"},
            {"title": "Super Eagles Coach Unveils Provisional Squad Ahead of Crucial AFCON Qualifier", "link": "https://www.completesports.com", "source": "Complete Sports", "summary": "Technical crew calls up 25 players including star European strikers and home talents for upcoming double-header.", "published": pub_date, "topic": "nigeria"},
            {"title": "Federal Government Signs Infrastructure Pact for Power Grid Expansion", "link": "https://www.vanguardngr.com", "source": "Vanguard News", "summary": "Power ministry signs multi-billion naira partnership with international engineering firms to upgrade transmission substations.", "published": pub_date, "topic": "nigeria"},
            {"title": "Lagos State Government Commissions Major Mass Transit Rail Extension", "link": "https://www.channelstv.com", "source": "Channels TV", "summary": "Governor commissions new transit phase to ease gridlock and connect millions across commercial districts.", "published": pub_date, "topic": "nigeria"}
        ],
        "politics": [
            {"title": "National Assembly Passes Electoral Amendment Bill Amid Heated Debate", "link": "https://www.channelstv.com", "source": "Channels TV", "summary": "Lawmakers vote overwhelmingly in favor of electronic transmission of election results and tighter campaign financing limits.", "published": pub_date, "topic": "politics"}
        ],
        "football": [
            {"title": "NPFL Board Announces Sweeping Referee Reforms and VAR Trials", "link": "https://www.completesports.com", "source": "Complete Sports", "summary": "League organizers introduce strict sanctions and technological reviews to restore credibility and reduce officiating controversies.", "published": pub_date, "topic": "football"}
        ],
        "tech": [
            {"title": "Lagos Tech Hub Secures $20M Series B Funding for Fintech Expansion", "link": "https://techpoint.africa", "source": "Techpoint Africa", "summary": "Prominent Nigerian fintech startup closes latest funding round led by global VC funds to scale SME lending.", "published": pub_date, "topic": "tech"}
        ],
        "finance": [
            {"title": "Nigerian Exchange Group Records Bullish Run as Banking Stocks Rally", "link": "https://nairametrics.com", "source": "Nairametrics", "summary": "Equities market capitalisation gains significantly as investors react to strong quarterly earnings from tier-1 banks.", "published": pub_date, "topic": "finance"}
        ]
    }
    return fallbacks.get(topic, fallbacks["nigeria"])

def generate_daily_digest():
    topics = ["nigeria", "politics", "football", "tech", "finance"]
    sections = []
    for t in topics:
        arts = fetch_topic_news(t, day_offset=0)[:2]
        enriched_items = []
        for art in arts:
            analysis = analyze_article(art["title"], art["summary"], art["source"], art["topic"])
            enriched_items.append({**art, "analysis": analysis})
        sections.append({"topic": t.capitalize(), "items": enriched_items})
    
    return {
        "date": datetime.now().strftime("%B %d, %Y"),
        "edition": "Daily Intelligence Brief — Unfiltered De-Spin",
        "sections": sections
    }

# --- API MODELS ---
class AnalyzeRequest(BaseModel):
    title: str
    summary: str
    source: str
    topic: str
    link: str = "#"

class ChatRequest(BaseModel):
    query: str
    context: str = ""

# --- API ROUTES ---
@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = os.path.join("templates", "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Stay Informed App Backend Running</h1>"

@app.get("/api/news/{topic}")
def get_news(topic: str, day: int = 0):
    articles = fetch_topic_news(topic, day_offset=day)
    enriched = []
    for art in articles:
        analysis = analyze_article(art["title"], art["summary"], art["source"], art["topic"])
        enriched.append({**art, "analysis": analysis})
    return {"topic": topic, "day": day, "articles": enriched}

@app.get("/api/daily-report")
def get_daily_report():
    return generate_daily_digest()

@app.post("/api/analyze")
def analyze_custom_story(req: AnalyzeRequest):
    analysis = analyze_article(req.title, req.summary, req.source, req.topic)
    return {**req.dict(), "analysis": analysis}

@app.post("/api/chat")
def chat_with_insider(req: ChatRequest):
    reply = brutal_chat_response(req.query, req.context)
    return {"response": reply}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8080, reload=True)
