"""
Module: app.agents.base

Purpose
  Defines the abstract contract for all agents. Concrete agents should
  implement a synchronous `run(**kwargs) -> dict` method returning
  structured JSON compliant with the corresponding Pydantic model.

Exposed API
  - class BaseAgent(ABC):
      • run(**kwargs) -> dict: execute agent logic and return result
"""

from abc import ABC, abstractmethod


class BaseAgent(ABC):
    @abstractmethod
    def run(self, **kwargs) -> dict:  # pragma: no cover - interface only
        """Execute the agent and return structured dictionary output."""
        raise NotImplementedError


