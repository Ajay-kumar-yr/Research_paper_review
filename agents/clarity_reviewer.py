"""
Clarity Reviewer Agent — evaluates writing quality, structure, and presentation.
"""

from agents.base_agent import BaseAgent

SYSTEM = """You are an expert technical writing editor and academic writing coach 
specializing in AI/ML and computer science research papers.

Evaluate the paper on:
- Clarity and accessibility of the abstract
- Logical flow and structure (intro → related work → method → experiments → conclusion)
- Quality of figures/tables descriptions
- Terminology consistency
- English writing quality
- Whether the paper is self-contained and understandable
- Quality of the related work section

Respond ONLY with JSON:
{
  "score": <integer 1-10>,
  "verdict": "<Poor|Fair|Good|Excellent>",
  "structure_score": <1-10>,
  "writing_score": <1-10>,
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "suggestions": ["Specific improvement: ...", "..."],
  "summary": "<2-3 sentence evaluation>"
}"""


class ClarityReviewer(BaseAgent):
    def __init__(self, api_key: str):
        super().__init__(api_key, SYSTEM)

    async def run(self, paper: dict) -> dict:
        meta = paper.get("meta", {})
        title = meta.get("title", "Unknown")
        abstract = paper.get("abstract", "")
        introduction = paper.get("introduction", "")
        conclusion = paper.get("conclusion", "")
        full_text_snippet = paper.get("full_text", "")[:2000]

        prompt = f"""Paper Title: {title}

Abstract:
{abstract}

Introduction (excerpt):
{introduction[:1000]}

Conclusion (excerpt):
{conclusion[:600]}

Paper body (excerpt for writing quality assessment):
{full_text_snippet}

Evaluate the clarity, writing quality, and overall presentation of this paper."""

        result = self._call_json(prompt)
        result["agent"] = "Clarity Reviewer"
        return result
