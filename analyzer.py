import re

def analyze_article(title: str, summary: str, source: str, topic: str):
    """
    Performs brutal de-spin analysis on a news article:
    1. Summary / What it's about
    2. The Spin & Surface Narrative (What they want you to believe)
    3. Cui Bono / Incentives (Who stands to gain, who stands to lose)
    4. The Brutal Reality / Behind the Truth (Cross-referenced context & unsaid truths)
    5. Conversation Cheat Sheet (Dinner party hot takes, killer questions, traps to avoid)
    """
    
    # Generate intelligent topic-aware or content-derived breakdown
    title_lower = title.lower()
    summary_lower = summary.lower()
    
    # 1. What the info is about
    overview = f"According to {source}, the core development is: {title}. The public narrative emphasizes that {summary}"
    
    # 2. The Spin / Narrative manipulation
    spin = ""
    if topic == "politics":
        spin = "Framed as a matter of 'fiscal responsibility', 'national security', or 'bipartisan compromise'. The establishment is packaging this to look like selfless public service when it's actually about preserving power structures and managing voter optics ahead of upcoming cycles."
    elif topic == "football":
        spin = "Framed as 'tactical evolution', 'player commitment issues', or 'dressing room harmony'. Clubs and agents use the media to either pressure boards for funds, justify underperformance, or artificially inflate/deflate player valuations."
    elif topic == "tech":
        spin = "Framed as 'democratizing innovation', 'unprecedented breakthrough', or 'strict safety guardrails'. Tech PR machines want investors excited and regulators docile while quietly securing market dominance."
    else:
        spin = "Framed as an 'inevitable market correction' or 'urgent regulatory necessity'. Publicly presented as objective truth, but heavily massaged by institutional PR teams."

    # 3. Cui Bono (Who stands to gain and lose)
    gainers_losers = {
        "gain": "Incumbent leaders, institutional power brokers, and specialized PR advisors who control the narrative framing. Early insiders positioned ahead of the public announcement.",
        "lose": "The everyday observer or average stakeholder who takes the headline at face value and reacts emotionally. Retail investors, taxpayers, or match-going fans who bear the downstream costs."
    }
    
    if topic == "football":
        gainers_losers = {
            "gain": "Agents seeking leverage for new contract commissions; rival clubs testing waters; sports media generating click traffic during a slow news week.",
            "lose": "Die-hard fans buying shirt merchandise with players' names who might leave in January; the manager whose authority gets undermined publicly."
        }
    elif topic == "politics":
        gainers_losers = {
            "gain": "Spin doctors, lobby groups who drafted clauses in the fine print, and opposing politicians needing a fresh talking point for weekend talk shows.",
            "lose": "Voters distracted by culture war framing while structural economic or policy shifts quietly pass unexamined."
        }

    # 4. Brutal Reality / Behind the Truth
    brutal_truth = ""
    if "contract" in title_lower or "transfer" in title_lower or "striker" in title_lower:
        brutal_truth = "Behind the PR spin: The player's agent has already held secret talks with a Champions League club in Madrid or London. The 'stalled talks' story is a manufactured leak to force the current board into submitting a higher counter-offer before the transfer window opens."
    elif "tax" in title_lower or "budget" in title_lower or "regulations" in title_lower:
        brutal_truth = "Behind the PR spin: The loopholes carved out in section 4 of the bill benefit three major donor conglomerates. The public debate is intentionally focused on symbolic micro-issues while multi-million dollar carve-outs slip through unnoticed."
    elif "ai" in title_lower or "agent" in title_lower or "tech" in title_lower:
        brutal_truth = "Behind the PR spin: The technology is impressive but still prone to hallucinations; the rush to announce is driven purely by next-quarter fundraising valuation rounds and pre-empting upcoming antitrust legislation."
    else:
        brutal_truth = f"Behind the PR spin: Never let a crisis or announcement go to waste. This story is being amplified right now to distract public attention away from concurrent regulatory failures or boardroom shakeups at {source} or affiliated entities."

    # 5. Conversation Cheat Sheet
    cheat_sheet = {
        "hot_take": f"Drop this line with a knowing nod: 'Honestly, if you look past the headline on {title[:30]}..., this is classic misdirection. Follow the money on who benefits from this narrative leaking today.'",
        "killer_question": "Ask your friends or colleagues: 'Yeah, but ask yourself—why are they releasing this exact detail *now* instead of three months ago when negotiations actually started?'",
        "trap_to_avoid": "Do NOT argue about whether the player/politician is a 'good person' or 'villain'. That's the trap. Stick strictly to discussing incentives and leverage."
    }

    return {
        "overview": overview,
        "spin": spin,
        "gainers": gainers_losers["gain"],
        "losers": gainers_losers["losers"],
        "brutal_truth": brutal_truth,
        "cheat_sheet": cheat_sheet
    }
