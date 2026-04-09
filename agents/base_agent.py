"""
Base agent — reads provider and model from config.py
"""

import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config


class BaseAgent:
    def __init__(self, api_key: str, system_prompt: str):
        self.api_key = api_key
        self.system_prompt = system_prompt
        self.provider = config.LLM_PROVIDER.lower()

        if self.provider == "claude":
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
        elif self.provider == "groq":
            from groq import Groq
            self.client = Groq(api_key=api_key)
        else:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.client = genai.GenerativeModel(
                model_name=config.GEMINI_MODEL,
                system_instruction=system_prompt,
            )

    def _call(self, user_content: str, max_tokens: int = 1500) -> str:
        if self.provider == "claude":
            response = self.client.messages.create(
                model=config.CLAUDE_MODEL,
                max_tokens=max_tokens,
                system=self.system_prompt,
                messages=[{"role": "user", "content": user_content}],
            )
            return response.content[0].text
        elif self.provider == "groq":
            response = self.client.chat.completions.create(
                model=config.GROQ_MODEL,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_content}
                ],
            )
            return response.choices[0].message.content
        else:
            response = self.client.generate_content(
                user_content,
                generation_config={"max_output_tokens": max_tokens},
            )
            return response.text

    def _call_json(self, user_content: str, max_tokens: int = 1500) -> dict:
        raw = self._call(user_content, max_tokens)
        clean = raw.strip()
        if clean.startswith("```"):
            lines = clean.splitlines()
            clean = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
        try:
            return json.loads(clean)
        except json.JSONDecodeError:
            return {"raw": raw, "parse_error": True}

    async def run(self, paper: dict) -> dict:
        raise NotImplementedError
