from langchain.agents import create_agent
from langchain_core.messages import AIMessage

from src.clients.prompts import AGENT_PROMPTS, FOLLOW_UP_PROMPTS, SYSTEM_PROMPT
from src.llm import get_model
from src.tools import ALL_TOOLS

agent = create_agent(
    model=get_model(),
    tools=ALL_TOOLS,
    system_prompt=SYSTEM_PROMPT,
)


def run(request: str) -> None:
    print(f"\n=== REQUEST: {request} ===")
    result = agent.invoke({"messages": [{"role": "user", "content": request}]})

    round_no = 0
    for msg in result["messages"]:
        if isinstance(msg, AIMessage):
            round_no += 1
            stop_reason = (
                msg.response_metadata.get("stop_reason")
                or msg.response_metadata.get("finish_reason")
            )
            print(f"[round {round_no}] stop_reason: {stop_reason}")
            for tc in msg.tool_calls:
                print(f"  -> {tc['name']}({tc['args']})")

    print(result["messages"][-1].text)


if __name__ == "__main__":
    for prompt in AGENT_PROMPTS + FOLLOW_UP_PROMPTS:
        run(prompt)
