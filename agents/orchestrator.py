"""
Orchestrator Agent — coordinates all sub-agents and aggregates results.
"""

import asyncio
import json
from typing import Any
from agents.novelty_checker import NoveltyChecker
from agents.method_critic import MethodCritic
from agents.claims_verifier import ClaimsVerifier
from agents.clarity_reviewer import ClarityReviewer
from agents.aggregator import Aggregator
from core.paper_parser import PaperParser


class OrchestratorAgent:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.parser = PaperParser()
        self.agents = {
            "novelty": NoveltyChecker(api_key),
            "methodology": MethodCritic(api_key),
            "claims": ClaimsVerifier(api_key),
            "clarity": ClarityReviewer(api_key),
        }
        self.aggregator = Aggregator(api_key)

    async def review(self, source: str, progress_cb=None) -> dict:
        """Full review pipeline for a paper (path or arXiv URL)."""

        if progress_cb:
            await progress_cb("parsing", "Parsing paper...")

        paper = self.parser.parse(source)

        if progress_cb:
            await progress_cb("agents", "Running specialist agents in parallel...")

        tasks = {
            name: agent.run(paper)
            for name, agent in self.agents.items()
        }

        results = {}
        agent_tasks = {
            name: asyncio.create_task(coro)
            for name, coro in tasks.items()
        }

        completed = 0
        for name, task in agent_tasks.items():
            result = await task
            results[name] = result
            completed += 1
            if progress_cb:
                await progress_cb(
                    "agents",
                    f"Completed {completed}/{len(agent_tasks)} agents ({name})..."
                )

        if progress_cb:
            await progress_cb("aggregating", "Synthesizing final review...")

        final = await self.aggregator.synthesize(paper, results)
        final["paper_meta"] = paper.get("meta", {})
        final["agent_reports"] = results
        return final
