from datetime import datetime
from news_fetcher import fetch_topic_news
from analyzer import analyze_article

def generate_daily_digest():
    """
    Compiles a comprehensive daily intelligence report across politics, football, tech, and finance,
    featuring brutal de-spins and executive conversation cheat sheets.
    """
    topics = ["politics", "football", "tech", "finance"]
    digest = {
        "date": datetime.now().strftime("%A, %B %d, %Y"),
        "edition": "Daily Brutal Insider Briefing",
        "sections": []
    }
    
    for topic in topics:
        articles = fetch_topic_news(topic)
        topic_items = []
        for art in articles[:2]: # top 2 per topic for the daily digest
            analysis = analyze_article(art["title"], art["summary"], art["source"], art["topic"])
            topic_items.append({
                "title": art["title"],
                "source": art["source"],
                "link": art["link"],
                "summary": art["summary"],
                "analysis": analysis
            })
        digest["sections"].append({
            "topic": topic.capitalize(),
            "items": topic_items
        })
        
    return digest
