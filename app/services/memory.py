memory_store = []


def ingest_text(text: str):
    memory_store.append(text)


def search_text(query: str):
    results = []

    query_words = query.lower().split()

    for text in memory_store:
        text_lower = text.lower()
        score = 0

        for word in query_words:
            if word in text_lower:
                score += 1

        if score > 0:
            results.append((score, text))

    # sort by score descending
    results.sort(reverse=True)

    return [r[1] for r in results[:3]]
