from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os

from news_fetcher import fetch_topic_news, get_fallback_articles
from analyzer import analyze_article
from insider_chat import brutal_chat_response
from daily_report import generate_daily_digest

app = FastAPI(title="Stay Informed - Brutal De-Spin & Conversation Cheat Sheet API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure templates and static directories exist
os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

class AnalyzeRequest(BaseModel):
    title: str
    summary: str
    source: str
    topic: str
    link: str = "#"

class ChatRequest(BaseModel):
    query: str
    context: str = ""

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = os.path.join("templates", "index.html")
    if os.path.exists(html_path):
        with open(html_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Stay Informed App Backend Running</h1><p>Frontend template not found.</p>"

@app.get("/api/news/{topic}")
def get_news(topic: str, day: int = 0):
    topic = topic.lower()
    articles = fetch_topic_news(topic, day_offset=day)
    
    enriched = []
    for art in articles:
        analysis = analyze_article(art["title"], art["summary"], art["source"], art["topic"])
        enriched.append({
            **art,
            "analysis": analysis
        })
    return {"topic": topic, "day": day, "articles": enriched}

@app.get("/api/daily-report")
def get_daily_report():
    digest = generate_daily_digest()
    return digest

@app.post("/api/analyze")
def analyze_custom_story(req: AnalyzeRequest):
    analysis = analyze_article(req.title, req.summary, req.source, req.topic)
    return {
        "title": req.title,
        "summary": req.summary,
        "source": req.source,
        "topic": req.topic,
        "link": req.link,
        "analysis": analysis
    }

@app.post("/api/chat")
def chat_with_insider(req: ChatRequest):
    reply = brutal_chat_response(req.query, req.context)
    return {"response": reply}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
