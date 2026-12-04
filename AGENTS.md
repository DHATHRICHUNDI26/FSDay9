# AGENTS.md

## Repo layout
- This is a small multi-folder repo, not a single app package: `activity1/` (script-style ticket manager), `activity2/` (uv-managed FastAPI project), `diagnostic_task/` (standalone FastAPI + pytest task).
- `activity2` is the only tracked subproject with `pyproject.toml`, `uv.lock`, and a `.venv`; run its commands from `activity2/` or via `uv run --directory D:\fs\fs_01\activity2 ...`.

## `activity2` (FastAPI, uv)
- Install/sync deps: `cd activity2; uv sync --dev`
- Run tests: `cd activity2; uv run pytest -q` (pytest config sets `pythonpath=["."]` and `testpaths=["tests"]`; without that config, root-level imports like `from config import ...` can fail).
- Run app: `cd activity2; uv run uvicorn main:app --reload` (or `uv run python main.py`, which uses `settings.host/port/debug`).
- Single-test examples: `cd activity2; uv run pytest tests/test_main.py -q`, `cd activity2; uv run pytest tests/test_main.py::test_get_root_preserves_existing_response -q`.
- Entrypoint is `activity2/main.py` with `app = FastAPI(...)`; `GET /` must return `{"message": "Hello, World!"}` by default (see `tests/test_main.py`).
- Config/env parsing lives in `activity2/config.py` + `activity2/utils.py`; invalid env values raise `ConfigurationError`/`UtilityError` (e.g. bad `APP_PORT`, bad `APP_DEBUG`).
- `activity2/src/activity2/__init__.py` is a placeholder and not the FastAPI entrypoint. `uv.lock` and `pyproject.toml` are the dependency source of truth.

## `diagnostic_task` / `activity1`
- `diagnostic_task` has no manifest; tests import `from main import app`. Run from that dir: `cd diagnostic_task; python -m pytest -q` (or `pytest -q`) with FastAPI/test deps available in the active environment.
- `activity1` is plain Python scripts (`main.py`, `ticket_manager.py`) with no package/test config; no repo-level CI, pre-commit, or lint/typecheck config was found.