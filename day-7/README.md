# PlacementGPT – Day 7: Multi-Agent Hand-offs and Human Approval

## 1. Project Overview

PlacementGPT is an AI-powered placement preparation assistant designed to help students prepare for their career opportunities.

For Day 7 of the AI Agents Workshop, the PlacementGPT project is extended with a multi-agent workflow using LangGraph.

The system accepts student placement-preparation requests, validates the information using Pydantic, and pauses for human approval before storing an approved request.

This project demonstrates how multiple agents can work together with checkpoints and human-in-the-loop approval.

## 2. Objectives

- Build and run a Python project using VS Code.
- Create and use an independent Python virtual environment.
- Understand when and why to split an AI agent into multiple agents.
- Implement agent hand-offs using shared graph state.
- Validate student requests using Pydantic.
- Implement checkpoints using LangGraph.
- Use `interrupt()` to pause execution for human approval.
- Resume execution using `Command(resume=...)`.
- Store approved student requests in a CSV file.

## 3. Technologies Used

- Python
- LangChain
- LangGraph
- Groq LLM
- Pydantic
- Python-dotenv
- CSV

## 4. Project Workflow

The PlacementGPT Day 7 workflow contains four main nodes.

1. **Placement Advisor Agent**
   - Receives the student's request.
   - Extracts student details.
   - Identifies the requested placement service.
   - Validates structured information.

2. **Coordinator Approval**
   - Displays the student request.
   - Pauses the graph using LangGraph's `interrupt()`.
   - Waits for the coordinator's YES or NO decision.

3. **Operations Agent**
   - Runs only after approval.
   - Stores the approved student request in a CSV file.
   - Returns a confirmation message.

4. **Decline Agent**
   - Runs when the coordinator rejects the request.
   - Returns a polite rejection message.
   - Does not store the request.

### Workflow Diagram

```text
          Student Request
                 |
                 v
       Placement Advisor Agent
                 |
                 v
         Pydantic Validation
                 |
                 v
        Coordinator Approval
                 |
           YES / NO
           /      \
          v        v
     Operations   Decline
       Agent       Agent
          |          |
          v          v
      Save CSV    Rejection
          |          |
          v          v
          End        End
```

**Important:** The request cannot reach the Operations Agent without passing through the coordinator approval step. Student consent to store personal information must also be checked before saving.

## 5. Project Structure

```text
placementgpt_day7/
│
├── .venv/
│
├── data/
│   └── student_requests.csv
│
├── app.py
├── graph.py
├── tools.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

### File Description

| File | Description |
|---|---|
| `app.py` | Main application that accepts student requests and approval decisions |
| `graph.py` | Defines the LangGraph workflow, nodes, and conditional edges |
| `tools.py` | Contains the Groq LLM configuration, validation model, and CSV-saving function |
| `requirements.txt` | Contains the required Python packages |
| `.env` | Stores the Groq API key |
| `.gitignore` | Prevents sensitive and unnecessary files from being uploaded |
| `data/student_requests.csv` | Stores approved student requests |
| `README.md` | Project documentation |

## 6. Installation and Setup

### Step 1: Create the project folder

Create a folder named:

```text
placementgpt_day7
```

Open this folder in Visual Studio Code.

### Step 2: Create a virtual environment

Open the VS Code terminal and run:

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### Step 4: Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Configure the Groq API key

Create a `.env` file in the project folder.

Add:

```env
GROQ_API_KEY=your_actual_groq_api_key
```

Replace the example with your own Groq API key.

Never upload the `.env` file to GitHub.

## 7. Required Dependencies

Add the following packages to `requirements.txt`:

```text
langchain
langchain-groq
langgraph
pydantic
python-dotenv
typing-extensions
```

Install them using:

```powershell
pip install -r requirements.txt
```

## 8. Running the Application

After creating the Python files and installing the required packages, run:

```powershell
python app.py
```

The application will ask the student to enter a placement-preparation request.

Example:

```text
Student: I'm Irfan. I want a resume review
and a mock interview for a Python Developer role.
```

The Placement Advisor Agent extracts and validates the request.

The coordinator then receives an approval prompt.

Example:

```text
STUDENT REQUEST

Name: Irfan
Target Role: Python Developer
Service: Resume Review and Mock Interview

Coordinator approval? yes / no:
```

If the coordinator enters:

```text
yes
```

The Operations Agent stores the approved request in:

```text
data/student_requests.csv
```

If the coordinator enters:

```text
no
```

The Decline Agent returns a polite rejection message, and the request is not saved.

## 9. Testing the Application

### Test Case 1: Approved Request

Input:

```text
I'm Irfan. I want a resume review
for a Python Developer role.
```

Coordinator decision:

```text
yes
```

Expected result:

- Student request is extracted.
- Information is validated.
- Coordinator approval is received.
- Request is saved in the CSV file.
- Confirmation message is displayed.

### Test Case 2: Rejected Request

Input:

```text
I'm Ravi. I want a mock interview
for a Java Developer role.
```

Coordinator decision:

```text
no
```

Expected result:

- Student request is extracted.
- Coordinator rejects the request.
- Decline message is displayed.
- No new row is added to the CSV file.

### Test Case 3: Invalid Request

Input:

```text
I need help.
```

Expected result:

- The system should request the missing placement details.
- Invalid information should not be stored.
- The approval step should not be reached until validation succeeds.

### Test Case 4: Student Does Not Consent

Input:

```text
I'm Irfan. I want a learning roadmap
for a Python Developer role.
```

If the student does not consent to storing personal information, the system must not save that information.

## 10. Day 7 Concepts Implemented

| Concept | Implementation |
|---|---|
| VS Code | Project development environment |
| Virtual Environment | Independent `.venv` |
| Agent Separation | Placement Advisor and Operations agents |
| Hand-off | Passing validated information through graph state |
| Pydantic | Structured student request validation |
| Checkpoint | `InMemorySaver()` |
| Thread ID | Identifies a particular graph execution |
| Human-in-the-loop | Coordinator approval |
| Interrupt | Pauses the workflow |
| Resume | Continues using `Command(resume=...)` |
| Conditional Edges | Selects Operations or Decline |

## 11. Learning Outcomes

After completing this project, I will understand:

- How to organize an AI agent project in VS Code.
- How to create and activate a fresh Python virtual environment.
- How to divide a large AI application into smaller agents.
- How agents exchange information through shared state.
- How to validate structured information using Pydantic.
- How LangGraph checkpoints preserve workflow state.
- How to pause execution for human approval.
- How to resume a paused workflow.
- Why sensitive or important actions should require human approval.

## 12. Future Enhancements

- Integrate PlacementGPT's existing Google Sheets enquiry-storage tool.
- Connect the workflow to the existing resume analyzer.
- Add mock interview scheduling.
- Add personalized career roadmap generation.
- Add a Marketing Agent and a Supervisor Agent.
- Integrate the Day 7 workflow into the main PlacementGPT application.

## 13. Conclusion

The PlacementGPT Day 7 project demonstrates a multi-agent workflow with human approval using LangGraph.

Instead of allowing an AI agent to perform every action independently, the system separates student support from operations and introduces a coordinator approval checkpoint.

This makes the workflow more structured, controlled, and suitable for extending into a complete AI-powered placement preparation assistant.

---

**Project:** PlacementGPT – Day 7

**Workshop:** AI Agents

**Focus:** VS Code, Agent Hand-offs, Checkpoints and Human Approval