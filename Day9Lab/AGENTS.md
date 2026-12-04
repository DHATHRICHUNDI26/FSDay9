# AGENTS.md

## Project

`ticket-service` — a ticket-domain service. Currently a scaffold only: the
package exposes a version string and imports cleanly, but no ticket logic
exists yet. Python 3.12, managed with `uv`; tests use `pytest`.

## Setup and commands

Run everything from this directory (`Day9Lab/`):

- Install/sync the environment (includes dev deps): `uv sync --dev`
- Run the full test suite: `uv run pytest -q`
- Run one file: `uv run pytest tests/test_package.py -q`
- Run one test: `uv run pytest tests/test_package.py::test_package_is_importable -q`
- Check the package imports: `uv run python -c "import ticket_service"`

Python 3.12 is pinned in `.python-version`; uv provisions it on first sync.
`uv.lock` and `pyproject.toml` are the source of truth for dependencies — add
runtime deps to `[project].dependencies` and test-only deps to
`[dependency-groups].dev`.

> Environment note: if `uv` fails with "not enough space on the disk", the
> machine's C: drive/cache is full. Set `UV_CACHE_DIR` to a location on a drive
> with free space before running the commands.

## Layout

```
Day9Lab/
├── pyproject.toml          # metadata, deps, pytest config (pythonpath = ["src"])
├── uv.lock                 # locked dependency versions — commit changes
├── .python-version         # 3.12
├── README.md
├── src/
│   └── ticket_service/     # application package (src layout)
│       └── __init__.py
└── tests/
    └── test_package.py
```

Keep the src layout: implementation goes under `src/ticket_service/`, tests
under `tests/` with names matching `test_*.py`. pytest already adds `src` to
`sys.path`, so tests import the package directly (`import ticket_service`).

## Conventions

**Type hints** — annotate all public functions, methods, and module-level
constants; test functions return `-> None`. Use PEP 604 unions (`str | None`)
and builtin generics (`list[str]`, `dict[str, int]`) rather than
`typing.Optional`/`typing.List`. Prefer `dataclasses` for domain records.

**Naming** — `snake_case` for modules, functions, variables, and test names;
`PascalCase` for classes and exceptions; `UPPER_SNAKE_CASE` for constants.
Name modules after the domain concept (`tickets.py`, `storage.py`), and
exceptions after the failure (`TicketValidationError`, `TicketStorageError`).
Prefix internal helpers with a single underscore.

**Error handling** — define a project-specific exception hierarchy rooted in
`TicketError`; make validation errors subclass `ValueError` and storage/IO
errors subclass `Exception`. Raise specific exceptions with actionable
messages instead of generic `Exception`/`RuntimeError`, and never use bare
`except:` or silently swallow errors. Validate at the boundary (public
functions, API edges) and let unexpected exceptions propagate. In tests,
assert with `pytest.raises(...)`.
