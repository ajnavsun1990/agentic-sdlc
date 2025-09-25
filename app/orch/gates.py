"""
Module: app.orch.gates

Purpose
  Small gating utilities used by orchestration to decide whether to
  continue iterating or to pass quality thresholds.

Exposed API
  - no_high_or_critical(crit: dict) -> bool
"""
from typing import Dict

def no_high_or_critical(crit: Dict) -> bool:
    """Return True if there are no high/critical severity issues.

    Args:
        crit: CriticResponse-like mapping containing an 'issues' list.
    """
    for issue in crit.get('issues', []):
        sev = (issue.get('severity') or '').lower()
        if sev in ('high', 'critical'):
            return False
    return True
