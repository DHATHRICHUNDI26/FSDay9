# ticket-service

Minimal Python 3.12 project scaffold for a ticket-domain service.

The service itself is not implemented yet; this repo only holds the project
layout, packaging configuration, and a smoke test.

## Requirements

- [uv](https://docs.astral.sh/uv/)

## Setup

```powershell
cd D:\fs\fs_01\Day9Lab
uv sync --dev
```

`uv` reads `.python-version` and provisions Python 3.12 automatically if needed.

## Run tests

```powershell
uv run pytest -q
```

## Layout

```
Day9Lab/
├── pyproject.toml
├── uv.lock
├── .python-version
├── README.md
├── src/
│   └── ticket_service/
│       └── __init__.py
└── tests/
    └── test_package.py
```
