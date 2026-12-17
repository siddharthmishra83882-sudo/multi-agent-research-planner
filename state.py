from typing import TypedDict, List, Optional


class ResearchState(TypedDict):
    topic: str
    papers: List[dict]
    research_gaps: str
    experiment_plan: str
    human_feedback: Optional[str]
    revision_count: int