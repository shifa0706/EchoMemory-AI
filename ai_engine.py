import re
from datetime import date, timedelta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

STOP_WORDS = {
    "the", "a", "an", "is", "was", "were", "am", "are", "i", "me", "my",
    "we", "our", "to", "at", "in", "on", "of", "and", "or", "for", "with",
    "did", "do", "does", "when", "where", "what", "which", "show", "tell",
    "find", "last", "remember", "please", "about", "this", "that", "it",
    "have", "had", "from", "yesterday", "today", "week"
}

def clean_words(text):
    words = re.findall(r"[a-zA-Z0-9']+", text.lower())
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]

def detect_date_filter(query, memories):
    """Return a date range for common time phrases, otherwise None."""
    q = query.lower()
    today = date.today()
    if "yesterday" in q:
        d = today - timedelta(days=1)
        return d.isoformat(), d.isoformat()
    if "today" in q:
        return today.isoformat(), today.isoformat()
    if "this week" in q or "this week's" in q:
        start = today - timedelta(days=6)
        return start.isoformat(), today.isoformat()
    if "last week" in q:
        start = today - timedelta(days=13)
        end = today - timedelta(days=7)
        return start.isoformat(), end.isoformat()
    return None

def search_memories(query, limit=8):
    from database import get_all_memories
    memories = get_all_memories()
    if not memories:
        return []
    date_range = detect_date_filter(query, memories)
    candidates = memories
    if date_range:
        candidates = [m for m in memories if date_range[0] <= m["memory_date"] <= date_range[1]]
    if not candidates:
        return []

    query_words = clean_words(query)
    if not query_words and not date_range:
        return []

    documents = [m["title"] + " " + m["content"] for m in candidates]
    # TF-IDF compares the query with each saved memory. Keyword overlap is
    # added to make short personal searches more forgiving.
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
    try:
        matrix = vectorizer.fit_transform(documents + [query])
        similarities = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
    except ValueError:
        similarities = [0.0] * len(candidates)

    scored = []
    query_set = set(query_words)
    for memory, similarity in zip(candidates, similarities):
        memory_words = set(clean_words(memory["title"] + " " + memory["content"]))
        overlap = len(query_set & memory_words) / max(len(query_set), 1)
        score = (0.75 * float(similarity)) + (0.25 * overlap)
        if date_range:
            score += 0.10
        if score > 0.015 or date_range:
            item = dict(memory)
            item["score"] = round(min(score, 1.0) * 100)
            scored.append(item)
    scored.sort(key=lambda x: (x["score"], x["memory_date"]), reverse=True)
    return scored[:limit]

def make_weekly_summary(memories):
    if not memories:
        return {
            "headline": "No memories saved this week yet.",
            "count": 0,
            "highlights": [],
            "keywords": []
        }
    highlights = []
    for m in sorted(memories, key=lambda x: x["memory_date"]):
        highlights.append({
            "date": m["memory_date"],
            "title": m["title"],
            "content": m["content"]
        })
    counts = {}
    for m in memories:
        for word in clean_words(m["title"] + " " + m["content"]):
            counts[word] = counts.get(word, 0) + 1
    keywords = [word for word, _ in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:5]]
    return {
        "headline": f"You saved {len(memories)} memories this week. Here are your highlights.",
        "count": len(memories),
        "highlights": highlights,
        "keywords": keywords
    }
