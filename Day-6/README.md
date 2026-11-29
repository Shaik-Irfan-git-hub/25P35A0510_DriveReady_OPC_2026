# Day 6 – Workflows, Planning and LangGraph

## Overview

Day 6 focuses on building a workflow-based AI agent using **LangGraph**.

The project implements an intelligent query classification and routing system called **PlacementGPT**. It identifies the user's intent and routes the query to a specialized agent based on its category.

The workflow uses structured output, Pydantic models, TypedDict state, conditional edges, and multiple AI agents to process user requests.

## Objective

Build a workflow-based AI system that classifies user queries into different categories and routes them to the appropriate specialized agent using LangGraph.

## Concepts Covered

- Structured Output
- Pydantic Models
- TypedDict State Management
- LangGraph StateGraph
- Nodes and Edges
- Conditional Routing
- Multiple Specialized Agents
- Graph Invocation
- Graph Streaming
- Workflow Visualization

## Workflow Architecture

The application follows this execution flow:

```text
                  START
                    |
                    v
                CLASSIFY
                    |
          +---------+---------+
          |         |         |
          v         v         v
        CAREER     FAQ      OTHER
          |         |         |
          v         v         v
     Career Agent FAQ Agent Other Agent
          |         |         |
          +---------+---------+
                    |
                    v
                   END
```

## Specialized Agents

### 1. Career Agent

Handles career-related queries, including:

- Career Guidance
- Learning Roadmaps
- Required Skills
- Interview Preparation

### 2. FAQ Agent

Handles technical and educational questions related to:

- Python
- Java
- Data Structures and Algorithms (DSA)
- Machine Learning
- Artificial Intelligence
- Retrieval-Augmented Generation (RAG)

### 3. Other Agent

Handles:

- Greetings and casual conversations
- General queries
- Requests outside the Career and FAQ categories

## Key Features

- **Intent Classification:** Identifies the category of user queries.
- **Structured Output:** Uses Pydantic models to produce structured classification results.
- **State Management:** Maintains workflow information using TypedDict.
- **Conditional Routing:** Routes queries to the appropriate agent based on the classified intent.
- **Multiple Agents:** Uses specialized agents for different categories of requests.
- **Graph Execution:** Executes the workflow using LangGraph.
- **Streaming:** Supports observing workflow execution as it progresses.
- **Visualization:** Represents the workflow structure through a graph.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and agent creation |
| LangGraph | Workflow orchestration and routing |
| Groq | LLM inference |
| Pydantic | Structured output validation |
| TypedDict | Workflow state definition |

## Sample Queries

| Query | Expected Intent |
|---|---|
| What skills should I learn to become an AI Applied Engineer? | Career |
| Explain Retrieval Augmented Generation (RAG). | FAQ |
| Give me a roadmap for becoming a Python Developer. | Career |
| Hello PlacementGPT! | Other |

## Project Execution

1. Install the required dependencies.
2. Configure the Groq API key as an environment variable.
3. Run the Python application.
4. Enter different queries to test intent classification.
5. Observe how LangGraph routes each query to the corresponding agent.

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Groq API Key

PowerShell:

```powershell
$env:GROQ_API_KEY="YOUR_GROQ_API_KEY"
```

### Run the Application

```bash
python task.py
```

## Learning Outcomes

Through this project, I learned how to:

- Build workflow-based AI applications using LangGraph.
- Classify user queries using structured LLM output.
- Define and manage workflow state using TypedDict.
- Create nodes and connect them using graph edges.
- Implement conditional routing between specialized agents.
- Execute and stream LangGraph workflows.
- Organize multiple AI agents into a single workflow.

## Conclusion

This project demonstrates how LangGraph can be used to build structured, modular, and workflow-based AI systems. Instead of relying on a single general-purpose agent, PlacementGPT uses intent classification and conditional routing to direct user queries to specialized agents.

**Day 6 Focus:** Workflow Orchestration, Intent Classification, Conditional Routing, and Multi-Agent Systems.