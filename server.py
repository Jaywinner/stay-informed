import os
import json
import time
import re
import logging
import threading
import concurrent.futures
import feedparser
import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("stay-informed")

ENV_FILE = os.environ.get("ENV_FILE", ".env")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
CHAT_MODEL = os.environ.get("GEMINI_CHAT_MODEL", "gemini-3.1-flash-lite")
RADAR_MODEL = os.environ.get("GEMINI_RADAR_MODEL", GEMINI_MODEL)
GEMINI_API_BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
CHAT_TIMEOUT = int(os.environ.get("CHAT_TIMEOUT", "120"))
RADAR_CACHE_TTL = int(os.environ.get("RADAR_CACHE_TTL", "300"))
FEED_TIMEOUT = int(os.environ.get("FEED_TIMEOUT", "8"))


def load_env_file(path: str = ENV_FILE) -> None:
    """Loads KEY=VALUE pairs from a .env file without overriding real env vars."""
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip('"').strip("'")
                if k and v and k not in os.environ:
                    os.environ[k] = v
    except Exception as e:
        logger.error(f"Could not load {path}: {e}")


load_env_file()

app = FastAPI(
    title="Stay Informed - Live AI Intelligence Center",
    description="Multi-field global news intelligence powered by Google Gemini AI."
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

# --- EXPANDED PUBLIC SOURCES ACROSS DIVERSE FIELDS ---
DOMAINS = {
    "politics": [
        {"name": "BBC Politics", "url": "http://feeds.bbci.co.uk/news/politics/rss.xml"},
        {"name": "Politico", "url": "https://www.politico.com/rss/politicopulls.xml"},
        {"name": "Al Jazeera", "url": "https://www.aljazeera.com/xml/rss/all.xml"}
    ],
    "football": [
        {"name": "Sky Sports Football", "url": "https://skysports.com/rss/12040"},
        {"name": "ESPN FC", "url": "https://www.espn.com/espn/rss/soccer/news"},
        {"name": "BBC Football", "url": "http://feeds.bbci.co.uk/sport/football/rss.xml"}
    ],
    "tech": [
        {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
        {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"},
        {"name": "Wired", "url": "https://www.wired.com/feed/rss"}
    ],
    "finance": [
        {"name": "Yahoo Finance", "url": "https://finance.yahoo.com/news/rssindex"},
        {"name": "Nairametrics", "url": "https://nairametrics.com/feed/"},
        {"name": "CNBC Finance", "url": "https://www.cnbc.com/id/10000664/device/rss/rss.html"}
    ],
    "culture": [
        {"name": "Variety", "url": "https://variety.com/feed/"},
        {"name": "Hollywood Reporter", "url": "https://www.hollywoodreporter.com/feed/"},
        {"name": "Rolling Stone", "url": "https://www.rollingstone.com/feed"}
    ],
    "science": [
        {"name": "Nature News", "url": "https://www.nature.com/nature.rss"},
        {"name": "Phys.org", "url": "https://phys.org/rss-feed/"},
        {"name": "SciTechDaily", "url": "https://scitechdaily.com/feed/"}
    ],
    "crypto": [
        {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/"},
        {"name": "CoinTelegraph", "url": "https://cointelegraph.com/rss"}
    ]
}


# --- KEY HANDLING ---
def resolve_api_key(client_key: Optional[str] = None) -> Optional[str]:
    """Resolves API key from client header first, then environment / .env file."""
    if client_key and client_key.strip():
        return client_key.strip()
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    return env_key.strip() if env_key else None


def persist_api_key(key: str) -> None:
    """Stores the key in the process env and in .env so the dashboard stops prompting."""
    os.environ["GEMINI_API_KEY"] = key
    lines: List[str] = []
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()

    out, replaced = [], False
    for line in lines:
        if re.match(r'^\s*(GEMINI_API_KEY|GOOGLE_API_KEY)\s*=', line):
            if not replaced:
                out.append(f"GEMINI_API_KEY={key}")
                replaced = True
            continue
        out.append(line)
    if not replaced:
        out.append(f"GEMINI_API_KEY={key}")

    fd = os.open(ENV_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join(out).strip() + "\n")


def forget_api_key() -> None:
    """Removes the persisted key from the process env and from .env."""
    for var in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        os.environ.pop(var, None)
    if not os.path.exists(ENV_FILE):
        return
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    kept = [l for l in lines if not re.match(r'^\s*(GEMINI_API_KEY|GOOGLE_API_KEY)\s*=', l)]
    fd = os.open(ENV_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        body = "\n".join(kept).strip()
        f.write(body + "\n" if body else "")


# --- GEMINI ---
def get_genai_model(api_key: str, name: str = GEMINI_MODEL):
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(name)


def call_gemini_with_retry(model, prompt: str, max_retries: int = 3):
    """Executes generate_content with backoff and retry handling for 429 rate limit."""
    for attempt in range(max_retries):
        try:
            return model.generate_content(prompt)
        except Exception as e:
            err_msg = str(e)
            if "429" in err_msg or "ResourceExhausted" in err_msg or "Quota exceeded" in err_msg:
                match = re.search(r'retry in (\d+(?:\.\d+)?)s', err_msg, re.IGNORECASE)
                if not match:
                    match = re.search(r'seconds:\s*(\d+)', err_msg)
                wait_time = float(match.group(1)) if match else (10 * (attempt + 1))
                wait_time = min(wait_time + 2, 45)
                logger.warning(f"Rate limit 429 hit. Waiting {wait_time}s before retry...")
                time.sleep(wait_time)
            else:
                raise e
    return model.generate_content(prompt)


def strip_code_fences(txt: str) -> str:
    txt = txt.strip()
    if "```json" in txt:
        return txt.split("```json")[1].split("```")[0].strip()
    if "```" in txt:
        return txt.split("```")[1].split("```")[0].strip()
    return txt


class KeyVerifyRequest(BaseModel):
    api_key: str


@app.post("/api/verify-key")
def verify_key(req: KeyVerifyRequest):
    if not req.api_key or not req.api_key.strip():
        raise HTTPException(status_code=400, detail="API key is required.")

    clean_key = req.api_key.strip()
    try:
        genai.configure(api_key=clean_key)
        models_gen = genai.list_models()
        first_model = next(iter(models_gen), None)
        if first_model:
            persist_api_key(clean_key)
            clear_radar_cache()
            return {"status": "valid", "message": "Gemini API key verified and saved on the server."}
        raise HTTPException(status_code=400, detail="Unable to retrieve Gemini models with this key.")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API key verification failed: {e}")
        err_msg = str(e)
        if "API_KEY_INVALID" in err_msg or "400" in err_msg or "invalid" in err_msg.lower():
            raise HTTPException(status_code=400, detail="Invalid API key. Please check your Google AI Studio key.")
        raise HTTPException(status_code=400, detail=f"Gemini verification error: {err_msg}")


@app.delete("/api/key")
def delete_key():
    forget_api_key()
    clear_radar_cache()
    return {"status": "cleared"}


# --- PURE AI ENGINES (NO HARDCODED MOCKS) ---
def analyze_radar_item_with_ai(title: str, summary: str, source: str, domain: str, api_key: str):
    model = get_genai_model(api_key, RADAR_MODEL)
    prompt = f"""You are Lead Intelligence Analyst at a high-stakes strategy firm.
Analyze this news item with zero filter:
Domain: {domain} | Source: {source}
Title: {title}
Summary: {summary}

Respond ONLY with a valid raw JSON object (no markdown, no backticks) containing strictly these keys:
{{
  "headline_verdict": "5-word punchy takeaway",
  "mainstream_spin": "What the public is conditioned to believe about this",
  "underground_reality": "The unsaid power dynamic, financial incentive, or structural truth",
  "gainers": "Who actually profits from this narrative",
  "losers": "Who absorbs the friction, tax, or cost",
  "tactical_angle": "A sharp provocative question or non-obvious observation"
}}"""

    res = call_gemini_with_retry(model, prompt)
    data = json.loads(strip_code_fences(res.text))
    for k in ["headline_verdict", "mainstream_spin", "underground_reality", "gainers", "losers", "tactical_angle"]:
        if k not in data:
            raise ValueError(f"AI response missing key {k}")
    return data


def simulate_debate_with_ai(topic: str, api_key: str):
    model = get_genai_model(api_key)
    prompt = f"""Simulate a fierce, high-level debate between two brilliant strategists regarding: "{topic}"
Persona 1: The Cynical Lobbyist (focuses entirely on capital, leverage, political corruption, and hidden incentives).
Persona 2: The Pragmatic Technocrat (focuses on systems engineering, macroeconomic reality, and structural constraints).

Provide a 4-turn clash formatted strictly as a raw JSON array of objects (no markdown, no backticks):
[
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}},
  {{"speaker": "Cynical Lobbyist", "statement": "..."}},
  {{"speaker": "Pragmatic Technocrat", "statement": "..."}}
]"""

    res = call_gemini_with_retry(model, prompt)
    return json.loads(strip_code_fences(res.text))


def build_chat_prompt(query: str, persona: str, context: str) -> str:
    persona_prompts = {
        "strategist": "You are a cynical, brilliant political strategist and elite lobbyist. Focus on leverage, power, and capital.",
        "contrarian": "You are an aggressive intellectual contrarian. Challenge every consensus view immediately with brutal logic.",
        "futurist": "You are a high-speed technological and financial futurist. Focus on second-order effects and structural disruption."
    }
    system_prompt = persona_prompts.get(persona, persona_prompts["strategist"])
    return f"""{system_prompt}
Context: "{context}"
User Query: "{query}"

Respond concisely and sharply (2 paragraphs max). Zero fluff."""


def agent_chat_with_ai(query: str, persona: str, context: str, api_key: str):
    model = get_genai_model(api_key)
    res = call_gemini_with_retry(model, build_chat_prompt(query, persona, context))
    return res.text.strip()


# The legacy google-generativeai SDK cannot send thinkingConfig, and on Gemini 3.x
# the default reasoning pass can stall the first token for a minute. These are tried
# in order until the API accepts one; the winner is remembered per model.
THINKING_CANDIDATES: List[Optional[Dict]] = [
    {"thinkingBudget": 0},
    {"thinkingLevel": "low"},
    {"thinkingLevel": "minimal"},
    None,
]
_thinking_config: Dict[str, Optional[Dict]] = {}
_thinking_probe: Dict[str, List[str]] = {}


def stream_gemini_rest(prompt: str, api_key: str, model: str = GEMINI_MODEL):
    """Yields text deltas straight from the REST streamGenerateContent endpoint."""
    url = f"{GEMINI_API_BASE}/models/{model}:streamGenerateContent?alt=sse"
    if model in _thinking_config:
        candidates = [_thinking_config[model]]
    else:
        candidates = THINKING_CANDIDATES

    last_err = ""
    for cfg in candidates:
        body: Dict = {"contents": [{"parts": [{"text": prompt}]}]}
        if cfg:
            body["generationConfig"] = {"thinkingConfig": cfg}

        with requests.post(
            url,
            json=body,
            headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
            stream=True,
            timeout=CHAT_TIMEOUT,
        ) as resp:
            if resp.status_code == 400:
                last_err = resp.text[:400]
                # Only a rejected thinkingConfig is worth retrying; a bad key is not.
                if "api key" in last_err.lower() or "API_KEY_INVALID" in last_err:
                    raise RuntimeError(f"400 {last_err}")
                _thinking_probe.setdefault(model, []).append(f"{cfg} -> 400: {last_err[:120]}")
                logger.warning(f"thinkingConfig {cfg} rejected, trying next: {last_err}")
                _thinking_config.pop(model, None)
                continue
            if resp.status_code != 200:
                raise RuntimeError(f"{resp.status_code} {resp.text[:400]}")

            _thinking_config[model] = cfg
            logger.info(f"Chat using thinkingConfig={cfg}")

            # Gemini's SSE content-type carries no charset, so requests would fall
            # back to latin-1 and mangle every curly quote and dash.
            for raw in resp.iter_lines(decode_unicode=False):
                if not raw:
                    continue
                line = raw.decode("utf-8", "replace")
                if not line.startswith("data: "):
                    continue
                payload = line[6:].strip()
                if payload in ("[DONE]", ""):
                    return
                try:
                    evt = json.loads(payload)
                except Exception:
                    continue

                blocked = evt.get("promptFeedback", {}).get("blockReason")
                if blocked:
                    raise RuntimeError(f"Prompt blocked: {blocked}")

                for cand in evt.get("candidates", []):
                    for part in cand.get("content", {}).get("parts", []):
                        text = part.get("text")
                        if text:
                            yield text
            return

    raise RuntimeError(last_err or "Gemini request failed")


# --- DATA FETCHING ---
def download_feed(url: str) -> bytes:
    resp = requests.get(
        url,
        timeout=FEED_TIMEOUT,
        headers={"User-Agent": "Mozilla/5.0 (compatible; StayInformed/1.0; +rss)"}
    )
    resp.raise_for_status()
    return resp.content


def fetch_single_feed(source_info: Dict[str, str], domain: str, max_entries: int = 1) -> List[Dict]:
    items = []
    try:
        parsed = feedparser.parse(download_feed(source_info["url"]))
        for entry in parsed.entries[:max_entries]:
            title = entry.get("title", "Untitled")
            link = entry.get("link", "#")
            summary = entry.get("summary", entry.get("description", ""))
            if summary:
                summary = BeautifulSoup(summary, "html.parser").get_text()
            items.append({
                "title": title,
                "link": link,
                "source": source_info["name"],
                "summary": summary[:240] + "..." if len(summary) > 240 else summary,
                "domain": domain
            })
    except Exception as e:
        logger.error(f"Feed error {source_info['name']}: {e}")
    return items


def fetch_feed(domain: str) -> List[Dict]:
    """Pulls news items across a domain, or one headline per field when domain is 'all'."""
    if domain == "all":
        targets = [(sources[0], name) for name, sources in DOMAINS.items()]
    else:
        targets = [(s, domain) for s in DOMAINS.get(domain, DOMAINS["politics"])]

    items: List[Dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(targets))) as executor:
        futures = [executor.submit(fetch_single_feed, src, dom, 1) for src, dom in targets]
        for future in futures:
            items.extend(future.result())
    return items


# --- RADAR CACHE ---
_radar_cache: Dict[str, tuple] = {}
_cache_lock = threading.Lock()


def cache_get(domain: str):
    with _cache_lock:
        hit = _radar_cache.get(domain)
        if hit and hit[0] > time.time():
            return hit[1]
        _radar_cache.pop(domain, None)
        return None


def cache_set(domain: str, payload: dict) -> None:
    with _cache_lock:
        _radar_cache[domain] = (time.time() + RADAR_CACHE_TTL, payload)


def clear_radar_cache() -> None:
    with _cache_lock:
        _radar_cache.clear()


def analyze_items_parallel(items: List[Dict], domain: str, key: str) -> List[Dict]:
    """Runs the Gemini calls concurrently while preserving the feed order."""
    enriched: List[Dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(items))) as executor:
        futures = [
            executor.submit(
                analyze_radar_item_with_ai,
                item["title"], item["summary"], item["source"], item.get("domain", domain), key
            )
            for item in items
        ]
        for item, future in zip(items, futures):
            try:
                enriched.append({**item, "intel": future.result()})
            except Exception as e:
                logger.error(f"Live AI analysis failed on item '{item['title']}': {e}")
                err_msg = str(e)
                if "429" in err_msg:
                    raise HTTPException(status_code=429, detail="Free Tier rate limit hit. Waiting a moment before retrying.")
                raise HTTPException(status_code=502, detail=f"AI Analysis Failed: {err_msg}")
    return enriched


# --- MODELS ---
class IntelRequest(BaseModel):
    title: str
    summary: str
    source: str = ""
    domain: str = ""


class DebateRequest(BaseModel):
    topic: str


class ChatRequest(BaseModel):
    query: str
    persona: str = "strategist"
    context: str = ""
    model: Optional[str] = None


# --- ROUTES ---
@app.get("/", response_class=HTMLResponse)
def dashboard():
    path = os.path.join("templates", "index.html")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Stay Informed Intelligence Center Active</h1>"


@app.get("/api/key-status")
def check_key_status(x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    return {
        "configured": bool(key),
        "model": GEMINI_MODEL,
        "chat_model": CHAT_MODEL,
        "radar_model": RADAR_MODEL,
        "thinking": _thinking_config,
        "thinking_probe": _thinking_probe,
    }


@app.get("/api/models")
def list_models(x_gemini_key: Optional[str] = Header(None)):
    """Lists the models this key can call, so a faster one can be picked."""
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")
    try:
        genai.configure(api_key=key)
        names = [
            m.name.replace("models/", "")
            for m in genai.list_models()
            if "generateContent" in getattr(m, "supported_generation_methods", [])
        ]
        return {"models": sorted(names)}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Model listing failed: {e}")


@app.get("/api/domains")
def get_domains():
    """Returns the list of supported news domains."""
    return {"domains": list(DOMAINS.keys())}


@app.get("/api/radar/{domain}")
def get_radar(domain: str, refresh: bool = False, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard to run AI analysis.")

    if not refresh:
        cached = cache_get(domain)
        if cached:
            return cached

    items = fetch_feed(domain)
    if not items:
        return {"domain": domain, "items": []}

    # Cap total analysis items per batch to stay within Free Tier limits
    max_items = 4 if domain == "all" else 3
    enriched = analyze_items_parallel(items[:max_items], domain, key)

    payload = {"domain": domain, "items": enriched}
    cache_set(domain, payload)
    return payload


@app.post("/api/analyze-custom")
def analyze_custom(req: IntelRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")

    try:
        intel = analyze_radar_item_with_ai(req.title, req.summary, req.source, req.domain, key)
        return {"title": req.title, "summary": req.summary, "source": req.source, "domain": req.domain, "link": "#", "intel": intel}
    except Exception as e:
        logger.error(f"Custom AI analysis failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Analysis Failed: {err_msg}")


@app.post("/api/debate")
def run_debate(req: DebateRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")

    try:
        turns = simulate_debate_with_ai(req.topic, key)
        return {"topic": req.topic, "turns": turns}
    except Exception as e:
        logger.error(f"AI Debate generation failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Debate Failed: {err_msg}")


@app.post("/api/chat")
def chat_endpoint(req: ChatRequest, x_gemini_key: Optional[str] = Header(None)):
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")

    try:
        reply = agent_chat_with_ai(req.query, req.persona, req.context, key)
        return {"reply": reply}
    except Exception as e:
        logger.error(f"AI Chat failed: {e}")
        err_msg = str(e)
        if "429" in err_msg:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait a few seconds and try again.")
        raise HTTPException(status_code=502, detail=f"Gemini AI Chat Failed: {err_msg}")


@app.post("/api/chat/stream")
def chat_stream(req: ChatRequest, x_gemini_key: Optional[str] = Header(None)):
    """Same reply as /api/chat, but emitted token-by-token so the UI fills in live."""
    key = resolve_api_key(x_gemini_key)
    if not key:
        raise HTTPException(status_code=401, detail="NO_API_KEY: Please enter and verify your Gemini API key on the dashboard.")

    prompt = build_chat_prompt(req.query, req.persona, req.context)
    model = (req.model or CHAT_MODEL).strip()

    def sse(payload: dict) -> str:
        return f"data: {json.dumps(payload)}\n\n"

    def event_stream():
        yield sse({"status": "Contacting Gemini..."})
        for attempt in range(3):
            emitted = False
            try:
                for text in stream_gemini_rest(prompt, key, model):
                    emitted = True
                    yield sse({"delta": text})
                yield sse({"done": True})
                return
            except Exception as e:
                err_msg = str(e)
                rate_limited = "429" in err_msg or "ResourceExhausted" in err_msg or "Quota exceeded" in err_msg
                if rate_limited and not emitted and attempt < 2:
                    wait_time = min(10 * (attempt + 1), 20)
                    logger.warning(f"Chat stream rate limited. Retrying in {wait_time}s...")
                    yield sse({"status": f"Rate limited, retrying in {wait_time}s..."})
                    time.sleep(wait_time)
                    continue
                logger.error(f"AI Chat stream failed: {err_msg}")
                yield sse({"error": err_msg})
                return

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"}
    )


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=True)
