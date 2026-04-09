"""
Novelty Checker Agent — evaluates how original the paper's contribution is.
Uses Semantic Scholar API to search for related prior work.
"""

import httpx
from agents.base_agent import BaseAgent

SYSTEM = """You are an expert academic reviewer specializing in assessing novelty and originality.

Given a research paper's title, abstract, and contributions, plus a list of related prior works retrieved 
from Semantic Scholar, evaluate the novelty of the paper.

Respond ONLY with a JSON object in this exact schema:
{
  "score": <integer 1-10>,
  "verdict": "<Poor|Fair|Good|Excellent>",
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "related_works_found": ["paper title 1", "paper title 2"],
  "summary": "<2-3 sentence evaluation>"
}"""


class NoveltyChecker(BaseAgent):
    def __init__(self, api_key: str):
        super().__init__(api_key, SYSTEM)
        self.s2_base = "https://api.semanticscholar.org/graph/v1"

    def _search_related(self, title: str, abstract: str) -> list[dict]:
        query = f"{title}"
        try:
            resp = httpx.get(
                f"{self.s2_base}/paper/search",
                params={
                    "query": query,
                    "limit": 8,
                    "fields": "title,year,authors,abstract",
                },
                timeout=10,
            )
            if resp.status_code == 200:
                return resp.json().get("data", [])
        except Exception:
            pass
        return []

    async def run(self, paper: dict) -> dict:
        meta = paper.get("meta", {})
        title = meta.get("title", "Unknown")
        abstract = paper.get("abstract", "")
        contributions = paper.get("contributions", "")

        related = self._search_related(title, abstract)
        related_summary = "\n".join(
            f"- {r.get('title','')} ({r.get('year','')})" for r in related
        ) or "No related works retrieved."

        prompt = f"""Paper Title: {title}

Abstract:
{abstract[:1500]}

Claimed Contributions:
{contributions[:800]}

Related Prior Works Found on Semantic Scholar:
{related_summary}

Evaluate the novelty and originality of this paper."""

        result = self._call_json(prompt)
        result["agent"] = "Novelty Checker"
        return result
