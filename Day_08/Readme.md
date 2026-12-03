# 🤝 Day 8: Multi-Agent Supervisor Team, Shared-State Contracts & Production Safety

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Supervisor%20Pattern-purple.svg)](https://langchain-ai.github.io/langgraph/)
[![Groq Cloud](https://img.shields.io/badge/LLM-Groq%20Cloud-orange.svg)](https://groq.com/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-green.svg)](https://www.trychroma.com/)
[![Pydantic v2](https://img.shields.io/badge/Validation-Pydantic%20v2-red.svg)](https://docs.pydantic.dev/)

Welcome to **Day 8** of the Agentic AI series. In this module, we scale from single-flow HITL graphs to a **Supervisor-orchestrated Multi-Agent AI Workforce** for **BrightPage Stationery & Office Supplies**. Using a strict **one-writer-per-key shared-state contract**, a hybrid deterministic + LLM **Supervisor**, isolated specialist roles (**Sales & Support**, **Marketing**, **Operations**), mandatory **owner approval interrupts**, persistent **ChromaDB RAG**, structured file logging, and **`recursion_limit` loop protection**, we build a resilient multi-agent team.

---

## 🎯 Overview & Objectives

- **Domain:** *BrightPage Stationery & Office Supplies — AI Workforce*
- **Primary Files:** [`team.py`](team.py), [`agents.py`](agents.py), [`tools.py`](tools.py), [`app.py`](app.py), [`test_team.py`](test_team.py)
- **Model Used:** `openai/gpt-oss-20b` via Groq Cloud (`ChatGroq`, `temperature=0.2`, `max_retries=3`)
- **Key Concepts:**
  1. **Supervisor Multi-Agent Architecture:** Central `supervisor` node routing between `sales`, `marketing`, `owner_approval -> operations / decline`, and `FINISH`.
  2. **Hybrid Deterministic + LLM Routing:** Enforces fast, zero-token deterministic rules in Python first, falling back to `llm.with_structured_output(Decision)` only when needed.
  3. **Shared-State Contract (One Writer per Key):** Prevents race conditions and overwrites across agents by assigning explicit ownership to each `TeamState` field.
  4. **Mandatory Human-in-the-Loop Gate:** Any `operations` transition from `supervisor` automatically routes through `owner_approval` (`interrupt`) before writing orders or generating invoices.
  5. **Production Safety Rails:** File + console logging (`team.log`), thread-isolated checkpointing (`InMemorySaver`), and `GraphRecursionError` guards (`recursion_limit=15`).

---

## 🧠 Architecture & Engineering Concepts

### 1. Supervisor-Orchestrated Workforce Graph
Unlike static pipelines, the `supervisor` acts as the team manager—evaluating completed work (`done`) and shared state flags to decide which specialist runs next or when to `FINISH`:

```
┌────────────────────────────────────────────────────────────────────────┐
│              BrightPage Stationery AI Workforce (Day 8)                │
└────────────────────────────────────────────────────────────────────────┘

                             ┌───────────────┐
                             │    __START__  │
                             └───────┬───────┘
                                     │
                                     ▼
                           ┌───────────────────┐
                  ┌───────►│    supervisor     │◄────────────────────┐
                  │        └─────────┬─────────┘                     │
                  │                  │ (conditional edge: route)     │
        ┌─────────┴──────┬───────────┼───────────┬─────────────┐     │
        │ sales          │ marketing │ operations│ FINISH      │     │
        ▼                ▼           ▼           ▼             │     │
┌───────────────┐ ┌─────────────┐ ╔═════════════════╗       ┌──────┐ │
│     sales     │ │  marketing  │ ║ owner_approval  ║       │ END  │ │
│(FAQ / Orders) │ │(Promo Draft)│ ║  (interrupt())  ║       └──────┘ │
└───────┬───────┘ └──────┬──────┘ ╚════════╤════════╝                │
        │                │                 │ (after_approval)        │
        │                │          ┌──────┴──────┐                  │
        │                │     yes  │             │  no              │
        │                │          ▼             ▼                  │
        │                │   ┌─────────────┐ ┌──────────┐            │
        │                │   │ operations  │ │ decline  │            │
        │                │   │(CSV+Invoice)│ │(Notice)  │            │
        │                │   └──────┬──────┘ └────┬─────┘            │
        │                │          │             │                  │
        └────────────────┴──────────┴─────────────┴──────────────────┘
```

### 2. Shared-State Contract (`TeamState`: One Writer per Key)
Every field in `TeamState` has a single designated writer to maintain clean state provenance:

| State Key | Written By | Read By | Purpose |
| :--- | :--- | :--- | :--- |
| `message` | `app.py` (user input) | `supervisor`, `sales`, `marketing` | Raw customer or owner message |
| `reply` | Active agent / `decline` | `app.py` | Final user-facing response text |
| `order` | `sales` **ONLY** | `owner_approval`, `operations` | Validated `StationeryOrder` dict + computed pricing |
| `approved` | `owner_approval` **ONLY** | `supervisor`, `after_approval` | Boolean owner approval outcome |
| `invoice` | `operations` **ONLY** | `app.py` | Formatted invoice string for approved orders |
| `post` | `marketing` **ONLY** | Owner | Draft promotional post (Instagram / WhatsApp) |
| `done` | Worker nodes (appended) | `supervisor` | Execution ledger (`["sales"]`, `["marketing"]`, etc.) |
| `next` | `supervisor` **ONLY** | `route` edge | Next routing target (`sales`, `marketing`, `operations`, `FINISH`) |

### 3. Hybrid Supervisor Routing (Deterministic Rules First)
To minimize latency, token cost, and routing drift, `supervisor` checks hard Python rules before invoking `decider = llm.with_structured_output(Decision)`:
1. If `"approved" in state` ➔ `"FINISH"` (order already approved/declined and finalized).
2. If `"marketing" in done` ➔ `"FINISH"` (promo draft complete).
3. If `"sales" in done` and no `order` exists ➔ `"FINISH"` (customer FAQ/incomplete inquiry answered).
4. Otherwise, query the LLM structured `Decision` using `SUPERVISOR_PROMPT` and state summary (`message`, `done`, `has_order`).

### 4. Specialist Roles & Pricing Engine
- **Role 1 · `sales` (`agents.py`):** Runs a LangChain `create_agent` backed by `[get_price, is_open, search_faq]` (`BRIGHTPAGE_FAQS` stored in persistent ChromaDB at `data/chroma`). Extracts complete orders via `OrderCheck` + `StationeryOrder` Pydantic schemas (supporting 10 BrightPage catalogue items) and computes totals via `calculate_order_totals()`:
  - **Bulk Discount:** 10% off when `qty >= 10` or `subtotal > Rs 1000`.
  - **Delivery Fee:** `Rs 0` for `store_pickup` or post-discount subtotal `> Rs 500`; otherwise `Rs 40`.
- **Role 2 · `marketing` (`agents.py`):** Drafts concise Instagram/WhatsApp promotional posts (< 45 words) for `"Owner: ..."` prompts without inventing unapproved prices or discounts.
- **Role 3 · `operations` & `decline` (`agents.py`):** Executed only after `owner_approval` (`interrupt()`). On `"yes"`, `operations` persists the order to `data/orders.csv` and builds an invoice; on `"no"`, `decline` returns a polite notice without touching CSV storage.

---

## 🛠️ Component Breakdown

| File | Purpose | Key Technical Details |
| :--- | :--- | :--- |
| [`team.py`](team.py) | **Supervisor & Team Graph** | Defines `TeamState`, `Decision` Pydantic router, hybrid `supervisor()`, and compiles the multi-agent `StateGraph` with `InMemorySaver`. |
| [`agents.py`](agents.py) | **Specialist Workers & HITL** | Implements `StationeryOrder`/`OrderCheck` schemas, `sales` (`create_agent`), `marketing`, `owner_approval` (`interrupt`), `operations`, and `decline`. |
| [`tools.py`](tools.py) | **Catalogue, ChromaDB & Storage** | Configures `ChatGroq`, 10-item `STATIONERY_CATALOGUE`, 16 `BRIGHTPAGE_FAQS` in `chromadb.PersistentClient("data/chroma")`, `@tool` functions, pricing logic, and `save_order()`. |
| [`app.py`](app.py) | **Interactive Workforce CLI** | Configures `team.log` + console logging, handles `Owner:` vs. customer prompts, resumes `__interrupt__`, and catches `GraphRecursionError` (`recursion_limit=15`). |
| [`test_team.py`](test_team.py) | **Sign-Off Test Suite** | Verifies FAQ routing, Order + YES (`invoice` + CSV row), Order + NO (CSV unchanged), Marketing draft flow, `team.log` output, and `GraphRecursionError` at `recursion_limit=2`. |
| [`requirements.txt`](requirements.txt) | **Dependencies** | Lists `langchain`, `langchain-groq`, `langgraph`, `chromadb`, `pydantic`, and `python-dotenv`. |
| [`.gitignore`](.gitignore) | **Exclusions** | Ignores `.env`, `.venv/`, `__pycache__/`, `data/chroma/`, `team.log`, `credentials.json`, and `*.pyc`. |

---

## 📊 Verification & Automated Sign-Off Tests

Execute the 5-part automated sign-off test suite from inside `DAY8/`:

```bash
cd DAY8
python test_team.py
```

| Test Case | Flow Verified | Expected Outcome |
| :--- | :--- | :--- |
| **1. FAQ Question** | `supervisor -> sales -> FINISH` | Answers via ChromaDB `search_faq`; no `owner_approval` interrupt; CSV unchanged. |
| **2. Order + Owner YES** | `sales -> supervisor -> owner_approval -> operations -> supervisor -> FINISH` | Triggers `interrupt`, saves order to `data/orders.csv`, and generates formatted `INVOICE`. |
| **3. Order + Owner NO** | `sales -> supervisor -> owner_approval -> decline -> supervisor -> FINISH` | Triggers `interrupt`, returns polite decline, leaves `data/orders.csv` unchanged. |
| **4. Owner Marketing** | `supervisor -> marketing -> FINISH` | Drafts promotional post (`post` key written) without interrupting or modifying orders. |
| **5. Logging & Recursion Safety** | `team.log` + `recursion_limit=2` | Confirms `"supervisor ->"` entries exist in `team.log` and `GraphRecursionError` is caught cleanly. |

---

## 🚀 How to Run

1. **Install Dependencies & Configure `.env`:**
   Ensure `GROQ_API_KEY` is set in your root `.env` file and install Day 8 requirements:
   ```bash
   pip install -r DAY8/requirements.txt
   ```
2. **Launch the Interactive CLI:**
   ```bash
   cd DAY8
   python app.py
   ```
   - Send customer queries or orders (e.g., `I'm Ravi, 2 spiral notebooks for home delivery on 24 Dec.`).
   - Send marketing instructions prefixed with `Owner:` (e.g., `Owner: write a Diwali offer post for our spiral notebooks`).
3. **Run Sign-Off Tests:**
   ```bash
   python test_team.py
   ```
