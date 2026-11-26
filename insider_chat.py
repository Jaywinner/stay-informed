def brutal_chat_response(query: str, context: str = ""):
    """
    Acts as a ruthless, cynical political strategist, elite sports agent, and investigative insider.
    Never gives generic PR answers. Cuts straight to power dynamics, hidden incentives, and raw reality.
    """
    q_lower = query.lower()
    
    # Analyze query context and generate ruthless insider truth
    response_prefix = "Listen, let's cut through the sanitized corporate PR and mainstream talking points. Here is the brutal, unfiltered reality:"
    
    if "why" in q_lower or "truth" in q_lower or "really" in q_lower:
        body = f"When everyone on TV is screaming about {query[:40]}..., they are looking at the smoke while the fire is somewhere else entirely. In politics and elite circles, nobody does anything out of 'moral obligation' or 'pure passion'. Follow the leverage: someone's campaign donor list, a upcoming regulatory vote, or a secret transfer clause is driving this 100%. Public statements are written by comms directors to manage optics; the backroom deal is where the actual decision was made three weeks ago."
    elif "football" in q_lower or "player" in q_lower or "manager" in q_lower or "transfer" in q_lower or "club" in q_lower:
        body = f"In football, fans argue about tactics and loyalty while owners and agents treat clubs like hedge funds and talent portfolios. When a manager says 'we fully support X', that is Latin for 'he has two games left before the sack'. When a star player hints at leaving, his agent is already quietly negotiating signing bonuses with a sporting director across Europe. Never buy the loyalty shirt."
    elif "politician" in q_lower or "election" in q_lower or "government" in q_lower or "party" in q_lower or "vote" in q_lower:
        body = f"Politicians don't care about the outrage cycle—they weaponize it. Every scandal or dramatic debate is a smoke screen designed to either rally the base or bury an unfavorable economic report released on a Friday afternoon. If you want to know what a politician actually wants, look at who funds their super PAC or which industry lobbyist drafted the footnotes of the bill."
    else:
        body = f"Regarding '{query}': The mainstream narrative is designed to make you feel outraged or hopeful just enough to keep clicking and voting. Strip away the emotional framing. Ask yourself two questions: Who stands to lose millions if this fails? And who already bought shares or positions before this announcement dropped? There is your answer."

    conclusion = "Don't fall for the theater. In conversations, simply drop this perspective and watch everyone else struggle to catch up."
    
    return f"{response_prefix}\n\n{body}\n\n{conclusion}"
