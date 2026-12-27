from langchain.agents import create_agent
from langchain_core.messages import AIMessage

from src.llm import get_model
from src.tools import ALL_TOOLS

SYSTEM_PROMPT = (
    "You are a helpful academy study assistant. "
    "Use the available tools to assist the user with his requests. "
    "DO NOT add an already existing course, and DO NOT add a submission for a non-existing course."
)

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
    prompts = [
        "Which courses am I taking?",
        "Add the course Ethics, lecturer Dr. David Statter, 2 credit points",
        "For the Ethics course, add the assignment 'Homework 1' due 15.1, weight 10",
        "Add the Ethics course again",
        "For the Operating Systems course, add the assignment 'Exercise 1' due 20.1, weight 5",
        "What do I need to submit in the upcoming month?"
    ]
    for prompt in prompts:
        run(prompt)

    prompts_stage6 = [
        "What are the submissions in course AI-Driven Programming?",
        "And when do I need to submit the first one?"
    ]
    for prompt in prompts_stage6:
        run(prompt)
