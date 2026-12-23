#!/usr/bin/env python3
"""Feeds -> top N updates -> data/items.json (history) + docs/index.html (dashboard)."""
import hashlib, json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import alert

ROOT = Path(__file__).resolve().parent
IST = timezone(timedelta(hours=5, minutes=30))
CATS = [
    ("Security", r"security|vulnerab|breach|attack|malware|exploit|ransom|prompt injection|cve"),
    ("AI Automation", r"automation|n8n|zapier|workflow|no-code|low-code|rpa"),
    ("AI Agents", r"agent|mcp|model context protocol|a2ui"),
    ("AI Coding Tools", r"copilot|codex|claude code|cursor|vibe coding|coding|code review|windsurf|devin|ide\b"),
    ("Gen AI (Image/Video/Voice)", r"image generation|video generation|text-to-|diffusion|midjourney|sora|veo|voice|tts|generative"),
    ("AI Research", r"paper|arxiv|study|benchmark|research|mathematic"),
    ("AI Models & LLMs", r"llm|gpt|gemini|claude|llama|mistral|deepseek|openai|anthropic|model|chatbot|chatgpt|ai\b"),
    ("App Dev", r"android|ios|flutter|swift|kotlin|mobile|app store|react native"),
    ("Web Dev", r"react|next\.?js|javascript|typescript|css|html|frontend|web|vercel|node|browser|api"),
    ("Cloud & DevOps", r"cloud|aws|azure|kubernetes|docker|devops|cloudflare|serverless|database|postgres|supabase|firebase"),
    ("Commerce & Fintech", r"checkout|payment|shopping|commerce|wallet|retail|fintech|bank"),
]


def classify(text):
    t = text.lower()
    for name, pat in CATS:
        if re.search(r"\b(?:" + pat + r")", t):
            return name
    return "Tech News"


def main():
    top = int(os.getenv("TOP_N", "30"))
    hours = int(os.getenv("LOOKBACK_HOURS", "36"))
    keep = int(os.getenv("KEEP_DAYS", "14"))
    min_score = int(os.getenv("MIN_SCORE", "1"))
    feeds = alert.load_feeds(os.getenv("FEEDS_FILE", str(ROOT / "feeds.txt")))
    items, failed = alert.collect(feeds, hours, min_score)
    if len(failed) == len(feeds):
        sys.exit("Saare feeds fail hue; purana dashboard waisa hi rakha.")
    items = items[:top]

    notes = {}
    key = os.getenv("ANTHROPIC_API_KEY")
    if items and key:
        notes = alert.hinglish_notes(items, key, os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"))

    path = ROOT / "data" / "items.json"
    store = {}
    if path.exists():
        store = {x["id"]: x for x in json.loads(path.read_text(encoding="utf-8"))}
    for x in store.values():  # purane items ko naye categories mein dalo
        x["cat"] = classify(x["t"] + " " + x["sum"])
        x.setdefault("sc", 1)
    for i, it in enumerate(items):
        pub = it["published"]
        rec = {
            "id": hashlib.sha1(it["link"].encode()).hexdigest()[:12],
            "cat": classify(it["title"] + " " + it["summary"]),
            "t": it["title"], "d": pub.isoformat(timespec="minutes"),
            "dl": f"{pub.astimezone(IST).day} {pub.astimezone(IST):%b %Y}",
            "s": "auto", "sl": it["source"], "sc": it["score"],
            "sum": (it["summary"][:280].rsplit(" ", 1)[0] + "…") if len(it["summary"]) > 280 else it["summary"],
            "src": [[it["source"], it["link"]]],
        }
        n = notes.get(i, {})
        if n.get("why"): rec["why"] = str(n["why"])
        if n.get("angle"): rec["angle"] = str(n["angle"])
        old = store.get(rec["id"], {})
        store[rec["id"]] = {**rec, **{k: old[k] for k in ("why", "angle") if k in old and k not in rec}}

    cutoff = (datetime.now(timezone.utc) - timedelta(days=keep)).isoformat(timespec="minutes")
    data = sorted((x for x in store.values() if x["d"] >= cutoff), key=lambda x: x["d"], reverse=True)[:600]
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    html = (ROOT / "template.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("\u2028", "\\u2028")
    html = html.replace("/*DATA*/[]", blob).replace(
        "__UPDATED__", datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"))
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[ok] {len(items)} naye, {len(data)} total, {len(failed)}/{len(feeds)} feeds fail", file=sys.stderr)
    if failed:
        print("[warn] fail: " + ", ".join(failed), file=sys.stderr)


if __name__ == "__main__":
    main()
