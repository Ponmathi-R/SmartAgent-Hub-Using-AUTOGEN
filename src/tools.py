import os
from ddgs import DDGS


def web_search(query: str) -> str:
    """Search the public web for current information.

    Use only when the answer depends on recent public facts, current laws,
    regulations, software documentation, service status or other information
    that may have changed.
    """
    if os.getenv("ENABLE_WEB_SEARCH", "true").lower() != "true":
        return "Web search is disabled by configuration."

    try:
        max_results = int(os.getenv("MAX_SEARCH_RESULTS", "5"))
    except ValueError:
        max_results = 5

    try:
        results = list(DDGS().text(query, max_results=max_results))
    except Exception as exc:
        return f"Web search failed: {exc}"

    if not results:
        return "No search results were found."

    output = []
    for number, result in enumerate(results, start=1):
        output.append(
            f"{number}. {result.get('title', 'Untitled')}\n"
            f"Summary: {result.get('body', '')}\n"
            f"Source: {result.get('href', '')}"
        )
    return "\n\n".join(output)
