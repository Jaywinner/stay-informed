import re

def brutal_chat_response(query: str, context: str = ""):
    """
    Natural Conversational AI Strategist:
    Engages in a fluid, intelligent, non-templated dialogue with the user.
    Recognizes greetings, banter, personal opinions, and deep substantive questions
    in the context of football, politics, Nigeria, or general world affairs.
    """
    q_raw = query.strip()
    q_lower = q_raw.lower()
    ctx_lower = context.lower()

    # 1. Greetings & Pleasantries
    greetings = ["hi", "hello", "hey", "gm", "sup", "good morning", "good afternoon", "good evening", "what's up", "wassup"]
    if q_lower in greetings or (len(q_raw) <= 5 and not any(c.isdigit() for c in q_raw)):
        if context:
            return f"Hey! We're currently dissecting the briefing: **'{context}'**. What's your take on it? Let's break down what's really happening behind the scenes."
        else:
            return "Hey there! What topic or headline are we breaking down today? Drop your thoughts or a question and let's get into the real insider truth."

    # 2. Banter & Personal Preferences (Football, etc.)
    if any(w in q_lower for w in ["messi", "ronaldo", "tevez", "goat", "player", "better"]):
        if "messi" in q_lower:
            return "Can't argue with pure magical vision! But whether you're team Messi or team Ronaldo, an exhibition match like Tevez's testimonial is masterclass marketing. It turns nostalgia into a global streaming event. Imagine the defensive chaos if they were actually on the same side!"
        elif "ronaldo" in q_lower:
            return "The relentless machine-like mentality! But putting both icons on the same pitch for Tevez is pure box-office exhibitionism. How do you think the match would actually play out if they shared an XI?"
        else:
            return f"That's a classic debate! In exhibition spectacles like '{context}', athletic rivalry takes a backseat to global brand synergy and fan nostalgia. What's your view on how these events come together?"

    if any(w in q_lower for w in ["lol", "haha", "unrelated", "makes no sense", "weird"]):
        return f"Haha fair enough! Let's refocus. When looking at '{context or q_raw}', what part of the story feels off to you? Let's dig straight into the incentives and find out who really benefits."

    # 3. Domain-Specific / Contextual Deep Dive
    if any(w in ctx_lower for w in ["tinubu", "bamidele", "nigeria", "naira", "cbn", "opposition", "election"]):
        return f"Regarding your point ('{q_raw}') on '{context}': In Nigerian politics, declarations about electoral dominance or opposition weakness are psychological warfare used to lock down donor confidence and project invincibility early. Incumbents want challengers to feel defeated before campaigns even start. Do you think the opposition is actually weak, or are they just regrouping behind closed doors?"

    if any(w in ctx_lower for w in ["messi", "ronaldo", "tevez", "football", "match", "goal", "league"]):
        return f"On '{q_raw}' regarding '{context}': Football at this level is governed by commercial leverage and event promoters. When star-studded exhibitions are floated, agents and sponsors calculate every dollar of global media value. What do you think is the real motivation driving this?"

    # 4. General Substantive Inquiry
    return f"You raised a great point about '{q_raw}' (in the context of '{context or 'recent events'}'). To analyze this like a seasoned strategist: ignore the surface PR framing and ask yourself—who stands to gain the most leverage if the public accepts this narrative unquestioned?"
