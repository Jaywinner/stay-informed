import os
import openai

def brutal_chat_response(query: str, context: str = ""):
    """
    Connects to OpenAI GPT model if OPENAI_API_KEY is configured,
    otherwise uses our high-end insider strategist intelligence engine.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    
    if api_key:
        try:
            openai.api_key = api_key
            prompt = f"""You are a cynical, ruthless, brilliant political strategist, elite lobbyist, and investigative insider.
You cut through all mainstream PR spin, corporate messaging, and public relations theater.
You focus entirely on leverage, power dynamics, financial incentives, and behind-the-scenes truth.
The user is discussing this context: "{context}"
User question/statement: "{query}"

Give a sharp, uncompromising, insightful insider response (2-3 paragraphs) that explains the raw truth and gives a killer talking point. Zero fluff."""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a cynical political strategist and investigative insider who gives brutal truth answers with zero PR filter."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=400
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}, falling back to local insider engine.")

    # Robust local intelligent insider engine fallback
    q_lower = query.lower()
    prefix = "Let's discuss this directly. Here is the unvarnished reality behind your point:"
    
    context_intro = f"Regarding the article ('{context}'): " if context else ""

    if "why" in q_lower or "how" in q_lower or "explain" in q_lower or "what" in q_lower:
        body = f"{context_intro}When analyzing '{query}', most people get bogged down by surface emotions and mainstream headlines. But a veteran strategist looks at who holds the leverage and who pays the price when the dust settles. The official narrative is crafted to make the public feel like something is being done while power structures remain untouched."
    elif "nigeria" in q_lower or "tinubu" in q_lower or "naira" in q_lower or "cbn" in q_lower or "lagos" in q_lower:
        body = f"{context_intro}In the Nigerian context, '{query}' cannot be taken at face value. Whether monetary policy or political alignments, everything is negotiated through resource control, patronage networks, and liquidity management. Public statements are for voter optics; real decisions are made in closed rooms weeks before the press conference."
    else:
        body = f"{context_intro}You've hit on a fascinating angle with '{query}'. To really unpack this, focus on the unspoken trade-offs: what problem are they pretending to solve, and what problem are they quietly creating for next year?"

    conclusion = "How do you want to play this in your discussion? Do you want a killer question to drop, or do you want to dig deeper into the financial incentives?"

    return f"{prefix}\n\n{body}\n\n{conclusion}"
