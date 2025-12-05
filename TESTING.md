# Testing

## Setup

```bash
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Run Tests

All tests:

```bash
pytest -v
```

Unit tests only (fast, no network):

```bash
pytest -v -m "not integration"
```

Integration tests only (requires network):

```bash
pytest -v -m integration
```

With coverage:

```bash
pytest --cov=server -m "not integration"
```

## Test Structure

- `tests/test_server.py` - Unit tests (mocked, fast)
- `tests/test_integration.py` - Integration tests (real DDGS calls, requires network)
