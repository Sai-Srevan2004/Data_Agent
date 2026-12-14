# Text-to-SQL Agent

Ask questions about a MySQL database in plain English and get a clear answer back.

The agent is built with **LangGraph**. It turns a question into SQL, validates that SQL against the real schema and a safety policy **before** it reaches the database, repairs its own mistakes, and explains the result in plain language. It remembers the conversation, so follow-ups such as *"and how many of those are cancelled?"* work.

## Highlights

- **Multi-step LangGraph pipeline** with conditional routing: clarification, validation, execution, self-correction and interpretation.
- **Safety does not depend on the LLM behaving.** Every query passes a deterministic, AST-based validator (sqlglot) and runs in a read-only, time-limited database session.
- **Secure columns.** Columns such as `customers.email` can be hidden by configuration. The LLM never sees them and the validator treats them as non-existent.
- **Self-correction.** Rejected or failed SQL goes back to the model together with the exact error message, with a hard cap on retries.
- **Clarifying questions** when a request is unclear, and friendly replies to greetings.
- **Conversation memory** with trimmed history, so context stays small.

## Architecture

```mermaid
flowchart TD
    A([User question]) --> B[query_curation]
    B -->|needs clarification| C[clarification]
    B -->|ready| D[sql_generation]
    D --> E[sql_validation]
    E -->|safe| F[sql_execution]
    E -->|unsafe, retries left| G[sql_correction]
    E -->|unsafe, no retries left| H[final_response]
    F -->|success| I[result_interpretation]
    F -->|error, retries left| G
    F -->|error, no retries left| H
    G -->|corrected SQL| E
    G -->|empty SQL| H
    C --> H
    I --> H
    H --> J([Answer, history saved])
```

| Node | Responsibility |
|---|---|
| `query_curation` | Resolves follow-ups using chat history, rewrites the question so it stands alone, or asks one clarification question |
| `sql_generation` | Writes MySQL from the live schema (tables, columns, keys, column comments) |
| `sql_validation` | Deterministic safety check, no LLM involved |
| `sql_execution` | Runs the query with a row limit applied inside the SQL |
| `sql_correction` | Rewrites the SQL using the exact validator or database error (maximum 2 attempts) |
| `result_interpretation` | Turns the rows into a plain-language answer |
| `final_response` | Single exit point: builds the reply and saves the turn to the conversation history |

## Safety layers

Each layer works independently of the others.

| Layer | Where | What it stops |
|---|---|---|
| AST validator | `utils/sql_validator.py` | Anything other than a single `SELECT` / `UNION` / `WITH` statement; `INTO OUTFILE`; `FOR UPDATE`; `SLEEP`, `BENCHMARK`, `LOAD_FILE`, `GET_LOCK` and similar functions |
| Schema allowlist | validator + `database/schema_inspector.py` | Unknown tables or columns, other databases, `information_schema`, `mysql.*`, tables in `SCHEMA_EXCLUDE_TABLES` |
| Secure columns | `SCHEMA_EXCLUDE_COLUMNS` | Hidden columns are removed from the schema, so they cannot be selected, filtered on, sorted by or grouped by |
| `SELECT *` guard | validator | `SELECT *` and `t.*` on any table that has a secure column (the database runs the original query, so a star would leak it) |
| Row cap in the SQL | `utils/sql_utils.py` | Huge result sets: the `LIMIT` is part of the query, so MySQL never sends more rows |
| Read-only session and timeout | `database/connection.py` | Writes and runaway queries, even if the validator had a bug |
| Retry cap | `agents/sql_agent/routers.py` | Endless correction loops |
| Data treated as data | `prompts/result_interpretation.py` | Reduces the risk of instructions hidden in database values (best effort; this step has no tools, so the worst case is misleading text) |

## Getting started

### Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- MySQL 8 (or a compatible server)
- A Groq API key

### Install

```bash
uv sync
```

This creates the virtual environment and installs the dependencies listed in `pyproject.toml`.

### Configure

Create a `.env` file in the project root :
```env
GROQ_API_KEY=your_groq_api_key
LLM_NAME=your_groq_model_name

DB_HOST=localhost
DB_PORT=3306
DB_NAME=your_database
DB_USER=your_readonly_user
DB_PASSWORD=your_password

# Optional
DB_QUERY_TIMEOUT_SECONDS=15
SCHEMA_EXCLUDE_TABLES=[]
SCHEMA_EXCLUDE_COLUMNS=["customers.email"]
SCHEMA_INCLUDE_VIEWS=true
```

Use a database user that only has `SELECT` permission. The agent should never connect as an admin account.

### Run

```bash
uv run python -m app.main
```

```text
You: How many orders are there in each status?
You: And how many of those are cancelled?
```

Type `exit` to quit.

## Secure columns

List sensitive columns in `.env` as `table.column`:

```env
SCHEMA_EXCLUDE_COLUMNS=["customers.email", "customers.phone"]
```

What happens:

1. The column is removed when the schema is read, so the LLM never sees it.
2. The validator rejects any query that references it, including in `WHERE`, `ORDER BY`, `GROUP BY`, joins, subqueries, CTEs, aliases and different letter cases.
3. `SELECT *` is rejected on queries that touch a table with a secure column.

If a view exposes the same column, list it as well, for example `"customer_view.email"`.

## Project structure

```text
app/
  main.py                      terminal chatbot
  agents/sql_agent/
    graph.py                   LangGraph definition
    state.py                   shared state
    routers.py                 conditional routing and retry limit
    conversation.py            history handling
    query_models.py            structured output of the curation step
    nodes/                     one file per node
  config/settings.py           environment-driven settings
  database/
    connection.py              engine with read-only session and timeout
    schema_inspector.py        schema discovery, secure-column filtering
  prompts/                     prompts for each LLM step
  utils/
    agent_runner.py            entry point used by the chatbot
    llm.py                     Groq client
    sql_validator.py           safety validator
    sql_utils.py               SQL cleaning and row limit
```

## Design decisions

- **Validation by AST, not regex.** String matching misses comments, casing and nesting. Parsing the query with sqlglot lets the validator check what the query actually does.
- **Schema read from the database.** The prompt and the allowlist come from the same live schema, including column comments, so they cannot drift apart.
- **Error messages drive the retry loop.** The correction step receives the validator's or MySQL's real message instead of a generic "try again".
- **One exit node.** Every path ends in `final_response`, so history is saved the same way for answers, failures and clarifications.
- **Defense in depth.** The validator, the read-only session and the database permissions each protect on their own.

## Limitations and future improvements

- MySQL only. Adding PostgreSQL would need a dialect setting in the validator and prompts.
- Conversation history is kept in memory and is lost on restart. A persistent LangGraph checkpointer (SQLite or PostgreSQL) is the next step.
- The whole schema goes into the prompt, which works for dozens of tables. Larger databases need schema retrieval.
- No authentication or row-level security yet.
- Production hardening ideas:
  - Enforce column hiding in the database with column-level grants for the agent's user.
  - Block information functions such as `VERSION()` and `CURRENT_USER()`.
  - Reject expensive queries using `EXPLAIN`.
  - Add an audit log, tracing and token-cost tracking.
  - Serve the agent through an API with streaming.