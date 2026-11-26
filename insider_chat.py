def brutal_chat_response(query: str, context: str = ""):
    """
    World-class cynical political strategist, elite lobbyist, and investigative insider persona.
    Answers any user question with zero fluff, cutting through mainstream PR spin to reveal
    the raw power dynamics, hidden incentives, and behind-the-scenes truth.
    """
    q_lower = query.lower()
    
    prefix = "Let's strip away the sanitised press releases and official talking points. Here is the unvarnished reality:"
    
    if "nigeria" in q_lower or "tinubu" in q_lower or "naira" in q_lower or "cbn" in q_lower or "lagos" in q_lower:
        body = f"Regarding your question about '{query}': In Nigerian politics and economic circles, public policy announcements are almost always layered with dual agendas. When the government rolls out a new directive, follow the forex allocation and who controls the import licenses. The elite operate on long-term positioning, while public outrage is managed through temporary palliative optics. The actual power move happens in closed-door meetings among party powerbrokers and regulatory chiefs."
    elif "football" in q_lower or "super eagles" in q_lower or "npfl" in q_lower or "match" in q_lower or "player" in q_lower:
        body = f"In African and international football, {query} looks like a sporting decision on the surface, but behind closed doors it's about board politics, agent commissions, and federation funding disbursement. When administrators make statements about 'rebuilding', it usually means they are buying time after financial or tactical mismanagement."
    elif "why" in q_lower or "how" in q_lower or "truth" in q_lower or "explain" in q_lower:
        body = f"To understand why '{query}' is happening right now, stop looking at what they said and look at who benefits financially and politically this quarter. Every high-profile narrative is timed to either distract from a concurrent policy failure or manufacture consent ahead of budgetary approvals."
    else:
        body = f"On '{query}': The mainstream narrative is designed to trigger emotional agreement or outrage. If you want to sound like an absolute insider in any conversation, point out the underlying structural incentives and ask who profits when the public focuses on the surface theater."

    conclusion = "Drop this line in your next conversation and watch everyone else realize you see right through the theater."
    
    return f"{prefix}\n\n{body}\n\n{conclusion}"
