import httpx
from bs4 import BeautifulSoup


def extract_blog_from_url(url: str) -> dict:
    """
    Fetch blog HTML and extract title + clean main content.
    Returns text suitable for LLM input.
    """
    response = httpx.get(
        url,
        timeout=15,
        headers={
            "User-Agent": "Mozilla/5.0 (AI Blog Reader)"
        }
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    # ---- Title ----
    title = ""
    if soup.title and soup.title.string:
        title = soup.title.string.strip()

    # ---- Main content ----
    article = (
        soup.find("article")
        or soup.find("main")
        or soup.find("div", class_="entry-content")
        or soup.find("div", class_="post-content")
    )

    if not article:
        article = soup.body

    # Remove noise
    for tag in article.find_all(
        ["script", "style", "nav", "footer", "form", "aside"]
    ):
        tag.decompose()

    text = "\n".join(
        line.strip()
        for line in article.get_text("\n").splitlines()
        if line.strip()
    )

    return {
        "title": title,
        "content": text
    }
