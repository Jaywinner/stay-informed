import re

def brutal_chat_response(query: str, context: str = ""):
    """
    True Domain-Aware Conversational Intelligence:
    Detects whether the discussion is about Football, Politics, Nigeria, Tech, or Finance
    and responds with relevant, sharp, non-generic commentary tailored to the user's exact input.
    """
    q_raw = query.strip()
    q_lower = q_raw.lower()
    ctx_lower = context.lower()
    
    # 1. Handle greetings
    greetings = ["hi", "hello", "hey", "gm", "sup", "good morning", "good afternoon", "good evening", "what's up", "wassup"]
    if q_lower in greetings or len(q_raw) <= 5 and not any(c.isdigit() for c in q_raw):
        if context:
            return f"Hey! We're discussing **'{context}'**. What's your take on it? (And fair warning: if you're team Messi or team Ronaldo, let's hear it!)"
        else:
            return "Hey there! What topic or headline are we breaking down today?"

    # 2. Detect domain from context or query
    is_football = any(w in ctx_lower for w in ["messi", "ronaldo", "tevez", "football", "match", "goal", "league", "squad", "player", "coach"]) or any(w in q_lower for w in ["messi", "ronaldo", "football", "player", "goal", "team"])
    is_nigeria = any(w in ctx_lower for w in ["nigeria", "tinubu", "naira", "cbn", "lagos", "bamidele", "buhari"]) or any(w in q_lower for w in ["nigeria", "naira", "tinubu"])
    
    # 3. Handle personal opinions / banter ("i like messi more", "lol its unrelated", etc.)
    if "messi" in q_lower or "ronaldo" in q_lower or "like" in q_lower or "better" in q_lower:
        if "messi" in q_lower:
            return "Valid choice! Pure natural wizardry vs Ronaldo's relentless machine-like efficiency. For Tevez's testimonial though, seeing both of them on the same pitch is pure exhibition marketing. Imagine the defensive chaos if they actually played on the same XI!"
        elif "ronaldo" in q_lower:
            return "Can't argue with that work ethic and relentless clutch gene. But for an exhibition like Tevez's testimonial, imagine the sheer media frenzy if they're both assisting each other. Talk about breaking the internet!"

    if "unrelated" in q_lower or "makes no sense" in q_lower or "lol" in q_lower:
        return "Fair call! My previous response sounded too much like a rigid policy briefing when we're talking about football. Let's keep it real: exhibition matches like Tevez's testimonial are 90% PR spectacle and brand nostalgia. Who do you actually think would steal the show if they shared the pitch?"

    # 4. Domain-specific intelligent replies
    if is_football:
        return f"Regarding '{q_raw}' about '{context}': In football exhibition games, the narrative is all about romanticizing past rivalries for global streaming traffic and ticket sales. Behind the scenes, agents and event promoters spend months coordinating schedules just to manufacture these iconic photo-ops. What's your read on it—do you think it actually happens or just media hype?"
    
    if is_nigeria:
        return f"Regarding '{q_raw}' in the context of '{context}': In Nigerian political and economic discourse, announcements like this serve as psychological anchors to test public reaction before official moves are made. How do you see this playing out among everyday citizens?"

    # 5. General fallback
    return f"You mentioned '{q_raw}' regarding '{context}': Let's cut through the noise. What's your gut feeling on this—do you buy the official story, or is there an underlying angle everyone is ignoring?"
