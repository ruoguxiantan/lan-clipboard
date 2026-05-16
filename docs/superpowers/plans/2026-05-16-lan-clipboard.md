# LAN Clipboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a `uv` managed FastAPI app for sharing one text clipboard across local-network browser clients.

**Architecture:** FastAPI serves a static browser UI, REST endpoints, and a WebSocket stream. Clipboard state is an in-memory dataclass guarded by an async lock and broadcast to connected WebSocket clients after writes.

**Tech Stack:** Python 3.12, uv, FastAPI, Uvicorn, Pytest, httpx.

---

### Task 1: Project Skeleton and Tests

**Files:**
- Create: `pyproject.toml`
- Create: `README.md`
- Create: `tests/test_clipboard_store.py`
- Create: `tests/test_api.py`

- [ ] **Step 1: Create project config**

Define package metadata, runtime dependencies, dev dependencies, and the `lan-clipboard` console script.

- [ ] **Step 2: Write failing store tests**

Test initial state, revision increments on update, and revision increments on clear.

- [ ] **Step 3: Write failing API tests**

Test health, read/update/delete endpoints, optional token checks, and WebSocket update delivery.

- [ ] **Step 4: Run tests to verify red**

Run: `uv run pytest`

Expected: tests fail because `lan_clipboard` implementation modules do not exist yet.

### Task 2: Core Implementation

**Files:**
- Create: `src/lan_clipboard/__init__.py`
- Create: `src/lan_clipboard/clipboard_store.py`
- Create: `src/lan_clipboard/settings.py`
- Create: `src/lan_clipboard/main.py`

- [ ] **Step 1: Implement clipboard store**

Create an async store with `snapshot`, `set_text`, and `clear` methods.

- [ ] **Step 2: Implement settings**

Read host, port, and optional token from CLI args and environment variables.

- [ ] **Step 3: Implement FastAPI routes**

Serve health, web UI, REST clipboard endpoints, token checks, and WebSocket broadcast.

- [ ] **Step 4: Run tests to verify green**

Run: `uv run pytest`

Expected: all tests pass.

### Task 3: Browser UI and Docs

**Files:**
- Create: `src/lan_clipboard/templates/index.html`
- Create: `src/lan_clipboard/static/app.js`
- Create: `src/lan_clipboard/static/style.css`
- Modify: `README.md`

- [ ] **Step 1: Implement UI**

Create a single-page interface with a textarea, status line, save, copy, and clear buttons.

- [ ] **Step 2: Document usage**

Explain setup, running on `0.0.0.0:8787`, LAN access, and optional token mode.

- [ ] **Step 3: Run final verification**

Run: `uv run pytest`

Expected: all tests pass.
