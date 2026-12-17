import os
import ssl
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import List, Optional, TypedDict

import certifi
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


class ResearchState(TypedDict):
    topic: str
    max_papers: int
    papers: List[dict]
    research_gaps: str
    experiment_plan: str
    human_feedback: Optional[str]
    revision_count: int


def get_llm() -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY missing hai. .env file mein key add karein.")
    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    return ChatGoogleGenerativeAI(model=model_name, temperature=0.3)


def _fetch_arxiv_papers(topic: str, max_results: int = 4) -> List[dict]:
    safe_limit = max(1, min(int(max_results or 4), 6))
    query = urllib.parse.quote(f"all:{topic.strip()}")
    url = (
        f"https://export.arxiv.org/api/query?"
        f"search_query={query}&start=0&max_results={safe_limit}"
        f"&sortBy=relevance&sortOrder=descending"
    )
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    req = urllib.request.Request(url, headers={"User-Agent": "ResearchPlannerAgent/1.0"})
    with urllib.request.urlopen(req, timeout=20, context=ssl_context) as resp:
        xml_data = resp.read().decode("utf-8")

    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(xml_data)
    papers: List[dict] = []

    for entry in root.findall("atom:entry", ns):
        title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        title = " ".join(title.split())
        summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
        summary = " ".join(summary.split())
        published = (entry.findtext("atom:published", default="", namespaces=ns) or "")[:10]
        link = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()

        authors = [
            (a.findtext("atom:name", default="", namespaces=ns) or "").strip()
            for a in entry.findall("atom:author", ns)
        ]
        authors = [name for name in authors if name]

        papers.append(
            {
                "title": title,
                "authors": ", ".join(authors[:5]) if authors else "Unknown",
                "published": published or "N/A",
                "url": link,
                "summary": summary,
            }
        )

    return papers


def searcher_node(state: ResearchState) -> dict:
    topic = (state.get("topic") or "").strip()
    max_papers = state.get("max_papers", 4)
    if not topic:
        return {"papers": []}
    papers = _fetch_arxiv_papers(topic=topic, max_results=max_papers)
    return {"papers": papers}


def gap_finder_node(state: ResearchState) -> dict:
    llm = get_llm()
    topic = (state.get("topic") or "").strip()
    papers = state.get("papers") or []

    if not papers:
        return {
            "research_gaps": (
                f"No ArXiv papers were retrieved for **{topic}**. "
                "Try a broader keyword or adjust the paper limit."
            )
        }

    papers_block = "\n\n".join(
        f"Paper {idx + 1}:\n"
        f"- Title: {p.get('title', 'N/A')}\n"
        f"- Published: {p.get('published', 'N/A')}\n"
        f"- Authors: {p.get('authors', 'N/A')}\n"
        f"- Abstract: {p.get('summary', '')}"
        for idx, p in enumerate(papers)
    )

    prompt = (
        f"Research Topic: {topic}\n\n"
        f"Retrieved ArXiv Papers:\n{papers_block}\n\n"
        "Analyze these papers and write a clear, structured Markdown report covering:\n"
        "1. Key Themes & Current Approaches\n"
        "2. Research Gaps & Unaddressed Limitations\n"
        "3. High-Potential Problem Statements"
    )
    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content if isinstance(response.content, str) else str(response.content)
    return {"research_gaps": content}


def experiment_designer_node(state: ResearchState) -> dict:
    llm = get_llm()
    topic = (state.get("topic") or "").strip()
    gaps = state.get("research_gaps") or ""
    feedback = (state.get("human_feedback") or "").strip()
    revisions = int(state.get("revision_count") or 0)

    prompt = (
        f"Research Topic: {topic}\n\n"
        f"Identified Research Gaps:\n{gaps}\n\n"
        f"Reviewer / Human Feedback: {feedback if feedback else 'None (Initial Draft)'}\n\n"
        "Create a concrete, practical experiment plan in Markdown with:\n"
        "1. Hypothesis & Target Gap\n"
        "2. Proposed Methodology / Architecture\n"
        "3. Baselines & Datasets\n"
        "4. Evaluation Metrics & Ablation Checklist\n"
        "5. Step-by-Step Execution Roadmap"
    )
    response = llm.invoke([HumanMessage(content=prompt)])
    content = response.content if isinstance(response.content, str) else str(response.content)

    return {
        "experiment_plan": content,
        "revision_count": revisions + (1 if feedback and feedback.lower() != "approve" else 0),
    }


def human_review_node(state: ResearchState) -> dict:
    return {}