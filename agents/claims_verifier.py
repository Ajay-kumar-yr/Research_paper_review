"""
Claims Verifier Agent — checks factual accuracy of key claims and citations.
"""

from agents.base_agent import BaseAgent

SYSTEM = """You are a meticulous fact-checker and citation auditor for academic research papers.

Given the abstract, introduction, and conclusion of a paper, identify and evaluate:
- Key empirical claims (e.g. "our method achieves X% on dataset Y")
- Whether cited works appear to be correctly cited
- Whether numbers/benchmarks cited match known literature
- Any unsupported or overstated claims
- Logical consistency between claims and reported results

Respond ONLY with JSON:
{
  "score": <integer 1-10>,
  "verdict": "<Poor|Fair|Good|Excellent>",
  "key_claims": [
    {"claim": "...", "assessment": "Supported|Unsupported|Overstated|Plausible", "note": "..."}
  ],
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "summary": "<2-3 sentence evaluation>"
}"""


class ClaimsVerifier(BaseAgent):
    def __init__(self, api_key: str):
        super().__init__(api_key, SYSTEM)

    async def run(self, paper: dict) -> dict:
        meta = paper.get("meta", {})
        title = meta.get("title", "Unknown")
        abstract = paper.get("abstract", "")
        introduction = paper.get("introduction", "")
        conclusion = paper.get("conclusion", "")
        contributions = paper.get("contributions", "")

        prompt = f"""Paper Title: {title}

Abstract:
{abstract[:800]}

Introduction (excerpt):
{introduction[:1000]}

Conclusion (excerpt):
{conclusion[:800]}

Stated Contributions:
{contributions[:600]}

Identify and verify the key claims made in this paper."""

        result = self._call_json(prompt)
        result["agent"] = "Claims Verifier"
        return result
