# day6_langgraph.py

import os
from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.graph import StateGraph, START, END


# -----------------------------
# API KEY
# -----------------------------
from dotenv import load_dotenv
import os

load_dotenv()

print("GROQ KEY =", os.getenv("GROQ_API_KEY"))


# -----------------------------
# LLM
# -----------------------------
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)

print("Groq LLM Connected Successfully!")


# -----------------------------
# INTENT CLASSIFIER
# -----------------------------
class Intent(BaseModel):
    intent: Literal["career", "faq", "other"] = Field(
        description="""
        career = asks for career guidance, skills or learning roadmaps
        faq = asks technical or placement questions
        other = greetings or unrelated questions
        """
    )


classifier = llm.with_structured_output(
    Intent,
    method="json_schema"
)

print("PlacementGPT Intent Classifier Created Successfully!")


# -----------------------------
# STATE
# -----------------------------
class PlacementState(TypedDict):
    message: str
    intent: str
    reply: str


# -----------------------------
# AGENT PROMPTS
# -----------------------------
CAREER_PROMPT = """
You are PlacementGPT Career Guidance Agent.

Help students with:
- Career Roadmaps
- Required Skills
- Job Preparation
- Interview Preparation
- Learning Resources

Give practical beginner-friendly guidance.
"""

FAQ_PROMPT = """
You are PlacementGPT Technical FAQ Agent.

Answer questions about:
- Python
- Java
- DSA
- Machine Learning
- AI
- RAG
- Agentic AI

Give simple explanations with examples.
Do not guess if unsure.
"""


# -----------------------------
# AGENTS
# -----------------------------
career_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=CAREER_PROMPT
)

faq_agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=FAQ_PROMPT
)

print("PlacementGPT Agents Created Successfully!")


# -----------------------------
# NODES
# -----------------------------
def classify(state: PlacementState):
    return {
        "intent": classifier.invoke(
            state["message"]
        ).intent
    }


def ask_agent(agent, message: str):
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ]
        }
    )

    return result["messages"][-1].content


def answer_career(state: PlacementState):
    return {
        "reply": ask_agent(
            career_agent,
            state["message"]
        )
    }


def answer_faq(state: PlacementState):
    return {
        "reply": ask_agent(
            faq_agent,
            state["message"]
        )
    }


def other(state: PlacementState):
    return {
        "reply": (
            "Hello! I am PlacementGPT. "
            "I can help with career guidance, "
            "technical questions and placement preparation."
        )
    }


print("PlacementGPT Nodes Created Successfully!")


# -----------------------------
# ROUTER
# -----------------------------
def route(state: PlacementState):
    return state["intent"]


# -----------------------------
# LANGGRAPH
# -----------------------------
builder = StateGraph(PlacementState)

builder.add_node("classify", classify)
builder.add_node("career", answer_career)
builder.add_node("faq", answer_faq)
builder.add_node("other", other)

builder.add_edge(START, "classify")

builder.add_conditional_edges(
    "classify",
    route,
    {
        "career": "career",
        "faq": "faq",
        "other": "other"
    }
)

builder.add_edge("career", END)
builder.add_edge("faq", END)
builder.add_edge("other", END)

graph = builder.compile()

print("PlacementGPT LangGraph Created Successfully!")


# -----------------------------
# STREAM TEST
# -----------------------------
message = "What skills should I learn for AI Applied Engineer?"

print("\nStreaming Output:\n")

for step in graph.stream(
    {"message": message},
    stream_mode="updates"
):
    print(step)


# -----------------------------
# MULTIPLE TESTS
# -----------------------------
tests = [
    "What skills should I learn to become an AI Applied Engineer?",
    "Explain Retrieval Augmented Generation (RAG).",
    "Hello PlacementGPT!",
    "Give me a roadmap for becoming a Python Developer.",
    "What is the difference between supervised and unsupervised learning?"
]

print("\n\n===== TESTING ROUTER =====\n")

for msg in tests:

    print(f"\nUser: {msg}")

    result = graph.invoke(
        {"message": msg}
    )

    print("Detected Intent:", result["intent"])
    print("PlacementGPT:", result["reply"])

    print("-" * 60)