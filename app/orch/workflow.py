"""
Module: app.orch.workflow

Purpose
  Orchestration of PRD/HLD phases: executes drafter/critic loops with
  iteration caps and quality thresholds, persists state and artifacts,
  and exposes helper APIs for human approval and exports.

Exposed API
  - class AgentsBundle: carries PRD drafter and Product critic
  - class AgentsBundleFull(AgentsBundle): adds HLD drafter and Arch critic
  - prd_loop(project, brief, kb, agents) -> dict: run PRD phase
  - hld_loop(project, brief, kb, agents) -> dict: run HLD phase (gated)
  - approve_prd(project) -> None: set approval flag
  - show_status(project) -> dict: get persisted state
  - export_all(project, state) -> None: write render outputs and diagrams
"""
from typing import Dict, Any
from ..core.settings import settings
from ..core.exporter import ensure_dirs, write_text
from ..core.memory import append_jsonl, load_state, save_state
from ..core.utils import apply_deltas
from .gates import no_high_or_critical


class AgentsBundle:
    def __init__(self, prd_drafter, product_critic):
        """Container for PRD-phase agents.

        Args:
            prd_drafter: Agent instance responsible for drafting PRDs.
            product_critic: Agent instance responsible for scoring PRDs.
        """
        self.prd_drafter = prd_drafter
        self.product_critic = product_critic


def prd_loop(project: str, brief: str, kb, agents: AgentsBundle) -> Dict[str, Any]:
    """Execute PRD drafting/critique loop with thresholds and persistence.

    Writes iteration logs and `prd.md` on success.

    Returns:
        Updated state dictionary containing PRD content/score/iters.
    """
    paths = ensure_dirs(project)
    state = load_state(paths['state']) or {'project': project, 'brief': brief}
    for i in range(settings.max_iters):
        prd = agents.prd_drafter.run(brief=brief, kb_context=kb.context())
        crit = agents.product_critic.run(prd_json=prd, rubrics=kb.get_rubric('prd'))
        append_jsonl(paths['logs'] / 'prd_iterations.jsonl', {'iter': i, 'score': crit.get('score'), 'issues': crit.get('issues', [])})
        if crit.get('score', 0.0) >= settings.prd_threshold and no_high_or_critical(crit):
            state['prd'] = prd
            state['prd_score'] = crit['score']
            state['prd_iters'] = i + 1
            break
        prd = apply_deltas(prd, crit.get('delta_requests', []))
    save_state(paths['state'], state)
    if state.get('prd') and state['prd'].get('render', {}).get('markdown'):
        write_text(paths['prd'], state['prd']['render']['markdown'])
    return state


from ..core.exporter import write_mermaid_and_render
from ..core.kb import KnowledgeBase
from ..core.llm_client import LLMClient
from ..core.schemas import WorkflowState
from ..core.settings import settings
from ..agents.hld_drafter import HLDDrafter
from ..agents.architecture_critic import ArchitectureCritic

class AgentsBundleFull(AgentsBundle):
    def __init__(self, prd_drafter, product_critic, hld_drafter, architecture_critic):
        """Container for full set of agents including HLD-phase agents."""
        super().__init__(prd_drafter, product_critic)
        self.hld_drafter = hld_drafter
        self.architecture_critic = architecture_critic

def approve_prd(project: str) -> None:
    """Set the `prd_approved` flag in project state."""
    paths = ensure_dirs(project)
    state = load_state(paths['state'])
    state['prd_approved'] = True
    save_state(paths['state'], state)

def show_status(project: str) -> dict:
    """Return the current persisted project state dictionary."""
    paths = ensure_dirs(project)
    return load_state(paths['state'])

def export_all(project: str, state: dict) -> None:
    """Export PRD/HLD markdown and optional diagrams if provided in state."""
    paths = ensure_dirs(project)
    if state.get('prd') and state['prd'].get('render', {}).get('markdown'):
        write_text(paths['prd'], state['prd']['render']['markdown'])
    if state.get('hld') and state['hld'].get('render', {}).get('markdown'):
        write_text(paths['hld'], state['hld']['render']['markdown'])
    # Optional: write diagrams if present in HLD
    try:
        mermaid = state.get('hld', {}).get('diagrams', {}).get('mermaid', {})
        comp = mermaid.get('component') if isinstance(mermaid, dict) else None
        if comp:
            write_mermaid_and_render(paths['diagrams']/ 'components.mmd', comp)
    except Exception:
        pass

def hld_loop(project: str, brief: str, kb, agents: AgentsBundleFull) -> dict:
    """Execute HLD drafting/critique loop if PRD is approved and valid.

    Returns:
        Updated state dictionary containing HLD content/score/iters.
    """
    paths = ensure_dirs(project)
    state = load_state(paths['state'])
    if not state.get('prd') or not state.get('prd_score'):
        return state
    if not state.get('prd_approved'):
        return state
    for i in range(settings.max_iters):
        hld = agents.hld_drafter.run(brief=brief, prd_json=state['prd'], kb_context=kb.context())
        crit = agents.architecture_critic.run(hld_json=hld, rubrics=kb.get_rubric('hld'))
        append_jsonl(paths['logs'] / 'hld_iterations.jsonl', {'iter': i, 'score': crit.get('score'), 'issues': crit.get('issues', [])})
        if crit.get('score', 0.0) >= settings.hld_threshold and no_high_or_critical(crit):
            state['hld'] = hld
            state['hld_score'] = crit['score']
            state['hld_iters'] = i + 1
            break
        hld = apply_deltas(hld, crit.get('delta_requests', []))
    save_state(paths['state'], state)
    return state
