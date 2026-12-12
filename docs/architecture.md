# P49 – System Architecture and Technical Design

## 1. Overall System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit UI]
    B --> C[Conversation Orchestrator]
    C --> D[LLM - Intent Identification]
    D --> C
    C -->|Tool invocation| E[L4 - Fitness Tools]
    E -->|Calculation result| C
    C -->|Read and update state| F[L5 - Memory]
    F --> G[(SQLite Database)]
    G --> F
    F -->|Stored context| C
    C --> H[Response Validation and Error Handling]
    H --> B
    B --> I[Final Response to User]
```

## 2. Component-Level Design

```mermaid
flowchart TD
    A[User Input] --> B[Input Validation]
    B --> C[Retrieve Conversation Context]
    C --> D[Intent Identification and Parameter Extraction]
    D --> E{Required Details Available and Valid?}
    E -->|No| F[Save Pending Context or Return Error]
    F --> M[Response Generation]
    E -->|Yes| G[Select Action]
    G --> H{Action Type}
    H -->|Save or Update| I[Update Memory]
    H -->|Calculate or Summarize| J[Retrieve Goal and Activity Data]
    J --> K[Validate and Execute Fitness Tool]
    I --> L[Validate Result and Handle Errors]
    K --> L
    L --> N[Update Conversation Context]
    N --> M
    M --> O[Final Response]
```

## 3. Component Responsibilities

| Component | Responsibility |
|---|---|
| Streamlit UI | Accept user input and display responses. |
| Conversation Orchestrator | Identify user intent, retrieve context and decide which operation to execute. |
| LLM | Understand natural language input and extract required parameters. |
| Fitness Tools | Validate inputs and perform fitness calculations and activity summaries. |
| Memory | Store and retrieve fitness goals, activity logs and conversation context. |
| Response Validation | Validate results and handle errors before returning the response. |

## 4. Component Interfaces

The components communicate through Python function calls. Input and output data are exchanged using Python dictionaries and lists.

The detailed interface definitions are available in interface_contracts.md.

## 5. Conversation State Management

The application maintains the following information for each user:

- Fitness goals.
- Activity logs.
- Previous conversation context.

The stored information is retrieved when the user asks a follow-up question. The memory is updated whenever the user sets or modifies a goal, records an activity or provides additional conversation details.

SQLite is used to persist the information.

## 6. Technology Selection

| Technology | Purpose | Justification |
|---|---|---|
| Python | Application development | Supports conversational AI integration and data processing. |
| Qwen 2.5 3B Instruct | Intent identification and parameter extraction | Runs through Hugging Face Transformers without a paid API. |
| Pandas | Activity data processing | Supports fitness data aggregation and summaries. |
| SQLite | Memory persistence | Lightweight database for storing goals, activities and context. |
| Streamlit | User interface | Provides a simple conversational interface. |

## 7. Latency, Reliability and Cost

| Aspect | Consideration |
|---|---|
| Latency | Model response time depends on the available CPU or GPU. Fitness calculations run locally. |
| Reliability | Input validation, validated fitness functions and error handling are used to improve reliability. |
| Cost | Local inference has no API charges. Google Colab can also run the model within its free usage limits. |

## 8. Error Handling

Invalid inputs and missing information are handled before executing the fitness functions or updating memory.

Tool execution failures are handled by the orchestrator and an appropriate response is returned to the user.

The application provides only non-medical fitness progress feedback.