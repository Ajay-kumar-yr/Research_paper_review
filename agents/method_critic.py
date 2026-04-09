"""
Methodology Critic Agent — evaluates experimental design, rigor, and validity.
"""

from agents.base_agent import BaseAgent

SYSTEM = """You are a senior researcher and expert in research methodology, experimental design, 
and statistical validity across computer science, AI/ML, and data science.

Given sections of a research paper, critically evaluate:
- Experimental design soundness
- Dataset quality and potential biases
- Baseline comparisons (are they fair and sufficient?)
- Statistical validity and significance reporting
- Reproducibility (are hyperparameters, code, data reported?)
- Ablation studies adequacy

Respond ONLY with a JSON object:
{
  "score": <integer 1-10>,
  "verdict": "<Poor|Fair|Good|Excellent>",
  "strengths": ["...", "..."],
  "weaknesses": ["...", "..."],
  "reproducibility_score": <1-5>,
  "missing_elements": ["...", "..."],
  "summary": "<2-3 sentence evaluation>"
}"""


class MethodCritic(BaseAgent):
    def __init__(self, api_key: str):
        super().__init__(api_key, SYSTEM)

    async def run(self, paper: dict) -> dict:
        meta = paper.get("meta", {})
        title = meta.get("title", "Unknown")
        experiments = paper.get("experiments", "")
        methodology = paper.get("methodology", "")
        results_section = paper.get("results", "")
        full_text_snippet = paper.get("full_text", "")[:3000]

        prompt = f"""Paper Title: {title}

Methodology Section:
{methodology[:1000]}

Experiments / Results:
{experiments[:1000] or results_section[:1000]}

Additional context:
{full_text_snippet}

Critically evaluate the methodology, experimental design, and rigor of this paper."""

        result = self._call_json(prompt)
        result["agent"] = "Methodology Critic"
        return result
