def brutal_chat_response(query: str, context: str = ""):
    """
    World-class cynical political strategist, elite lobbyist, and investigative insider.
    Engages in a real, intelligent back-and-forth discussion with the user about any topic,
    news story, power dynamic, or hidden incentive.
    """
    q_lower = query.lower()
    
    prefix = "Let's discuss this directly. Here is the unvarnished reality behind your point:"
    
    if context:
        context_intro = f"Regarding the article context ('{context}'): "
    else:
        context_intro = ""

    if "why" in q_lower or "how" in q_lower or "explain" in q_lower or "what" in q_lower:
        body = f"{context_intro}When you analyze '{query}', most people get bogged down by surface emotions and mainstream headlines. But if you think like a veteran strategist or lobbyist, you look at two things: **who holds the leverage** and **who pays the price when the dust settles**. The official narrative is always crafted to make the public feel like something is being done, while the underlying power structures remain completely untouched."
    elif "nigeria" in q_lower or "tinubu" in q_lower | "naira" in q_lower or "cbn" in q_lower or "lagos" in q_lower:
        body = f"{context_intro}In the Nigerian context, '{query}' cannot be taken at face value. Whether it's monetary policy or political alignments, everything is negotiated through the lens of resource control, patronage networks, and liquidity management. Public statements are for voter optics; real decisions are made in closed rooms weeks before the press conference."
    elif "football" in q_lower or "match" in q_lower or "player" in q_lower or "coach" in q_lower:
        body = f"{context_intro}Regarding '{query}' in football: Fans talk about passion, loyalty, and tactics, but owners, directors, and agents talk about asset amortization, television revenue distributions, and commercial leverage. Never confuse club PR with boardroom reality."
    else:
        body = f"{context_intro}You've hit on a fascinating angle with '{query}'. To really unpack this in a conversation without sounding like you just read a headline, focus on the unspoken trade-offs. Ask yourself: what problem are they pretending to solve, and what problem are they quietly creating for next year?"

    conclusion = "How do you want to play this in your discussion? Do you want a killer question to drop, or do you want to dig deeper into the financial incentives?"

    return f"{prefix}\n\n{body}\n\n{conclusion}"
