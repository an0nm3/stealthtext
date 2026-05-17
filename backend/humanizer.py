import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import httpx
import re
import random
from config import HF_API_TOKEN, HUMANIZER_MODEL

HF_BASE = "https://router.huggingface.co/v1"

SYSTEM_PROMPT = """You are a text rewriting assistant. Rewrite AI-generated text to sound completely human and natural.

Rules:
1. Vary sentence structure and length
2. Use contractions (don't, can't, won't, it's, etc.)
3. Add occasional informal transitions (honestly, basically, actually, the thing is)
4. Include natural imperfections - sentence fragments, varied punctuation
5. Keep all facts and key information intact
6. Maintain the same meaning and tone
7. Avoid overly perfect structure
8. Output ONLY the rewritten text, nothing else"""

FILLER_WORDS = [
    "honestly", "basically", "actually", "to be honest",
    "the thing is", "here's the deal", "look",
    "frankly", "at the end of the day", "in my experience",
    "you know", "i mean", "well",
]

CONTRACTIONS = {
    "do not": "don't", "cannot": "can't", "will not": "won't",
    "is not": "isn't", "are not": "aren't", "was not": "wasn't",
    "were not": "weren't", "have not": "haven't", "has not": "hasn't",
    "had not": "hadn't", "would not": "wouldn't", "could not": "couldn't",
    "should not": "shouldn't", "it is": "it's", "that is": "that's",
    "there is": "there's", "what is": "what's", "i am": "I'm",
    "you are": "you're", "they are": "they're", "we are": "we're",
    "i have": "I've", "you have": "you've", "we have": "we've",
    "they have": "they've", "i will": "I'll", "you will": "you'll",
    "we will": "we'll", "they will": "they'll",
}

async def query_llm(text: str) -> str:
    if not HF_API_TOKEN:
        return ""
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{HF_BASE}/chat/completions",
                json={
                    "model": HUMANIZER_MODEL,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": f"Rewrite this to sound human:\n\n{text}"},
                    ],
                    "max_tokens": 2048,
                    "temperature": 0.85,
                    "top_p": 0.92,
                },
                headers={"Authorization": f"Bearer {HF_API_TOKEN}"},
            )
            if resp.status_code == 200:
                data = resp.json()
                choice = data.get("choices", [{}])[0]
                content = choice.get("message", {}).get("content", "")
                return content.strip()
            return ""
    except Exception as e:
        print(f"LLM error: {e}")
        return ""

def fallback_humanize(text: str) -> str:
    lines = text.strip().split("\n")
    processed = []
    for line in lines:
        line = line.strip()
        if not line:
            processed.append("")
            continue
        for long_f, short_f in CONTRACTIONS.items():
            line = re.sub(rf'\b{long_f}\b', short_f, line, flags=re.IGNORECASE)
        sentences = re.split(r'(?<=[.!?])\s+', line)
        varied = []
        for i, sent in enumerate(sentences):
            sent = sent.strip()
            if sent and i > 0 and random.random() < 0.2:
                filler = random.choice(FILLER_WORDS)
                sent = f"{filler.capitalize()}, {sent[0].lower()}{sent[1:]}"
            varied.append(sent)
        line = " ".join(varied)
        if random.random() < 0.15:
            line = line.rstrip(".") + "..."
        elif random.random() < 0.1:
            line = line.rstrip(".") + "!"
        processed.append(line)
    result = "\n".join(processed)
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result.strip()

async def humanize_text(text: str) -> dict:
    llm_result = await query_llm(text)
    final = llm_result if llm_result else fallback_humanize(text)

    return {
        "success": True,
        "original": text,
        "humanized": final,
        "stats": {
            "original_words": len(text.split()),
            "humanized_words": len(final.split()),
            "used_ai": bool(llm_result),
            "used_fallback": not bool(llm_result),
        },
    }
