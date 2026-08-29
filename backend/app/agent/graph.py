
from langgraph.prebuilt import create_react_agent

from app.agent.llm import llm
from app.agent.prompts import SYSTEM_PROMPT

from app.agent.tools import (
    log_interaction,
    search_interactions,
    edit_interaction,
    suggest_followup,
    generate_email,
)

agent = create_react_agent(
    model=llm,
    tools=[
        log_interaction,
        search_interactions,
        edit_interaction,
        suggest_followup,
        generate_email,
    ],
    prompt=SYSTEM_PROMPT,
)