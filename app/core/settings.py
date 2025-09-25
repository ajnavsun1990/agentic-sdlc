"""
Module: app.core.settings

Purpose
  Centralized runtime configuration using pydantic-settings. Provides
  strongly-typed access to environment variables and sensible defaults
  for iteration thresholds and artifacts layout.

Exposed API
  - class Settings(BaseSettings):
      Fields
        • openai_api_key: Optional API key for OpenAI client
        • openai_drafter_model: model name for drafting agents
        • openai_critic_model: model name for critic agents
        • prd_threshold: quality gate for PRD loop
        • hld_threshold: quality gate for HLD loop
        • max_iters: max iterations per phase
        • artifacts_dir: base folder for per-project outputs
  - settings: singleton instance used across the app
"""
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str | None = None
    openai_drafter_model: str = "gpt-4o"
    openai_critic_model: str = "gpt-4o-mini"
    prd_threshold: float = 0.9
    hld_threshold: float = 0.9
    max_iters: int = 3
    artifacts_dir: str = "artifacts"

settings = Settings()
