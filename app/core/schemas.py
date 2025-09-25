"""
Module: app.core.schemas

Purpose
  Central Pydantic models for agent I/O and orchestration state.

Exposed API
  - class Severity(Enum): levels {low, medium, high, critical}
  - class Issue(BaseModel): id, severity, suggestion, category?
  - class CriticResponse(BaseModel): score, issues[], delta_requests[]
  - class PRDModel(BaseModel): prd{}, render.markdown
  - class HLDModel(BaseModel): hld{}, render.markdown
  - class WorkflowState(BaseModel): per-project state and scores
"""
from typing import List, Dict, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime


class Severity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Issue(BaseModel):
    id: str
    severity: Severity
    suggestion: str
    category: Optional[str] = None


class CriticResponse(BaseModel):
    score: float = Field(ge=0.0, le=1.0)
    issues: List[Issue] = []
    delta_requests: List[str] = []


class PRDModel(BaseModel):
    prd: Dict[str, Any]
    render: Dict[str, str]  # expects {"markdown": "..."}


class HLDModel(BaseModel):
    hld: Dict[str, Any]
    render: Dict[str, str]


class WorkflowState(BaseModel):
    project: str
    brief: str
    prd: Optional[Dict[str, Any]] = None
    hld: Optional[Dict[str, Any]] = None
    prd_score: Optional[float] = None
    hld_score: Optional[float] = None
    prd_iters: int = 0
    hld_iters: int = 0
    prd_approved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


