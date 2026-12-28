"""Prompts shared by all clients, so every client is compared on the same input."""

SYSTEM_PROMPT = (
    "You are a helpful academy study assistant. "
    "Use the available tools to assist the user with his requests. "
)

# Part 1, stage 2: read-only questions for the manual loop
MANUAL_LOOP_PROMPTS = [
    "Which courses am I taking?",
    "How many assignments do I have in total, across all courses?",
]

# Part 1, stage 3: the six agent requests (reused in part 2, stage 4)
AGENT_PROMPTS = [
    "Which courses am I taking?",
    "Add the course Ethics, lecturer Dr. David Statter, 2 credit points",
    "For the Ethics course, add the assignment 'Homework 1' due 15.1, weight 10",
    "Add the Ethics course again",
    "For the Operating Systems course, add the assignment 'Exercise 1' due 20.1, weight 5",
    "What do I need to submit in the upcoming month?",
]

# Part 1, stage 6: a question and its follow-up (reused in part 2, stage 5)
FOLLOW_UP_PROMPTS = [
    "What are the submissions in course AI-Driven Programming?",
    "And when do I need to submit the first one?",
]

MCP_LOOP_PROMPTS = [
    "Which courses am I taking?",
    "What are the assignments in course Data Structures?"
]
