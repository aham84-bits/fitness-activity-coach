# fitness-activity-coach
BITS Pilani Conversational AI Assignment 1 – P49


# Fitness Knowledge and Activity Coach

Conversational AI – Assignment 1, Phase I  
BITS Pilani WILP | S1-26_AIMLCZG521

## Project overview

The Fitness Knowledge and Activity Coach is a conversational assistant for maintaining synthetic fitness goals and activity logs. It supports setting/updating a daily or weekly goal, logging walking/running/cycling activity, checking progress and requesting a weekly activity summary. It is an informational activity tracker, not a medical or clinical system.

## Phase I capabilities

- **L1–L3 – Conversation workflow:** LLM-based intent and parameter extraction, structured JSON validation, intent routing, clarification handling and controlled responses.
- **L4 – Tool/function calling:** Python functions perform step totals, goal-progress calculations, remaining-target calculations, activity summaries and goal comparisons.
- **L5 – Memory:** CSV files persist goals and activity records; per-user in-memory context stores pending intent/details for multi-turn clarification.

## Architecture

```text
Streamlit chat
    -> input/session validation
    -> ConversationOrchestrator
        -> intent_extraction + LLM (Qwen2.5-3B-Instruct)
        -> FileSystemMemory
            -> database.py -> goals.csv / activities.csv
        -> tool_registry.py
            -> fitness_tools.py + tool_validation.py
    -> validated assistant response / error handler
```

## Repository structure

The notebook export contains the implementation in `fitness_chatbot_development.py`. When preparing the final repository, materialize the notebook's `%%writefile` modules into the following structure and ensure that the integrated Streamlit app is the only active `app.py`.

```text
.
├── app.py
├── check_llm.py
├── session.py
├── validators.py
├── error_handler.py
├── requirements.txt
├── README.md
├── goals.csv                 # generated at runtime
├── activities.csv            # generated at runtime
├── src/
│   ├── __init__.py
│   ├── database.py
│   ├── generate_synthetic_data.py
│   ├── intent.py
│   ├── intent_extraction.py
│   ├── orchestrator.py
│   ├── fitness_tools.py
│   ├── tool_validation.py
│   ├── tool_registry.py
│   └── memory.py
└── tests/
    ├── test_orchestrator.py
    ├── test_memory.py
    └── test_integration.py
```

## Prerequisites

- Python 3.10 or 3.11.
- pip and an internet connection for initial package/model download.
- The Qwen model `Qwen/Qwen2.5-3B-Instruct` from Hugging Face.
- CUDA-capable GPU is optional; the model loader selects CUDA when available and CPU otherwise.
- Install dependencies listed in `requirements.txt`. The notebook names `torch`, `transformers`, `accelerate`, `python-dotenv`, `pydantic`, `pytest` and `streamlit`. Add `pandas` if retaining the CSV preview cell.

## Setup and installation

### Windows (Command Prompt)

```bat
py -3.10 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS/Linux

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Generate synthetic data

From the repository root:

```bash
python -m src.generate_synthetic_data
```

The generator creates/updates `goals.csv` and `activities.csv` with synthetic users and sample activity records. Do not place real personal health data or credentials in these files.

## Run the application

Use the integrated `app.py` that constructs the LLM generator, `FileSystemMemory`, `ConversationOrchestrator` and tool registry:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

**Important implementation note:** the supplied notebook contains an integrated Streamlit app definition and, later, a separate placeholder-only app definition that replies that fitness features will be connected later. Do not use the placeholder version for the final demonstration. Also remove Google Colab-only launch code (`google.colab`, `get_ipython`, `proxyPort`) from a local application entry point.

## Supported conversation examples

| User input | Expected operation |
|---|---|
| `Set my daily walking goal to 8000 steps.` | Save a daily walking goal. |
| `I walked 6000 steps today.` | Record today's walking activity. |
| `How much of my goal have I completed?` | Retrieve today's matching activity and call progress tools. |
| `Log my walk.` followed by `6000 steps.` | Ask for the missing amount, retain pending context and complete the activity on the next turn. |
| `Summarize my activities for this week.` | Retrieve the date-bounded records and call the weekly summary tool. |
| `Change my daily goal to 10000 steps.` | Update the target while preserving other goal fields. |

A representative test scenario sets an 8,000-step daily goal, records 6,000 steps and expects 75% progress. The weekly-summary unit test seeds seven days with 6,000 steps/day and expects 42,000 total steps and a 6,000-step daily average. These are values asserted by the test fixtures; capture actual application output separately for submission evidence.

## Run tests

```bash
python -m pytest -q tests/test_orchestrator.py
python -m pytest -q tests/test_memory.py
python -m pytest -q tests/test_integration.py
```

Or run all tests together:

```bash
python -m pytest -q
```

Save the real terminal output and include it with the report. The notebook contains test definitions and test commands, but the supplied export does not include the terminal results.

## Data design

- `goals.csv`: `user_id`, `activity_type`, `target`, `unit`, `frequency`.
- `activities.csv`: `user_id`, `activity_type`, `date`, `steps`, `duration_minutes`, `distance_km`.

Goal and activity records are persisted in CSV. Pending conversation context is held in a Python dictionary keyed by user ID and is cleared after the clarification is completed; it is not durable across process restarts.

## Known limitations

- CSV is intended for a small prototype and is not a transactional, concurrent production database.
- Pending clarification context is process-memory state and is lost on application restart.
- CPU inference may have high latency; initial model download can be large.
- Real-model intent extraction needs separate evaluation; automated tests use deterministic fake generators.
- The final local app must use the integrated app definition, not the later placeholder-only Streamlit example.
- Capture actual screenshots, five or more executed conversation transcripts, test logs and a working video link; these artifacts are not embedded in the supplied source file.

## Team ownership

| Member | Responsibility | Main source mapping |
|---|---|---|
| Member 1 | L1–L3: scope, LLM integration, intent, prompts, orchestration, tests and architecture | `check_llm.py`, `src/intent.py`, `src/intent_extraction.py`, `src/orchestrator.py`, `tests/test_orchestrator.py` |
| Member 2 | L4: deterministic fitness tools, validation, registry and tests | `src/fitness_tools.py`, `src/tool_validation.py`, `src/tool_registry.py` |
| Member 3 | L5: synthetic dataset, CSV database, memory and tests | `src/generate_synthetic_data.py`, `src/database.py`, `src/memory.py`, `tests/test_memory.py` |
| Member 4 | Streamlit UI, session handling, validators, error handling and integration | `app.py`, `session.py`, `validators.py`, `error_handler.py`, `tests/test_integration.py` |

Each member should add their actual commit IDs, test evidence and Microsoft Stream timestamp to the final contribution record. The technical challenge notes should be checked by the person who performed the work.

## Evidence and submission notes

For the final assessment recording, demonstrate application startup, repository structure, at least five real scenarios, the multi-turn memory case, L4 tool execution, negative input handling and each member's own code/test. Preserve actual screenshots and logs; do not present reconstructed transcripts as captured live output.

The final report and repository should include the GitHub URL, Microsoft Stream URL, actual member-specific timestamps and any required references. Never commit passwords, API keys, private user data or confidential information.
