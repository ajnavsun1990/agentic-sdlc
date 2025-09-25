"""
Module: app.cli.main

Purpose
  Typer-based CLI entrypoint to run PRD/HLD phases locally. Commands are
  intended for developer workflows (no service). Artifacts are stored
  under `artifacts/<project>/`.

Commands
  - start(project, brief): run PRD phase (draft+critic loop)
  - approve-prd(project): mark PRD as approved for HLD gating
  - continue_hld(project, brief): run HLD phase if PRD approved
  - status(project): show current persisted state
  - export(project): write markdown/diagrams based on state
"""
import typer
from app.core.kb import KnowledgeBase
from app.core.llm_client import LLMClient
from app.agents.prd_drafter import PRDDrafter
from app.agents.product_critic import ProductCritic
from app.agents.hld_drafter import HLDDrafter
from app.agents.architecture_critic import ArchitectureCritic
from app.orch.workflow import prd_loop, hld_loop, AgentsBundle, AgentsBundleFull, approve_prd as gate_approve, show_status, export_all

app = typer.Typer()

@app.command()
def start(project: str, brief: str):
    """Run PRD drafting loop for a project.

    Args:
        project: Logical project name for artifacts/state.
        brief: Problem statement to seed the PRD drafter.
    """
    kb = KnowledgeBase()
    llm = LLMClient()
    prd_t = kb.get_template('prd_drafter') or {"system": "", "user": """Problem brief:\n{{ brief }}\nContext:\n{{ context }}"""}
    critic_t = kb.get_template('product_critic') or {"system": "", "user": """PRD:\n{{ prd }}\nRubrics:\n{{ rubrics }}"""}
    drafter = PRDDrafter(llm, prd_t)
    critic = ProductCritic(llm, critic_t)
    prd_loop(project=project, brief=brief, kb=kb, agents=AgentsBundle(drafter, critic))
    typer.echo('PRD phase completed (pending approval if not approved).')

@app.command('approve-prd')
def approve_prd_cmd(project: str):
    """Set the PRD approval flag for a project to allow HLD phase."""
    gate_approve(project)
    typer.echo('PRD approved.')

@app.command()
def continue_hld(project: str, brief: str):
    """Run HLD drafting loop if PRD is approved.

    Args:
        project: Logical project name for artifacts/state.
        brief: Problem statement (may be reused for HLD context).
    """
    kb = KnowledgeBase()
    llm = LLMClient()
    hld_t = kb.get_template('hld_drafter') or {"system": "", "user": """Problem brief:\n{{ brief }}\nPRD (for context):\n{{ prd }}"""}
    arch_t = kb.get_template('architecture_critic') or {"system": "", "user": """HLD:\n{{ hld }}\nRubrics:\n{{ rubrics }}"""}
    drafter = HLDDrafter(llm, hld_t)
    critic = ArchitectureCritic(llm, arch_t)
    from app.core.exporter import ensure_dirs
    # Build a minimal AgentsBundleFull by reusing PRD agents as dummies (not used here)
    agents = AgentsBundleFull(PRDDrafter(llm, {"system":"","user":""}), ProductCritic(llm, {"system":"","user":""}), drafter, critic)
    hld_loop(project=project, brief=brief, kb=kb, agents=agents)
    typer.echo('HLD phase completed (if PRD approved).')

@app.command()
def status(project: str):
    """Print the current project state to stdout."""
    st = show_status(project)
    typer.echo(st)

@app.command()
def export(project: str):
    """Export markdown and optional diagrams based on current state."""
    st = show_status(project)
    export_all(project, st)
    typer.echo('Exported.')

if __name__ == '__main__':
    app()
