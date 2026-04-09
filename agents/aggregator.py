"""
Aggregator Agent — synthesizes all sub-agent reports into a final structured review.
"""

import json
from agents.base_agent import BaseAgent

SYSTEM = """You are a senior program committee chair at a top-tier AI/ML conference (NeurIPS, ICML, ICLR).

You receive structured reports from 4 specialist review agents:
1. Novelty Checker — assesses originality
2. Methodology Critic — assesses experimental rigor
3. Claims Verifier — assesses factual accuracy
4. Clarity Reviewer — assesses writing and presentation

Synthesize these into a final comprehensive review as if you were the meta-reviewer.

Respond ONLY with JSON:
{
  "overall_score": <1-10>,
  "recommendation": "<Strong Reject|Reject|Weak Reject|Borderline|Weak Accept|Accept|Strong Accept>",
  "confidence": "<Low|Medium|High>",
  "dimension_scores": {
    "novelty": <1-10>,
    "methodology": <1-10>,
    "claims": <1-10>,
    "clarity": <1-10>
  },
  "overall_strengths": ["...", "..."],
  "overall_weaknesses": ["...", "..."],
  "required_changes": ["Must address: ...", "..."],
  "optional_improvements": ["Consider: ...", "..."],
  "meta_review_summary": "<3-4 sentence executive summary of the paper and review decision>",
  "reviewer_confidence_note": "..."
}"""


class Aggregator(BaseAgent):
    def __init__(self, api_key: str):
        super().__init__(api_key, SYSTEM)

    async def synthesize(self, paper: dict, agent_results: dict) -> dict:
        title = paper.get("meta", {}).get("title", "Unknown")
        abstract = paper.get("abstract", "")[:600]

        reports_text = json.dumps(agent_results, indent=2)

        prompt = f"""Paper: {title}

Abstract: {abstract}

=== SPECIALIST AGENT REPORTS ===
{reports_text}

Synthesize these reports into a final meta-review and recommendation."""

        result = self._call_json(prompt, max_tokens=2000)
        result["agent"] = "Meta-Reviewer (Aggregator)"
        return result
