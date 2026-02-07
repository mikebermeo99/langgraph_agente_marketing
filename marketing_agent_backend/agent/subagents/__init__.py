from agent.subagents.researcher import RESEARCHER_CONFIG
from agent.subagents.brainstormer import BRAINSTORMER_CONFIG
from agent.subagents.planner import PLANNER_CONFIG
from agent.subagents.copywriter import COPYWRITER_CONFIG
from agent.subagents.seo_specialist import SEO_SPECIALIST_CONFIG
from agent.subagents.email_wizard import EMAIL_WIZARD_CONFIG


def get_all_subagents():
    """Return list of all sub-agent configuration dicts."""
    return [
        RESEARCHER_CONFIG,
        BRAINSTORMER_CONFIG,
        PLANNER_CONFIG,
        COPYWRITER_CONFIG,
        SEO_SPECIALIST_CONFIG,
        EMAIL_WIZARD_CONFIG,
    ]
