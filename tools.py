import arxiv


def search_arxiv_papers(topic: str, max_results: int = 3) -> list[dict]:
    client = arxiv.Client()
    search = arxiv.Search(
        query=topic,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    papers = []
    for result in client.results(search):
        papers.append(
            {
                "title": result.title,
                "published": str(result.published.date()),
                "summary": result.summary.replace("\n", " "),
                "url": result.entry_id,
            }
        )
    return papers